"""Publish posts.

Instagram is posted automatically. LinkedIn and X are posted by hand:
their versions are emailed (with the image attached) so they can be copied and pasted.

Usage:
  python scripts/post_social.py posts/01-intro.md   # publish one post now
  python scripts/post_social.py --due                # publish every post whose date is today or earlier and not yet posted

Post file format (settings, blank line, caption):
  date: 2026-12-08
  image: assets/posts/01-intro.png
  x: Short version for X (under 280 characters)

  Caption for Instagram and LinkedIn...
"""
import datetime as dt
import mimetypes
import os
import smtplib
import sys
import time
from email.message import EmailMessage
from pathlib import Path

import requests

env = os.environ.get
LOG = Path("posted.log")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
HOST = f"https://{env('GRAPH_HOST') or 'graph.facebook.com'}/{env('GRAPH_VERSION') or 'v23.0'}"


def read_post(path):
    head, _, body = Path(path).read_text(encoding="utf-8").partition("\n\n")
    meta = {}
    for line in head.splitlines():
        k, _, v = line.partition(":")
        meta[k.strip().lower()] = v.strip()
    meta["caption"] = body.strip()
    return meta


def public_url(path):
    if not path or path.startswith("http"):
        return path
    return f"https://raw.githubusercontent.com/{env('REPO')}/{env('SHA') or 'main'}/{path.lstrip('/')}"


def ok(r):
    if r.status_code >= 400:
        raise RuntimeError(f"{r.status_code}: {r.text}")
    return r.json() if r.content else {}


# ---------- Instagram (API setup with Unified login; system user token) ----------
def post_instagram(caption, media_url):
    if not media_url:
        raise RuntimeError("Instagram needs an image or video")
    host = HOST
    tok, uid = env("IG_TOKEN"), env("IG_USER_ID")
    data = {"caption": caption, "access_token": tok}
    if media_url.lower().split("?")[0].endswith((".mp4", ".mov")):
        data.update(media_type="REELS", video_url=media_url)
    else:
        data["image_url"] = media_url
    cid = ok(requests.post(f"{host}/{uid}/media", data=data))["id"]
    for _ in range(60):  # videos can take a few minutes to process
        st = ok(requests.get(f"{host}/{cid}", params={"fields": "status_code", "access_token": tok}))
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"container error: {st}")
        time.sleep(5)
    return ok(requests.post(f"{host}/{uid}/media_publish", data={"creation_id": cid, "access_token": tok}))["id"]


# ---------- Email the manual versions ----------
def email_manual(name, meta, ig_status):
    user, pwd, to = env("SMTP_USER"), env("SMTP_PASS"), env("NOTIFY_TO")
    if not (user and pwd and to):
        print("[email] skipped: SMTP_USER / SMTP_PASS / NOTIFY_TO not set")
        return
    x_text = meta.get("x") or meta["caption"][:280]
    msg = EmailMessage()
    msg["Subject"] = f"Own The Talk: post ready for LinkedIn and X ({name})"
    msg["From"], msg["To"] = user, to
    msg.set_content(
        f"Instagram: {ig_status}\n\n"
        "========== LINKEDIN (copy everything below) ==========\n\n"
        f"{meta['caption']}\n\n"
        "========== X (copy everything below) ==========\n\n"
        f"{x_text}\n\n"
        "The image is attached. Post it with both.\n"
    )
    img = meta.get("image", "")
    if img and not img.startswith("http") and Path(img).exists():
        ctype = mimetypes.guess_type(img)[0] or "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)
        msg.add_attachment(Path(img).read_bytes(), maintype=maintype, subtype=subtype, filename=Path(img).name)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(user, pwd)
        s.send_message(msg)
    print(f"[email] sent to {to}")


def publish(path):
    meta = read_post(path)
    name = Path(path).name
    try:
        ig = f"posted (id {post_instagram(meta['caption'], public_url(meta.get('image', '')))})"
        ok_ig = True
    except Exception as e:
        ig, ok_ig = f"FAILED: {e}", False
    print(f"[instagram] {ig}")
    email_manual(name, meta, ig)
    return ok_ig


def posted():
    return set(LOG.read_text().split()) if LOG.exists() else set()


def due_posts():
    today = dt.datetime.now(IST).date()
    done = posted()
    for p in sorted(Path("posts").glob("*.md")):
        d = read_post(p).get("date")
        if d and p.name not in done and dt.date.fromisoformat(d) <= today:
            yield p


def check():
    """Test the token without posting anything."""
    r = ok(requests.get(f"{HOST}/{env('IG_USER_ID')}", params={"fields": "username,media_count", "access_token": env("IG_TOKEN")}))
    print(f"[check] connected to @{r.get('username')} ({r.get('media_count')} posts). Token works.")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--check"]:
        check()
        sys.exit(0)
    paths = list(due_posts()) if args == ["--due"] else [Path(a) for a in args]
    if not paths:
        print("Nothing to post.")
        sys.exit(0)
    failed = False
    for p in paths:
        if publish(p):
            with LOG.open("a") as f:
                f.write(p.name + "\n")
        else:
            failed = True
    sys.exit(1 if failed else 0)
