"""Drafts the weekly subscriber newsletter. Run by .github/workflows/newsletter-draft.yml.

1. If a "Newsletter:" pull request is already open, it emails Jessica a reminder and stops.
2. Collects the pull requests merged into main since the newest file in newsletter/.
3. Asks Claude (Anthropic API) to write the email in Jessica's voice (rules in tools/newsletter_prompt.md).
4. Writes newsletter/YYYY-MM-DD-<slug>.md and tells the workflow to open the pull request.
   If nothing visitors would notice changed, it emails Jessica one line instead.

Repository secrets: ANTHROPIC_API_KEY, RESEND_API_KEY, REPORT_EMAIL.
Optional repository variable: NEWSLETTER_MODEL (default claude-opus-5-5).
"""
import datetime as dt, glob, json, os, re, subprocess, sys, urllib.error, urllib.request

REPO = os.environ.get('GITHUB_REPOSITORY', 'unravelingtherift/collect-bound-data')
GH_TOKEN = os.environ.get('GH_TOKEN', '')
ANTHROPIC_KEY = os.environ.get('ANTHROPIC_API_KEY', '').strip()
MODEL = os.environ.get('NEWSLETTER_MODEL', '').strip() or 'claude-opus-5-5'
RESEND_KEY = os.environ.get('RESEND_API_KEY', '').strip()
REPORT = os.environ.get('REPORT_EMAIL', '').strip() or 'customerservice@unravelingtherift.com'
OUT = os.environ.get('GITHUB_OUTPUT', '/dev/null')
PULLS = f'https://github.com/{REPO}/pulls'


def output(**kv):
    with open(OUT, 'a') as f:
        for k, v in kv.items():
            f.write(f'{k}={v}\n')


def http(url, payload=None, headers=None, method=None):
    req = urllib.request.Request(url, method=method or ('POST' if payload is not None else 'GET'),
                                 data=json.dumps(payload).encode() if payload is not None else None,
                                 headers={'Content-Type': 'application/json',
                                          'User-Agent': 'collection-bound-newsletter', **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{url.split("?")[0]} returned HTTP {e.code}: '
                           f'{e.read().decode(errors="replace")[:300]}') from None


def github(path):
    return http(f'https://api.github.com/repos/{REPO}/{path}',
                headers={'Authorization': f'Bearer {GH_TOKEN}', 'Accept': 'application/vnd.github+json'})


def email(subject, text):
    print(f'Email to {REPORT}: {subject}\n{text}')
    if not RESEND_KEY:
        print('::warning title=No email sent::RESEND_API_KEY is not set.')
        return
    http('https://api.resend.com/emails', {
        'from': 'Unraveling the Rift <updates@unravelingtherift.com>', 'to': [REPORT],
        'subject': subject, 'text': text}, headers={'Authorization': f'Bearer {RESEND_KEY}'})


def newsletter_files():
    return sorted(f for f in glob.glob('newsletter/*.md')
                  if not os.path.basename(f).startswith(('_', 'README')))


def last_sent():
    """Date (UTC) of the newest newsletter file on main, from git history."""
    best = None
    for f in newsletter_files():
        ts = subprocess.run(['git', 'log', '-1', '--format=%cI', '--', f],
                            capture_output=True, text=True).stdout.strip()
        if ts:
            t = dt.datetime.fromisoformat(ts).astimezone(dt.timezone.utc)
            best = max(best, t) if best else t
    return best or dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)


def merged_since(since):
    prs, page = [], 1
    while page <= 10:
        batch = github(f'pulls?state=closed&base=main&sort=updated&direction=desc&per_page=100&page={page}')
        if not batch:
            break
        for p in batch:
            if p.get('merged_at') and dt.datetime.fromisoformat(p['merged_at'].replace('Z', '+00:00')) > since \
                    and not p['title'].startswith('Newsletter:'):
                prs.append(p)
        oldest = dt.datetime.fromisoformat(batch[-1]['updated_at'].replace('Z', '+00:00'))
        if oldest < since:
            break
        page += 1
    prs.sort(key=lambda p: p['merged_at'])
    return prs


def handbook_anchors():
    try:
        page = open('handbook/riftbound-starter-handbook.html', encoding='utf-8').read()
        return ', '.join('#' + a for a in re.findall(r'<section id="([a-z0-9-]+)"', page))
    except OSError:
        return '#path, #errata'


