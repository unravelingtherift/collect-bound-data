-- Riot Korea news (Nov 27 2026): Spiritforged launches in Korea on Dec 11, so the Korean Spiritforged Booster Display and Booster Pack go from "tbd" to "soon" with the release date added. Never downgrades an "ok". Safe to run more than once.
update public.product_items set data = jsonb_set(data, '{tg}', to_jsonb($t$24 Booster Packs Per Box
스피릿포지드 · Korean release Dec 11 2026
Source: Riot Korea news, "스피릿포지드 대한민국 출시 안내" (playriftbound.com/ko-kr, Nov 27 2026)$t$::text)) where id = 'prod-25-ko';
update public.product_items set data = jsonb_set(data, '{tg}', to_jsonb($t$Spiritforged Booster Pack
Jumbo
스피릿포지드 · Korean release Dec 11 2026
Source: Riot Korea news, "스피릿포지드 대한민국 출시 안내" (playriftbound.com/ko-kr, Nov 27 2026)$t$::text)) where id = 'prod-26-ko';
update public.product_items set data = jsonb_set(data, '{st}', '"soon"'::jsonb) where id in ('prod-25-ko','prod-26-ko') and coalesce(data->>'st','') <> 'ok';
