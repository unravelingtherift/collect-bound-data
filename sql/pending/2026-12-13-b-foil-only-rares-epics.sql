-- Rares and Epics only come in Foil. A few Radiance and Spiritforged ones were listed with a Normal version
-- by mistake (Radiance: 28 Epics plus Akali, Brash; Spiritforged: Draven, Vanquisher), in every language.
-- Proving Grounds (OGS) is left alone. Copies already marked as Normal are moved to Foil by the tracker.
update cards set pr = array['Foil']
where se in ('OGN', 'SFD', 'UNL', 'VEN', 'RAD')
  and ra in ('Rare', 'Epic')
  and 'Normal' = any(pr);

-- Radiance Mech / Recruit token (T06 / T07) had a broken printing value: give it the same printings
-- as the other Radiance tokens in that language (Normal if there are none).
update cards c set pr = coalesce((
    select t.pr from cards t
    where t.se = c.se and t.la = c.la and t.ty = c.ty and t.r <> c.r and not ('None' = any(t.pr::text[]))
    order by t.r limit 1), array['Normal'])
where c.se = 'RAD' and 'None' = any(c.pr::text[]);
