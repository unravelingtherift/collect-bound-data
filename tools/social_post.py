"""Post the next social post from social/queue to Facebook, Instagram and X.

Runs from the "Social posts" GitHub workflow. Each post is two files with the
same name in social/queue: a picture (.jpg) and a caption (.txt). Posts go out
in file-name order. What has been posted is kept in log.json on the
social-state branch (main is protected, so the workflow can't write to it).

Caption file: the main caption first. Optional sections after it:
  ---instagram---   a different caption for Instagram
  ---x---           a shorter caption for X (280 characters max)
Facebook and Instagram use the main caption when they have no section of their own.
X uses its section, or the main caption if it fits in 280 characters.

It only publishes. It never replies, likes, follows or reads comments.
"""
import json, os, re, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from requests_oauthlib import OAuth1

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, 'social', 'queue')
LOG = os.environ.get('SOCIAL_LOG') or os.path.join(ROOT, 'social', 'log.json')
SETTINGS = os.path.join(ROOT, 'social', 'settings.json')
GRAPH = 'https://graph.facebook.com/v27.0'
DRY = os.environ.get('DRY_RUN', '').lower() in ('1', 'true', 'yes')
PACIFIC = ZoneInfo('America/Los_Angeles')


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def captions(text):
    parts = re.split(r'^---(instagram|x|facebook)---\s*$', text, flags=re.M)
    out = {'main': parts[0].strip()}
    for i in range(1, len(parts), 2):
        out[parts[i]] = parts[i + 1].strip()
    return {
        'facebook': out.get('facebook', out['main']),
        'instagram': out.get('instagram', out['main']),
        'x': out.get('x', out['main'] if len(out['main']) <= 280 else ''),
    }


def check(r, what):
    if r.status_code >= 300:
        raise RuntimeError(f'{what} failed ({r.status_code}): {r.text[:500]}')
    return r.json()


# ---------- Facebook ----------
def post_facebook(img, caption):
    page, token = os.environ['FB_PAGE_ID'], os.environ['FB_PAGE_TOKEN']
    with open(img, 'rb') as f:
        r = requests.post(f'{GRAPH}/{page}/photos', data={'caption': caption, 'access_token': token},
                          files={'source': ('post.jpg', f, 'image/jpeg')}, timeout=120)
    d = check(r, 'Facebook post')
    return d.get('post_id') or d['id'], d['id']


def facebook_image_url(photo_id):
    r = requests.get(f'{GRAPH}/{photo_id}', params={'fields': 'images', 'access_token': os.environ['FB_PAGE_TOKEN']}, timeout=60)
    imgs = check(r, 'Facebook picture link').get('images') or []
    return max(imgs, key=lambda i: i.get('width', 0))['source'] if imgs else None


# ---------- Instagram ----------
def post_instagram(image_url, caption):
    ig, token = os.environ['IG_USER_ID'], os.environ.get('IG_TOKEN') or os.environ['FB_PAGE_TOKEN']
    d = check(requests.post(f'{GRAPH}/{ig}/media', data={'image_url': image_url, 'caption': caption, 'access_token': token}, timeout=120), 'Instagram upload')
    cid = d['id']
    for _ in range(30):
        s = check(requests.get(f'{GRAPH}/{cid}', params={'fields': 'status_code', 'access_token': token}, timeout=60), 'Instagram status')
        if s.get('status_code') == 'FINISHED':
            break
        if s.get('status_code') == 'ERROR':
            raise RuntimeError('Instagram could not process the picture')
        time.sleep(5)
    d = check(requests.post(f'{GRAPH}/{ig}/media_publish', data={'creation_id': cid, 'access_token': token}, timeout=120), 'Instagram publish')
    return d['id']


# ---------- X ----------
def post_x(img, text):
    auth = OAuth1(os.environ['X_API_KEY'], os.environ['X_API_SECRET'], os.environ['X_ACCESS_TOKEN'], os.environ['X_ACCESS_SECRET'])
    data = open(img, 'rb').read()
    d = check(requests.post('https://api.x.com/2/media/upload/initialize', auth=auth, timeout=60,
                            json={'media_type': 'image/jpeg', 'total_bytes': len(data), 'media_category': 'tweet_image'}), 'X picture start')
    mid = d['data']['id']
    check(requests.post(f'https://api.x.com/2/media/upload/{mid}/append', auth=auth, timeout=120,
                        data={'segment_index': 0}, files={'media': ('post.jpg', data, 'image/jpeg')}), 'X picture upload')
    check(requests.post(f'https://api.x.com/2/media/upload/{mid}/finalize', auth=auth, timeout=60), 'X picture finish')
    d = check(requests.post('https://api.x.com/2/tweets', auth=auth, timeout=60,
                            json={'text': text, 'media': {'media_ids': [mid]}}), 'X post')
    return d['data']['id']


def check_keys(p):
    """Read-only check that a site's keys work. Posts nothing."""
    if p == 'facebook':
        d = check(requests.get(f"{GRAPH}/{os.environ['FB_PAGE_ID']}", params={'fields': 'name', 'access_token': os.environ['FB_PAGE_TOKEN']}, timeout=60), 'Facebook key check')
        return 'Page: ' + d.get('name', '?')
    if p == 'instagram':
        token = os.environ.get('IG_TOKEN') or os.environ['FB_PAGE_TOKEN']
        d = check(requests.get(f"{GRAPH}/{os.environ['IG_USER_ID']}", params={'fields': 'username', 'access_token': token}, timeout=60), 'Instagram key check')
        return '@' + d.get('username', '?')
    if p == 'x':
        auth = OAuth1(os.environ['X_API_KEY'], os.environ['X_API_SECRET'], os.environ['X_ACCESS_TOKEN'], os.environ['X_ACCESS_SECRET'])
        d = check(requests.get('https://api.x.com/2/users/me', auth=auth, timeout=60), 'X key check')
        return '@' + d['data']['username']


