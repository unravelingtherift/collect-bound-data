-- RC Stuttgart plated Irelia: brighter, higher-contrast picture so the card is easier to see.
update promo_items set data = data || jsonb_build_object('img', 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/rc-stuttgart-irelia-blade-dancer-plated-en-v2.webp')
where data->>'nm' = 'Irelia - Blade Dancer (RC Stuttgart Plated Legend)' and data->>'la' = 'English';
