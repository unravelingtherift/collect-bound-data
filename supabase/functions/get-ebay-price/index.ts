// get-ebay-price: RETIRED (Dec 2026).
// Collection-Bound no longer uses eBay in any way: no eBay prices, links, pictures or affiliate tracking.
// This stub replaces the old function so the deployed copy makes no calls to eBay. It can be deleted
// from Supabase (Edge Functions -> get-ebay-price -> Delete) together with the EBAY_* secrets.
Deno.serve((_req) => new Response(JSON.stringify({ retired: true, prices: {} }), {
  status: 410,
  headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' },
}));
