"""Turns a newsletter file (newsletter/*.md) into an email and sends it with Resend.
Run by .github/workflows/newsletter.yml.

  python3 tools/newsletter.py test newsletter/2026-11-23-poro-tab.md
      -> sends a [TEST] copy to REPORT_EMAIL only (used on pull requests)
  python3 tools/newsletter.py send newsletter/2026-11-23-poro-tab.md
      -> sends the real newsletter to the Collection-Bound Updates segment
         (used when the pull request is merged)

Repository secrets it uses:
  RESEND_API_KEY     a FULL ACCESS key from the Resend account that owns
                     unravelingtherift.com (sending-only keys can't make broadcasts)
  REPORT_EMAIL       where test copies go (falls back to customerservice@)
  RESEND_SEGMENT_ID  optional; defaults to the Collection-Bound Updates segment

File format (see newsletter/_example.md):
  subject: ...
  preview: ...
  topic: New Features        (must match a topic name in Resend's Topics tab)
  ---
  Email body. Blank lines between paragraphs, "- " for bullets,
  **bold**, [link text](https://...). Bare https:// links become links.
"""
import html, json, os, re, sys, urllib.error, urllib.parse, urllib.request

FROM = 'Unraveling the Rift <updates@unravelingtherift.com>'
REPLY_TO = 'customerservice@unravelingtherift.com'
DEFAULT_SEGMENT = 'fd3d9bab-9f85-427a-8a00-eae69eb2f1b9'  # Collection-Bound Updates
ADDRESS = 'Unraveling the Rift · 600 1st Ave Ste 102 PMB 1142, Seattle, WA 98104'
NOTE = ("You're getting this because you signed up for Collection-Bound update emails on "
        "unravelingtherift.com. Updates only: no tracking, no ads.")
RIOT = ("Unraveling the Rift is a fan site and isn't endorsed by Riot Games. Riftbound and "
        "League of Legends are trademarks of Riot Games, Inc.")
UNSUB = '{{{RESEND_UNSUBSCRIBE_URL}}}'

KEY = os.environ.get('RESEND_API_KEY', '').strip()
REPORT = os.environ.get('REPORT_EMAIL', '').strip() or 'customerservice@unravelingtherift.com'
SEGMENT = os.environ.get('RESEND_SEGMENT_ID', '').strip() or DEFAULT_SEGMENT


def fail(title, msg):
    print(f'::error title={title}::{msg}')
    sys.exit(1)


def parse(path):
    raw = open(path, encoding='utf-8').read().replace('\r\n', '\n')
    if '\n---\n' not in raw:
        fail('Newsletter file format', f'{path} needs subject/preview/topic lines, then a line with ---, then the body.')
    head, body = raw.split('\n---\n', 1)
    meta = {}
    for line in head.split('\n'):
        if ':' in line:
            k, v = line.split(':', 1)
            meta[k.strip().lower()] = v.strip()
    for k in ('subject', 'topic'):
        if not meta.get(k):
            fail('Newsletter file format', f'{path} is missing a "{k}:" line.')
    # Sign-off rule: emails are signed "Unraveling the Rift" only, never a
    # personal name (Dec 2026).
    if re.search(r'^\s*Jessica\b', body, re.M | re.I):
        fail('Sign-off', f'{path}: sign emails "Unraveling the Rift" only, with no personal name. '
             'Remove the "Jessica" line.')
    return meta, body.strip()


def inline(text):
    """Escape, then turn **bold**, [text](url) and bare links into HTML."""
    out, pos = [], 0
    pattern = re.compile(r'\[([^\]]+)\]\((https?://[^\s)]+)\)|(https?://[^\s<]+[^\s<.,!?)])|\*\*(.+?)\*\*')
    for m in pattern.finditer(text):
        out.append(html.escape(text[pos:m.start()]))
        a = f"style='color:{LINK}'"
        if m.group(1):
            out.append(f"<a href='{html.escape(m.group(2))}' {a}>{html.escape(m.group(1))}</a>")
        elif m.group(3):
            out.append(f"<a href='{html.escape(m.group(3))}' {a}>{html.escape(m.group(3))}</a>")
        else:
            out.append(f"<strong style='color:{TEXT}'>{html.escape(m.group(4))}</strong>")
        pos = m.end()
    out.append(html.escape(text[pos:]))
    return ''.join(out)


