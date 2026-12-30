#!/usr/bin/env python3
"""Deploy ~/notjustdave/site to Netlify via file-digest API with pre-flight and live smoke checks."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SITE_ID = "4ba9bb3b-d054-4c9e-85fd-ad271c41311c"
SITE_DIR = Path("/home/antigravity/notjustdave/site")
API_BASE = "https://api.netlify.com/api/v1"
REQUIRED_PATHS = {
    "/index.html",
    "/thank-you.html",
    "/wallpapers/index.html",
    "/projects.json",
    "/assets/wallpapers/amber-glow.png",
    "/assets/wallpapers/midnight-blue.png",
    "/assets/wallpapers/notjustdave-wallpapers.zip",
}


def sha1_file(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def api_request(
    method: str,
    url: str,
    token: str,
    data: bytes | None = None,
    content_type: str = "application/json",
) -> dict:
    for attempt in range(3):
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": content_type,
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read()
                return json.loads(body.decode("utf-8")) if body else {}
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise
        except urllib.error.URLError:
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError(f"Failed request {method} {url}")


def verify_live(base_url: str) -> None:
    base = base_url.rstrip("/")
    for path in ["/", "/projects.json", "/wallpapers/", "/thank-you.html"]:
        url = base + path
        with urllib.request.urlopen(url, timeout=20) as resp:
            if resp.status != 200:
                raise RuntimeError(f"Live smoke check failed: {url} returned HTTP {resp.status}")
            body = resp.read().decode("utf-8", errors="ignore").lower()
            if path in ("/", "/projects.json") and "divine-creations" in body:
                raise RuntimeError(f"Divine-Creations text found on live {url}")
    print(f"LIVE SMOKE CHECK PASSED for {base}")


def main() -> None:
    token = os.environ.get("NETLIFY_AUTH_TOKEN", "").strip()
    if not token:
        print("ERROR: NETLIFY_AUTH_TOKEN is not set", file=sys.stderr)
        sys.exit(1)

    files_map: dict[str, str] = {}
    path_by_rel: dict[str, Path] = {}
    for p in sorted(SITE_DIR.rglob("*")):
        if p.is_dir():
            continue
        if any(part.startswith(".") for part in p.relative_to(SITE_DIR).parts):
            continue
        rel = "/" + p.relative_to(SITE_DIR).as_posix()
        files_map[rel] = sha1_file(p)
        path_by_rel[rel] = p

    missing = REQUIRED_PATHS - set(files_map.keys())
    if missing:
        print(f"ERROR: Missing required deploy files: {sorted(missing)}", file=sys.stderr)
        sys.exit(1)

    print(f"Preparing Netlify deploy for {len(files_map)} files...")
    deploy = api_request(
        "POST",
        f"{API_BASE}/sites/{SITE_ID}/deploys",
        token,
        data=json.dumps({"files": files_map}).encode("utf-8"),
    )
    deploy_id = deploy["id"]
    required_hashes = set(deploy.get("required") or [])
    print(f"Deploy {deploy_id} created. Required uploads: {len(required_hashes)} hashes")

    uploaded = 0
    for rel, digest in files_map.items():
        if digest not in required_hashes:
            continue
        encoded = urllib.parse.quote(rel.lstrip("/"), safe="/")
        url = f"{API_BASE}/deploys/{deploy_id}/files/{encoded}"
        api_request(
            "PUT",
            url,
            token,
            data=path_by_rel[rel].read_bytes(),
            content_type="application/octet-stream",
        )
        uploaded += 1
        if uploaded % 25 == 0 or uploaded == len(required_hashes):
            print(f"Uploaded {uploaded} files...")

    for _ in range(30):
        status = api_request("GET", f"{API_BASE}/deploys/{deploy_id}", token)
        state = status.get("state")
        if state == "ready":
            live_url = status.get("ssl_url") or status.get("url")
            print(f"LIVE: {live_url} (deploy {deploy_id})")
            verify_live(live_url)
            return
        if state == "error":
            print(f"ERROR: Deploy failed: {status.get('error_message')}", file=sys.stderr)
            sys.exit(1)
        time.sleep(2)

    print("WARNING: Deploy still processing after 60s", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
