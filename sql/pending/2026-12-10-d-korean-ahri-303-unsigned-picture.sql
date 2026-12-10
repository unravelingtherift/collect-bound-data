-- Korean Origins packs have BOTH Ahri overnumbers: the standard art (OGN 303 / 303*, Card Sets)
-- and the Korea-exclusive hanbok art by Allen Song (OGN 303a, Promos & Collectibles).
-- 1) Put the standard art back on Korean 303 and 303* in Card Sets (an earlier change swapped them).
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/ogn-korean/ogn-kr-303.jpg'
where id = 'card-kr-81336' and la = 'Korean' and se = 'OGN';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/ogn-korean/ogn-kr-303s.jpg'
where id = 'card-kr-81337' and la = 'Korean' and se = 'OGN';

-- 2) Both Korea-exclusive Ahri promos (303a unsigned and signed) are also pulled from Korean Origins packs.
update promo_items
set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\nKorean Origins booster packs (alongside the standard overnumber)'))
         || jsonb_build_object('inf', (data->>'inf') || ' Also pulled from Korean Origins booster packs, alongside the standard Nine-Tailed Fox overnumber (OGN 303).')
where id = 'item-10649' and position('Korean Origins booster packs' in coalesce(data->>'ev','')) = 0;

update promo_items
set data = jsonb_set(data, '{ev}', to_jsonb(E'Korean Origins booster packs (signed, alongside the standard overnumber)'))
         || jsonb_build_object('inf', 'Signed version of the Korea-exclusive Ahri, Nine-Tailed Fox (OGN 303a/298, foil, Korean, art by Allen Song). Pulled from Korean Origins booster packs, alongside the standard signed Nine-Tailed Fox overnumber (OGN 303*).')
where id = 'item-10737' and position('Korean Origins booster packs' in coalesce(data->>'ev','')) = 0;

-- 3) Unsigned Korea-exclusive Ahri promo: sharper, straightened picture (old one was an angled photo with glare and a stand).
update promo_items set data = data || jsonb_build_object('img', 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/nine-tailed-fox-303a-korea-launch-kr-item-10649-v2.webp')
where id = 'item-10649';
