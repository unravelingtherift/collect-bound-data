-- Daily prize wall check (Dec 3 2026).
-- RQ Bologna prize wall (uvsgames.com/rqbolognaprizewall): makes sure Bologna is on the 16 Origins and
-- 12 Spiritforged Plated Legends and the Treasure Hoard and Emperor's Dais double-sized battlefields.
-- Riftbound Origin Korea Major (Seoul, Dec 5-6 2026) prize wall lists the Korean Origins Nexus Night
-- promo pack, which was missing from the Korean product tab, so it is added.
-- Rows that already list the event are left alone. Safe to run more than once.

update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-249' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-250' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-251' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-252' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-253' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-254' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-255' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-256' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-257' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-258' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-259' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-260' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-261' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-262' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-263' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-264' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10083' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10084' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10085' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10086' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10087' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10088' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10089' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10090' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10091' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10092' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10093' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10094' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10095' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Bologna, Italy')) where id = 'item-10096' and position('RQ - Bologna, Italy' in coalesce(data->>'ev','')) = 0;

-- Korean Origins Nexus Night Single Pack (on the Korea Major prize wall; sold to stores like the other languages).
insert into public.product_items (id, r, data) values ('prod-12-ko', 12, $j${"r":12,"nm":"Origins Nexus Night Single Pack","se":"OGN","ty":"Single Pack","tg":"3 card packs foil promo\nExclusive chase promo\nCompetition","la":"Korean","id":"prod-12-ko","st":"tbd","img":""}$j$::jsonb) on conflict (id) do nothing;
