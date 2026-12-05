# Unraveling the Rift homepage

The live homepage on unravelingtherift.com loads from this folder, the same way the Starter Handbook and Play Simulator do.

| File | What it is |
| --- | --- |
| `unraveling-homepage.html` | The homepage itself. Edit this to change the live page. Anything about memberships, VIP or plans sits between `<!--M:START-->` and `<!--M:END-->` so it can be left out of the review copy. |
| `unraveling-homepage-preview.html` | The review copy (no membership content) for Riot / TCGplayer. **Don't edit it by hand**: it is made from the live file with `python3 homepage/tools/build_preview.py`. |
| `squarespace-loader.html` | The small snippet pasted into the Home page's Page Settings → Advanced → Page Header Code Injection. It fetches the homepage from here, so it never needs to change. |
| `squarespace-loader-preview.html` | The same snippet for the hidden "Home (Preview)" review page. |
| `images/` | The pictures used on the page (hero art, the four card screenshots, the Legend Finder picture, the holiday banner). |
| `tools/build_preview.py` | Makes the review copy from the live file; `--check` fails if the review copy is out of date. |

## How updates go live

1. Edit `unraveling-homepage.html` on a branch, run `python3 homepage/tools/build_preview.py`, and open a pull request.
2. Open the preview link to see the change on the real page: add `?preview=BRANCH-NAME` to the homepage address (a gold bar at the bottom marks it as a preview).
3. Merge to publish. A merged change shows on the live page within a few minutes, after the "Refresh homepage on CDN" workflow clears the CDN copy. Browsers also keep their own copy so return visits open instantly.

## If the live page doesn't show a merged change

Go to **Actions → Refresh homepage on CDN → Run workflow**, then reload the page.

## Holiday popup

The holiday sale popup is inside the homepage file. It appears 10 seconds after the page loads, can be closed (and stays closed for 3 days), and removes itself after the sale end date in its `data-ends` attribute (Dec 26, 2026, 11:59 PM Pacific).
