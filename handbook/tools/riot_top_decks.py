#!/usr/bin/env python3
"""Find new Riot "Top Decks" / "Best-of" posts and add their decklists to
handbook/data/riot-top-decks.json, and notice when the handbook's ban list has
changed since the Legend Finder was last built.

This is the same check the twice-daily Claude task did, written as a plain
script so it runs in GitHub Actions with no AI and no credits.

Only Riot's own pages are read (playriftbound.com). Every card name comes
straight from Riot's decklist tables; nothing is guessed.

Usage:
  python3 handbook/tools/riot_top_decks.py            check Riot and add new events
  python3 handbook/tools/riot_top_decks.py --dry-run  only report, change nothing
  python3 handbook/tools/riot_top_decks.py --parse URL  print one post's decks (for testing)

It writes a short report to report.md (used as the pull request text) and
prints `changed=true|false` so the workflow knows whether to open a PR.
"""
import html as htmllib
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DECKS = os.path.join(ROOT, 'handbook', 'data', 'riot-top-decks.json')
HANDBOOK = os.path.join(ROOT, 'handbook', 'riftbound-starter-handbook.html')
SETS = ['ogn', 'ogs', 'sfd', 'unl', 'ven', 'rad']
SITE = 'https://playriftbound.com'
LIST_PAGES = [SITE + '/en-us/news/organizedplay/', SITE + '/en-us/news/announcements/']
TITLE_RE = re.compile(r'top decks|best decks|best[- ]ofs?\b', re.I)
UA = 'Mozilla/5.0 (UnravelingTheRift Legend Finder check; +https://unravelingtherift.com)'


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')


def next_data(page):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    if not m:
        raise RuntimeError('Riot page layout changed: no __NEXT_DATA__ block found')
    return json.loads(m.group(1))


def walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk(v)


def canon(url):
    url = url.split('?')[0].split('#')[0].rstrip('/')
    return url if url.startswith('http') else SITE + url


def cardkey(n):
    return re.sub(r'[^a-z0-9]', '', n.lower().replace('’', "'"))


CARDS = {}   # simplified name -> name as written in the card files
for _s in SETS:
    for _c in json.load(open(os.path.join(ROOT, _s + '.json'), encoding='utf-8')):
        if _c.get('la', 'English') == 'English':
            _n = re.sub(r' AA$', '', _c['nm'])
            CARDS.setdefault(cardkey(_n), _n)



# ------------------------------------------------------------ Riot post list
def list_posts():
    posts = {}
    for page in LIST_PAGES:
        try:
            d = next_data(fetch(page))
        except Exception as e:  # one list page failing shouldn't hide the other
            print(f'warning: could not read {page}: {e}', file=sys.stderr)
            continue
        for x in walk(d):
            if isinstance(x.get('title'), str) and x.get('publishedAt') and isinstance(x.get('action'), dict):
                url = (x['action'].get('payload') or {}).get('url') or ''
                if url.startswith('/en-us/news/') or url.startswith(SITE + '/en-us/news/'):
                    posts[canon(url)] = {'title': x['title'], 'url': canon(url), 'published': x['publishedAt'][:10]}
    return list(posts.values())


# ------------------------------------------------------------ one decklist post
def post_text(page):
    """Riot's article body as lines; headings kept as '#h1 ...', '#h2 ...', '#h3 ...'."""
    d = next_data(page)
    meta = {}
    bodies = []
    for x in walk(d):
        if x.get('type') == 'articleMasthead' or ('publishDate' in x and 'title' in x):
            meta.setdefault('title', x.get('title'))
            meta.setdefault('published', (x.get('publishDate') or '')[:10])
        rt = x.get('richText')
        if isinstance(rt, dict) and rt.get('type') == 'html' and rt.get('body'):
            bodies.append(rt['body'])
    b = '\n'.join(bodies)
    b = re.sub(r'<(h[1-6])[^>]*>', lambda m: '\n#' + m.group(1) + ' ', b)
    b = re.sub(r'<(br|p|tr|td|th|li|div)[^>]*>', '\n', b)
    b = re.sub(r'<[^>]+>', '', b)
    b = htmllib.unescape(b).replace('\xa0', ' ')
    lines = [re.sub(r'\s+', ' ', l).strip() for l in b.split('\n')]
    lines = [l for l in lines if l]
    for i in range(len(lines) - 1):   # a player name written as plain text right above "Legend Rank:"
        if (re.match(r'legend rank', lines[i + 1], re.I) and not lines[i].startswith('#')
                and not LABEL.match(lines[i]) and not QTY.match(lines[i])):
            lines[i] = '#h3 ' + lines[i]
    return meta, lines


