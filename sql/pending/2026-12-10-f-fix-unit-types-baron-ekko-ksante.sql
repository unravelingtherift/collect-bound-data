-- Overnumber / Ultimate cards that were listed as "Legend" but are printed as units (all languages).
-- UNL 238 Baron Nashor (Ultimate Rare): printed "Unit · The Void".
update cards set ty = 'Unit' where se = 'UNL' and cn = '238' and ty = 'Legend';

-- RAD 177 Ekko, Revolutionary and RAD 178 / 178* K'Sante, Courageous: printed "Champion Unit".
-- Copy type and stats from the regular card of the same language (RAD 21 Ekko, RAD 86 K'Sante).
update cards c set ty = b.ty, en = b.en, mi = b.mi, po = b.po, mb = b.mb, dom = b.dom
from cards b
where c.se = 'RAD' and c.cn = '177' and c.ty = 'Legend' and b.se = 'RAD' and b.cn = '21' and b.la = c.la;

update cards c set ty = b.ty, en = b.en, mi = b.mi, po = b.po, mb = b.mb, dom = b.dom
from cards b
where c.se = 'RAD' and c.cn in ('178', '178*') and c.ty = 'Legend' and b.se = 'RAD' and b.cn = '86' and b.la = c.la;