def ask_claude(system, user):
    res = http('https://api.anthropic.com/v1/messages',
               {'model': MODEL, 'max_tokens': 6000, 'system': system,
                'messages': [{'role': 'user', 'content': user}]},
               headers={'x-api-key': ANTHROPIC_KEY, 'anthropic-version': '2023-06-01'})
    text = ''.join(b.get('text', '') for b in res.get('content', []))
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        raise RuntimeError(f'Claude did not answer with JSON: {text[:300]}')
    return json.loads(m.group(0))


def problems(d):
    out = []
    if len(d.get('subject', '')) >= 50: out.append('subject must be under 50 characters')
    if len(d.get('preview', '')) >= 90: out.append('preview must be under 90 characters')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+){0,6}', d.get('slug', '')): out.append('slug must be lowercase words joined by hyphens')
    if not d.get('body', '').strip(): out.append('body is empty')
    if re.search(r'^\s*-\s+\*\*', d.get('body', ''), re.M): out.append('a bullet starts with bold text; never start a bullet with bold')
    return out


def main():
    today = dt.datetime.now(dt.timezone.utc).astimezone(dt.timezone(dt.timedelta(hours=-8))).date()

    waiting = [p for p in github('pulls?state=open&per_page=100') if p['title'].startswith('Newsletter:')]
    if waiting:
        p = waiting[0]
        email('Newsletter still waiting for you',
              f'Last week\'s newsletter is still waiting for you, so no new draft this week.\n\n'
              f'{p["title"]}\n{p["html_url"]}\n\nMerge it to send it to subscribers, or close it to cancel.')
        return output(result='waiting')

    since = last_sent()
    prs = merged_since(since)
    print(f'Last newsletter: {since:%Y-%m-%d %H:%M} UTC. {len(prs)} pull requests merged since.')
    if not prs:
        email('Nothing to announce this week', 'Nothing visible to visitors changed since the last newsletter, so no draft this week.')
        return output(result='nothing')

    if not ANTHROPIC_KEY:
        raise RuntimeError('The ANTHROPIC_API_KEY repository secret is not set, so the email could not be written.')

    previous = ''.join(f'\n--- {f} ---\n' + open(f, encoding='utf-8').read() for f in newsletter_files()[-2:])
    changes = ''.join(f'\n=== PR #{p["number"]} (merged {p["merged_at"][:10]}): {p["title"]}\n'
                      f'{(p.get("body") or "")[:3500]}\n' for p in prs)
    system = open('tools/newsletter_prompt.md', encoding='utf-8').read().replace('{anchors}', handbook_anchors())
    user = (f'The email goes out on {today:%A, %B %-d, %Y}.\n\nPREVIOUS EMAILS (already sent; '
            f'don\'t repeat their news, vary the greeting):{previous}\n\nPULL REQUESTS MERGED SINCE THE LAST EMAIL:{changes}')

    draft = ask_claude(system, user)
    if draft.get('announce') and problems(draft):
        draft = ask_claude(system, user + '\n\nYour last answer had these problems, fix them: '
                           + '; '.join(problems(draft)) + '\n\nYour last answer:\n' + json.dumps(draft))
    if not draft.get('announce'):
        email('Nothing to announce this week',
              'Nothing visible to visitors changed since the last newsletter, so no draft this week.\n\n'
              + draft.get('left_out', ''))
        return output(result='nothing')
    if problems(draft):
        raise RuntimeError('The draft still had problems: ' + '; '.join(problems(draft)))

    path = f'newsletter/{today:%Y-%m-%d}-{draft["slug"]}.md'
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f'subject: {draft["subject"]}\npreview: {draft["preview"]}\ntopic: New Features\n---\n'
                f'{draft["body"].strip()}\n')
    numbers = ', '.join(f'#{p["number"]}' for p in prs)
    with open('/tmp/newsletter-pr-body.md', 'w', encoding='utf-8') as f:
        f.write(f'**Subject:** {draft["subject"]}\n**Topic:** New Features\n\n'
                'Merging this sends the email to all Collection-Bound Updates subscribers. Close it to cancel.\n\n'
                f'Covers pull requests merged since the last newsletter ({numbers}).\n\n'
                f'Left out: {draft.get("left_out", "")}\n\n_Written automatically by the weekly Newsletter draft workflow._\n')
    output(result='draft', file=path, subject=draft['subject'].replace('\n', ' '),
           left_out=draft.get('left_out', '').replace('\n', ' '))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f'::error title=Newsletter draft failed::{e}')
        output(result='failed')
        try:
            email('Newsletter draft failed this week',
                  f'The weekly newsletter draft could not be written.\n\nWhat went wrong: {e}\n\n'
                  f'Details: https://github.com/{REPO}/actions/workflows/newsletter-draft.yml')
        except Exception as e2:
            print(f'::error title=Could not email Jessica::{e2}')
        sys.exit(1)