QTY = re.compile(r'^(\d+)\s*x?\s+(.+)$')
LABEL = re.compile(r'^(legend|champion|main deck|maindeck|battlefields?|rune pool|runes|sideboard)\s*:?\s*(.*)$', re.I)
PART = {'legend': 'legend', 'champion': 'champion', 'main deck': 'main', 'maindeck': 'main',
        'battlefield': 'bf', 'battlefields': 'bf', 'rune pool': 'runes', 'runes': 'runes', 'sideboard': 'side'}


def parse_deck(name, lines):
    deck = {'player': name, 'legend': None, 'champion': None, 'rank': None, 'legend_players': None,
            'main': [], 'battlefields': []}
    part = None
    for l in lines:
        low = l.lower()
        m = re.match(r'legend rank:\s*#?\s*(\d+)\s*/\s*(\d+)', low)
        if m:
            deck['legend_players'] = int(m.group(2))
            continue
        m = re.match(r'overall rank(?:ing)?:\s*#?\s*(\d+)', low)
        if m:
            deck['rank'] = int(m.group(1))
            continue
        lm = LABEL.match(l)
        if lm:
            part = PART[lm.group(1).lower()]
            l = lm.group(2).strip()
            if not l:
                continue
        if part is None:
            continue
        m = QTY.match(l)
        if m:
            q, card = int(m.group(1)), m.group(2).strip()
        elif part in ('legend', 'champion', 'bf'):
            q, card = 1, l      # some posts leave out the "1"
        else:
            continue
        if part == 'main' and re.search(r'\brunes?$', card, re.I):
            continue            # older posts list runes inside the main deck
        if len(card) < 3:
            continue
        if part == 'main' and cardkey(card) not in CARDS:
            g = re.match(r'^(.*?\D)(\d)\s*x?\s+(.+)$', card)   # two lines run together on Riot's page
            if g and cardkey(g.group(1)) in CARDS and cardkey(g.group(3)) in CARDS:
                deck['main'] += [[q, CARDS[cardkey(g.group(1))]], [int(g.group(2)), CARDS[cardkey(g.group(3))]]]
                continue
        card = tidy(card)
        if part == 'legend':
            deck['legend'] = card
        elif part == 'champion':
            deck['champion'] = card
        elif part == 'main':
            deck['main'].append([q, card])
        elif part == 'bf':
            deck['battlefields'] += [card] * q
    return deck


def parse_post(url):
    meta, lines = post_text(fetch(url))
    sections = []          # (kind, [(player, lines)])
    kind, cur = None, None
    intro = []
    for l in lines:
        if re.match(r'#h[12]\b', l):
            h = l[3:].strip().lower()
            if not h:
                continue
            kind = 'top8' if 'top' in h and ('8' in h or 'eight' in h) else ('best' if 'best' in h else 'other')
            cur = None
            continue
        if re.match(r'#h[3-6]\b', l):
            if kind in ('top8', 'best') and l[3:].strip():
                cur = [l[3:].strip(), []]
                sections.append((kind, cur))
            continue
        if cur is not None:
            cur[1].append(l)
        elif kind is None:
            intro.append(l)
    decks = {}
    order = []
    for k, (player, ls) in sections:
        d = parse_deck(player, ls)
        if not d['legend'] and not d['main']:
            continue
        key = re.sub(r'\s+', ' ', player).strip().lower()
        if key not in decks:   # same deck under a misspelt name (same rank and same list)
            key = next((k2 for k2, o in decks.items() if o['rank'] and o['rank'] == d['rank']
                        and sorted(o['main']) == sorted(d['main'])), key)
        if key in decks:
            old = decks[key]
            old['top8'] = old['top8'] or k == 'top8'
            for f in ('rank', 'legend_players'):
                old[f] = old[f] or d[f]
        else:
            d['top8'] = k == 'top8'
            decks[key] = d
            order.append(key)
    decks = [decks[k] for k in order]
    top8 = [d for d in decks if d['top8']]
    winner = next((d for d in decks if d['rank'] == 1), None) or (top8[-1] if top8 else None)
    return meta, intro, decks, winner


