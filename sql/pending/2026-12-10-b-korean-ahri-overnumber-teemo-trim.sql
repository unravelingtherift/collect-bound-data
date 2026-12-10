-- Korean Teemo - Scout (GG EZ) promo: white border trimmed.
-- (The Korean 303 / 303* card changes that used to be here were dropped: both Ahri versions exist,
-- so the standard overnumber art stays on 303 / 303*. See 2026-12-10-e for the hanbok 303a cards.)
update promo_items set data = data || jsonb_build_object('img', 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/teemo-scout-gg-ez-kr-item-10661-v2.webp')
where id = 'item-10661';
