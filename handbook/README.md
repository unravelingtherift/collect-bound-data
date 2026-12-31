# Riftbound Starter Handbook

The live Starter Handbook on unravelingtherift.com loads from this folder.

| File | What it is |
| --- | --- |
| `riftbound-starter-handbook.html` | The handbook itself. Edit this to change the live page. |
| `squarespace-loader.html` | The small snippet pasted into the Starter Handbook's Page Settings → Advanced → Page Header Code Injection in Squarespace. It fetches the handbook from here, so it never needs to change. |
| `riot-posts-reviewed.json` | Riot news posts already reviewed for the handbook, so the weekly update doesn't repeat them. |
| `data/riot-top-decks.json` | Decklists from official Riftbound events: every list Riot published in its "Top Decks" / "Best-of" posts, plus Top 8 lists from official events Riot doesn't post (China National Open, Showdown Series) transcribed by Runes & Rift. Runes & Rift's own community events are never included. The Legend Finder is built from it. |
| `data/china-results.json` | Official China event results (from 符文战场 graphics the owner sends as screenshots), used by the Legend Finder. |
| `data/china-weekly.json` | China's weekly Best-of-1 meta reports (top decks from official store events and City Challenges) and store-event winners, from the official China posts the owner sends as screenshots. Shown in the Legend Finder separately; it doesn't change the "right now" ranking. |
| `tools/riot_top_decks.py` | Checks Riot's Organized Play and Announcements news for new "Top Decks" / "Best-of" posts, reads every decklist straight from Riot's page into `data/riot-top-decks.json`, and notices ban-list changes: `python3 handbook/tools/riot_top_decks.py` (`--dry-run` to only report). |
| `tools/smoke_test.mjs` | Opens the handbook in a browser at desktop and phone width, tries the Legend Finder quiz and ban tab, and fails on any page error. |
| `tools/build_legend_finder.py` | Rebuilds the Legend Finder table inside the handbook from the two data files, the card files and the handbook's ban list: `python3 handbook/tools/build_legend_finder.py` |
| `tools/validate.mjs` | Safety check run before any update is proposed: `node handbook/tools/validate.mjs` |
| `tools/riot_news_watch.py` | Lists Riot news posts (English, Chinese, Taiwanese, French, Korean) not yet in `riot-posts-reviewed.json`. Free, no AI. |
| `tools/weekly-update-prompt.md` | The instructions Claude follows in the weekly GitHub workflow. |
| `tools/riot_news_email.py` | Emails the new posts when the AI step can't run. |

## How updates go live

1. Every Wednesday the **Weekly handbook update** GitHub workflow (`.github/workflows/handbook-weekly.yml`) checks Riot's news on playriftbound.com. It runs on GitHub, so it doesn't depend on Claude chat credits. If there are new posts, Claude (using the `ANTHROPIC_API_KEY` repository secret) reads them, edits the handbook if needed, and the workflow opens a pull request with a plain-English summary and a preview link. With no key, or if the AI step fails, it emails the list of new posts to `REPORT_EMAIL` instead. You can also run it any time from **Actions → Weekly handbook update → Run workflow**.
2. Open the preview link to see the change on the real page (a gold bar at the bottom marks it as a preview).
3. Merge the pull request to publish, or close it to discard. A merged change shows on the live page within a few minutes, after the "Refresh handbook on CDN" workflow clears the CDN copy. Each browser also keeps its own copy of the handbook so return visits open instantly; if the fresh copy is slow to arrive, that visitor sees the update on their next visit.

## Previewing any branch

Add `?preview=BRANCH-NAME` to the Starter Handbook address, for example
`https://unravelingtherift.squarespace.com/starter-handbook?preview=handbook-update-2026-10-19`.

## If the live page doesn't show a merged change

Go to **Actions → Refresh handbook on CDN → Run workflow**, then reload the page.

## Legend Finder

The "Find your Legend" section (quiz and ban helper) is built only from Riot data:

- **Playstyle bars** compare each Legend's Riot-posted lists: average card cost, share of cheap cards, units vs. spells, and Reaction cards.
- **"Right now"** uses Riot's 4 most recent posted events (Top 8s and wins).
- **Ban impact** lists banned cards that the Legend's most recent Riot lists still played. **Suggested swaps** are cards that fill the same slot (same card type, cost within 1, legal in the Legend's domains) in other Riot-posted lists. They're labelled on the page as suggestions, not guaranteed winners.
- **Prices** on suggested swaps are the free English TCGplayer price from the tracker's price function. Card names link to the card in Collection-Bound (`#card=SET-NUMBER`), and each Legend links to Riot's latest list in the tracker's Decks tab (`#deck=`).

When Riot posts a new Top Decks article or the ban list changes, add the decks to `data/riot-top-decks.json`, run the build script, then `node handbook/tools/validate.mjs`. The **Legend Finder refresh** GitHub Action (`.github/workflows/legend-finder-refresh.yml`) does this twice a day with no AI and no credits: it opens or updates a `legend-data-` pull request and emails the owner, or emails if the check fails. Decks it can't be sure about (a Legend Riot didn't name, a card name with a typo) are listed with ⚠️ in the pull request.

## Layout lock (keep on every update)

The owner asked for these to stay the same no matter what else changes:

- On computers (1024px and wider) the handbook shows at **80% size**, like browser zoom at 80%. This is the `zoom:.8` rule on `#rift-handbook-root`. Don't set a font-size on `html`, because that also resizes the Squarespace header.
- Section intro paragraphs span the **full page width** (`.section-head{max-width:none}`).
- Section spacing stays at **76px top / 68px bottom**, which keeps the gap under the site header.

`tools/validate.mjs` checks all three, and the **Handbook check** workflow runs it on every pull request that touches the handbook. A change that breaks the layout shows a red check.