# Readability rule: every email is a white card with dark text, and every text
# element sets its own color. Phone mail apps in dark mode paint a dark
# background behind emails that don't set one, which left our dark text
# unreadable (Dec 2026). Keep BG and TEXT set on the body, the table, the card
# and each p/li/strong, and keep the "light only" color-scheme tags.
BG, TEXT, MUTED, LINK = '#ffffff', '#1f1f1f', '#666666', '#6a3fc4'

# Logos (newsletter/images). The header banner has its dark background baked
# into the picture, so it looks the same in light and dark mode. Pictures are
# served by jsDelivr from this repo: test copies use the pull request's branch,
# real sends use main.
IMG_REF = os.environ.get('IMG_REF', '').strip() or 'main'
IMG_BASE = f'https://cdn.jsdelivr.net/gh/unravelingtherift/collect-bound-data@{IMG_REF}/newsletter/images/'
SITE = 'https://unravelingtherift.com'
TRACKER = 'https://unravelingtherift.com/collection-bound/tracker'
# A heading line that is exactly "**Collection-Bound**" becomes the logo.
CB_HEADING = re.compile(r'^\*\*\s*Collection-Bound\s*\*\*$', re.I)


def to_html(meta, body):
    p = f"style='margin:0 0 14px;line-height:1.55;color:{TEXT}'"
    blocks = []
    for block in re.split(r'\n\s*\n', body):
        lines = [l.rstrip() for l in block.split('\n') if l.strip()]
        # Split the block into runs of bullet lines and plain lines, so a
        # heading line like "What's new:" can sit right above its bullets.
        runs = []
        for l in lines:
            is_bullet = bool(re.match(r'\s*[-•*]\s+', l))
            if runs and runs[-1][0] == is_bullet:
                runs[-1][1].append(l)
            else:
                runs.append((is_bullet, [l]))
        for is_bullet, group in runs:
            if is_bullet:
                items = ''.join(f"<li style='margin:0 0 6px;color:{TEXT}'>{inline(re.sub(r'^\s*[-•*]\s+', '', l))}</li>" for l in group)
                blocks.append(f"<ul style='margin:0 0 14px;padding-left:22px;line-height:1.5;color:{TEXT}'>{items}</ul>")
            else:
                if CB_HEADING.match(group[0].strip()):
                    blocks.append(f"<p style='margin:22px 0 12px;color:{TEXT}'><a href='{TRACKER}' style='color:{TEXT}'>"
                                  f"<img src='{IMG_BASE}collection-bound.jpg' width='260' alt='Collection-Bound' "
                                  f"style='display:block;width:260px;max-width:100%;height:auto;border:0'></a></p>")
                    group = group[1:]
                    if not group:
                        continue
                blocks.append(f"<p {p}>{'<br>'.join(inline(l) for l in group)}</p>")
    preview = meta.get('preview', '')
    preheader = (f"<div style='display:none;max-height:0;overflow:hidden;opacity:0'>{html.escape(preview)}"
                 + '&#847;&zwnj;&nbsp;' * 40 + '</div>') if preview else ''
    foot = f"style='margin:0 0 8px;color:{MUTED};font-size:12px;line-height:1.5'"
    footer = (f"<hr style='border:none;border-top:1px solid #dddddd;margin:22px 0 14px'>"
              f"<p {foot}>{html.escape(NOTE)}</p>"
              f"<p {foot}>{html.escape(ADDRESS)}</p>"
              f"<p {foot}><a href='{UNSUB}' style='color:{MUTED}'>Unsubscribe</a></p>"
              f"<p {foot}>{html.escape(RIOT)}</p>")
    header = (f"<a href='{SITE}' style='color:{TEXT}'><img src='{IMG_BASE}email-header.png' width='600' "
              f"alt='Unraveling the Rift' style='display:block;width:100%;max-width:600px;height:auto;border:0'></a>")
    card = (f"{header}<div style='font-family:Arial,Helvetica,sans-serif;color:{TEXT};background-color:{BG};"
            f"font-size:15px;padding:20px'>{''.join(blocks)}{footer}</div>")
    return ("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<meta name='color-scheme' content='light only'>"
            "<meta name='supported-color-schemes' content='light only'>"
            f"<style>:root{{color-scheme:light only}} body{{margin:0;padding:0;background:{BG};color:{TEXT}}}</style>"
            f"</head><body style='margin:0;padding:0;background-color:{BG};color:{TEXT}' bgcolor='{BG}'>"
            f"{preheader}"
            f"<table role='presentation' width='100%' cellpadding='0' cellspacing='0' border='0' bgcolor='{BG}' "
            f"style='background-color:{BG}'><tr><td align='center' style='padding:8px'>"
            f"<table role='presentation' width='100%' cellpadding='0' cellspacing='0' border='0' bgcolor='{BG}' "
            f"style='max-width:600px;background-color:{BG}'><tr><td style='color:{TEXT}'>{card}</td></tr></table>"
            "</td></tr></table></body></html>")


