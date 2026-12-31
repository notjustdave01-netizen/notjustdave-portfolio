#!/usr/bin/env python3
"""Generate a print-ready 5-slide 16:9 Capabilities Deck PDF matching the redesigned site."""

from __future__ import annotations

import functools
import http.server
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path("/home/antigravity/notjustdave/site")
OUT_PDF = SITE / "assets" / "notjustdave-capabilities-deck.pdf"
PREVIEW_SHOT = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/f1c41502-2a3f-415f-9799-5d3426fd6ce4/scratch/deck-cover.png"
)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def build_html(base: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  @page {{ size: 1280px 720px; margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #0b0c0f;
    color: #f4f1ea;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .slide {{
    width: 1280px;
    height: 720px;
    padding: 54px 64px;
    background: #0b0c0f;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .slide:last-child {{ page-break-after: auto; }}
  .glow {{
    position: absolute;
    width: 560px;
    height: 560px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(77,156,255,0.18), transparent 68%);
    pointer-events: none;
  }}
  .glow-tl {{ top: -180px; left: -160px; }}
  .glow-br {{ bottom: -220px; right: -140px; }}
  .top-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid rgba(244,241,234,0.1);
    padding-bottom: 16px;
    position: relative;
    z-index: 1;
  }}
  .brand {{
    display: flex;
    align-items: center;
    gap: 12px;
    font-weight: 700;
    font-size: 16px;
    letter-spacing: -0.02em;
  }}
  .brand img {{ height: 24px; width: auto; }}
  .meta-tag {{
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #7cb7ff;
  }}
  .eyebrow {{
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #4d9cff;
    margin-bottom: 14px;
  }}
  h1, h2 {{
    font-family: 'Instrument Serif', Georgia, serif;
    font-weight: 400;
    line-height: 1.02;
    letter-spacing: -0.02em;
  }}
  h1 {{ font-size: 70px; margin-bottom: 20px; }}
  h2 {{ font-size: 48px; margin-bottom: 14px; }}
  em {{ font-style: italic; color: #7cb7ff; }}
  .lead {{ font-size: 17px; color: #c6c9d1; line-height: 1.55; max-width: 48ch; }}
  .cover-grid {{
    display: grid;
    grid-template-columns: 1.06fr 0.94fr;
    gap: 44px;
    align-items: center;
    flex: 1;
    position: relative;
    z-index: 1;
  }}
  .mosaic {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    height: 490px;
  }}
  .col {{ display: flex; flex-direction: column; gap: 14px; }}
  .tile {{
    flex: 1;
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid rgba(244,241,234,0.12);
    position: relative;
  }}
  .tile.tall {{ flex: 1.35; }}
  .tile img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 22%; }}
  .tile-lbl {{
    position: absolute;
    left: 10px;
    bottom: 10px;
    background: rgba(11,12,15,0.82);
    border: 1px solid rgba(244,241,234,0.15);
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }}
  .foot-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid rgba(244,241,234,0.1);
    padding-top: 14px;
    font-size: 12px;
    color: #8f95a3;
    position: relative;
    z-index: 1;
  }}
  .grid-6 {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-top: 18px;
  }}
  .card {{
    background: #171a21;
    border: 1px solid rgba(244,241,234,0.1);
    border-radius: 14px;
    padding: 20px 22px;
  }}
  .card.ai {{
    background: linear-gradient(155deg, rgba(77,156,255,0.16), #171a21 62%);
    border-color: rgba(77,156,255,0.42);
  }}
  .card-num {{ font-size: 11px; color: #7cb7ff; font-weight: 700; letter-spacing: 0.08em; margin-bottom: 8px; display: block; }}
  .card h3 {{ font-size: 17px; font-weight: 700; margin-bottom: 6px; }}
  .card p {{ font-size: 13px; color: #c6c9d1; line-height: 1.5; }}
  .cases-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-top: 18px;
  }}
  .case-card {{
    background: #171a21;
    border: 1px solid rgba(244,241,234,0.1);
    border-radius: 14px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .case-card img {{ width: 100%; height: 195px; object-fit: cover; object-position: center 22%; }}
  .case-body {{ padding: 18px 20px; }}
  .case-body small {{ color: #7cb7ff; font-size: 10px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; }}
  .case-body h3 {{ font-size: 18px; margin: 6px 0 8px; }}
  .case-body p {{ font-size: 12.5px; color: #c6c9d1; line-height: 1.5; }}
  .photo-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-top: 20px;
  }}
  .photo-frame {{
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid rgba(244,241,234,0.12);
    height: 350px;
  }}
  .photo-frame img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 20%; }}
  .pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 18px;
  }}
  .pill {{
    padding: 8px 16px;
    border-radius: 999px;
    background: #171a21;
    border: 1px solid rgba(244,241,234,0.14);
    font-size: 13px;
    font-weight: 600;
    color: #f4f1ea;
  }}
  .contact-grid {{
    display: grid;
    grid-template-columns: 1.1fr 0.9fr;
    gap: 44px;
    align-items: center;
    flex: 1;
    position: relative;
    z-index: 1;
  }}
  .portrait {{
    border-radius: 18px;
    overflow: hidden;
    border: 1px solid rgba(244,241,234,0.14);
    height: 460px;
  }}
  .portrait img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 18%; }}
  .contact-link {{
    font-family: 'Instrument Serif', serif;
    font-size: 38px;
    color: #7cb7ff;
    margin: 22px 0 10px;
    display: block;
  }}
  .steps {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 24px; }}
  .step {{ background: #171a21; border: 1px solid rgba(244,241,234,0.1); border-radius: 12px; padding: 14px; }}
  .step strong {{ display: block; font-size: 13px; margin: 4px 0; }}
  .step span {{ font-size: 11.5px; color: #c6c9d1; }}
</style>
</head>
<body>
  <!-- Slide 1: Cover -->
  <section class="slide">
    <div class="glow glow-tl"></div>
    <div class="top-bar">
      <div class="brand"><img src="{base}/assets/njd-mark.svg" alt=""><span>NotJustDave</span></div>
      <span class="meta-tag">Capabilities Deck · 2026</span>
    </div>
    <div class="cover-grid">
      <div>
        <p class="eyebrow">AI-Native Creative Direction &amp; Agentic Production</p>
        <h1>AI-native direction across <em>film, motion, design &amp; digital.</em></h1>
        <p class="lead">David Olabode Oluwatimilehin — partnering with international agencies, UN/development organizations, and ambitious brands through AI-native creative direction and agentic production pipelines.</p>
      </div>
      <div class="mosaic">
        <div class="col">
          <div class="tile"><img src="{base}/assets/unfpa.webp" alt=""><span class="tile-lbl">Film &amp; Videography</span></div>
          <div class="tile tall"><img src="{base}/assets/aremmic-sweet-communion-brejnrjx.jpg" alt=""><span class="tile-lbl">Brand &amp; Design</span></div>
        </div>
        <div class="col">
          <div class="tile tall"><img src="{base}/assets/thumbs/photo-14Y8VJB0cyDvQPGu7ZLm7JVkON05gNzMd.jpg" alt=""><span class="tile-lbl">Photography</span></div>
          <div class="tile"><img src="{base}/assets/trinasolar-aerial-bp3ssrzm.png" alt=""><span class="tile-lbl">Motion &amp; 3D</span></div>
        </div>
      </div>
    </div>
    <div class="foot-bar">
      <span>notjustdave.netlify.app</span>
      <span>UNFPA · UNICEF · IOM · World Bank · ECOWAS–EU · MSI · Access Bank</span>
      <span>01 / 05</span>
    </div>
  </section>

  <!-- Slide 2: Six Capabilities + AI-Enhanced Production -->
  <section class="slide">
    <div class="glow glow-br"></div>
    <div class="top-bar">
      <div class="brand"><img src="{base}/assets/njd-mark.svg" alt=""><span>NotJustDave</span></div>
      <span class="meta-tag">01 / Disciplines &amp; Skill Set</span>
    </div>
    <div style="position:relative;z-index:1;">
      <h2>Seven capabilities. <em>One coherent vision.</em></h2>
      <p class="lead">End-to-end visual and digital production from a single multidisciplinary specialist—combining craft with modern AI production tools.</p>
      <div class="grid-6">
        <div class="card"><span class="card-num">01 · ON-LOCATION</span><h3>Videography</h3><p>Event coverage, corporate &amp; commercial shoots, executive interviews, field capture, and fast-turnaround recaps.</p></div>
        <div class="card"><span class="card-num">02 · NARRATIVE</span><h3>Film &amp; Direction</h3><p>Story-driven documentaries, behaviour-change campaigns, and institutional films directed from treatment through colour.</p></div>
        <div class="card"><span class="card-num">03 · 2D / 3D</span><h3>Motion &amp; 3D</h3><p>Title sequences, brand animations, campaign explainers, and 3D spatial visuals in After Effects, Blender &amp; Cinema 4D.</p></div>
        <div class="card"><span class="card-num">04 · IDENTITY</span><h3>Brand &amp; Graphic Design</h3><p>Visual identities, campaign systems, editorial print, packaging concepts, music art direction, and social visuals.</p></div>
        <div class="card"><span class="card-num">05 · STILLS</span><h3>Photography</h3><p>Editorial, beauty, fashion, bridal, and studio portraiture with intentional lighting and colour retouching.</p></div>
        <div class="card"><span class="card-num">06 · DIGITAL</span><h3>Web &amp; App Development</h3><p>Responsive websites, interactive web applications (incl. Waka Abuja), landing pages, and custom digital builds.</p></div>
        <div class="card ai" style="grid-column: 1 / -1; display:flex; align-items:center; justify-content:space-between; gap:24px; padding:14px 22px;">
          <div><span class="card-num" style="margin-bottom:4px;">07 · MODERN PRODUCTION EDGE</span><h3 style="margin-bottom:2px;">AI-Enhanced Production</h3><p>Integrating AI video and image tools (Runway, Midjourney, Adobe Firefly, ElevenLabs) into video production, motion, and design.</p></div>
        </div>
      </div>
    </div>
    <div class="foot-bar">
      <span>Toolkit: Premiere Pro · After Effects · Audition · Photoshop · Illustrator · Blender · Cinema 4D · Runway · Midjourney · Firefly · ElevenLabs</span>
      <span>02 / 05</span>
    </div>
  </section>

  <!-- Slide 3: Flagship Case Studies -->
  <section class="slide">
    <div class="top-bar">
      <div class="brand"><img src="{base}/assets/njd-mark.svg" alt=""><span>NotJustDave</span></div>
      <span class="meta-tag">02 / Flagship Case Studies</span>
    </div>
    <div>
      <h2>Selected <em>Case Studies.</em></h2>
      <div class="cases-grid">
        <div class="case-card">
          <img src="{base}/assets/unfpa.webp" alt="">
          <div class="case-body">
            <small>Film &amp; Direction · UN &amp; Development</small>
            <h3>UNFPA Nigeria — Livelihoods</h3>
            <p><strong>Role:</strong> Director, Cinematographer &amp; Editor. Field-level livelihoods documentary crafted for international development stakeholders and public advocacy channels.</p>
          </div>
        </div>
        <div class="case-card">
          <img src="{base}/assets/aremmic-sweet-communion-brejnrjx.jpg" alt="">
          <div class="case-body">
            <small>Brand &amp; Visual Direction</small>
            <h3>Aremmic — Sweet Communion</h3>
            <p><strong>Role:</strong> Creative &amp; Visual Director. Unified 10-piece visual direction suite spanning release cover art, event visuals, and multi-format social collateral.</p>
          </div>
        </div>
        <div class="case-card">
          <img src="{base}/assets/trinasolar-aerial-bp3ssrzm.png" alt="">
          <div class="case-body">
            <small>Motion &amp; 3D · Spatial Design</small>
            <h3>TrinaSolar — 3D Exhibition</h3>
            <p><strong>Role:</strong> 3D &amp; Spatial Designer. Presentation-ready 3D booth and aerial exhibition concepts enabling rapid stakeholder sign-off before fabrication.</p>
          </div>
        </div>
      </div>
    </div>
    <div class="foot-bar">
      <span>Full interactive archive of 69+ projects at notjustdave.netlify.app</span>
      <span>03 / 05</span>
    </div>
  </section>

  <!-- Slide 4: Photography & Global Institutional Trust -->
  <section class="slide">
    <div class="top-bar">
      <div class="brand"><img src="{base}/assets/njd-mark.svg" alt=""><span>NotJustDave</span></div>
      <span class="meta-tag">03 / Photography &amp; Global Impact</span>
    </div>
    <div>
      <h2>Stills with <em>presence</em> &amp; global trust.</h2>
      <div class="photo-row">
        <div class="photo-frame"><img src="{base}/assets/thumbs/photo-14Y8VJB0cyDvQPGu7ZLm7JVkON05gNzMd.jpg" alt=""></div>
        <div class="photo-frame"><img src="{base}/assets/thumbs/photo-1T48iMCmw8tpzleFUslAp_4hnXrBXIx70.jpg" alt=""></div>
        <div class="photo-frame"><img src="{base}/assets/thumbs/photo-1fNUyl8fwlcPhZat__hh0GDpo1IYD9anA.jpg" alt=""></div>
        <div class="photo-frame"><img src="{base}/assets/thumbs/photo-1_16W2N9gK_4dtnwHIrE3V2dtotqXUa1v.jpg" alt=""></div>
      </div>
      <div class="pills">
        <span class="pill">UNICEF</span>
        <span class="pill">UNFPA</span>
        <span class="pill">IOM</span>
        <span class="pill">World Bank</span>
        <span class="pill">ECOWAS–EU</span>
        <span class="pill">MSI Reproductive Choices</span>
        <span class="pill">AfDB</span>
        <span class="pill">Access Bank</span>
      </div>
    </div>
    <div class="foot-bar">
      <span>19 curated editorial, beauty, fashion &amp; bridal portraits online</span>
      <span>04 / 05</span>
    </div>
  </section>

  <!-- Slide 5: Remote Collaboration & Contact -->
  <section class="slide">
    <div class="glow glow-tl"></div>
    <div class="top-bar">
      <div class="brand"><img src="{base}/assets/njd-mark.svg" alt=""><span>NotJustDave</span></div>
      <span class="meta-tag">04 / Let’s Work Together</span>
    </div>
    <div class="contact-grid">
      <div>
        <p class="eyebrow">Abuja, Nigeria (WAT / UTC+1) · Worldwide</p>
        <h2>Let’s build your <em>next visual story.</em></h2>
        <p class="lead">Available for international remote commissions, ongoing retainer partnerships, and on-location shoots across Nigeria and West Africa.</p>
        <span class="contact-link">notjustdave01@gmail.com</span>
        <p style="font-size:15px;color:#c6c9d1;">+234 703 914 1502 &nbsp;·&nbsp; https://notjustdave.netlify.app</p>
        <div class="steps">
          <div class="step"><span class="card-num">01 / ALIGN</span><strong>Brief &amp; Direction</strong><span>Clear scope &amp; milestones across time zones.</span></div>
          <div class="step"><span class="card-num">02 / PRODUCE</span><strong>Craft &amp; AI Speed</strong><span>Capture, design, motion &amp; rapid iteration.</span></div>
          <div class="step"><span class="card-num">03 / DELIVER</span><strong>Multi-Format</strong><span>Broadcast, web, print &amp; social masters.</span></div>
        </div>
      </div>
      <div class="portrait">
        <img src="{base}/assets/portrait-bvydjiyy.jpg" alt="David Olabode Oluwatimilehin">
      </div>
    </div>
    <div class="foot-bar">
      <span>© 2026 NotJustDave · David Olabode Oluwatimilehin</span>
      <span>05 / 05</span>
    </div>
  </section>
</body>
</html>"""


def main() -> None:
    httpd = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(SITE)))
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.set_content(build_html(base), wait_until="networkidle")
            page.wait_for_timeout(400)
            PREVIEW_SHOT.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(PREVIEW_SHOT))
            page.pdf(
                path=str(OUT_PDF),
                width="1280px",
                height="720px",
                print_background=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            )
            browser.close()
    finally:
        httpd.shutdown()
    print(f"Generated {OUT_PDF} ({OUT_PDF.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