def event_name(title, intro, slug):
    place = re.sub(r"[’']s? (top|best) decks.*$", '', title, flags=re.I)
    place = re.sub(r'^(the )?(best decks out of|best[- ]ofs? for the|best[- ]ofs? from)\s*', '', place, flags=re.I).strip()
    place = re.sub(r'^.*,\s*', '', place)            # "From Garen to Annie, RQ Houston" -> "RQ Houston"
    place = re.sub(r'^(RQ|RC)\s+', '', place)
    place = {'Vegas': 'Las Vegas'}.get(place, place)
    text = ' '.join(intro[:3])
    if re.search(r'championship', title, re.I):
        return 'Regional Championship ' + re.sub(r'\s*championship$', '', place, flags=re.I).replace('European', 'Europe')
    if re.search(r'world|continental|nationals?', title, re.I):
        return title
    if re.search(r'regional qualifier|\bRQ\b', text + ' ' + title) or place:
        return 'RQ ' + place
    return title


# ------------------------------------------------------------ ban list check
def ban_mismatch():
    html = open(HANDBOOK, encoding='utf-8').read()
    a = html.find('/* LEGEND-FINDER:START */')
    b = html.find('/* LEGEND-FINDER:END */')
    if a < 0 or b < 0:
        return ['Legend Finder block missing from the handbook']
    m = re.search(r'"bans":(\[.*?\])', html[a:b])
    lf = {(x['card'], x['date']) for x in json.loads(m.group(1))} if m else set()
    hb = set()
    for bm in re.finditer(r'banned:\[(.*?)\]\s*,?\s*(?:bannedExtra|\})', html[:a] + html[b:], re.S):
        hb |= set(re.findall(r'\{name:"([^"]+)".*?date:"([^"]+)"', bm.group(1)))
    out = [f'Newly banned: {n} ({d})' for n, d in sorted(hb - lf)]
    out += [f'No longer banned: {n} ({d})' for n, d in sorted(lf - hb)]
    return out


# ------------------------------------------------------------ main
def legend_names():
    names = set()
    for s in SETS:
        for c in json.load(open(os.path.join(ROOT, s + '.json'), encoding='utf-8')):
            if c.get('ty') == 'Legend' and c.get('la', 'English') == 'English':
                names.add(f"{c['tg']}, {re.sub(r' AA$', '', c['nm'].replace(' - Starter', ''))}")
    return names


def tidy(name):
    """Fix spacing slips on Riot's page ("Si vir", "Mega- Mech", "Ahri,Alluring"); otherwise keep Riot's spelling."""
    name = re.sub(r'(\w)- (\w)', r'\1-\2', re.sub(r',(?=\S)', ', ', name.strip()))
    c = CARDS.get(cardkey(name))
    if (c and c != name and re.sub(r'\s', '', c) == re.sub(r'\s', '', name)
            and not re.search(r',\S|\w- \w', c)):
        return c
    return name


def resolve_legend(raw, champion, legends):
    k = lambda x: cardkey(re.sub(r'\bthe\b', '', x or '', flags=re.I))
    if raw in legends:
        return raw
    hit = [l for l in legends if k(l) == k(raw)]
    if raw and len(hit) == 1:
        return hit[0]
    tag = (champion or raw or '').split(',')[0].strip()
    hit = [l for l in legends if l.split(',')[0] == tag]
    return hit[0] if len(hit) == 1 else None


