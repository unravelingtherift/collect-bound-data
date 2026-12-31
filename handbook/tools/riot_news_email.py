#!/usr/bin/env python3
"""Email the new Riot posts found by riot_news_watch.py (used by the weekly handbook
workflow when the AI step can't run). Sends through Resend to REPORT_EMAIL. Exits with
an error if it can't send, so the workflow run turns red and GitHub notifies the owner."""
import html, json, os, sys, urllib.request

d = json.load(open('handbook/.new-riot-posts.json', encoding='utf-8'))
reason = os.environ.get('REASON', '')
run = os.environ.get('RUN_URL', '')
items = []
for s in d['new_posts']:
    tag = ' <b>(regional only)</b>' if s['regional_only'] else ''
    langs = '<br>'.join(f'&nbsp;&nbsp;{loc}: <a href="{html.escape(v["url"])}">{html.escape(v["title"])}</a>'
                        for loc, v in s['versions'].items())
    items.append(f'<li>{s["published"]}{tag}<br>{langs}</li>')
body = (f'<p>{html.escape(reason)}</p><p>New Riot posts since {d["checked_through"]} '
        f'(checked {d["checked_at"]}):</p><ul>{"".join(items)}</ul>'
        f'<p>Send these to Claude in chat to update the handbook, or add an Anthropic key so it '
        f'happens automatically. <a href="{run}">Run log</a></p>')
print(reason)
for s in d['new_posts']:
    print(' ', s['published'], s['url'])
with open(os.environ.get('GITHUB_STEP_SUMMARY', os.devnull), 'a') as f:
    f.write(f'## New Riot posts not handled automatically\n{reason}\n\n' +
            '\n'.join(f"- {s['published']} {s['url']}" for s in d['new_posts']) + '\n')

key, to = os.environ.get('RESEND_API_KEY'), os.environ.get('REPORT_EMAIL')
if not (key and to):
    print('::error title=Riot posts need review::RESEND_API_KEY or REPORT_EMAIL is not set, so no email was sent. See the run summary for the posts.')
    sys.exit(1)
req = urllib.request.Request('https://api.resend.com/emails', method='POST',
    data=json.dumps({'from': 'Collection-Bound <updates@unravelingtherift.com>', 'to': [to],
                     'subject': f'{len(d["new_posts"])} new Riot post(s) to review for the Starter Handbook',
                     'html': body}).encode(),
    headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json',
             'User-Agent': 'collect-bound-data'})
try:
    urllib.request.urlopen(req, timeout=30).read()
except Exception as e:
    print(f'::error title=Email failed::{e}')
    sys.exit(1)
print('Emailed', to)
