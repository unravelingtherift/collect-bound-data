-- Daily prize wall check (Dec 25 2026).
-- RQ Atlanta prize wall (uvsgames.com/rq-atlanta-prize-wall): makes sure Atlanta is on the 16 Origins and
-- 12 Spiritforged Plated Legends, the Treasure Hoard and Emperor's Dais double-sized battlefields, and the
-- Atlanta Commemorative Pin. Everything on this prize wall is already on the tracker; packs, set art sleeves,
-- set playmats and the Rumble/Fiora champion decks are regular retail product and are skipped.
-- Rows that already list the event are left alone. Safe to run more than once.

update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-249' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-250' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-251' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-252' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-253' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-254' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-255' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-256' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-257' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-258' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-259' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-260' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-261' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-262' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-263' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-264' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10083' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10084' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10085' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10086' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10087' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10088' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10089' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10090' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10091' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10092' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10093' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10094' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10095' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10096' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
update promo_items set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RQ - Atlanta, GA USA')) where id = 'item-10073' and position('RQ - Atlanta, GA USA' in coalesce(data->>'ev','')) = 0;
