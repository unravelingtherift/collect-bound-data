-- eBay removed from Collection-Bound (Dec 2026): delete the stored eBay asking prices. Safe to run more than once.
drop table if exists public.ebay_price_cache;
