#!/usr/bin/env python3
"""End-to-end headless browser verification for ~/notjustdave/site."""

from __future__ import annotations

import functools
import http.server
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE_DIR = Path("/home/antigravity/notjustdave/site")
SHOT_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/f1c41502-2a3f-415f-9799-5d3426fd6ce4/scratch")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(SITE_DIR))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def run_checks():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}"
    errors: list[str] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)

            # 1. Desktop 1440x900
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
            page.on(
                "console",
                lambda msg: errors.append(f"console.error: {msg.text}")
                if msg.type == "error"
                and "drive.google.com" not in msg.text
                and "ERR_FAILED" not in msg.text
                else None,
            )
            page.on(
                "response",
                lambda res: errors.append(f"HTTP {res.status} {res.url}")
                if res.url.startswith(base) and res.status >= 400
                else None,
            )

            page.goto(base + "/", wait_until="networkidle")
            page.wait_for_selector("#portfolio .project-card")
            page.wait_for_selector("#photo-showcase .photo-tile")

            # Verify no Divine-Creations text anywhere on rendered page
            body_text = page.inner_text("body").lower()
            assert "divine-creations" not in body_text and "divine creations" not in body_text, "Divine-Creations found in DOM"

            # Verify overflow
            overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            assert not overflow, "Desktop horizontal overflow detected"

            # Scroll through to trigger lazy images then verify all loaded
            page.evaluate("""async () => {
                for (let y = 0; y <= document.body.scrollHeight; y += 500) {
                    window.scrollTo({ top: y, behavior: 'instant' });
                    await new Promise(r => setTimeout(r, 120));
                }
                await Promise.all(Array.from(document.images).map(img =>
                    img.complete ? Promise.resolve() : new Promise(res => { img.onload = img.onerror = res; })
                ));
                window.scrollTo({ top: 0, behavior: 'instant' });
            }""")
            page.wait_for_timeout(200)
            broken_imgs = page.evaluate("""() => Array.from(document.images)
                .filter(i => i.getAttribute('src') && (!i.complete || i.naturalWidth === 0))
                .map(i => i.getAttribute('src'))""")
            assert not broken_imgs, f"Broken images on desktop: {broken_imgs}"

            # Screenshot hero and full page
            page.screenshot(path=str(SHOT_DIR / "desktop-hero.png"))
            page.screenshot(path=str(SHOT_DIR / "desktop-full.png"), full_page=True)

            # Featured count == 14 (2 per each of 7 disciplines)
            feat_count = page.locator("#portfolio .project-card").count()
            assert feat_count == 14, f"Expected 14 featured cards, got {feat_count}"

            # Filter checks
            for cat in ["Videography", "Film & Direction", "Motion & 3D", "Brand & Design", "Photography", "Web & App Dev", "UN & Development", "All Work"]:
                page.locator("#filters button", has_text=cat).click()
                n = page.locator("#portfolio .project-card").count()
                min_n = 3 if cat == "Web & App Dev" else 4
                assert n >= min_n, f"Expected >={min_n} cards in {cat}, got {n}"

            # Filter focus preservation (Important #2)
            v_btn = page.locator("#filters button", has_text="Videography")
            v_btn.focus()
            page.keyboard.press("Enter")
            focused_text = page.evaluate("document.activeElement?.textContent")
            assert focused_text == "Videography", f"Focus lost after filter activation: {focused_text!r}"

            # Search dedup for photography (Important #7)
            page.locator("#filters button", has_text="All Work").click()
            page.locator("#search").fill("portrait")
            page.wait_for_timeout(100)
            photo_ids = page.evaluate("""() => Array.from(document.querySelectorAll('#portfolio .project-card'))
                .map(a => decodeURIComponent(a.getAttribute('href').replace('#project=', '')))
                .filter(id => id === 'photography' || id.startsWith('photo-'))""")
            assert len(photo_ids) <= 1, f"Duplicate photography cards in search: {photo_ids}"
            page.locator("#search").fill("")

            # Discipline card jump
            page.locator('#disciplines button[data-filter="Videography"]').click()
            assert "Videography" in page.locator("#result-count").inner_text()

            # Modal open & Escape close
            page.locator("#portfolio .project-card").first.click()
            page.wait_for_selector("#project-dialog[open]")
            page.keyboard.press("Escape")
            page.wait_for_timeout(150)
            assert not page.evaluate("document.getElementById('project-dialog').open"), "Dialog did not close on Escape"

            # MSI unavailable modal notice (Critical #3)
            page.evaluate("window.location.hash = '#project=msi'")
            page.wait_for_selector("#project-dialog[open]")
            msi_text = page.locator("#project-detail").inner_text().lower()
            assert "available on request" in msi_text, f"MSI modal missing unavailable notice: {msi_text}"
            page.keyboard.press("Escape")
            page.wait_for_timeout(150)

            # Stale hash & malformed URI hash check (Review Focus #2 / Important #4)
            page.evaluate("window.location.hash = '#project=nonexistent-divine-id'")
            page.wait_for_timeout(150)
            assert not page.evaluate("document.getElementById('project-dialog').open"), "Dialog opened for invalid hash"
            page.evaluate("window.location.hash = '#project=%E0%A4%A'")
            page.wait_for_timeout(150)
            assert not page.evaluate("document.getElementById('project-dialog').open"), "Dialog opened for malformed URI hash"

            # Photo lightbox check
            page.locator("#photo-showcase .photo-tile").first.click()
            page.wait_for_selector("#lightbox-dialog[open]")
            cap1 = page.locator("#lightbox-caption").inner_text()
            page.locator("#lightbox-next").click()
            cap2 = page.locator("#lightbox-caption").inner_text()
            assert cap1 != cap2, "Lightbox next did not advance"
            page.keyboard.press("Escape")
            page.wait_for_timeout(150)
            assert not page.evaluate("document.getElementById('lightbox-dialog').open"), "Lightbox did not close on Escape"

            # Live Time-Zone Overlap Widget check
            tz_clock = page.locator("#tz-clock").inner_text()
            tz_overlap = page.locator("#tz-overlap").inner_text()
            assert "WAT" in tz_clock, f"Time-zone clock missing WAT: {tz_clock}"
            assert len(tz_overlap) > 15, f"Time-zone overlap text missing: {tz_overlap}"

            # Interactive Brief Builder check
            page.locator('#brief-builder button[data-value="Videography"]').click()
            page.locator('#brief-builder button[data-value="AI-Enhanced Production"]').click()
            page.locator("#apply-brief").click()
            msg_val = page.locator("#contact-message").input_value()
            assert "Videography" in msg_val and "AI-Enhanced Production" in msg_val, f"Brief builder failed: {msg_val}"

            # ⌘K Quick-Jump Command Palette check
            page.locator("#cmd-trigger").click()
            page.wait_for_selector("#cmd-dialog[open]")
            page.locator("#cmd-input").fill("UNICEF")
            page.wait_for_timeout(100)
            page.keyboard.press("Enter")
            page.wait_for_selector("#project-dialog[open]")
            assert "unicef" in page.locator("#project-title").inner_text().lower()
            page.keyboard.press("Escape")
            page.wait_for_timeout(150)

            # Case Study panel check
            page.evaluate("window.location.hash = '#project=aremmic'")
            page.wait_for_selector("#project-dialog[open] .case-study-box")
            cs_text = page.locator(".case-study-box").inner_text().lower()
            assert "challenge" in cs_text and "approach" in cs_text and "outcome" in cs_text
            page.keyboard.press("Escape")
            page.wait_for_timeout(150)

            # SEO, Agent-Legible Metadata (llms.txt, llms-full.txt, JSON-LD @graph) & static assets check
            og_img = page.locator('meta[property="og:image"]').get_attribute("content")
            assert og_img and "og-card.png" in og_img, f"Missing og:image: {og_img}"
            ld_raw = page.locator('script[type="application/ld+json"]').inner_text()
            import json as _json
            ld_obj = _json.loads(ld_raw)
            graph_types = {n.get("@type") for n in ld_obj.get("@graph", [])}
            assert {"Person", "ProfessionalService", "ItemList"}.issubset(graph_types), f"Incomplete JSON-LD @graph: {graph_types}"
            for static_path in ["/llms.txt", "/llms-full.txt", "/assets/og-card.png", "/assets/notjustdave-capabilities-deck.pdf", "/robots.txt", "/sitemap.xml"]:
                r = page.request.get(base + static_path)
                assert r.status == 200, f"{static_path} returned {r.status}"
                if static_path in ("/llms.txt", "/llms-full.txt"):
                    txt = r.text().lower()
                    assert "ai-native creative direction" in txt and "divine-creations" not in txt

            # Pen Tool cursor + Living Cards tilt/spotlight check
            assert page.locator(".pen-cursor").count() == 1, "Pen Tool cursor not mounted"
            first_disc = page.locator("#disciplines .discipline-card").first
            first_disc.scroll_into_view_if_needed()
            box = first_disc.bounding_box()
            page.mouse.move(box["x"] + box["width"] * 0.7, box["y"] + box["height"] * 0.3)
            page.wait_for_timeout(120)
            assert page.evaluate("document.querySelector('.pen-cursor').classList.contains('is-visible')"), "Pen cursor not visible on mousemove"
            assert page.evaluate("document.querySelector('#disciplines .discipline-card').classList.contains('is-tilting')"), "Living card did not tilt on hover"
            # Reduce motion toggle cleanly disables custom pen cursor
            page.locator("#motion-toggle").click()
            page.wait_for_timeout(80)
            assert not page.evaluate("document.documentElement.classList.contains('has-pen-cursor')"), "Reduce motion did not disable pen cursor"
            page.locator("#motion-toggle").click()

            # Legacy /#wallpapers redirect (Important #6)
            page.goto(base + "/#wallpapers")
            page.wait_for_url("**/wallpapers/", timeout=5000)
            assert "/wallpapers/" in page.url, f"Legacy /#wallpapers did not redirect: {page.url}"

            # Secondary pages
            page.goto(base + "/wallpapers/", wait_until="networkidle")
            assert page.locator(".wallpaper-card").count() == 2
            page.goto(base + "/thank-you.html", wait_until="networkidle")
            assert "message received" in page.inner_text("h1").lower()
            ctx.close()

            # 2. Tablet 820px header overflow check (Important #1)
            tctx = browser.new_context(viewport={"width": 820, "height": 900})
            tpage = tctx.new_page()
            tpage.goto(base + "/", wait_until="networkidle")
            assert not tpage.evaluate("document.documentElement.scrollWidth > window.innerWidth"), "820px overflow"
            assert tpage.locator("#nav-toggle").is_visible(), "Mobile nav toggle should be active at 820px to prevent header clip"
            tctx.close()

            # 3. Mobile 375x812
            mctx = browser.new_context(viewport={"width": 375, "height": 812})
            mpage = mctx.new_page()
            mpage.on("pageerror", lambda err: errors.append(f"mobile pageerror: {err}"))
            mpage.on("console", lambda msg: errors.append(f"mobile console.error: {msg.text}") if msg.type == "error" else None)
            mpage.goto(base + "/", wait_until="networkidle")
            mpage.wait_for_selector("#portfolio .project-card")
            m_overflow = mpage.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            assert not m_overflow, "Mobile 375px horizontal overflow detected"
            mpage.screenshot(path=str(SHOT_DIR / "mobile-hero.png"))
            # Mobile nav toggle
            mpage.locator("#nav-toggle").click()
            assert mpage.evaluate("document.getElementById('nav-menu').classList.contains('is-open')")
            mpage.keyboard.press("Escape")
            assert not mpage.evaluate("document.getElementById('nav-menu').classList.contains('is-open')")
            # Thank-you page mobile nav toggle (Critical #4)
            mpage.goto(base + "/thank-you.html", wait_until="networkidle")
            assert mpage.locator("#nav-toggle").is_visible(), "thank-you.html missing mobile nav toggle at 375px"
            mctx.close()

            browser.close()
    finally:
        httpd.shutdown()

    assert not errors, f"Browser errors recorded: {errors}"
    print("ALL E2E BROWSER CHECKS PASSED (desktop 1440px, mobile 375px, filters, modal, stale hash, lightbox, wallpapers, thank-you)")


if __name__ == "__main__":
    run_checks()
