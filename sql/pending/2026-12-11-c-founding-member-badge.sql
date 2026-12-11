-- Founding Member badge.
-- Anyone who joins the Collector Club or VIP before the holiday sale ends
-- (Dec 26, 2026, 11:59 PM Pacific) is marked as a founding member for good.
-- Only the database sets this flag: whatever the page sends is ignored, so
-- nobody can give themselves the badge.

alter table public.user_collections
  add column if not exists founding_member boolean not null default false;

create or replace function public.set_founding_member()
returns trigger
language plpgsql
as $$
declare
  cutoff constant timestamptz := '2026-12-27 07:59:59+00';
  joined_now boolean := coalesce(new.tier, 'free') in ('tier1', 'tier2') and now() <= cutoff;
begin
  if tg_op = 'INSERT' then
    new.founding_member := joined_now;
  else
    -- Once a founding member, always a founding member (even after a pause).
    new.founding_member := coalesce(old.founding_member, false) or joined_now;
  end if;
  return new;
end;
$$;

drop trigger if exists user_collections_founding_member on public.user_collections;
create trigger user_collections_founding_member
  before insert or update on public.user_collections
  for each row execute function public.set_founding_member();

-- Anyone already on a paid tier today counts too.
update public.user_collections
  set founding_member = true
  where tier in ('tier1', 'tier2') and founding_member = false;
