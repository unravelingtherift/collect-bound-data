#!/usr/bin/env python3
"""Build tracker-data/deck-card-ideas.json for Collection-Bound's Decks tab.

For each Legend, it lists the main-deck cards Riot's posted tournament lists play
(from handbook/data/riot-top-decks.json, the same data as the Starter Handbook's
Legend Finder), with the usual number of copies. How many lists play a card is never
written out: Riot's Riftbound policy doesn't allow publishing or keeping play rates.
Legends with no tournament lists yet fall back to Riot's own preconstructed decks
(tracker-data/decks.json). The Decks tab uses this to suggest cards when a deck is
short of the 40 cards Riot's rules require.

Run:  python3 tools/build_deck_suggestions.py
"""
import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOP = ROOT / 'handbook' / 'data' / 'riot-top-decks.json'
PRE = ROOT / 'tracker-data' / 'decks.json'
OUT = ROOT / 'tracker-data' / 'deck-card-ideas.json'


def norm(s):
    s = str(s or '').lower().replace('’', "'").replace('‘', "'")
    return re.sub(r"[^a-z0-9']+", ' ', s).strip()


def add(store, key, champ, title, cards, source, bfs=()):
    e = store.setdefault(key, {'champion': champ, 'legend': title, 'source': source, 'lists': 0, 'cards': defaultdict(lambda: [0, 0]), 'bfs': defaultdict(int)})
    if e['source'] != source:
        return
    e['lists'] += 1
    for b in bfs:
        if b:
            e['bfs'][b] += 1
    for qty, name in cards:
        c = e['cards'][name]
        c[0] += 1
        c[1] += int(qty)


def main():
    store = {}
    top = json.loads(TOP.read_text(encoding='utf-8'))
    for ev in top.get('events', []):
        for d in ev.get('decks', []):
            leg = d.get('legend') or ''
            if ', ' not in leg or d.get('incomplete'):
                continue
            champ, title = leg.split(', ', 1)
            add(store, norm(title), champ, title, d.get('main') or [], 'tournament', d.get('battlefields') or [])
    pre = json.loads(PRE.read_text(encoding='utf-8'))
    for d in pre.get('decks', []):
        legs = d.get('legend') or []
        if not legs:
            continue
        title = legs[0].get('n')
        key = norm(title)
        if key in store and store[key]['source'] == 'tournament':
            continue
        cards = [(x.get('q', 1), x.get('n')) for x in (d.get('champion') or []) + (d.get('main') or []) if x.get('n')]
        add(store, key, d.get('name') or '', title, cards, 'riot-precon', [x.get('n') for x in (d.get('battlefields') or [])])
    out = {
        '_about': 'Built by tools/build_deck_suggestions.py from Riot tournament lists (handbook/data/riot-top-decks.json), '
                  'or Riot preconstructed decks when a Legend has no tournament lists. Used by the Decks tab to suggest cards.',
        'updated': date.today().isoformat(),
        'legends': {},
    }
    for key, e in sorted(store.items()):
        rows = sorted(((name, v[0], round(v[1] / v[0])) for name, v in e['cards'].items()), key=lambda r: (-r[1], -r[2], r[0]))
        out['legends'][key] = {'champion': e['champion'], 'legend': e['legend'], 'source': e['source'],
                               'cards': [[name, copies] for name, lists, copies in rows[:45]],
                               'battlefields': [b for b, k in sorted(e['bfs'].items(), key=lambda r: (-r[1], r[0]))[:8]]}
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print('Deck suggestions: %d Legends -> %s' % (len(out['legends']), OUT.relative_to(ROOT)))


if __name__ == '__main__':
    main()
