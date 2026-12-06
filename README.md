# Own The Talk: social posting

Read **STRATEGY.md** first: platform goals and the hard rules (anonymous, never signal job seeking).

- **Instagram** posts automatically on the scheduled day at 7:00 PM IST.
- **Approval first:** one day before, at 7:00 PM IST, an approval email arrives with the image and caption. A post goes out only once its file says `approved: yes`; otherwise it is held.
- **LinkedIn and X** are posted by hand: at the same time, an email arrives with both versions ready to copy, and the image attached.

## Folders
- `posts/` one file per post
- `assets/posts/` images for those posts
- `assets/templates/` blank post (4:5) and reel cover (9:16)
- `assets/logo/` logo files (SVG)
- `posted.log` filled in automatically; lists posts already published

## Post file format
```
date: 2026-12-10
approved: no
image: assets/posts/02-talk-up-01.png
x: Short version for X, under 280 characters

Instagram caption goes after one blank line.

---linkedin---

LinkedIn version (business strategy only; leave out to skip LinkedIn)
```

## One-time setup
The repo must stay **public** so Instagram can fetch the images.

Settings → Secrets and variables → Actions → **Secrets**:

| Secret | What it is |
|---|---|
| `IG_USER_ID` | Meta app → Instagram → API setup with Instagram Login → Generate access tokens |
| `IG_TOKEN` | Same place (long-lived token) |
| `GH_PAT` | GitHub fine-grained token with "Secrets: read and write" on this repo; renews `IG_TOKEN` every month |
| `SMTP_USER` | Gmail address that sends the email |
| `SMTP_PASS` | A Gmail **app password** for that address (Google Account → Security → App passwords) |
| `NOTIFY_TO` | Email address that receives the LinkedIn and X versions |
| `APPROVER_EMAIL` | Email address that receives the day-before approval request |

## Posting
- **Scheduled:** add a post file with a `date:`. It goes out at 7:00 PM IST on that day.
- **Right now:** Actions → **Post to socials** → Run workflow → enter the post file, e.g. `posts/04-topic.md`.

To change the posting time, edit the `cron` line in `.github/workflows/social-post.yml` (it is in UTC; IST is UTC + 5:30).
