#!/usr/bin/env python3
"""Find Riot Riftbound news posts the handbook hasn't reviewed yet.

Reads the official news listings on playriftbound.com (English plus the
Chinese, Taiwanese, French and Korean regional listings), compares them with
handbook/riot-posts-reviewed.json and writes the new posts to
handbook/.new-riot-posts.json (not committed). No AI and no credits: this is
the free first step of the weekly handbook workflow.

Usage: python3 handbook/tools/riot_news_watch.py [--out PATH]
Exit code 0 always; the count of new posts is printed and written to
$GITHUB_OUTPUT as new_count when running in GitHub Actions.
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REVIEWED = os.path.join(ROOT, 'handbook', 'riot-posts-reviewed.json')
OUT = os.path.join(ROOT, 'handbook', '.new-riot-posts.json')
SITE = 'https://playriftbound.com'
LISTINGS = [
    ('en-us', '/en-us/news/'),
    ('en-us', '/en-us/news/announcements/'),
    ('en-us', '/en-us/news/organizedplay/'),
    ('zh-cn', '/zh-cn/news/'),
    ('zh-tw', '/zh-tw/news/'),
    ('fr-fr', '/fr-fr/news/'),
    ('ko-kr', '/ko-kr/news/'),
    ('ko-kr', '/ko-kr/news/announcements/'),
    ('ko-kr', '/ko-kr/news/organizedplay/'),
]


def fetch(path):
    req = urllib.request.Request(SITE + path, headers={
        'User-Agent': 'Mozilla/5.0 (compatible; UnravelingTheRift handbook watcher)'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


def posts_in(html):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return []
    found = []

    def walk(o):
        if isinstance(o, dict):
            url = ((o.get('action') or {}).get('payload') or {}).get('url')
            date = o.get('publishedAt') or (o.get('analytics') or {}).get('publishDate')
            if url and date and isinstance(o.get('title'), str):
                found.append({'title': o['title'], 'url': url, 'published': date[:10],
                              'category': (o.get('category') or {}).get('title', '')})
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(json.loads(m.group(1)))
    return found


def slug(url):
    return url.rstrip('/').split('?')[0].split('/')[-1].lower()


def main():
    out = OUT
    if '--out' in sys.argv:
        out = sys.argv[sys.argv.index('--out') + 1]
    reviewed = json.load(open(REVIEWED, encoding='utf-8'))
    since = reviewed.get('checked_through', '2000-01-01')
    known = {slug(p['url']) for p in reviewed.get('posts', [])}

    stories, errors = {}, []
    for locale, path in LISTINGS:
        try:
            items = posts_in(fetch(path))
        except Exception as e:  # keep going; report at the end
            errors.append(f'{path}: {e}')
            continue
        if not items:
            errors.append(f'{path}: no posts found (page layout may have changed)')
        for it in items:
            url = it['url'] if it['url'].startswith('http') else SITE + it['url']
            s = slug(url)
            if s in known or it['published'] < since:
                continue
            st = stories.setdefault(s, {'slug': s, 'published': it['published'],
                                         'category': it['category'], 'versions': {}})
            st['versions'].setdefault(locale, {'title': it['title'], 'url': url})
            st['published'] = min(st['published'], it['published'])

    new = sorted(stories.values(), key=lambda s: s['published'], reverse=True)
    for s in new:
        v = s['versions']
        s['url'] = (v.get('en-us') or next(iter(v.values())))['url']
        s['regional_only'] = 'en-us' not in v
    result = {'checked_at': datetime.now(timezone.utc).strftime('%Y-%m-%d'),
              'checked_through': since, 'new_posts': new, 'errors': errors}
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f'{len(new)} new post(s) since {since}')
    for s in new:
        tag = ' [regional only]' if s['regional_only'] else ''
        print(f"  {s['published']}  {s['url']}{tag}")
    for e in errors:
        print('  warning:', e)
    gh = os.environ.get('GITHUB_OUTPUT')
    if gh:
        with open(gh, 'a') as f:
            f.write(f'new_count={len(new)}\nerror_count={len(errors)}\n')


if __name__ == '__main__':
    main()
