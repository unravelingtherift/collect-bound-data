-- Daily prize wall check (Dec 16): riftboundop.com/season-5-rcna-prizing/ lists the Regional Championship
-- North America (Convergence Fest, Las Vegas, Dec 11-13 2026) prizes. The K'Sante, Courageous participation (base art),
-- Top 128 (alt art) and Top 8 (exclusive art) promos are the same cards already on the tracker from RC Stuttgart,
-- so this adds the Las Vegas RC to their event field. Safe to run more than once.

update promo_items
set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RC - Las Vegas, NV USA'))
where data->>'nm' = $n$K'Sante - Courageous (RC Stuttgart Participation Promo)$n$
  and data->>'la' = 'English'
  and position('RC - Las Vegas, NV USA' in coalesce(data->>'ev','')) = 0;

update promo_items
set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RC - Las Vegas, NV USA'))
where data->>'nm' = $n$K'Sante - Courageous (RC Stuttgart Top 128 Promo)$n$
  and data->>'la' = 'English'
  and position('RC - Las Vegas, NV USA' in coalesce(data->>'ev','')) = 0;

update promo_items
set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'RC - Las Vegas, NV USA'))
where data->>'nm' = $n$K'Sante - Courageous (RC Stuttgart Top 8 Promo)$n$
  and data->>'la' = 'English'
  and position('RC - Las Vegas, NV USA' in coalesce(data->>'ev','')) = 0;
