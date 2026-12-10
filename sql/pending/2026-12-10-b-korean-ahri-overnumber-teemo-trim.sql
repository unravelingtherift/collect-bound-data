-- Korean Origins boosters swap the Nine-Tailed Fox overnumber for the Korean-exclusive art
-- (the one listed in Promos & Collectibles), so the Korean 303 / 303* cards should not show
-- the standard overnumber art.
-- 303* (signed): use the clean picture of the signed Korean-exclusive Ahri.
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/ahri-nine-tailed-fox-korean-exclusive-signed-kr-item-10737-nw.webp'
where id = 'card-kr-81337' and la = 'Korean' and se = 'OGN';
-- 303 (unsigned): no clean picture of the unsigned Korean-exclusive art yet, so it shows
-- "Image coming soon" instead of the wrong art.
update cards set img = ''
where id = 'card-kr-81336' and la = 'Korean' and se = 'OGN' and img like '%/ogn-korean/ogn-kr-303.jpg';

-- Korean Teemo - Scout (GG EZ) promo: white border trimmed.
update promo_items set data = data || jsonb_build_object('img', 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/teemo-scout-gg-ez-kr-item-10661-v2.webp')
where id = 'item-10661';