def main():
    settings = load(SETTINGS, {})
    if settings.get('paused'):
        print('Posting is paused in social/settings.json. Nothing posted.')
        return
    want = [p for p in ('facebook', 'instagram', 'x') if settings.get('platforms', {}).get(p, True)]
    ready = {
        'facebook': bool(os.environ.get('FB_PAGE_ID') and os.environ.get('FB_PAGE_TOKEN')),
        'instagram': bool(os.environ.get('IG_USER_ID') and (os.environ.get('IG_TOKEN') or os.environ.get('FB_PAGE_TOKEN'))),
        'x': all(os.environ.get(k) for k in ('X_API_KEY', 'X_API_SECRET', 'X_ACCESS_TOKEN', 'X_ACCESS_SECRET')),
    }
    platforms = [p for p in want if ready[p]]
    for p in want:
        if not ready[p]:
            print(f'{p}: no keys saved yet, skipping.')
    if not platforms:
        print('No platform has keys yet. Nothing posted.')
        return

    log = load(LOG, {})
    today = datetime.now(PACIFIC).strftime('%Y-%m-%d')
    per_day = int(settings.get('posts_per_day', 2))
    posted_today = sum(1 for v in log.values() if v.get('date') == today and v.get('done'))
    if posted_today >= per_day and not os.environ.get('FORCE'):
        print(f'Already {posted_today} posts today (limit {per_day}).')
        return

    names = sorted(f[:-4] for f in os.listdir(QUEUE) if f.endswith('.txt'))
    names = [n for n in names if os.path.exists(os.path.join(QUEUE, n + '.jpg')) and not log.get(n, {}).get('done')]
    if not names:
        print('The queue is empty. Nothing posted.')
        return
    name = names[0]
    img, txt = os.path.join(QUEUE, name + '.jpg'), os.path.join(QUEUE, name + '.txt')
    caps = captions(open(txt, encoding='utf-8').read())
    entry = log.setdefault(name, {'date': today})
    entry['date'] = today
    print(f'Posting {name} to: {", ".join(platforms)}')

    errors = []
    image_url = None
    for p in platforms:
        if entry.get(p):
            print(f'{p}: already posted ({entry[p]})')
            continue
        if p == 'x' and not caps['x']:
            print('x: caption is over 280 characters and has no ---x--- section, skipping X for this post.')
            entry['x'] = 'skipped'
            continue
        if DRY:
            print(f'--- {p} (test run, not posted) ---\n{caps[p]}\n')
            try:
                print(f'{p}: keys work ({check_keys(p)})')
            except Exception as e:
                errors.append(f'{p}: {e}')
                print(f'{p}: KEYS DON\'T WORK: {e}')
            continue
        try:
            if p == 'facebook':
                post_id, photo_id = post_facebook(img, caps[p])
                entry['facebook'] = post_id
                image_url = facebook_image_url(photo_id)
            elif p == 'instagram':
                url = image_url or entry.get('image_url')
                if not url and ready['facebook']:
                    # Upload a hidden copy to the Page just to give Instagram a link to the picture.
                    with open(img, 'rb') as f:
                        r = requests.post(f"{GRAPH}/{os.environ['FB_PAGE_ID']}/photos",
                                          data={'published': 'false', 'access_token': os.environ['FB_PAGE_TOKEN']},
                                          files={'source': ('post.jpg', f, 'image/jpeg')}, timeout=120)
                    url = facebook_image_url(check(r, 'Hidden picture upload')['id'])
                if not url:
                    url = f'https://raw.githubusercontent.com/{os.environ.get("GITHUB_REPOSITORY", "unravelingtherift/collect-bound-data")}/main/social/queue/{name}.jpg'
                entry['instagram'] = post_instagram(url, caps[p])
            elif p == 'x':
                entry['x'] = post_x(img, caps[p])
            print(f'{p}: posted')
        except Exception as e:
            fails = entry.setdefault('fails', {})
            fails[p] = fails.get(p, 0) + 1
            if fails[p] >= 3:
                # Give up on this platform for this post so the queue keeps moving.
                entry[p] = 'failed'
            errors.append(f'{p}: {e}')
            print(f'{p}: FAILED (try {fails[p]} of 3): {e}')
        if image_url:
            entry['image_url'] = image_url

    if DRY:
        if errors:
            sys.exit(1)
        return
    entry['done'] = all(entry.get(p) for p in platforms)
    if entry['done']:
        entry.pop('image_url', None)
    with open(LOG, 'w') as f:
        json.dump(log, f, indent=1)
    if entry['done']:
        write_remaining(len(names) - 1)
    if errors:
        print('\n'.join(errors))
        sys.exit(1)


def write_remaining(n):
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a') as f:
            f.write(f'remaining={n}\n')
    print(f'{n} posts left in the queue.')


if __name__ == '__main__':
    main()
