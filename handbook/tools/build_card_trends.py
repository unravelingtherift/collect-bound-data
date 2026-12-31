#!/usr/bin/env python3
"""Build the Card Trends table for the Starter Handbook ("Meta watch" section and the
"Before rotation" staples in the Rotation section).

Everything is counted from official-event decklists, never opinion or prices:
  - handbook/data/riot-top-decks.json   decklists from Riot's posts (plus official Showdown /
                                         China National Open Top 8s Riot doesn't post itself)
  - ogn/ogs/sfd/unl/ven/rad.json        card set, number, type, cost
  - the ban list already in the handbook (RIFT.errataData.*.banned)

How it counts:
  - A "set season" runs from one set's English release to the next. Each event belongs to the
    season it was played in.
  - (Internally) share of a season's lists that run at least one copy of the card. Only card NAMES
    are written to the page — no rates, no ranking — because Riot's Riftbound policy doesn't allow
    publishing or keeping play rates.
  - "Showing up more" = cards in more of this season's lists than last season's. "This season" is the
    newest season with at least MIN_LISTS lists; until a new set's season has that many, the
    comparison stays on the last two seasons that do.
  - Staples = cards in at least STAPLE_RATE of lists in each of the last STAPLE_SEASONS seasons.
  - Banned cards are left out of every list.

It rewrites the block between CARD-TRENDS:START and CARD-TRENDS:END in
handbook/riftbound-starter-handbook.html.

Usage: python3 handbook/tools/build_card_trends.py
"""
import datetime
import json
import os
import re
import subprocess
from urllib.parse import urlparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
HANDBOOK = os.path.join(ROOT, 'handbook', 'riftbound-starter-handbook.html')
DECKS = os.path.join(ROOT, 'handbook', 'data', 'riot-top-decks.json')
def _find_sets():
    """Every card-set file in the repo root (ogn.json, rad.json, and any new set's file once it's
    added), so a new set's cards are counted without editing this list."""
    import glob, json as _j
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, '[a-z][a-z][a-z].json'))):
        try:
            d = _j.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        if isinstance(d, list) and d and isinstance(d[0], dict) and 'nm' in d[0] and 'se' in d[0]:
            out.append(os.path.basename(f)[:-5])
    return out


SETS = _find_sets()
START, END = '/* CARD-TRENDS:START */', '/* CARD-TRENDS:END */'

# English release dates. Add each new set here when Riot announces its date.
SEASONS = [
    ('OGN', 'Origins', '2025-10-31'),
    ('SFD', 'Spiritforged', '2026-02-13'),
    ('UNL', 'Unleashed', '2026-05-08'),
    ('VEN', 'Vendetta', '2026-07-31'),
    ('RAD', 'Radiance', '2026-10-23'),
    ('LEG', 'Legacy', '2027-01-29'),
    ('REK', 'The Reckoning', '2027-04-30'),
]
MIN_LISTS = 40          # a season needs this many lists before it's compared
MIN_RATE = 0.10         # a card must be in 10% of lists in one of the two seasons to count as a mover
TOP_N = 8
STAPLE_SEASONS = 3
STAPLE_RATE = 0.15


def norm(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower().replace('’', "'").replace('the ', ''))


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


# ---------------------------------------------------------------- cards
cards = {}
for s in SETS:
    for c in load(os.path.join(ROOT, s + '.json')):
        if c.get('la', 'English') != 'English' or c.get('ty') == 'Legend':
            continue
        cn = str(c.get('cn', ''))
        showcase = 'Showcase' in (c.get('ra') or '') or not cn.isdigit() or c['nm'].endswith(' AA')
        name = re.sub(r' AA$', '', c['nm'])
        k = norm(name)
        info = {'n': name, 's': c['se'], 'c': cn, 'ty': c.get('ty') or '', 'ra': c.get('ra') or '',
                'en': c.get('en') if isinstance(c.get('en'), (int, float)) else None,
                'img': re.sub(r'\?.*$', '', c.get('img') or ''), 'showcase': showcase}
        old = cards.get(k)
        if old is None or (old['showcase'] and not showcase):
            cards[k] = info

