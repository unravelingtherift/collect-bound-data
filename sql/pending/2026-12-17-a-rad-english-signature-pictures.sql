-- Radiance English signature overnumbers: pictures now kept in the repo instead of Google Drive links
-- (168* Boy Who Shattered Time's Drive file was in the trash, so it showed "Image coming soon").
-- 169* Hexplosives Expert and 180* Ezreal, Dashing: clean TCGplayer scans (no rainbow glare).
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-168s.webp?v=2' where r = 70186 and se = 'RAD' and la = 'English' and cn = '168*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-169s.webp?v=2' where r = 70188 and se = 'RAD' and la = 'English' and cn = '169*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-171s.webp?v=2' where r = 70192 and se = 'RAD' and la = 'English' and cn = '171*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-173s.webp?v=2' where r = 70196 and se = 'RAD' and la = 'English' and cn = '173*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-174s.webp?v=2' where r = 70198 and se = 'RAD' and la = 'English' and cn = '174*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-175s.webp?v=2' where r = 70200 and se = 'RAD' and la = 'English' and cn = '175*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-176s.webp?v=2' where r = 70202 and se = 'RAD' and la = 'English' and cn = '176*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-178s.webp?v=2' where r = 70205 and se = 'RAD' and la = 'English' and cn = '178*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-179s.webp?v=2' where r = 70207 and se = 'RAD' and la = 'English' and cn = '179*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-180s.webp?v=2' where r = 70209 and se = 'RAD' and la = 'English' and cn = '180*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-181s.webp?v=2' where r = 70211 and se = 'RAD' and la = 'English' and cn = '181*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-182s.webp?v=2' where r = 70213 and se = 'RAD' and la = 'English' and cn = '182*';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-183s.webp?v=2' where r = 70215 and se = 'RAD' and la = 'English' and cn = '183*';

-- Radiance English token cards (front side), from TCGplayer scans.
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-t01.webp' where r = 70234 and se = 'RAD' and la = 'English' and coalesce(img, '') = '';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-t03.webp' where r = 70235 and se = 'RAD' and la = 'English' and coalesce(img, '') = '';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-t04.webp' where r = 70236 and se = 'RAD' and la = 'English' and coalesce(img, '') = '';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-t05.webp' where r = 70237 and se = 'RAD' and la = 'English' and coalesce(img, '') = '';
update cards set img = 'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@main/card-images/rad-en-t06.webp' where r = 70238 and se = 'RAD' and la = 'English' and coalesce(img, '') = '';
