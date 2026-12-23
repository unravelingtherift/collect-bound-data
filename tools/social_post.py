"""Post the next social post from social/queue to Facebook, Instagram and X.

Runs from the "Social posts" GitHub workflow. Each post is two files with the
same name in social/queue: a picture (.jpg) and a caption (.txt). Extra slides
are NAME-2.jpg, NAME-3.jpg ... (a carousel; X shows the first 4). A NAME.mp4
instead of pictures posts as a video (Facebook video, Instagram Reel, X video). Posts go out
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
def fb_upload(img, published, caption=None):
    data = {'published': 'true' if published else 'false', 'access_token': os.environ['FB_PAGE_TOKEN']}
    if caption is not None:
        data['caption'] = caption
    with open(img, 'rb') as f:
        r = requests.post(f"{GRAPH}/{os.environ['FB_PAGE_ID']}/photos", data=data,
                          files={'source': ('post.jpg', f, 'image/jpeg')}, timeout=120)
    return check(r, 'Facebook picture upload')


def facebook_image_url(photo_id):
    r = requests.get(f'{GRAPH}/{photo_id}', params={'fields': 'images', 'access_token': os.environ['FB_PAGE_TOKEN']}, timeout=60)
    imgs = check(r, 'Facebook picture link').get('images') or []
    return max(imgs, key=lambda i: i.get('width', 0))['source'] if imgs else None


def post_facebook(imgs, caption):
    """One picture: a normal photo post. Several: one post with all the pictures."""
    if len(imgs) == 1:
        d = fb_upload(imgs[0], True, caption)
        return d.get('post_id') or d['id'], [d['id']]
    ids = [fb_upload(i, False)['id'] for i in imgs]
    data = {'message': caption, 'access_token': os.environ['FB_PAGE_TOKEN']}
    for n, pid in enumerate(ids):
        data[f'attached_media[{n}]'] = json.dumps({'media_fbid': pid})
    d = check(requests.post(f"{GRAPH}/{os.environ['FB_PAGE_ID']}/feed", data=data, timeout=120), 'Facebook post')
    return d['id'], ids


# ---------- Instagram ----------
def ig_wait(cid, token):
    for _ in range(30):
        s = check(requests.get(f'{GRAPH}/{cid}', params={'fields': 'status_code', 'access_token': token}, timeout=60), 'Instagram status')
        if s.get('status_code') == 'FINISHED':
            return
        if s.get('status_code') == 'ERROR':
            raise RuntimeError('Instagram could not process the picture')
        time.sleep(5)


def post_instagram(image_urls, caption):
    """One picture: a photo post. Several (up to 10): a carousel."""
    ig, token = os.environ['IG_USER_ID'], os.environ.get('IG_TOKEN') or os.environ['FB_PAGE_TOKEN']
    if len(image_urls) == 1:
        d = check(requests.post(f'{GRAPH}/{ig}/media', data={'image_url': image_urls[0], 'caption': caption, 'access_token': token}, timeout=120), 'Instagram upload')
    else:
        kids = []
        for u in image_urls[:10]:
            k = check(requests.post(f'{GRAPH}/{ig}/media', data={'image_url': u, 'is_carousel_item': 'true', 'access_token': token}, timeout=120), 'Instagram slide upload')
            ig_wait(k['id'], token)
            kids.append(k['id'])
        d = check(requests.post(f'{GRAPH}/{ig}/media', data={'media_type': 'CAROUSEL', 'children': ','.join(kids), 'caption': caption, 'access_token': token}, timeout=120), 'Instagram carousel')
    ig_wait(d['id'], token)
    d = check(requests.post(f'{GRAPH}/{ig}/media_publish', data={'creation_id': d['id'], 'access_token': token}, timeout=120), 'Instagram publish')
    return d['id']


# ---------- X ----------
def post_x(imgs, text):
    auth = OAuth1(os.environ['X_API_KEY'], os.environ['X_API_SECRET'], os.environ['X_ACCESS_TOKEN'], os.environ['X_ACCESS_SECRET'])
    mids = []
    for img in imgs[:4]:
        data = open(img, 'rb').read()
        d = check(requests.post('https://api.x.com/2/media/upload/initialize', auth=auth, timeout=60,
                                json={'media_type': 'image/jpeg', 'total_bytes': len(data), 'media_category': 'tweet_image'}), 'X picture start')
        mid = d['data']['id']
        check(requests.post(f'https://api.x.com/2/media/upload/{mid}/append', auth=auth, timeout=120,
                            data={'segment_index': 0}, files={'media': ('post.jpg', data, 'image/jpeg')}), 'X picture upload')
        check(requests.post(f'https://api.x.com/2/media/upload/{mid}/finalize', auth=auth, timeout=60), 'X picture finish')
        mids.append(mid)
    d = check(requests.post('https://api.x.com/2/tweets', auth=auth, timeout=60,
                            json={'text': text, 'media': {'media_ids': mids}}), 'X post')
    return d['data']['id']


# ---------- Video (one .mp4 instead of pictures) ----------
def fb_video(path, caption):
    with open(path, 'rb') as f:
        r = requests.post(f"https://graph-video.facebook.com/v27.0/{os.environ['FB_PAGE_ID']}/videos",
                          data={'description': caption, 'access_token': os.environ['FB_PAGE_TOKEN']},
                          files={'source': ('video.mp4', f, 'video/mp4')}, timeout=600)
    return check(r, 'Facebook video upload')['id']


def fb_video_hidden(path):
    with open(path, 'rb') as f:
        r = requests.post(f"https://graph-video.facebook.com/v27.0/{os.environ['FB_PAGE_ID']}/videos",
                          data={'published': 'false', 'access_token': os.environ['FB_PAGE_TOKEN']},
                          files={'source': ('video.mp4', f, 'video/mp4')}, timeout=600)
    return check(r, 'Hidden video upload')['id']


def fb_video_url(video_id):
    """Wait for Facebook to finish the video, then return a link Instagram can fetch."""
    for _ in range(60):
        d = check(requests.get(f'{GRAPH}/{video_id}', params={'fields': 'source,status', 'access_token': os.environ['FB_PAGE_TOKEN']}, timeout=60), 'Facebook video status')
        if d.get('source') and (d.get('status') or {}).get('video_status') in (None, 'ready'):
            return d['source']
        time.sleep(10)
    return None


def ig_reel(video_url, caption):
    ig, token = os.environ['IG_USER_ID'], os.environ.get('IG_TOKEN') or os.environ['FB_PAGE_TOKEN']
    d = check(requests.post(f'{GRAPH}/{ig}/media', data={'media_type': 'REELS', 'video_url': video_url, 'caption': caption,
                                                        'share_to_feed': 'true', 'access_token': token}, timeout=120), 'Instagram video upload')
    for _ in range(60):
        st = check(requests.get(f"{GRAPH}/{d['id']}", params={'fields': 'status_code', 'access_token': token}, timeout=60), 'Instagram video status')
        if st.get('status_code') == 'FINISHED':
            break
        if st.get('status_code') == 'ERROR':
            raise RuntimeError('Instagram could not process the video')
        time.sleep(10)
    return check(requests.post(f'{GRAPH}/{ig}/media_publish', data={'creation_id': d['id'], 'access_token': token}, timeout=120), 'Instagram publish')['id']


def x_video(path, text):
    auth = OAuth1(os.environ['X_API_KEY'], os.environ['X_API_SECRET'], os.environ['X_ACCESS_TOKEN'], os.environ['X_ACCESS_SECRET'])
    data = open(path, 'rb').read()
    mid = check(requests.post('https://api.x.com/2/media/upload/initialize', auth=auth, timeout=60,
                              json={'media_type': 'video/mp4', 'total_bytes': len(data), 'media_category': 'tweet_video'}), 'X video start')['data']['id']
    for n, i in enumerate(range(0, len(data), 4 * 1024 * 1024)):
        check(requests.post(f'https://api.x.com/2/media/upload/{mid}/append', auth=auth, timeout=300,
                            data={'segment_index': n}, files={'media': ('video.mp4', data[i:i + 4 * 1024 * 1024], 'video/mp4')}), 'X video upload')
    info = check(requests.post(f'https://api.x.com/2/media/upload/{mid}/finalize', auth=auth, timeout=60), 'X video finish')
    for _ in range(60):
        pi = (info.get('data') or {}).get('processing_info')
        if not pi or pi.get('state') == 'succeeded':
            break
        if pi.get('state') == 'failed':
            raise RuntimeError('X could not process the video')
        time.sleep(pi.get('check_after_secs', 5))
        info = check(requests.get('https://api.x.com/2/media/upload', params={'command': 'STATUS', 'media_id': mid}, auth=auth, timeout=60), 'X video status')
    return check(requests.post('https://api.x.com/2/tweets', auth=auth, timeout=60,
                               json={'text': text, 'media': {'media_ids': [mid]}}), 'X post')['data']['id']


def slides(name):
    """The post's pictures in order: NAME.jpg, then NAME-2.jpg, NAME-3.jpg ..."""
    if os.path.exists(os.path.join(QUEUE, name + '.mp4')):
        return [os.path.join(QUEUE, name + '.mp4')]
    out = [os.path.join(QUEUE, name + '.jpg')]
    n = 2
    while os.path.exists(os.path.join(QUEUE, f'{name}-{n}.jpg')):
        out.append(os.path.join(QUEUE, f'{name}-{n}.jpg')); n += 1
    return out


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
    names = [n for n in names if (os.path.exists(os.path.join(QUEUE, n + '.jpg')) or os.path.exists(os.path.join(QUEUE, n + '.mp4')))
             and not log.get(n, {}).get('done')]
    if not names:
        print('The queue is empty. Nothing posted.')
        return
    name = names[0]
    imgs, txt = slides(name), os.path.join(QUEUE, name + '.txt')
    video = imgs[0] if imgs[0].endswith('.mp4') else None
    caps = captions(open(txt, encoding='utf-8').read())
    entry = log.setdefault(name, {'date': today})
    entry['date'] = today
    what = 'video' if video else f'{len(imgs)} picture{"s" if len(imgs) > 1 else ""}'
    print(f'Posting {name} ({what}) to: {", ".join(platforms)}')

    errors = []
    image_urls = None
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
            if video:
                if p == 'facebook':
                    vid_id = fb_video(video, caps[p])
                    entry['facebook'] = vid_id
                    image_urls = [fb_video_url(vid_id)]
                elif p == 'instagram':
                    url = (image_urls or entry.get('image_urls') or [None])[0]
                    if not url and ready['facebook']:
                        url = fb_video_url(fb_video_hidden(video))
                    if not url:
                        repo = os.environ.get('GITHUB_REPOSITORY', 'unravelingtherift/collect-bound-data')
                        url = f'https://raw.githubusercontent.com/{repo}/main/social/queue/{os.path.basename(video)}'
                    entry['instagram'] = ig_reel(url, caps[p])
                elif p == 'x':
                    entry['x'] = x_video(video, caps[p])
            elif p == 'facebook':
                post_id, photo_ids = post_facebook(imgs, caps[p])
                entry['facebook'] = post_id
                image_urls = [facebook_image_url(i) for i in photo_ids]
            elif p == 'instagram':
                urls = image_urls or entry.get('image_urls')
                if not urls and ready['facebook']:
                    # Upload hidden copies to the Page just to give Instagram links to the pictures.
                    urls = [facebook_image_url(fb_upload(i, False)['id']) for i in imgs]
                if not urls:
                    repo = os.environ.get('GITHUB_REPOSITORY', 'unravelingtherift/collect-bound-data')
                    urls = [f'https://raw.githubusercontent.com/{repo}/main/social/queue/{os.path.basename(i)}' for i in imgs]
                entry['instagram'] = post_instagram(urls, caps[p])
            elif p == 'x':
                entry['x'] = post_x(imgs, caps[p])
            print(f'{p}: posted')
        except Exception as e:
            fails = entry.setdefault('fails', {})
            fails[p] = fails.get(p, 0) + 1
            if fails[p] >= 3:
                # Give up on this platform for this post so the queue keeps moving.
                entry[p] = 'failed'
            errors.append(f'{p}: {e}')
            print(f'{p}: FAILED (try {fails[p]} of 3): {e}')
        if image_urls:
            entry['image_urls'] = image_urls

    if DRY:
        if errors:
            sys.exit(1)
        return
    entry['done'] = all(entry.get(p) for p in platforms)
    if entry['done']:
        entry.pop('image_urls', None)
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
