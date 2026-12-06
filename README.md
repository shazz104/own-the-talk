# Own The Talk: social posting

Posts to Instagram, X and LinkedIn from GitHub Actions.

## Folders
- `posts/` one file per post (caption + settings)
- `assets/posts/` images for those posts
- `assets/templates/` blank post (4:5) and reel cover (9:16) designs
- `assets/logo/` logo files (SVG)

## Post file format
```
image: assets/posts/02-talk-up-01.png
platforms: instagram,linkedin,x
x: Short version for X, under 280 characters

Full caption for Instagram and LinkedIn goes after one blank line.
```

## One-time setup
Repo must be **public** so Instagram can fetch the images.

Settings → Secrets and variables → Actions → **Secrets**:

| Secret | Where it comes from |
|---|---|
| `IG_USER_ID` | Meta app → Instagram → API setup with Instagram Login → Generate access tokens |
| `IG_TOKEN` | Same place (long-lived token) |
| `GH_PAT` | GitHub fine-grained token with "Secrets: read and write" on this repo (renews `IG_TOKEN` monthly) |
| `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_SECRET` | X developer console (app with Read and Write) |
| `LINKEDIN_TOKEN`, `LINKEDIN_AUTHOR` | LinkedIn developer app (`w_member_social`); author is `urn:li:person:<id>` |

Optional **Variables**: `GRAPH_VERSION` (default `v23.0`), `LINKEDIN_VERSION` (default `202511`).

## Post
Actions → **Post to socials** → Run workflow, and enter the post file, for example `posts/01-intro.md`.

Or from a terminal:
```bash
gh workflow run social-post.yml -f post=posts/01-intro.md
```

Platforms without secrets set will fail and be reported; the others still post.
