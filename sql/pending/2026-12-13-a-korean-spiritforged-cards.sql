-- Spiritforged launched in Korea on Dec 11 2026 (Riot Korea news "스피릿포지드 대한민국 출시 안내", playriftbound.com/ko-kr).
-- Every English Spiritforged card gets a Korean copy, the same way the French and Chinese rows work.
-- Korean Spiritforged card numbers: 33000 + (English number - 30000).
-- Pictures: left empty so the tracker shows "Image coming soon" until Korean card pictures are added.
-- Safe to run more than once: skips any card that is already there.
insert into cards (r, nm, se, ty, tg, en, mi, po, mb, dom, ra, cn, img, la, pr, ext_id, ba)
select e.r + 3000, e.nm, e.se, e.ty, e.tg, e.en, e.mi, e.po, e.mb, e.dom, e.ra, e.cn, '', 'Korean', e.pr, 'card-' || (e.r + 3000), e.ba
from cards e
where e.se = 'SFD' and e.la = 'English'
  and not exists (select 1 from cards k where k.r = e.r + 3000)
  and not exists (select 1 from cards k where k.se = 'SFD' and k.la = 'Korean' and k.cn = e.cn);

-- Korean Spiritforged Booster Display and Booster Pack are out now.
update public.product_items set data = jsonb_set(data, '{st}', '"ok"'::jsonb)
where id in ('prod-25-ko', 'prod-26-ko') and coalesce(data->>'st', '') in ('soon', 'tbd');
