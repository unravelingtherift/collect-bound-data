#!/usr/bin/env python3
"""Link promos to their TCGplayer listing automatically (title + card artwork).

A promo is linked only when exactly one TCGplayer Riftbound product
  1. has (nearly) the same artwork as the promo's picture, and
  2. has every word of the promo's champion/title in its name,
with the card number and event words used to break ties. Anything uncertain is
skipped, never guessed.

Safety check: before linking anything new, the same rules are run on promos that
are ALREADY linked (tracker-data/promo-tcg.json). If they pick the right listing
less than MIN_PRECISION of the time, nothing new is linked this run.

Output: a JSON file (written to the `promo-links` branch by the workflow) that the
tracker merges with tracker-data/promo-tcg.json. Links on main always win.

Usage:
  SUPABASE_DB_URL=... python3 tools/promo_auto_match.py out.json
  python3 tools/promo_auto_match.py out.json --promos promos.json   # offline test
"""
import concurrent.futures as cf
import io
import json
import os
import re
import sys
import urllib.request

import numpy as np
from PIL import Image

TCGCSV = 'https://tcgcsv.com/tcgplayer/89'
UA = {'User-Agent': 'Collection-Bound/1.0 (+https://unravelingtherift.com)'}
ART_MAX = 0.03        # artwork distance for "same picture" (correct pairs are ~0.001)
ART_MARGIN = 0.004    # a second product this close on art AND title = ambiguous
MIN_PRECISION = 0.97
# Regular set groups on TCGplayer: their listings are the plain set cards. A promo needs its own
# promo listing; only tokens (e.g. "Bomb / Gold (Radiance Token ...)") may match a regular set listing.
MAIN_SET_GROUPS = {'origins', 'origins: proving grounds', 'spiritforged', 'unleashed', 'vendetta', 'radiance'}
STOP = set('''a an the of and promo promos promotional card cards foil foils alternate alt art overnumber
signature signed edition version exclusive event events english en nexus night'''.split())


def http_json(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))


def http_img(url):
    # Pictures stored in this repo are read from disk (faster, and works offline).
    m = re.search(r'/collect-bound-data@main/(.+)$', str(url))
    if m and os.path.exists(m.group(1)):
        return Image.open(m.group(1))
    req = urllib.request.Request(url, headers=UA)
    return Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read()))


# ---------- artwork fingerprint ----------
def card_crop(im):
    im = im.convert('RGBA')
    a = np.asarray(im).astype(int)
    rgb, alpha = a[..., :3], a[..., 3]
    content = (alpha > 40) & ~(rgb.min(2) > 235)
    rows = np.where(content.mean(1) > 0.25)[0]
    cols = np.where(content.mean(0) > 0.25)[0]
    if len(rows) < 10 or len(cols) < 10:
        return im.convert('RGB')
    return im.convert('RGB').crop((cols.min(), rows.min(), cols.max() + 1, rows.max() + 1))


def fingerprint(im, C=8, R=11):
    c = card_crop(im)
    if c.size[0] > c.size[1]:
        c = c.rotate(90, expand=True)
    w, h = c.size
    c = c.crop((int(w * .06), int(h * .05), int(w * .94), int(h * .62)))   # art, not the text box
    a = np.asarray(c.resize((C * 6, R * 6), Image.BILINEAR)).astype(float).reshape(R, 6, C, 6, 3).mean((1, 3))
    v = a.reshape(-1)
    return (v - v.mean()) / (v.std() + 1e-6)


# ---------- titles ----------
def words(s):
    s = re.sub(r"[’']", '', str(s or '').lower())
    return [w for w in re.findall(r'[a-z0-9]+', s) if w not in STOP]


def core_and_extra(name):
    """'Jinx - Loose Cannon (Immersive Arcane Promo)' -> core {jinx, loose, cannon}, extra {immersive, arcane}"""
    core = re.split(r'[\(\[]', str(name or ''), maxsplit=1)[0]
    extra = ' '.join(re.findall(r'[\(\[]([^\)\]]*)[\)\]]', str(name or '')))
    return set(words(core)), set(words(extra))


def number_of(promo):
    return re.sub(r'^0+(?=\d)', '', str(promo.get('cn') or '').lower().strip())


