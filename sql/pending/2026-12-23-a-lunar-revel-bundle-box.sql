-- Lunar Revel Bundle 2026 (Chinese): the box picture was a Google Drive link to a file that is now in the Drive trash,
-- so the box stopped showing in Products. Picture now kept in the repo.
update product_items
set data = jsonb_set(data, '{img}', to_jsonb('https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/lunar-revel-bundle-2026-ch.webp'::text))
where id = 'prod-24-ch';

-- The sealed box itself in Collectibles, next to the Irelia card, playmat, sleeves and Poro coins it comes with.
-- Safe to run more than once.
insert into promo_items (id, r, data)
select 'item-11040', 11040, $j${"cat": "COLLECTIBLE", "ty": "Sealed Box", "tn": false, "me": false, "bm": false, "pw": false, "pt": "", "nm": "Lunar Revel Bundle 2026 (Sealed Box)", "se": "SFD", "cn": "N/A", "ra": "Rare", "do": "N/A", "tg": "New Year Exclusive\nLunar New Year\nSealed Box", "img": "https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/lunar-revel-bundle-2026-ch.webp", "inf": "The Lunar Revel Bundle 2026 is a special regional promotional bundle celebrating the Lunar New Year and the Year of the Horse. Originally created for the Chinese market, Riot has made this bundle available worldwide through the Riot Merch Store due to high community interest. All components in the Lunar Revel Bundle 2026 are in Simplified Chinese. There is no English version of this bundle. Contents: Mythmaker Irelia alt-art Champion Legend promo card, Mythmaker Irelia playmat, Mythmaker Irelia sleeves (70ct), 3 Spiritforged booster packs, 8 custom red envelopes and 1 metal Poro coin (silver, with a chance of gold).", "r": 11040, "id": "item-11040", "la": "Chinese", "ev": "China", "fo": false, "nn": false}$j$::jsonb || jsonb_build_object('st', coalesce((select data->>'st' from promo_items where upper(data->>'st')='NEED' limit 1),'NEED'))
where not exists (select 1 from promo_items where id = 'item-11040' or data->>'nm' = 'Lunar Revel Bundle 2026 (Sealed Box)');
