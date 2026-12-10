-- Korean OGN 303 (unsigned Nine-Tailed Fox overnumber): picture of the Korean-exclusive art,
-- which replaces the standard overnumber art in Korean boosters. Picture from Jessica (small eBay photo).
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/nine-tailed-fox-korean-exclusive-unsigned-kr-ogn-303.webp'
where id = 'card-kr-81336' and la = 'Korean' and se = 'OGN';

-- Both Korean-exclusive Ahri promos are also chase cards in Korean Origins booster boxes
-- (they replace the standard Nine-Tailed Fox overnumber there).
update promo_items
set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\nKorean Origins booster boxes (overnumber chase)'))
         || jsonb_build_object('inf', (data->>'inf') || ' Also found in Korean Origins booster boxes, where it replaces the standard Nine-Tailed Fox overnumber.')
where id = 'item-10649' and position('Korean Origins booster boxes' in coalesce(data->>'ev','')) = 0;

update promo_items
set data = jsonb_set(data, '{ev}', to_jsonb(E'Korean Origins booster boxes (signed overnumber chase)'))
         || jsonb_build_object('inf', 'Signed version of the Korean-exclusive Ahri, Nine-Tailed Fox (OGN 303a/298, foil, Korean). A chase card in Korean Origins booster boxes, where it replaces the standard signed Nine-Tailed Fox overnumber.')
where id = 'item-10737' and position('Korean Origins booster boxes' in coalesce(data->>'ev','')) = 0;

-- Unsigned Korean-exclusive Ahri promo: sharper, straightened picture (old one was an angled photo with glare and a stand).
update promo_items set data = data || jsonb_build_object('img', 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/nine-tailed-fox-303a-korea-launch-kr-item-10649-v2.webp')
where id = 'item-10649';
