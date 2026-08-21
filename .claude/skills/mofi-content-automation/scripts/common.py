"""Shared helpers for MOFI AI content generation + posting scripts.

Both fal.ai and Upload-Post credentials live in dashboard/.env, one directory
up from this skill. Nothing here ever prints or logs a raw key.
"""
import json
import os
import time
import urllib.error
import urllib.request

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SKILL_DIR)))
ENV_PATH = os.path.join(PROJECT_ROOT, "dashboard", ".env")
REFERENCE_HEADSHOT = os.path.join(PROJECT_ROOT, "reference-images", "person-headshot.jpg")


def load_env():
    if not os.path.exists(ENV_PATH):
        raise SystemExit(
            f"Missing {ENV_PATH} — this skill expects UPLOAD_POST_API_KEY, "
            "FAL_KEY and UPLOAD_POST_PROFILE there, same as dashboard/server.js."
        )
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())


def day_dir(day_number):
    return os.path.join(PROJECT_ROOT, f"day {day_number}")


# ---------------------------------------------------------------------------
# fal.ai queue API
# ---------------------------------------------------------------------------

FAL_BASE = "https://queue.fal.run"


def fal_headers():
    key = os.environ.get("FAL_KEY")
    if not key:
        raise SystemExit("FAL_KEY not set in dashboard/.env")
    return {"Authorization": f"Key {key}", "Content-Type": "application/json"}


def _http_json(url, method="GET", payload=None, headers=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        raise RuntimeError(f"HTTP {e.code} from {url}: {body}") from None


def fal_submit(model, payload):
    return _http_json(f"{FAL_BASE}/{model}", "POST", payload, fal_headers())


def fal_poll(status_url, response_url, label, timeout=600, on_update=None):
    start = time.time()
    while time.time() - start < timeout:
        status = _http_json(status_url, "GET", headers=fal_headers())
        state = status.get("status")
        if on_update:
            on_update(label, state)
        if state == "COMPLETED":
            return _http_json(response_url, "GET", headers=fal_headers())
        if state in ("FAILED", "ERROR"):
            raise RuntimeError(f"{label} failed: {status}")
        time.sleep(5)
    raise RuntimeError(f"{label} timed out after {timeout}s")


def fal_download(url, out_path):
    req = urllib.request.Request(url, headers=fal_headers())
    with urllib.request.urlopen(req, timeout=180) as r, open(out_path, "wb") as f:
        f.write(r.read())


# ---------------------------------------------------------------------------
# Upload-Post API
# ---------------------------------------------------------------------------

UPLOAD_POST_BASE = "https://api.upload-post.com/api"


def upload_post_key():
    key = os.environ.get("UPLOAD_POST_API_KEY")
    if not key:
        raise SystemExit("UPLOAD_POST_API_KEY not set in dashboard/.env")
    return key


def upload_post_profile():
    return os.environ.get("UPLOAD_POST_PROFILE", "ai")


def _multipart_request(endpoint, fields, files):
    """fields: list of (name, value) str pairs. files: list of (name, filepath, mime)."""
    boundary = "----mofiSkillBoundary" + str(int(time.time() * 1000))
    body = bytearray()

    def add_field(name, value):
        body.extend(f"--{boundary}\r\n".encode())
        body.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
        body.extend(f"{value}\r\n".encode())

    for name, value in fields:
        add_field(name, value)

    for name, filepath, mime in files:
        filename = os.path.basename(filepath)
        body.extend(f"--{boundary}\r\n".encode())
        body.extend(
            f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode()
        )
        body.extend(f"Content-Type: {mime}\r\n\r\n".encode())
        with open(filepath, "rb") as f:
            body.extend(f.read())
        body.extend(b"\r\n")

    body.extend(f"--{boundary}--\r\n".encode())

    req = urllib.request.Request(
        f"{UPLOAD_POST_BASE}/{endpoint}",
        data=bytes(body),
        method="POST",
        headers={
            "Authorization": f"Apikey {upload_post_key()}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return {"ok": True, "status": r.status, "data": json.loads(r.read().decode())}
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            data = {"raw": raw}
        return {"ok": False, "status": e.code, "data": data}


def post_video(filepath, platform, title, media_type="REELS"):
    fields = [
        ("user", upload_post_profile()),
        ("platform[]", platform),
        ("title", title),
        ("media_type", media_type),
    ]
    return _multipart_request("upload", fields, [("video", filepath, "video/mp4")])


def post_photos(filepaths, platform, title, media_type=None):
    fields = [("user", upload_post_profile()), ("platform[]", platform), ("title", title)]
    if media_type:
        fields.append(("media_type", media_type))
    files = [("photos[]", fp, "image/png") for fp in filepaths]
    return _multipart_request("upload_photos", fields, files)


def list_connected_accounts():
    req = urllib.request.Request(
        f"{UPLOAD_POST_BASE}/uploadposts/users",
        headers={"Authorization": f"Apikey {upload_post_key()}"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())
