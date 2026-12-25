"""Kaggle helpers for cloud.py. Kernels are pushed by the Cloudflare worker only (cloud/cloudflare/worker.js); the
slug and the job id here are made the same way it makes them, so both find the same files on Drive.
"""
import json
import os
import re
import sys
from pathlib import Path

# this channel's own Kaggle account, kept with its other keys: the Mac's ~/.kaggle belongs to another channel
KAGGLE_JSON = Path(__file__).resolve().parent.parent / "secrets" / "kaggle.json"
if KAGGLE_JSON.exists():
    os.environ["KAGGLE_CONFIG_DIR"] = str(KAGGLE_JSON.parent)  # the kaggle command reads it from there too


def user():
    return json.loads(KAGGLE_JSON.read_text())["username"]


def signed_in():
    """Stops at once when Kaggle refuses secrets/kaggle.json: an upload with a dead key only waits ten minutes."""
    import requests
    d = json.loads(KAGGLE_JSON.read_text())
    r = requests.get("https://www.kaggle.com/api/v1/kernels/list", params={"mine": "true"},
                     auth=(d["username"], d["key"]), timeout=60)
    if r.status_code == 401:
        raise SystemExit(f"Kaggle refuses the key of {d['username']} in secrets/kaggle.json. Make a new one at "
                         "https://www.kaggle.com/settings/api (Legacy API Credentials), put it there, then run: "
                         "python cloud.py worker, and this again")
    print(f"  kaggle: signed in as {d['username']}", flush=True)


def kaggle():
    exe = Path(sys.executable).with_name("kaggle")
    return str(exe) if exe.exists() else "kaggle"


def job(title, minutes=12, style="kahani", subject="", day=None):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60]
    return {"id": slug[:40], "title": title, "minutes": minutes, "style": style, "slug": slug, "subject": subject,
            "day": day}
