#!/usr/bin/env python3
"""Build the card-art fingerprints the Decks tab uses to read a deck picture.

For every card number (one per SET|number, English picture preferred) this
stores a tiny colour fingerprint of the artwork. The Decks tab compares each
card it finds in a dropped picture against these, so it works for any
language (the art is the same).

Usage:
  python3 tools/card_art_index.py out.json                 # fetch from get-cards (GitHub Action)
  python3 tools/card_art_index.py out.json --local DIR     # use DIR/<SET>_<num>.img files

The fingerprint must stay identical to deckArtFeature() in tracker-app/tracker.js.
"""
import base64
import concurrent.futures as cf
import io
import json
import os
import re
import sys
import time
import urllib.request

import numpy as np
from PIL import Image

COLS, ROWS, B = 6, 5, 8
SCALE = 24          # stored value = round(z * SCALE), clamped to int8
SETS = ['OGN', 'SFD', 'UNL', 'VEN', 'RAD', 'OGS']
SUPABASE_URL = 'https://jnxgkasdbzobwzyxiumg.supabase.co'
ANON = 'sb_publishable_cnsyWSOCpek5R1fjhf4o6Q_NP4rWyJI'


def region(w, h, land):
    if land:
        return (0.06 * w, 0.18 * h, 0.94 * w, 0.62 * h)
    return (0.12 * w, 0.10 * h, 0.88 * w, 0.50 * h)


def feature(im):
    im = im.convert('RGB')
    w, h = im.size
    land = w > h
    box = tuple(int(round(v)) for v in region(w, h, land))
    c = im.crop(box).resize((COLS * B, ROWS * B), Image.BILINEAR)
    a = np.asarray(c).astype(float).reshape(ROWS, B, COLS, B, 3).mean((1, 3))
    v = a.reshape(-1)
    v = (v - v.mean()) / (v.std() + 1e-6)
    q = np.clip(np.round(v * SCALE), -127, 127).astype(np.int8)
    return q, land


def key_of(se, cn):
    cn = re.sub(r'^0+(?=\d)', '', str(cn or '').lower())
    return str(se or '').upper() + '|' + cn


def fetch_cards():
    out = []
    for se in SETS:
        off, total = 0, None
        while total is None or off < total:
            req = urllib.request.Request(
                f'{SUPABASE_URL}/functions/v1/get-cards?set={se}&offset={off}',
                headers={'Authorization': 'Bearer ' + ANON, 'apikey': ANON,
                         'Origin': 'https://www.unravelingtherift.com'})
            for attempt in range(5):
                try:
                    page = json.load(urllib.request.urlopen(req, timeout=60))
                    break
                except Exception as e:  # rate limit or hiccup
                    print('retry', se, off, e)
                    time.sleep(3 + attempt * 3)
            else:
                raise SystemExit(f'could not load {se}')
            rows = page.get('data') or []
            total = page.get('total') or len(rows)
            out += rows
            if not rows:
                break
            off += len(rows)
    return out


def fetch_promos():
    out, off, total = [], 0, None
    while total is None or off < total:
        req = urllib.request.Request(f'{SUPABASE_URL}/functions/v1/get-promos?offset={off}',
                                     headers={'Authorization': 'Bearer ' + ANON, 'apikey': ANON,
                                              'Origin': 'https://www.unravelingtherift.com'})
        for attempt in range(5):
            try:
                page = json.load(urllib.request.urlopen(req, timeout=60))
                break
            except Exception as e:
                print('retry promos', off, e)
                time.sleep(3 + attempt * 3)
        else:
            print('could not load promos; skipping promo art')
            return out
        rows = page.get('data') or []
        total = page.get('total') or len(rows)
        out += rows
        if not rows:
            break
        off += len(rows)
    return out


def promo_alt_art(promos, card_keys):
    """Promo cards that are another printing of a playable card (e.g. the Chinese lunar box
    Irelia, SFD 195a = Blade Dancer). Their art is matched to that card's number."""
    extra = []
    for p in promos:
        if 'PROMO' not in str(p.get('cat', '')).upper() or not p.get('img') or not p.get('se') or not p.get('cn'):
            continue
        k = key_of(p['se'], p['cn'])
        if k not in card_keys:
            base = key_of(p['se'], re.sub(r'[a-z*]+$', '', str(p['cn']).lower()))
            if base not in card_keys:
                continue
            k = base
        extra.append((k, p['img']))
    return extra


def pick_images(rows):
    best = {}
    for r in rows:
        img = r.get('img')
        if not img or not r.get('se') or r.get('cn') in (None, ''):
            continue
        k = key_of(r['se'], r['cn'])
        pref = 2 if r.get('la') == 'English' else 1
        if k not in best or pref > best[k][0]:
            best[k] = (pref, img)
    return {k: v[1] for k, v in best.items()}


def load(url):
    url = re.sub(r'([?&])w=\d+', r'\g<1>w=240', url)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (collection-bound card-art index)'})
    return Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read()))


def main():
    out_path = sys.argv[1]
    items = {}
    if '--local' in sys.argv:
        d = sys.argv[sys.argv.index('--local') + 1]
        for f in sorted(os.listdir(d)):
            se, _, cn = f.rsplit('.', 1)[0].partition('_')
            try:
                items[key_of(se, cn.replace('star', '*'))] = Image.open(os.path.join(d, f))
            except Exception:
                pass
        feats = {k: feature(im) for k, im in items.items()}
    else:
        urls = pick_images(fetch_cards())
        print(len(urls), 'card numbers with a picture')
        jobs = list(urls.items()) + promo_alt_art(fetch_promos(), set(urls))
        print(len(jobs) - len(urls), 'promo alternate arts')

        def one(kv):
            k, u = kv
            try:
                return k, feature(load(u))
            except Exception as e:
                print('skip', k, e)
                return k, None
        with cf.ThreadPoolExecutor(12) as ex:
            pairs = [(k, f) for k, f in ex.map(one, jobs) if f is not None]
    if '--local' in sys.argv:
        pairs = sorted(feats.items())
    # One key can appear more than once (card art + promo alternate arts).
    pairs = sorted(pairs, key=lambda kv: kv[0])
    keys = [k for k, _ in pairs]
    blob = b''.join(f[0].tobytes() for _, f in pairs)
    data = {
        'v': 1, 'cols': COLS, 'rows': ROWS, 'scale': SCALE,
        'keys': keys,
        'land': ''.join('1' if f[1] else '0' for _, f in pairs),
        'f': base64.b64encode(blob).decode(),
    }
    with open(out_path, 'w') as fh:
        json.dump(data, fh, separators=(',', ':'))
    print('wrote', len(keys), 'fingerprints to', out_path)


if __name__ == '__main__':
    main()
