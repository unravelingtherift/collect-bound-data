-- Korea-exclusive hanbok Ahri (art by Allen Song) is pulled from Korean Origins booster packs as an extra
-- overnumber alongside the standard Nine-Tailed Fox (303 / 303*), so it is listed in Card Sets too:
-- OGN 303a (unsigned) and 303a* (signed). Copies the Korean 303 / 303* rows. Safe to run more than once.
insert into cards (r, nm, se, ty, tg, en, mi, po, mb, dom, ra, cn, img, la, pr, ext_id, ba)
select 81360, 'Nine-Tailed Fox (Korean Exclusive)', se, ty, tg, en, mi, po, mb, dom, ra, '303a',
       'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/nine-tailed-fox-303a-korea-launch-kr-item-10649-v2.webp', la, pr, 'card-kr-81360', ba
from cards where r = 81336 and la = 'Korean'
and not exists (select 1 from cards where r = 81360 or (se = 'OGN' and cn = '303a' and la = 'Korean'));

insert into cards (r, nm, se, ty, tg, en, mi, po, mb, dom, ra, cn, img, la, pr, ext_id, ba)
select 81361, 'Nine-Tailed Fox (Korean Exclusive)', se, ty, tg, en, mi, po, mb, dom, ra, '303a*',
       'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/promo-images/ahri-nine-tailed-fox-korean-exclusive-signed-kr-item-10737-nw.webp', la, pr, 'card-kr-81361', ba
from cards where r = 81337 and la = 'Korean'
and not exists (select 1 from cards where r = 81361 or (se = 'OGN' and cn = '303a*' and la = 'Korean'));
