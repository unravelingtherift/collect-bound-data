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

Free Play has nine decks: Jayce, Zed, Shen, Viktor and Lillia, Riot's two Radiance Showdown decks, Evelynn (Body / Chaos) and Seraphine (Mind / Order), and two tournament lists with their sideboards:

- **Orianna (Calm / Mind):** CATL LuscoLuna's list from the Regional Championship Europe (Nov 8, 2026), featured in Riot's RC Europe Best-Ofs. 8 Calm / 4 Mind runes; Ornn's Forge, Rockfall Path, Veiled Temple.
- **Ziggs (Fury / Chaos):** 1st place at the Black Cat TCG Set 5 Constructed Tournament (Dec 8, 2026), by ARBD-加州旅馆. 8 Fury / 4 Chaos runes; Rockfall Path, Sigil of the Storm, Void Gate.

Only cards in these decks and sideboards are implemented in the rules engine. Each deck's `source` field names the event it came from; it shows on the deck pickers.

The Radiance card text was transcribed from Riot's official card images (the same images the tracker uses). Riot's Radiance errata is applied: Elnuk Herd says "a friendly unit", and Last Caress uses the updated wording. The Radiance decks bring in Hidden (face-down cards at a battlefield you control), Show Off, Deploy gear, Predict, Accelerate, Ambush, Stun, Backline, Buff and Gold tokens.

### Radiance mechanics added with Orianna and Ziggs

- **Unit gear:** at the start of your Main Phase, Orianna's Legend (Lady of Clockwork) may pay 1 to turn a friendly gear into a unit with Might equal to its Energy cost, until you choose another gear. Attached Equipment detaches as it becomes a unit (Radiance core rules). Patched Porobot is printed as a Unit Gear.
- **Bomb tokens:** Ziggs and his Legend play Bomb gear tokens to a battlefield. A Bomb has Deploy; when it dies it deals 2 to an enemy unit there and sets off your other Bombs there. The simulator picks the Bomb's target for you (the enemy it can kill with the most Might, otherwise the biggest enemy), because a Bomb often dies in the middle of the other player's turn.
- **Deploy** gear can now be played to any battlefield, including one the opponent controls (Radiance core rules patch notes). It was limited to battlefields you control before.
- Also new: Equipment keywords (Cloth Armor's Shield 2), the printed Equip cost, "can't be chosen by enemy spells and abilities" (Baron Nashor, Twilight Shroud), Void Gate's Bonus Damage, Rockfall Path, Ornn's Forge, Runeblade Anvil's play-from-banishment (shown in an "Anvil" strip next to your hand), and Fizz, Trickster playing a spell from the trash.
- Simplifications: Baron Nashor enters your base (there's no Baron Pit battlefield yet), Scuttle Crab's XP isn't tracked, Piercing Light asks about Repeat when it resolves, and Not So Fast counters spells only (abilities don't use the Chain in this simulator).

## Play a friend, best of 3 and sideboards

- **Same device:** two players take turns on one screen. Before each decision the board is hidden behind a "Pass the device to …" screen, so neither player sees the other's hand.
- **Online:** one player makes a game and sends the invite link (`#room=<code>`). Both browsers run the same game from the same random seed and send each other only their moves, through Supabase Realtime broadcast (nothing is stored). If the friend reloads, the game is rebuilt from the moves. For local testing, add `?net=local` to use the browser's BroadcastChannel instead.
- **Best of 3:** follows the Tournament Rules: sideboarding only between games, one-for-one swaps so the Main Deck stays at 40, the Chosen Champion may change, the Legend, runes and battlefields can't (403.4); constructed sideboards hold up to 10 cards (601.1.c.1, July 2026 update); the loser of each game chooses to play first or last (407.4). The Computer doesn't sideboard. Decks without a published sideboard have nothing to swap.
