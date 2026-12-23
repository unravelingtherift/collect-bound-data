# Social posts (Facebook, Instagram, X)

GitHub posts these for you twice a day, about 9:23 am and 5:53 pm Pacific (an hour later in summer).
It runs on GitHub's own schedule, so it keeps going even when you're not chatting with Claude.
It only publishes posts. It never replies, likes, follows or reads comments.

## How the queue works

Each post is 2 files in `social/queue` with the same name:

- `004-something.jpg`: the picture
- `004-something.txt`: the caption

Want more than one slide? Add `004-something-2.jpg`, `004-something-3.jpg` and so on.
Facebook and Instagram show them all as one swipeable post (up to 10). X shows the first 4.

A `.mp4` with the same name instead of pictures posts as a video (Facebook video, Instagram Reel, X video).

`social/drafts` holds posts that are ready but waiting on something. They never post from there.
To release one, rename it to the next free number and move it into `social/queue`.

Posts go out in number order, one per time slot, and never more than 2 a day.
Posts that have already gone out stay in the folder. The record of what posted lives on the
`social-state` branch, so nothing gets posted twice.

When only 5 posts are left (and again at 2 and at 0), you get a "Social posts: queue running low" email,
sent to the same address as your daily click email. That's your reminder to ask Claude for the next batch.

## Adding your own post

1. Open `social/queue` on GitHub, then **Add file → Upload files**.
2. Upload your picture (`.jpg`, 4:5 portrait works best, e.g. 1080×1350) and a `.txt` file with the same name.
3. Pick **Create a new branch**, then open the pull request and merge it.

The caption file can hold different text for each site. Anything you leave out uses the main caption:

```
Main caption here (Facebook, and Instagram if there's no Instagram part)
---instagram---
Instagram caption (links aren't clickable there, so say "link in bio")
---x---
Short X caption, 280 characters max
```

If a caption is too long for X and has no `---x---` part, that post just skips X.

## Pausing, or turning a site off

Edit `social/settings.json` on GitHub (pencil icon), then merge:

- `"paused": true` stops all posting until you set it back to `false`.
- Set `"x": false` (or `"facebook"` / `"instagram"`) to stop posting to that one site.

## Test run

**Actions → Social posts → Run workflow**. "Test run" is ticked by default: it shows what would post
and posts nothing. Untick it to post the next one right now (this still counts toward the 2-a-day limit).

## If a site fails

GitHub emails you when a run fails. That site gets tried again at the next time slot, up to 3 tries.
After 3 failed tries it moves on, so one broken site never holds up the others.

---

## One-time setup: Facebook + Instagram (free)

1. **Instagram app → Settings → Account type and tools → Switch to professional account** (Creator or Business).
   Then link it to your Facebook Page (Facebook Page settings → **Linked accounts → Instagram**).
2. Go to **developers.facebook.com → My Apps → Create app**. Pick the use cases for managing a Page
   and for Instagram content, and connect it to your business.
3. Open **Graph API Explorer** (Tools menu). Choose your app, click **Generate Access Token**, and allow:
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `instagram_basic`,
   `instagram_content_publish`, `business_management`.
4. Copy that token into the **Access Token Debugger** (Tools menu) and click **Extend Access Token**.
   Copy the new, longer token.
5. Back in Graph API Explorer, paste the long token and run:
   `me/accounts?fields=id,name,access_token,instagram_business_account`
   For your Page, the result shows:
   - `id` → save as **FB_PAGE_ID**
   - `access_token` → save as **FB_PAGE_TOKEN** (this one doesn't expire)
   - `instagram_business_account.id` → save as **IG_USER_ID**

## One-time setup: X (about $1 a month at 2 posts a day, no links)

1. Go to **console.x.com**, sign in with the Unraveling the Rift X account, and create an app.
2. In the app's **User authentication settings**, set permissions to **Read and write**.
3. Under **Keys and tokens**, copy the API Key and Secret, then generate the Access Token and Secret
   (generate them *after* step 2, or they can't post).
4. Add about $5 of credit under billing.
5. Save the 4 values as **X_API_KEY**, **X_API_SECRET**, **X_ACCESS_TOKEN**, **X_ACCESS_SECRET**.

Links in X posts cost much more ($0.20 each instead of $0.015), so X captions point people to the link in your bio.

## Where to save the keys

GitHub repo → **Settings → Secrets and variables → Actions → New repository secret**.
Use the exact names above. Secrets stay hidden, even though the repo is public.
A site starts posting at the next time slot after its keys are saved. Until then it's skipped.