def product_number(p):
    m = re.search(r'(\d+[a-z]?\*?)\s*(?:/|$)', str(p.get('number') or '').lower())
    return re.sub(r'^0+(?=\d)', '', m.group(1)) if m else ''


# ---------- matching ----------
def best_match(promo, fp, products, P):
    d = ((P - fp) ** 2).mean(1)
    core, extra = core_and_extra(promo.get('nm'))
    if not core:
        return None, 'no title words'
    num = number_of(promo)
    cands = []
    for i in np.where(d <= ART_MAX)[0]:
        p = products[i]
        pw = set(words(p['name'])) | set(words(p['group']))
        if not core <= pw:
            continue
        # A stamped event version ("Summoner Skirmish Champion", "Top 8", ...) is a different card
        # from the plain set card: at least one of the promo's event words must be in the listing.
        if extra and not (extra & pw):
            continue
        group = str(p['group']).lower()
        # Regular set listings are the plain card: only tokens (sold in the set itself) may use them.
        # "Radiance Nexus Night" or "Radiance Pre-Rift" promos are different cards from the plain set card.
        if group in MAIN_SET_GROUPS and not ('token' in extra and extra & set(words(p['group']))):
            continue
        # A listing's own version words, e.g. "(Metal) (Best Of)", must be in the promo's name too.
        p_extra = set(words(' '.join(re.findall(r'\(([^)]*)\)', p['name']))))
        if p_extra - (core | extra):
            continue
        tie = len(extra & pw) + (2 if num and product_number(p) == num else 0) + (1 if 'promotional' in group else 0)
        cands.append((-tie, float(d[i]), p['pid'], p['name'], group in MAIN_SET_GROUPS))
    # If the same art is listed outside the regular sets (a promo listing), the plain set card is out.
    if any(not c[4] for c in cands):
        cands = [c for c in cands if not c[4]]
    if not cands:
        return None, 'no product with the same art, title and event'
    cands.sort()   # most event/number words first, then closest artwork
    best = cands[0]
    rivals = [c for c in cands[1:] if c[0] == best[0] and c[1] - best[1] < ART_MARGIN and c[2] != best[2]]
    if rivals:
        return None, 'ambiguous: ' + ' | '.join(c[3] for c in [best] + rivals[:2])
    return best, 'ok'


def load_promos(args):
    if '--promos' in args:
        return json.load(open(args[args.index('--promos') + 1]))
    import psycopg
    with psycopg.connect(os.environ['SUPABASE_DB_URL']) as con:
        rows = con.execute("select id, data from promo_items").fetchall()
    return [dict(d, id=i) for i, d in rows]


def peek_cardtrader():
    """Read-only look at the CardTrader tables (test runs only): columns, a few rows, coverage."""
    import psycopg
    with psycopg.connect(os.environ['SUPABASE_DB_URL']) as con:
        for tbl in ('ct_blueprints', 'ct_price_history'):
            cols = con.execute("select column_name, data_type from information_schema.columns where table_name = %s order by ordinal_position", (tbl,)).fetchall()
            print('PEEK', tbl, 'columns:', cols)
        print('PEEK blueprints:', con.execute("select count(*) from ct_blueprints").fetchone())
        for r in con.execute("select * from ct_blueprints order by random() limit 4").fetchall():
            print('PEEK row', [str(x)[:120] for x in r])
        print('PEEK expansions:', con.execute("select expansion_code, count(*) from ct_blueprints group by 1 order by 2 desc limit 40").fetchall())
        print('PEEK priced blueprints (latest day):', con.execute("select count(distinct blueprint_id), max(day) from ct_price_history where day = (select max(day) from ct_price_history)").fetchone())
        print('PEEK priced by language:', con.execute("select language, count(distinct blueprint_id) from ct_price_history where day = (select max(day) from ct_price_history) group by 1").fetchall())
        print('PEEK cards by set and language:', con.execute("select se, la, count(*), max(r) from cards group by 1, 2 order by 1, 2").fetchall())
        import json as _j
        q = {
          'cards': "select r, se, la, cn, nm, ra, ty from cards where coalesce(img,'') = '' order by se, la, r",
          'promos': "select id, data->>'nm', data->>'ev', data->>'se', data->>'la', data->>'cat', data->>'ty', data->>'st' from promo_items where coalesce(data->>'img','') = '' order by r",
          'products': "select id, data->>'nm', data->>'se', data->>'la', data->>'ty', data->>'st' from product_items where coalesce(data->>'img','') = '' order by r",
          'prepromos': "select 'P', id, data::text from promo_items where data::text ~* '(lunar|new year|year of the|chinese new|spring festival|10048)' union all select 'R', id, data::text from product_items where data::text ~* '(lunar|new year|year of the|chinese new|spring festival)' union all select 'X', id, count(*)::text from (select 1) z, (select 'x' id) y group by 2",
          'radsig': "select r, la, cn, nm, img from cards where se = 'RAD' and cn like '%*' order by la, r",
        }
        for k, sql in q.items():
            try:
                print('MISSINGJSON', k, _j.dumps([list(x) for x in con.execute(sql).fetchall()], default=str))
            except Exception as e:
                print('MISSINGJSON', k, 'failed', e); con.rollback()


