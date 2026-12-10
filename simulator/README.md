# Riftbound Play Simulator

The Play Simulator on unravelingtherift.com (the riftbound-play-tutorial-simulator page) loads from this folder.

| File | What it is |
| --- | --- |
| `riftbound-play-simulator.html` | The simulator itself: styles, card data, rules engine, lessons and the game screen. Edit this to change the live page. |
| `squarespace-loader.html` | The small snippet that goes in the Code Block on the Play Simulator page in Squarespace. It fetches the simulator from here, so it never needs to change. |

## How updates go live

1. Changes are proposed as a pull request with a preview link.
2. Open the preview link to try the change on the real page (a gold bar at the bottom marks it as a preview).
3. Merge the pull request to publish, or close it to discard. The "Refresh simulator on CDN" workflow clears the CDN copy after each merge, so the live page updates within a few minutes. Each browser also keeps its own copy so return visits open instantly; if the fresh copy is slow, that visitor sees the update on their next visit.

## Previewing any branch

Add `?preview=BRANCH-NAME` to the Play Simulator address, for example
`https://unravelingtherift.squarespace.com/riftbound-play-tutorial-simulator?preview=simulator-on-github`.

## If the live page doesn't show a merged change

Go to **Actions → Refresh simulator on CDN → Run workflow**, then reload the page.

## Decks and card text

Free Play has seven decks: Jayce, Zed, Shen, Viktor and Lillia, plus Riot's two Radiance Showdown decks, Evelynn (Body / Chaos) and Seraphine (Mind / Order). Only cards in these decks are implemented in the rules engine.

The Radiance card text was transcribed from Riot's official card images (the same images the tracker uses). Riot's Radiance errata is applied: Elnuk Herd says "a friendly unit", and Last Caress uses the updated wording. The Radiance decks bring in Hidden (face-down cards at a battlefield you control), Show Off, Deploy gear, Predict, Accelerate, Ambush, Stun, Backline, Buff and Gold tokens.

## Play a friend, best of 3 and sideboards

- **Same device:** two players take turns on one screen. Before each decision the board is hidden behind a "Pass the device to …" screen, so neither player sees the other's hand.
- **Online:** one player makes a game and sends the invite link (`#room=<code>`). Both browsers run the same game from the same random seed and send each other only their moves, through Supabase Realtime broadcast (nothing is stored). If the friend reloads, the game is rebuilt from the moves. For local testing, add `?net=local` to use the browser's BroadcastChannel instead.
- **Best of 3:** follows the Tournament Rules: sideboarding only between games, one-for-one swaps so the Main Deck stays at 40, the Chosen Champion may change, the Legend, runes and battlefields can't (403.4); constructed sideboards hold up to 10 cards (601.1.c.1, July 2026 update); the loser of each game chooses to play first or last (407.4). The Computer doesn't sideboard. Decks without a published sideboard have nothing to swap.