def build_event(post, legends):
    meta, intro, decks, winner = parse_post(post['url'])
    slug = post['url'].rstrip('/').rsplit('/', 1)[-1]
    name = event_name(post['title'], intro, slug)
    eid = re.sub(r'[^a-z0-9]+', '-', re.sub(r'^RQ |^Regional Championship ', lambda m: '' if m.group(0) == 'RQ ' else 'rc-',
                                             name).lower()).strip('-') or slug
    notes = []
    out = []
    for d in decks:
        leg = resolve_legend(d['legend'], d['champion'], legends)
        if not leg:
            notes.append(f"Left out {d['player']}'s deck: couldn't tell which Legend it uses (\"{d['legend'] or 'not listed'}\", "
                         f"champion \"{d['champion']}\"). It can be added by hand.")
            continue
        d['legend'] = leg
        bad = [n for _, n in d['main'] if cardkey(n) not in CARDS] + [n for n in d['battlefields'] if cardkey(n) not in CARDS]
        if bad:
            notes.append(f"{d['player']}: card name(s) not in the card files: {', '.join(bad)} "
                         "(probably a typo on Riot's page - the build leaves these out of the numbers).")
        total = sum(q for q, _ in d['main'])
        incomplete = not d['legend'] or not d['main'] or len(d['battlefields']) < 3
        if incomplete:
            notes.append(f"{d['player']}'s list looks incomplete on Riot's page ({total} main-deck cards, "
                         f"{len(d['battlefields'])} battlefields).")
        out.append({'player': d['player'], 'legend': d['legend'], 'champion': d['champion'],
                    'top8': d['top8'], 'winner': d is winner, 'overall_rank': d['rank'],
                    'legend_players': d['legend_players'], 'main': d['main'],
                    'battlefields': d['battlefields'], 'incomplete': incomplete})
    out.sort(key=lambda d: (not d['winner'], not d['top8'], d['overall_rank'] or 10**6))
    if not winner:
        notes.append("Couldn't tell the winner from Riot's post - please check.")
    ev = {'id': eid, 'title': post['title'].replace('’', "'"), 'url': post['url'],
          'published': post['published'], 'event': name,
          'winner_legend': winner['legend'] if winner else None,
          'top8_note': None if any(d['top8'] for d in out) else
          "Riot's post doesn't list a Top 8 separately.",
          'top8_known': None, 'source': 'riot', 'decks': out}
    return ev, notes


def main():
    args = sys.argv[1:]
    legends = legend_names()
    if args[:1] == ['--parse']:
        ev, notes = build_event({'url': canon(args[1]), 'title': args[2] if len(args) > 2 else '', 'published': ''}, legends)
        print(json.dumps(ev, ensure_ascii=False, indent=1))
        print('\n'.join(notes), file=sys.stderr)
        return
    dry = '--dry-run' in args
    data = json.load(open(DECKS, encoding='utf-8'))
    known = {canon(e['url']) for e in data['events']}
    newest = max(e['published'] for e in data['events'] if e.get('source', 'riot') == 'riot')
    posts = list_posts()
    if not posts:
        raise SystemExit("Couldn't read Riot's news pages (layout may have changed).")
    new = [p for p in posts if TITLE_RE.search(p['title']) and p['url'] not in known and p['published'] >= '2025-11-01']
    new.sort(key=lambda p: p['published'])
    report = []
    added = []
    for p in new:
        ev, notes = build_event(p, legends)
        if not ev['decks']:
            report.append(f"- [{p['title']}]({p['url']}): no decklists found on the page - skipped "
                          "(Riot may have changed its page layout; the Claude task can add it by hand).")
            continue
        if any(e['id'] == ev['id'] for e in data['events']):
            ev['id'] += '-' + p['published'][:4]
        data['events'].append(ev)
        added.append(ev)
        t8 = sum(d['top8'] for d in ev['decks'])
        report.append(f"- **[{p['title']}]({p['url']})** ({p['published']}) - {len(ev['decks'])} decks "
                      f"({t8} from the Top 8). Winner: {ev['winner_legend'] or 'not clear'}. "
                      f"Event name used: \"{ev['event']}\".")
        report += [f'  - ⚠️ {n}' for n in notes]
    bans = ban_mismatch()
    changed = bool(added or bans)
    if added and not dry:
        with open(DECKS, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
            f.write('\n')
    lines = []
    if added or report:
        lines += ['### New Riot tournament posts', *report, '']
    if bans:
        lines += ['### Ban list changes picked up from the handbook', *[f'- {b}' for b in bans], '']
    summary = ', '.join(([f"{len(added)} new event{'s' * (len(added) != 1)}"] if added else []) +
                        (['ban list update'] if bans else [])) or 'nothing new'
    with open(os.path.join(ROOT, 'report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f'Newest stored Riot event: {newest}. Checked {len(posts)} Riot posts.')
    print('\n'.join(lines) or 'Nothing new.')
    gh = os.environ.get('GITHUB_OUTPUT')
    if gh:
        with open(gh, 'a') as f:
            f.write(f"changed={'true' if changed else 'false'}\nsummary={summary}\n")
    print(f"changed={'true' if changed else 'false'}")


if __name__ == '__main__':
    main()
