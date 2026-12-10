"""Publish posts.

Instagram is posted automatically. LinkedIn and X are posted by hand:
their versions are emailed (with the image attached) so they can be copied and pasted.

Usage:
  python scripts/post_social.py posts/01-intro.md   # publish one post now
  python scripts/post_social.py --due                # publish every post whose date is today or earlier and not yet posted

Post file format (settings, blank line, caption):
  date: 2026-12-08
  approved: no            (must be "yes" or the post is held)
  image: assets/posts/01-intro.png          (Instagram, branded; .mp4 for a reel)
  instagram: manual                         (optional: post by hand, e.g. reels with trending audio)
  share_image: assets/share/01-intro.png    (LinkedIn/X, no brand at all)
  x: Short version for X (under 280 characters)

  Instagram caption...

  ---linkedin---

  LinkedIn version (business strategy only; leave out to skip LinkedIn)

See STRATEGY.md for the content rules.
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


# Hard rules from STRATEGY.md: stay anonymous, never signal job seeking.
import hashlib
import re

# Personal names are stored only as hashes, so they never appear in this repo.
BANNED_NAME_HASHES = {'16c288ca7ff062c7', 'eec47d9891bc884a'}
BANNED = ["open to work", "opentowork", "open for work", "looking for opportunities",
          "looking for a new role", "available for hire", "hire me", "seeking opportunities", "job seeker"]


def read_post(path):
    head, _, body = Path(path).read_text(encoding="utf-8").partition("\n\n")
    meta = {}
    for line in head.splitlines():
        k, _, v = line.partition(":")
        meta[k.strip().lower()] = v.strip()
    caption, _, linkedin = body.partition("---linkedin---")
    meta["caption"], meta["linkedin"] = caption.strip(), linkedin.strip()
    return meta


# LinkedIn and X must never link back to the anonymous brand.
BRAND_TERMS = ["own the talk", "ownthetalk", "talk up", "talkup"]


def rule_breaks(meta):
    text = " ".join([meta.get("caption", ""), meta.get("linkedin", ""), meta.get("x", ""), meta.get("image", "")]).lower()
    hits = [b for b in BANNED if b in text]
    personal = " ".join([meta.get("linkedin", ""), meta.get("x", "")]).lower()
    hits += [f"brand name in LinkedIn/X: {b}" for b in BRAND_TERMS if b in personal]
    if (meta.get("linkedin") or meta.get("x")) and not meta.get("share_image"):
        hits.append("no unbranded share_image for LinkedIn/X")
    for word in set(re.findall(r"[a-z]+", text)):
        if hashlib.sha256(word.encode()).hexdigest()[:16] in BANNED_NAME_HASHES:
            hits.append("a personal name")
    return hits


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


# ---------- Email ----------
def send(to, subject, text, image=""):
    user, pwd = env("SMTP_USER"), env("SMTP_PASS")
    if not (user and pwd and to):
        print(f"[email] skipped ({subject}): SMTP_USER / SMTP_PASS / recipient not set")
        return
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, user, to
    msg.set_content(text)
    if image and not image.startswith("http") and Path(image).exists():
        ctype = mimetypes.guess_type(image)[0] or "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)
        msg.add_attachment(Path(image).read_bytes(), maintype=maintype, subtype=subtype, filename=Path(image).name)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(user, pwd)
        s.send_message(msg)
    print(f"[email] sent to {to}: {subject}")


def email_manual(name, meta, ig_status):
    x_text = meta.get("x") or meta["caption"][:280]
    linkedin = meta.get("linkedin") or "(No LinkedIn version for this post. Skip LinkedIn.)"
    send(env("NOTIFY_TO"), f"Own The Talk: post ready for LinkedIn and X ({name})",
         f"Instagram: {ig_status}\n\n"
         "========== LINKEDIN (copy everything below) ==========\n\n"
         f"{linkedin}\n\n"
         "========== X (copy everything below) ==========\n\n"
         f"{x_text}\n\n"
         "The attached image has no brand on it. Use it for both.\n",
         meta.get("share_image", ""))


def approved(meta):
    return meta.get("approved", "").lower() in ("yes", "true", "y")


def remind():
    """Email the approver a preview of tomorrow's posts that are not approved yet."""
    tomorrow = dt.datetime.now(IST).date() + dt.timedelta(days=1)
    for p in sorted(Path("posts").glob("*.md")):
        meta = read_post(p)
        if meta.get("date") != tomorrow.isoformat() or approved(meta):
            continue
        edit = f"https://github.com/{env('REPO')}/edit/main/{p.as_posix()}"
        send(env("APPROVER_EMAIL"), f"Approve tomorrow's post? ({p.name}, {tomorrow:%d %b} 7:00 PM IST)",
             f"This post goes out tomorrow at 7:00 PM IST, only if approved.\n\n"
             f"To approve: reply to Claude in chat, or open {edit}\n"
             f"and change 'approved: no' to 'approved: yes'.\n\n"
             f"========== INSTAGRAM ==========\n\n{meta['caption']}\n\n"
             f"========== LINKEDIN ==========\n\n{meta.get('linkedin') or '(skip)'}\n\n"
             f"========== X ==========\n\n{meta.get('x', '')}\n",
             meta.get("image", ""))


def publish(path):
    meta = read_post(path)
    name = Path(path).name
    broken = rule_breaks(meta)
    if broken:
        print(f"[blocked] {name} breaks the content rules ({', '.join(broken)}); not posted")
        return False
    if meta.get("instagram", "").lower() == "manual":
        # Reels go up by hand so trending audio can be added in the Instagram app.
        ig, ok_ig = f"post by hand with trending audio: {public_url(meta.get('image', ''))}", True
        send(env("APPROVER_EMAIL") or env("NOTIFY_TO"), f"Own The Talk: reel to post by hand today ({name})",
             f"Download the reel: {public_url(meta.get('image', ''))}\n\n"
             "In the Instagram app: New reel > pick the video > Add audio (trending track) > paste the caption.\n\n"
             f"========== CAPTION ==========\n\n{meta['caption']}\n")
    else:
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
        meta = read_post(p)
        d = meta.get("date")
        if d and p.name not in done and dt.date.fromisoformat(d) <= today:
            if approved(meta):
                yield p
            else:
                print(f"[hold] {p.name} is due but not approved, so it was not posted")


def check():
    """Test the token without posting anything."""
    r = ok(requests.get(f"{HOST}/{env('IG_USER_ID')}", params={"fields": "username,media_count", "access_token": env("IG_TOKEN")}))
    print(f"[check] connected to @{r.get('username')} ({r.get('media_count')} posts). Token works.")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--check"]:
        check()
        sys.exit(0)
    if args == ["--remind"]:
        remind()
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