def main():
    out_path, args = sys.argv[1], sys.argv[2:]
    if '--peek-ct' in args:
        try:
            peek_cardtrader()
        except Exception as e:
            print('PEEK failed:', e)
    main_links = json.load(open('tracker-data/promo-tcg.json')).get('links', {})
    promos = [p for p in load_promos(args)
              if 'PROMO' in str(p.get('cat', '')).upper() and p.get('la', 'English') == 'English' and p.get('img')]
    print(len(promos), 'English promos with a picture')

    groups = http_json(f'{TCGCSV}/groups')['results']
    products = []
    for g in groups:
        for p in http_json(f"{TCGCSV}/{g['groupId']}/products")['results']:
            ext = {e['name']: e['value'] for e in p.get('extendedData', [])}
            products.append({'pid': p['productId'], 'name': p['name'], 'group': g['name'], 'number': ext.get('Number')})
    print(len(products), 'TCGplayer Riftbound products')

    def fp_product(p):
        try:
            return fingerprint(http_img(f"https://tcgplayer-cdn.tcgplayer.com/product/{p['pid']}_in_400x400.jpg"))
        except Exception:
            return None
    with cf.ThreadPoolExecutor(16) as ex:
        fps = list(ex.map(fp_product, products))
    keep = [i for i, f in enumerate(fps) if f is not None]
    products = [products[i] for i in keep]
    P = np.array([fps[i] for i in keep])

    def fp_promo(p):
        try:
            return fingerprint(http_img(p['img']))
        except Exception:
            return None
    with cf.ThreadPoolExecutor(16) as ex:
        promo_fps = dict(zip([p['id'] for p in promos], ex.map(fp_promo, promos)))

    # 1) safety check on promos that are already linked
    checked = right = 0
    wrong = []
    for p in promos:
        if p['id'] not in main_links or promo_fps.get(p['id']) is None:
            continue
        m, _ = best_match(p, promo_fps[p['id']], products, P)
        if not m:
            continue
        checked += 1
        if int(m[2]) == int(main_links[p['id']]):
            right += 1
        else:
            wrong.append({'id': p['id'], 'name': p.get('nm'), 'expected': main_links[p['id']], 'got': m[2], 'got_name': m[3]})
    precision = right / checked if checked else 0
    print(f'safety check: {right}/{checked} already-linked promos matched correctly ({precision:.1%})')

    # 2) new links
    new, skipped = {}, []
    if checked >= 10 and precision >= MIN_PRECISION:
        for p in promos:
            if p['id'] in main_links or promo_fps.get(p['id']) is None:
                continue
            m, why = best_match(p, promo_fps[p['id']], products, P)
            if m:
                new[p['id']] = int(m[2])
            else:
                skipped.append({'id': p['id'], 'name': p.get('nm'), 'why': why})
    else:
        print('safety check failed: no new links this run')

    json.dump({
        'note': 'Promos linked to TCGplayer automatically by title + card artwork (tools/promo_auto_match.py). '
                'tracker-data/promo-tcg.json on main always wins over these.',
        'safety_check': {'checked': checked, 'right': right, 'precision': round(precision, 4), 'wrong': wrong[:20]},
        'links': new,
        'names': {k: next((p.get('nm') for p in promos if p['id'] == k), '') for k in new},
        'skipped': skipped,
    }, open(out_path, 'w'), indent=1)
    print(len(new), 'new links;', len(skipped), 'skipped')


if __name__ == '__main__':
    main()
