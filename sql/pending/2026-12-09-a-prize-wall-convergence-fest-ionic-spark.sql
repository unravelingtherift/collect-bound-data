-- Daily prize wall check (Dec 9): Riot's "Celebrate Convergence Fest at American game stores" post says the
-- Ionic Spark battlefield promo (Packed Amphitheater, RAD 164a) is also given to Convergence Fest attendees
-- in Las Vegas, while supplies last. Adds that event to the existing tracker item. Safe to run more than once.
update promo_items
set data = jsonb_set(data, '{ev}', to_jsonb(coalesce(data->>'ev','') || E'\n' || 'Convergence Fest 2026 - Las Vegas'))
where data->>'nm' = $n$Packed Amphitheater (Sonic Spark LGS Promo)$n$
  and data->>'la' = 'English'
  and position('Convergence Fest 2026 - Las Vegas' in coalesce(data->>'ev','')) = 0;
