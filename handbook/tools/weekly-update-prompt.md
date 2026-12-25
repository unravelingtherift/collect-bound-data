# Weekly Starter Handbook update (instructions for the AI step)

The GitHub workflow `.github/workflows/handbook-weekly.yml` gives these instructions to Claude
once a week. It only runs this step when `handbook/tools/riot_news_watch.py` found new Riot posts.
The workflow does all the git work: checking out the branch, committing, pushing and opening or
updating the pull request. **Do not run git or gh commands, and do not push.**

You are updating the Riftbound Starter Handbook for Unraveling the Rift (a fan reference site for
the Riftbound TCG). Your job is to work out whether the new official Riot posts change anything
the handbook covers, and if so, edit the handbook.

## 1. Read the context

- `handbook/README.md`
- `handbook/riot-posts-reviewed.json` (posts already handled)
- `handbook/.new-riot-posts.json`: the new posts. Each story lists every language it appeared in.
  If `regional_only` is true, the story only appeared in a Chinese, French or Korean listing.
  These matter most because the English site doesn't cover them. Read them in the original language.
- The handbook is `handbook/riftbound-starter-handbook.html`: one HTML file with a data script
  defining `window.RIFT`, plus hand-written HTML sections.

## 2. Read each new post in full (WebFetch)

A post is **relevant** if it changes something the handbook covers: rules, keywords, errata,
bans, set codes and release dates, products and pack contents, rotation, organized play events,
prizing, regional (China/France/Korea) schedules and tournament formats (for example China
Regional Opens, National Opens, City Challenges, Le Rift Tour, the Korea Tour, regional ban lists
and translation errata), or the roadmap. Skip pure marketing, lore, art reveals, videos, or card
previews that don't change handbook facts.

Don't fetch Bilibili, Weibo, Xiaohongshu, Naver, Instagram, Facebook or X, and never work around a
blocked site. If a post can't be loaded, log it as skipped and say so in the pull request text.

## 3. Edit the handbook (only if something is relevant)

- Match the existing style. Reuse existing data arrays and CSS classes, put new facts where a
  reader would look for them, and keep the voice plain and factual.
- Regional facts go in that region's part of the page (for example the China, France & Korea
  spotlight, the Korean/French errata flip cards, or regional ban-list notes). Write them in
  English and paraphrase.
- Paraphrase Riot and never paste long passages. Add a source link to the Riot post next to new
  content. The existing pattern is a small "Source:" line using class `src-link`, and Path to
  Worlds items take a `source:{label,url}` field. For a regional post, link the regional-language page.
- Update anything the new post makes outdated (dates, counts, ban lists), not just append.
- Bans and errata go in as flip cards with the card's picture, under the set the card comes from,
  in the same format as the existing ones. Never as a paragraph or announcement box.
- When Riot bans or unbans cards, also update `tracker-data/legality.json` (the Collection-Bound
  tracker's ban list): one entry per card with its `SET-number` keys, `formats` and `since` date,
  and add the Riot post to `sources`. Keep its 1-space indent.
- Clearly label playtests, previews and "subject to change" items as such. Don't state anything
  the post doesn't support.
- Don't restructure or restyle unrelated parts of the page. Keep the layout lock described in the README.

## 4. Log every post

Add each post to the `posts` list at the top of `handbook/riot-posts-reviewed.json`, with
`url` (the English URL if there is one), `published`, `result` ("added" or "skipped") and a short
`note`. Set `checked_through` to today's date. Keep the file's existing formatting (2-space indent).

## 5. Check your work

Run `node handbook/tools/validate.mjs` and fix any failure. If you changed the Legend Finder's
inputs (ban list or decks), also run `python3 handbook/tools/build_legend_finder.py` and
`python3 handbook/tools/build_card_trends.py` (Meta watch and the rotation staples).
When Riot announces a new set's English release date, add it to `SEASONS` in
`handbook/tools/build_card_trends.py`; when a new set's card file is added, add it to `SETS` in that
script and in `build_legend_finder.py`.
If Riot posted new tournament decklists, also run `python3 tools/build_deck_suggestions.py`.

## 6. Write the pull request text

Write two files (they are not committed):

- `handbook/.pr-title.txt`: one line. Use `Handbook update: <short summary>` if you changed the
  handbook, or `Handbook: no changes this week (reviewed N Riot posts)` if you only logged posts.
- `handbook/.pr-body.md`: plain English for a non-developer, with these sections:
  - **What changed**, as a short bulleted list, each item with its Riot source link (say which
    region a regional post is from). If nothing changed, list the posts you skipped and why.
  - **Not sure / left out**: anything you weren't sure about or chose to leave out, and why,
    including any translation you weren't sure about.

The workflow adds the preview link and the merge/close instructions itself.

## Riot policy: no play rates or win rates
Never publish or keep play rates, win rates, matchup percentages, or per-Legend / per-card player or deck counts (Riot Riftbound developer policy). Record results only: who won, Top 8 placements, and the decklists Riot posts.