# ---------------------------------------------------------------- bans (from the handbook itself)
JS = r"""
const fs=require('fs'),vm=require('vm');
const h=fs.readFileSync(process.argv[1],'utf8');
const s=[...h.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script[^>]*>/gi)][0][1];
const sb={};sb.window=sb;vm.createContext(sb);vm.runInContext(s,sb);
const out=[];for(const k in sb.RIFT.errataData){(sb.RIFT.errataData[k].banned||[]).forEach(b=>out.push(b.name));}
console.log(JSON.stringify(out));
"""
banned = {norm(n) for n in json.loads(subprocess.check_output(['node', '-e', JS, HANDBOOK], text=True))}


# ---------------------------------------------------------------- lists by season
def season_of(iso):
    cur = None
    for i, (_, _, start) in enumerate(SEASONS):
        if iso >= start:
            cur = i
    return cur


data = load(DECKS)
seasons = [{'code': c, 'name': n, 'start': d, 'lists': [], 'events': []} for c, n, d in SEASONS]
for e in data['events']:
    i = season_of(e['published'])
    if i is None:
        continue
    decks = [d for d in e['decks'] if not d.get('incomplete')]
    if not decks:
        continue
    seasons[i]['events'].append(e['event'])
    for d in decks:
        names = {norm(n) for _, n in d.get('main', [])}
        if d.get('champion'):
            names.add(norm(d['champion']))
        seasons[i]['lists'].append(names)

ready = [i for i, s in enumerate(seasons) if len(s['lists']) >= MIN_LISTS]
if len(ready) < 2:
    raise SystemExit('Not enough seasons with lists to compare')
now_i, prev_i = ready[-1], ready[-2]


def rates(i):
    lists = seasons[i]['lists']
    out = {}
    for names in lists:
        for k in names:
            out[k] = out.get(k, 0) + 1
    return {k: v / len(lists) for k, v in out.items()}


r_now, r_prev = rates(now_i), rates(prev_i)
new_set = seasons[now_i]['code']


def entry(k, extra=None):
    c = cards[k]
    o = {'n': c['n'], 's': c['s'], 'c': c['c'], 'ty': c['ty'], 'ra': c['ra'], 'en': c['en'],
         'img': c['img'] + ('?accountingTag=RB&fm=webp&q=80&w=240' if (urlparse(c['img']).hostname or '').endswith('.rgpub.io') else '')}
    o.update(extra or {})
    return o


movers = []
for k in set(r_now) | set(r_prev):
    if k not in cards or k in banned:
        continue
    a, b = r_prev.get(k, 0), r_now.get(k, 0)
    if max(a, b) < MIN_RATE:
        continue
    movers.append((b - a, k, a, b))

# Only card names are published (no rates, no ranking): Riot's Riftbound policy doesn't allow publishing play rates.
rising = sorted([entry(k, {'new': cards[k]['s'] == new_set})
                 for d, k, a, b in sorted(movers, key=lambda x: -x[0]) if d > 0][:TOP_N], key=lambda x: x['n'])
falling = []

# staples: steady in each of the last STAPLE_SEASONS ready seasons
span = ready[-STAPLE_SEASONS:]
per = [rates(i) for i in span]
staples = []
for k in set(per[-1]):
    if k not in cards or k in banned:
        continue
    if all(p.get(k, 0) >= STAPLE_RATE for p in per):
        staples.append((-per[-1].get(k, 0), entry(k)))
staples = sorted([e for _, e in sorted(staples, key=lambda x: (x[0], x[1]['n']))][:16], key=lambda x: x['n'])

table = {
    'built': datetime.date.today().isoformat(),
    'now': {'name': seasons[now_i]['name'], 'events': seasons[now_i]['events']},
    'prev': {'name': seasons[prev_i]['name'], 'events': seasons[prev_i]['events']},
    'staplesSeasons': [seasons[i]['name'] for i in span],
    'rising': rising, 'falling': falling, 'staples': staples[:16],
}

block = START + '\nRIFT.cardTrends = ' + json.dumps(table, ensure_ascii=False, separators=(',', ':')) + ';\n' + END
with open(HANDBOOK, encoding='utf-8') as f:
    html = f.read()
if START in html:
    html = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: block, html, flags=re.S)
else:
    anchor = '/* LEGEND-FINDER:END */'
    html = html.replace(anchor, anchor + '\n' + block, 1)
with open(HANDBOOK, 'w', encoding='utf-8') as f:
    f.write(html)
print(f"Card trends: {table['now']['name']} vs {table['prev']['name']}; {len(rising)} cards newly in top decks, {len(staples)} staples")