def check_readable(page):
    """Stops the send if the email could turn unreadable in dark mode."""
    missing = [tag for tag, attrs in re.findall(r'<(p|li|strong|ul|a)(\s[^>]*)?>', page) if 'color' not in (attrs or '')]
    if missing or f"background-color:{BG}" not in page or 'light only' not in page:
        fail('Email not dark-mode safe', 'Every email needs the white background, dark text on every '
             f'paragraph/bullet/bold/link, and the light-only color tags (missing color on: {sorted(set(missing))}).')


def to_text(body):
    clean = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', r'\1 (\2)', body).replace('**', '')
    return f"{clean}\n\n---\n{NOTE}\n{ADDRESS}\nUnsubscribe: {UNSUB}\n\n{RIOT}\n"


def resend(method, path, payload=None):
    req = urllib.request.Request(
        'https://api.resend.com' + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json',
                 'User-Agent': 'collection-bound-newsletter'})
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors='replace')[:400].replace('\n', ' ')
        hint = ''
        if 'not verified' in detail:
            hint = (' This key belongs to a Resend account where unravelingtherift.com is not set up. '
                    'Log in to Resend as customerservice@unravelingtherift.com, make a Full access key there, '
                    'and put it in the RESEND_API_KEY repository secret.')
        elif e.code in (401, 403):
            hint = ' The RESEND_API_KEY secret may be a sending-only key; newsletters need a Full access key.'
        fail('Resend refused the request', f'HTTP {e.code}: {detail}{hint}')
    except Exception as e:
        fail('Could not reach Resend', f'{type(e).__name__}: {e}')


def topic_id(name):
    after = ''
    while True:
        res = resend('GET', '/topics?limit=100' + (f'&after={urllib.parse.quote(after)}' if after else ''))
        data = res.get('data') or []
        for t in data:
            if (t.get('name') or '').strip().lower() == name.lower():
                return t['id']
        if not res.get('has_more') or not data:
            break
        after = data[-1]['id']
    fail('Topic not found', f'No Resend topic called "{name}". Check the Topics tab in Resend.')


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('test', 'send'):
        fail('Usage', 'newsletter.py test|send FILE...')
    mode, files = sys.argv[1], sys.argv[2:]
    for path in files:
        meta, body = parse(path)
        page, text = to_html(meta, body), to_text(body)
        check_readable(page)
        print(f'--- {path}\nSubject: {meta["subject"]}\nPreview: {meta.get("preview", "")}\nTopic: {meta["topic"]}\n\n{text}')
        if not KEY:
            print('::warning title=Nothing sent::The RESEND_API_KEY repository secret is not set.')
            continue
        if mode == 'test':
            res = resend('POST', '/emails', {
                'from': FROM, 'to': [REPORT], 'reply_to': REPLY_TO,
                'subject': f'[TEST] {meta["subject"]}',
                'html': page.replace(UNSUB, 'https://unravelingtherift.com'),
                'text': text.replace(UNSUB, '(unsubscribe link goes here)')})
            print(f'::notice title=Test email sent::"{meta["subject"]}" sent to {REPORT} ({res.get("id", "")}).')
        else:
            res = resend('POST', '/broadcasts', {
                'segment_id': SEGMENT, 'topic_id': topic_id(meta['topic']),
                'from': FROM, 'reply_to': REPLY_TO, 'subject': meta['subject'],
                'name': os.path.basename(path)[:-3], 'html': page, 'text': text, 'send': True})
            print(f'::notice title=Newsletter sent::"{meta["subject"]}" sent to Collection-Bound Updates '
                  f'({meta["topic"]}). Broadcast {res.get("id", "")}.')


if __name__ == '__main__':
    main()
