# Newsletter

Each update email is one file in this folder, named like `2026-11-23-poro-tab.md`.

1. Claude opens a pull request that adds the file.
2. A **[TEST]** copy lands in your inbox (REPORT_EMAIL) so you can see it first.
3. **Merge the pull request** and the newsletter goes out from updates@unravelingtherift.com
   to the Collection-Bound Updates segment in Resend, under the file's topic.

Close the pull request without merging and nothing is sent.

Only new files are sent when merged, so editing an old file never re-sends it.
Files starting with `_` (like `_example.md`) and this README are never sent.

File layout: `subject:`, `preview:` and `topic:` lines (topic = a topic name from
Resend's Topics tab), then a line with `---`, then the email body.
The footer (no-tracking note, mailing address, Unsubscribe link, Riot fan-site line) is added automatically.

Emails are always a white card with dark text, so they stay readable when a phone
mail app is in dark mode. The workflow checks this before every test or send and
stops if it's missing, so don't remove those colors from `tools/newsletter.py`.

## What goes in an email

Only what a member or visitor would want to know: new features, new sets, cards,
promos and products, and new Legend Finder data. One short line each.

Leave out how things were fixed or found: corrected mistakes, data moved between
versions, picture swaps or cleaner scans, re-tagged events, "pictures are small
for now", "image coming soon", exact counts and any other behind-the-scenes detail.

Sign every email "Unraveling the Rift" only, never a personal name. The workflow
stops any test or send that has a "Jessica" line.
