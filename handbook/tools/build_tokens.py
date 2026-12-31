#!/usr/bin/env python3
"""Build the token and colorless card lists for the Starter Handbook's Domains section.

Reads every card-set file in the repo root (ogn.json, rad.json, ... and any new set's file
once it is added, e.g. Legacy), takes the English cards, and groups:
  - tokens by kind, from the card type: Unit token, Gear token, Battlefield token, and the
    double-sided combinations (Unit + Gear, Battlefield + Gear, Battlefield + Unit, ...)
  - colorless cards that aren't tokens or battlefields (e.g. Neeko, Blending In)
It rewrites the block between TOKENS:START and TOKENS:END in the handbook.

Runs from .github/workflows/handbook-tokens-refresh.yml whenever a set file changes on main.
Usage: python3 handbook/tools/build_tokens.py
"""
import glob
import json
import os
import re
from urllib.parse import urlparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
HANDBOOK = os.path.join(ROOT, 'handbook', 'riftbound-starter-handbook.html')
START, END = '/* TOKENS:START */', '/* TOKENS:END */'
SET_ORDER = ['ogn', 'ogs', 'sfd', 'unl', 'ven', 'rad']   # newer sets sort after these, A to Z


def set_files():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, '[a-z][a-z][a-z].json'))):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        if isinstance(d, list) and d and isinstance(d[0], dict) and 'nm' in d[0] and 'se' in d[0]:
            out.append(os.path.basename(f)[:-5])
    return sorted(out, key=lambda s: (SET_ORDER.index(s) if s in SET_ORDER else 99, s))


PARTS = ['Unit', 'Gear', 'Battlefield']
LABEL = {
    ('Unit',): 'Unit tokens',
    ('Gear',): 'Gear tokens',
    ('Battlefield',): 'Battlefield tokens',
    ('Unit', 'Gear'): 'Unit + Gear tokens',
    ('Gear', 'Battlefield'): 'Battlefield + Gear tokens',
    ('Unit', 'Battlefield'): 'Battlefield + Unit tokens',
}
ABOUT = {
    ('Unit',): 'Units your cards create, like Recruits, Sprites, Mechs and Sand Soldiers. Most are printed back to back with a Buff or another token.',
    ('Gear',): 'Gear your cards create, like Gold, which you can spend for an extra resource.',
    ('Battlefield',): 'Tokens that sit on a battlefield.',
    ('Unit', 'Gear'): 'Double-sided cards with a unit token on one side and a gear token on the other.',
    ('Gear', 'Battlefield'): 'Double-sided cards with a battlefield token on one side and a gear token on the other.',
    ('Unit', 'Battlefield'): 'Double-sided cards with a battlefield token on one side and a unit token on the other.',
}


def kind_of(ty):
    return tuple(p for p in PARTS if p in (ty or ''))


def entry(c):
    img = c.get('img') or ''
    if (urlparse(img).hostname or '').endswith('.rgpub.io'):
        img = re.sub(r'\?.*$', '', img) + '?accountingTag=RB&fm=webp&q=80&w=420'
    return {'n': c['nm'].strip(), 's': c['se'], 'c': str(c.get('cn') or '').strip(), 'img': img}


tokens, colorless = {}, []
for s in set_files():
    for c in json.load(open(os.path.join(ROOT, s + '.json'), encoding='utf-8')):
        if c.get('la', 'English') != 'English':
            continue
        ty = c.get('ty') or ''
        if 'Token' in ty:
            k = kind_of(ty)
            if k:
                tokens.setdefault(k, []).append(entry(c))
        elif (c.get('do') == 'Colorless') and ty != 'Battlefield' and not c['nm'].endswith(' AA'):
            e = entry(c)
            e['ty'] = ty
            colorless.append(e)

order = sorted(tokens, key=lambda k: (len(k), [PARTS.index(p) for p in k]))
table = {
    'kinds': [{'label': LABEL.get(k, ' + '.join(k) + ' tokens'), 'about': ABOUT.get(k, ''), 'cards': tokens[k]} for k in order],
    'colorless': colorless,
}
block = START + '\nRIFT.tokenKinds = ' + json.dumps(table, ensure_ascii=False, separators=(',', ':')) + ';\n' + END
html = open(HANDBOOK, encoding='utf-8').read()
if START in html:
    html = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: block, html, flags=re.S)
else:
    anchor = '/* CARD-TRENDS:END */'
    assert anchor in html
    html = html.replace(anchor, anchor + '\n' + block, 1)
open(HANDBOOK, 'w', encoding='utf-8').write(html)
print('Tokens:', ', '.join(f"{x['label']} {len(x['cards'])}" for x in table['kinds']), f"| colorless cards {len(colorless)}")
