#!/usr/bin/env python3
"""Record a studio-grade 1080p MP4 showcase video of the redesigned NotJustDave portfolio."""

from __future__ import annotations

import functools
import http.server
import math
import shutil
import socketserver
import subprocess
import tempfile
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE_DIR = Path("/home/antigravity/notjustdave/site")
OUT_DIR = Path("/home/antigravity/notjustdave/showcase")
OUT_MP4 = OUT_DIR / "notjustdave-showcase-1080p.mp4"
ARTIFACT_MP4 = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/f1c41502-2a3f-415f-9799-5d3426fd6ce4/notjustdave-showcase-1080p.mp4"
)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def ease_in_out(t: float) -> float:
    return 0.5 * (1 - math.cos(math.pi * t))


def glide_mouse(page, x0: float, y0: float, x1: float, y1: float, steps: int = 28, delay_ms: int = 16):
    for i in range(1, steps + 1):
        k = ease_in_out(i / steps)
        page.mouse.move(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k)
        page.wait_for_timeout(delay_ms)
    return x1, y1


def smooth_scroll_to(page, target_y: float, steps: int = 38, delay_ms: int = 18):
    start_y = page.evaluate("window.scrollY")
    for i in range(1, steps + 1):
        k = ease_in_out(i / steps)
        y = start_y + (target_y - start_y) * k
        page.evaluate(f"window.scrollTo({{ top: {y:.1f}, behavior: 'instant' }})")
        page.wait_for_timeout(delay_ms)


def scroll_to_selector(page, selector: str, offset: int = 76, steps: int = 38):
    y = page.evaluate(
        f"(() => {{ const el = document.querySelector({selector!r}); return el ? el.getBoundingClientRect().top + window.scrollY - {offset} : window.scrollY; }})()"
    )
    smooth_scroll_to(page, max(0, y), steps=steps)


def center_of(locator):
    box = locator.bounding_box()
    return box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="njd-video-"))

    httpd = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(SITE_DIR)))
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"

    raw_webm = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
            context = browser.new_context(
                viewport={"width": 1600, "height": 900},
                record_video_dir=str(tmp_dir),
                record_video_size={"width": 1600, "height": 900},
            )
            page = context.new_page()
            page.goto(base + "/", wait_until="networkidle")
            page.wait_for_selector("#portfolio .project-card")
            page.wait_for_selector("#photo-showcase .photo-tile")
            page.wait_for_timeout(900)

            # 1. Hero Mosaic — glide Pen Tool across all 4 discipline tiles
            cx, cy = 420.0, 420.0
            page.mouse.move(cx, cy)
            page.wait_for_timeout(450)
            for idx in range(4):
                tx, ty = center_of(page.locator(".hero-mosaic .mosaic-tile").nth(idx))
                cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=24, delay_ms=16)
                page.wait_for_timeout(320)

            # 2. 01 / Disciplines & Skill Set — showcase 3D tilt + blue spotlight glow
            scroll_to_selector(page, "#disciplines", offset=68, steps=42)
            page.wait_for_timeout(450)
            for idx in [0, 1, 5, 6]:
                tx, ty = center_of(page.locator("#disciplines .discipline-card").nth(idx))
                cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=22, delay_ms=16)
                page.wait_for_timeout(380)

            # 3. 02 / Selected Work — filter Web & App Dev + open Waka Abuja Case Study
            scroll_to_selector(page, "#work", offset=68, steps=42)
            page.wait_for_timeout(550)
            web_tab = page.locator("#filters button", has_text="Web & App Dev")
            tx, ty = center_of(web_tab)
            cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=24, delay_ms=15)
            page.mouse.click(tx, ty)
            page.wait_for_timeout(750)

            waka_card = page.locator("#portfolio .project-card").first
            tx, ty = center_of(waka_card)
            cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=24, delay_ms=16)
            page.wait_for_timeout(450)
            page.mouse.click(tx, ty)
            page.wait_for_selector("#project-dialog[open]")
            page.wait_for_timeout(1900)
            page.keyboard.press("Escape")
            page.wait_for_timeout(450)

            # Switch back to balanced Featured grid
            feat_tab = page.locator("#filters button", has_text="Featured")
            tx, ty = center_of(feat_tab)
            cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=20, delay_ms=15)
            page.mouse.click(tx, ty)
            page.wait_for_timeout(750)

            # 4. 03 / Photography Showcase + Lightbox
            scroll_to_selector(page, "#photography", offset=68, steps=44)
            page.wait_for_timeout(500)
            photo_tile = page.locator("#photo-showcase .photo-tile").first
            tx, ty = center_of(photo_tile)
            cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=24, delay_ms=16)
            page.wait_for_timeout(350)
            page.mouse.click(tx, ty)
            page.wait_for_selector("#lightbox-dialog[open]")
            page.wait_for_timeout(1000)
            next_btn = page.locator("#lightbox-next")
            tx, ty = center_of(next_btn)
            cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=18, delay_ms=15)
            page.mouse.click(tx, ty)
            page.wait_for_timeout(1000)
            page.keyboard.press("Escape")
            page.wait_for_timeout(400)

            # 5. 04 Global Impact -> 06 Contact (Time-Zone Overlap + Quick Brief Builder)
            scroll_to_selector(page, "#impact", offset=68, steps=36)
            page.wait_for_timeout(700)
            scroll_to_selector(page, "#contact", offset=68, steps=46)
            page.wait_for_timeout(600)

            for val in ["Videography", "Web & App Development", "AI-Enhanced Production"]:
                chip = page.locator(f'#brief-builder button[data-value="{val}"]')
                tx, ty = center_of(chip)
                cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=16, delay_ms=14)
                page.mouse.click(tx, ty)
                page.wait_for_timeout(200)

            apply_btn = page.locator("#apply-brief")
            tx, ty = center_of(apply_btn)
            cx, cy = glide_mouse(page, cx, cy, tx, ty, steps=18, delay_ms=14)
            page.mouse.click(tx, ty)
            page.wait_for_timeout(950)

            # 6. ⌘K Command Palette finale
            page.keyboard.press("Control+k")
            page.wait_for_selector("#cmd-dialog[open]")
            page.wait_for_timeout(350)
            page.locator("#cmd-input").type("UNICEF", delay=85)
            page.wait_for_timeout(1100)
            page.keyboard.press("Escape")
            page.wait_for_timeout(400)

            video = page.video
            context.close()
            raw_webm = Path(video.path())
            browser.close()
    finally:
        httpd.shutdown()

    # Probe duration for clean fade-out
    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(raw_webm),
        ],
        text=True,
    ).strip()
    dur = float(probe)
    fade_out_start = max(0.0, dur - 0.9)

    vf = (
        f"scale=1920:1080:flags=lanczos,fps=30,"
        f"fade=t=in:st=0:d=0.5,fade=t=out:st={fade_out_start:.2f}:d=0.9"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw_webm),
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-an",
            str(OUT_MP4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    shutil.copy2(OUT_MP4, ARTIFACT_MP4)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"SHOWCASE READY: {OUT_MP4} ({OUT_MP4.stat().st_size // 1024} KB, {dur:.1f}s, 1920x1080 H.264)")


if __name__ == "__main__":
    main()
