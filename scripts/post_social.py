"""Post to Instagram, X and LinkedIn. Driven by env vars set in the workflow.

Caption comes from POST_TEXT, or from a post file (POST_FILE, e.g. posts/01-intro.md).
A post file can set `image:`, `platforms:` and `x:` (a short X version) on its first lines, then a blank line, then the caption.
"""
import os
import sys
import time

import requests
from requests_oauthlib import OAuth1

env = os.environ.get
TEXT = env("POST_TEXT", "").strip()
PLATFORMS = [p.strip().lower() for p in env("PLATFORMS", "").split(",") if p.strip()]
IMAGE = env("IMAGE", "").strip()
X_TEXT = ""

# ---------- optional post file ----------
POST_FILE = env("POST_FILE", "").strip()
if POST_FILE:
    with open(POST_FILE, encoding="utf-8") as f:
        head, _, body = f.read().partition("\n\n")
    meta = {}
    for line in head.splitlines():
        k, _, v = line.partition(":")
        meta[k.strip().lower()] = v.strip()
    TEXT = TEXT or body.strip()
    IMAGE = IMAGE or meta.get("image", "")
    X_TEXT = meta.get("x", "")
    if not PLATFORMS and meta.get("platforms"):
        PLATFORMS = [p.strip().lower() for p in meta["platforms"].split(",")]

# Repo path -> public raw URL (repo must be public for Instagram to fetch it)
if IMAGE and not IMAGE.startswith("http"):
    IMAGE = f"https://raw.githubusercontent.com/{env('REPO')}/{env('SHA')}/{IMAGE.lstrip('/')}"
IS_VIDEO = IMAGE.lower().split("?")[0].endswith((".mp4", ".mov"))


def media_bytes():
    r = requests.get(IMAGE, timeout=120)
    r.raise_for_status()
    return r.content, r.headers.get("Content-Type", "image/jpeg")


def ok(r):
    if r.status_code >= 400:
        raise RuntimeError(f"{r.status_code}: {r.text}")
    return r.json() if r.content else {}


# ---------- X ----------
def post_x():
    auth = OAuth1(env("X_API_KEY"), env("X_API_SECRET"), env("X_ACCESS_TOKEN"), env("X_ACCESS_SECRET"))
    body = {"text": (X_TEXT or TEXT)[:280]}
    if IMAGE and not IS_VIDEO:
        data, mime = media_bytes()
        m = ok(requests.post("https://api.x.com/2/media/upload", auth=auth,
                             files={"media": ("image", data, mime)},
                             data={"media_category": "tweet_image"}))
        body["media"] = {"media_ids": [m["data"]["id"]]}
    res = ok(requests.post("https://api.x.com/2/tweets", auth=auth, json=body))
    return f"https://x.com/i/status/{res['data']['id']}"


# ---------- LinkedIn ----------
def post_linkedin():
    h = {
        "Authorization": f"Bearer {env('LINKEDIN_TOKEN')}",
        "LinkedIn-Version": env("LINKEDIN_VERSION") or "202511",
        "X-Restli-Protocol-Version": "2.0.0",
    }
    author = env("LINKEDIN_AUTHOR")
    body = {
        "author": author,
        "commentary": TEXT,
        "visibility": "PUBLIC",
        "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }
    if IMAGE and not IS_VIDEO:
        init = ok(requests.post("https://api.linkedin.com/rest/images?action=initializeUpload", headers=h,
                                json={"initializeUploadRequest": {"owner": author}}))["value"]
        data, _ = media_bytes()
        up = requests.put(init["uploadUrl"], data=data, headers={"Authorization": h["Authorization"]})
        if up.status_code >= 400:
            raise RuntimeError(f"image upload {up.status_code}: {up.text}")
        body["content"] = {"media": {"id": init["image"]}}
    r = requests.post("https://api.linkedin.com/rest/posts", headers=h, json=body)
    ok(r)
    return r.headers.get("x-restli-id", "posted")


# ---------- Instagram (API setup with Instagram Login) ----------
def post_instagram():
    if not IMAGE:
        raise RuntimeError("Instagram needs an image or video")
    host = f"https://graph.instagram.com/{env('GRAPH_VERSION') or 'v23.0'}"
    tok = env("IG_TOKEN")
    data = {"caption": TEXT, "access_token": tok}
    if IS_VIDEO:
        data.update(media_type="REELS", video_url=IMAGE)
    else:
        data["image_url"] = IMAGE
    cid = ok(requests.post(f"{host}/{env('IG_USER_ID')}/media", data=data))["id"]
    for _ in range(60):  # videos can take a few minutes
        st = ok(requests.get(f"{host}/{cid}", params={"fields": "status_code", "access_token": tok}))
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"container error: {st}")
        time.sleep(5)
    res = ok(requests.post(f"{host}/{env('IG_USER_ID')}/media_publish", data={"creation_id": cid, "access_token": tok}))
    return res["id"]


HANDLERS = {"x": post_x, "twitter": post_x, "linkedin": post_linkedin, "instagram": post_instagram, "ig": post_instagram}

if not TEXT:
    sys.exit("No caption: set POST_TEXT or POST_FILE")

failed = False
for p in PLATFORMS:
    fn = HANDLERS.get(p)
    if not fn:
        print(f"[{p}] unknown platform, skipped")
        continue
    try:
        print(f"[{p}] OK -> {fn()}")
    except Exception as e:  # keep going with the other platforms
        failed = True
        print(f"[{p}] FAILED -> {e}")

sys.exit(1 if failed else 0)
