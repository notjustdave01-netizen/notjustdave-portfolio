#!/usr/bin/env python3
"""Render a 22-second 1080p SaaS-style kinetic typography & 3D motion-graphics promo video for NotJustDave."""

from __future__ import annotations

import functools
import http.server
import shutil
import socketserver
import subprocess
import tempfile
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE_DIR = Path("/home/antigravity/notjustdave/site")
OUT_MP4 = SITE_DIR / "assets" / "notjustdave-saas-promo.mp4"
SCRATCH = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/f1c41502-2a3f-415f-9799-5d3426fd6ce4/scratch"
)

FPS = 30
DURATION = 22.0
TOTAL_FRAMES = int(FPS * DURATION)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def capture_ui_plates(base: str, plates_dir: Path, browser) -> None:
    """Capture crisp real UI plates of the redesigned site for 3D motion-graphics compositing."""
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
    page = ctx.new_page()
    page.goto(base + "/", wait_until="networkidle")
    page.wait_for_selector("#portfolio .project-card")
    page.wait_for_selector("#photo-showcase .photo-tile")
    # Force all reveal elements visible for crisp captures
    page.evaluate("document.querySelectorAll('[data-reveal]').forEach(n => n.classList.add('is-visible'))")
    page.wait_for_timeout(300)

    # 1. Hero
    page.screenshot(path=str(plates_dir / "hero.jpg"), type="jpeg", quality=90)

    # 2. Disciplines
    page.evaluate("document.querySelector('#disciplines').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(250)
    page.screenshot(path=str(plates_dir / "disciplines.jpg"), type="jpeg", quality=90)

    # 3. Selected Work + Waka Abuja Case Study modal
    page.evaluate("window.location.hash = '#project=web-waka-abuja'")
    page.wait_for_selector("#project-dialog[open] .case-study-box")
    page.wait_for_timeout(300)
    page.screenshot(path=str(plates_dir / "casestudy.jpg"), type="jpeg", quality=90)
    page.keyboard.press("Escape")
    page.wait_for_timeout(200)

    # 4. Photography Showcase
    page.evaluate("document.querySelector('#photography').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(300)
    page.screenshot(path=str(plates_dir / "photography.jpg"), type="jpeg", quality=90)

    # 5. Contact (Time-Zone Overlap + Quick Brief Builder)
    page.evaluate("document.querySelector('#contact').scrollIntoView({behavior:'instant'})")
    page.locator('#brief-builder button[data-value="Videography"]').click()
    page.locator('#brief-builder button[data-value="Web & App Development"]').click()
    page.locator('#brief-builder button[data-value="AI-Enhanced Production"]').click()
    page.locator("#apply-brief").click()
    page.wait_for_timeout(250)
    page.screenshot(path=str(plates_dir / "contact.jpg"), type="jpeg", quality=90)

    ctx.close()


def build_motion_stage_html(site_base: str, plates_base: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    background: #06070a;
    color: #f4f1ea;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  #stage {{
    position: relative;
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    perspective: 1800px;
    background: radial-gradient(circle at 50% 40%, #101726 0%, #06070a 72%);
  }}
  /* Animated SaaS grid & ambient light orbs */
  .bg-grid {{
    position: absolute;
    inset: -200px;
    background-image:
      linear-gradient(rgba(77, 156, 255, 0.08) 1px, transparent 1px),
      linear-gradient(90deg, rgba(77, 156, 255, 0.08) 1px, transparent 1px);
    background-size: 72px 72px;
    mask-image: radial-gradient(circle at 50% 50%, black 25%, transparent 72%);
    will-change: transform, opacity;
  }}
  .orb {{
    position: absolute;
    border-radius: 50%;
    filter: blur(90px);
    pointer-events: none;
    will-change: transform, opacity;
  }}
  .orb-1 {{ width: 760px; height: 760px; background: rgba(77, 156, 255, 0.28); left: 180px; top: -180px; }}
  .orb-2 {{ width: 680px; height: 680px; background: rgba(124, 183, 255, 0.18); right: 120px; bottom: -220px; }}

  .scene {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    opacity: 0;
    pointer-events: none;
    will-change: transform, opacity;
  }}

  /* Scene 1: Kinetic Hook */
  .k-eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
    padding: 10px 22px;
    border-radius: 999px;
    background: rgba(77, 156, 255, 0.15);
    border: 1px solid rgba(77, 156, 255, 0.45);
    color: #7cb7ff;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-bottom: 34px;
  }}
  .k-dot {{ width: 10px; height: 10px; border-radius: 50%; background: #4d9cff; box-shadow: 0 0 16px #4d9cff; }}
  .mask-line {{ overflow: hidden; padding: 6px 16px; }}
  .k-big {{
    font-family: 'Instrument Serif', Georgia, serif;
    font-weight: 400;
    font-size: 148px;
    line-height: 0.96;
    letter-spacing: -0.025em;
    text-align: center;
    will-change: transform, opacity;
  }}
  .k-big em {{
    font-style: italic;
    background: linear-gradient(110deg, #7cb7ff, #4d9cff 50%, #cde3ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  .k-sub {{
    margin-top: 28px;
    font-size: 26px;
    font-weight: 500;
    color: #a8b2c4;
    letter-spacing: 0.02em;
  }}

  /* Scene 2: 3D Browser Window Showcase */
  .browser-wrap {{
    width: 1380px;
    border-radius: 24px;
    background: #12151d;
    border: 1px solid rgba(124, 183, 255, 0.32);
    box-shadow:
      0 60px 120px -25px rgba(0, 0, 0, 0.88),
      0 0 90px -20px rgba(77, 156, 255, 0.35);
    overflow: hidden;
    position: relative;
    transform-style: preserve-3d;
    will-change: transform, opacity;
  }}
  .browser-bar {{
    height: 46px;
    background: #181c26;
    border-bottom: 1px solid rgba(244, 241, 234, 0.08);
    display: flex;
    align-items: center;
    padding: 0 20px;
    gap: 10px;
  }}
  .win-dot {{ width: 12px; height: 12px; border-radius: 50%; background: rgba(244,241,234,0.2); }}
  .win-dot.r {{ background: #ff5f57; }}
  .win-dot.y {{ background: #febc2e; }}
  .win-dot.g {{ background: #28c840; }}
  .url-pill {{
    margin-left: auto;
    margin-right: auto;
    padding: 6px 28px;
    border-radius: 999px;
    background: rgba(6, 7, 10, 0.65);
    border: 1px solid rgba(244, 241, 234, 0.09);
    font-size: 13px;
    color: #9ba5b8;
    letter-spacing: 0.03em;
  }}
  .browser-body {{
    position: relative;
    width: 1380px;
    height: 780px;
    overflow: hidden;
  }}
  .browser-body img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: top center;
  }}
  .sheen {{
    position: absolute;
    inset: 0;
    background: linear-gradient(115deg, transparent 35%, rgba(255,255,255,0.16) 49%, transparent 62%);
    pointer-events: none;
    will-change: transform;
  }}
  .float-badge {{
    position: absolute;
    padding: 14px 24px;
    border-radius: 16px;
    background: rgba(15, 19, 28, 0.92);
    border: 1px solid rgba(77, 156, 255, 0.45);
    box-shadow: 0 24px 50px rgba(0, 0, 0, 0.65);
    font-size: 18px;
    font-weight: 700;
    color: #f4f1ea;
    display: flex;
    align-items: center;
    gap: 12px;
    will-change: transform, opacity;
  }}
  .float-badge span.accent {{ color: #7cb7ff; }}

  /* Animated Pen Tool vector overlay */
  #pen-svg {{
    position: absolute;
    width: 54px;
    height: 54px;
    z-index: 30;
    filter: drop-shadow(0 8px 18px rgba(77, 156, 255, 0.75));
    pointer-events: none;
    will-change: transform, opacity;
  }}

  /* Scene 3: Rapid Kinetic Discipline Blitz */
  .blitz-num {{
    font-size: 28px;
    font-weight: 800;
    letter-spacing: 0.22em;
    color: #4d9cff;
    margin-bottom: 18px;
  }}
  .blitz-word {{
    font-family: 'Instrument Serif', Georgia, serif;
    font-size: 168px;
    line-height: 0.95;
    letter-spacing: -0.025em;
    text-align: center;
    padding: 0 80px;
  }}
  .blitz-word.ai-glow {{
    font-style: italic;
    background: linear-gradient(110deg, #ffffff, #7cb7ff 45%, #4d9cff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 0 40px rgba(77, 156, 255, 0.55));
  }}
  .blitz-sub {{
    margin-top: 22px;
    font-size: 24px;
    color: #9ba5b8;
    font-weight: 500;
  }}
  .blitz-bar-wrap {{
    position: absolute;
    bottom: 92px;
    width: 560px;
    height: 4px;
    border-radius: 999px;
    background: rgba(244, 241, 234, 0.12);
    overflow: hidden;
  }}
  .blitz-bar {{
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #4d9cff, #7cb7ff);
  }}

  /* Scene 4: 3D Parallax Multi-Card Stack */
  .stack-stage {{
    position: relative;
    width: 1920px;
    height: 1080px;
    perspective: 1800px;
  }}
  .ui-card {{
    position: absolute;
    border-radius: 20px;
    overflow: hidden;
    background: #141822;
    border: 1px solid rgba(124, 183, 255, 0.35);
    box-shadow: 0 45px 95px -20px rgba(0, 0, 0, 0.85), 0 0 55px -15px rgba(77, 156, 255, 0.25);
    will-change: transform, opacity;
  }}
  .ui-card img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .ui-chip {{
    position: absolute;
    left: 22px;
    bottom: 22px;
    padding: 10px 18px;
    border-radius: 999px;
    background: rgba(8, 10, 15, 0.86);
    border: 1px solid rgba(77, 156, 255, 0.5);
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #7cb7ff;
  }}

  /* Scene 5: Global Trust */
  .trust-title {{
    font-family: 'Instrument Serif', serif;
    font-size: 128px;
    margin-bottom: 48px;
    text-align: center;
  }}
  .trust-title em {{ font-style: italic; color: #7cb7ff; }}
  .marquee-row {{
    display: flex;
    gap: 22px;
    white-space: nowrap;
    margin-bottom: 20px;
    will-change: transform;
  }}
  .org-pill {{
    padding: 18px 38px;
    border-radius: 999px;
    background: #141822;
    border: 1px solid rgba(244, 241, 234, 0.16);
    font-size: 26px;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: #f4f1ea;
  }}
  .org-pill.blue {{
    background: rgba(77, 156, 255, 0.16);
    border-color: rgba(77, 156, 255, 0.5);
    color: #7cb7ff;
  }}

  /* Scene 6: Studio Outro */
  .outro-logo {{
    height: 112px;
    width: auto;
    margin-bottom: 30px;
    filter: drop-shadow(0 0 36px rgba(77, 156, 255, 0.55));
  }}
  .outro-name {{
    font-size: 64px;
    font-weight: 800;
    letter-spacing: -0.03em;
    margin-bottom: 14px;
  }}
  .outro-role {{
    font-size: 26px;
    color: #a8b2c4;
    margin-bottom: 40px;
  }}
  .outro-url {{
    padding: 18px 42px;
    border-radius: 999px;
    background: #4d9cff;
    color: #06070a;
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -0.01em;
    box-shadow: 0 20px 60px rgba(77, 156, 255, 0.5);
  }}

  /* Subtle cinematic letterbox/progress line */
  #timeline-bar {{
    position: absolute;
    bottom: 0;
    left: 0;
    height: 4px;
    background: linear-gradient(90deg, #4d9cff, #7cb7ff);
    width: 0%;
    z-index: 50;
  }}
  #fade-overlay {{
    position: absolute;
    inset: 0;
    background: #06070a;
    opacity: 0;
    pointer-events: none;
    z-index: 60;
  }}
</style>
</head>
<body>
<div id="stage">
  <div class="bg-grid" id="bg-grid"></div>
  <div class="orb orb-1" id="orb-1"></div>
  <div class="orb orb-2" id="orb-2"></div>

  <!-- Scene 1: Kinetic Hook (0.0 - 3.2s) -->
  <section class="scene" id="s1">
    <div class="k-eyebrow" id="s1-eyebrow"><span class="k-dot"></span>Introducing NotJustDave · 2026</div>
    <div class="mask-line"><div class="k-big" id="s1-l1">One creative partner.</div></div>
    <div class="mask-line"><div class="k-big" id="s1-l2"><em>Seven</em> disciplines.</div></div>
    <p class="k-sub" id="s1-sub">Film · Videography · Motion &amp; 3D · Design · Photography · Web &amp; App · AI Production</p>
  </section>

  <!-- Scene 2: 3D Floating Hero Browser Reveal (3.2 - 7.6s) -->
  <section class="scene" id="s2">
    <div class="browser-wrap" id="s2-browser">
      <div class="browser-bar">
        <span class="win-dot r"></span><span class="win-dot y"></span><span class="win-dot g"></span>
        <span class="url-pill">https://notjustdave.netlify.app</span>
      </div>
      <div class="browser-body">
        <img src="{plates_base}/hero.jpg" alt="">
        <div class="sheen" id="s2-sheen"></div>
      </div>
    </div>
    <div class="float-badge" id="s2-badge1" style="left:110px; top:160px;">
      <span class="k-dot"></span> Multimedia Specialist · <span class="accent">Abuja / Worldwide</span>
    </div>
    <div class="float-badge" id="s2-badge2" style="right:110px; bottom:110px;">
      <span class="accent">✦</span> Custom Pen Tool &amp; Living 3D Cards
    </div>
    <svg id="pen-svg" viewBox="0 0 32 32" fill="none">
      <path d="M4.2 4.2L14.5 27.6L18.1 19.2L26.5 15.6L4.2 4.2Z" fill="#f4f1ea" stroke="#06070a" stroke-width="1.6" stroke-linejoin="round"/>
      <path d="M4.2 4.2L16.2 16.2" stroke="#06070a" stroke-width="1.6" stroke-linecap="round"/>
      <circle cx="16.4" cy="16.4" r="2.3" fill="#4d9cff" stroke="#06070a" stroke-width="1.2"/>
      <circle cx="4.2" cy="4.2" r="2.2" fill="#4d9cff"/>
    </svg>
  </section>

  <!-- Scene 3: Rapid Kinetic Discipline Blitz (7.6 - 12.2s) -->
  <section class="scene" id="s3">
    <div class="blitz-num" id="s3-num">01 / 07</div>
    <div class="blitz-word" id="s3-word">Videography</div>
    <div class="blitz-sub" id="s3-sub">Events · Corporate · Field Coverage</div>
    <div class="blitz-bar-wrap"><div class="blitz-bar" id="s3-bar"></div></div>
  </section>

  <!-- Scene 4: 3D Parallax UI Feature Stack (12.2 - 16.8s) -->
  <section class="scene" id="s4">
    <div class="stack-stage">
      <div class="ui-card" id="s4-c1" style="width:940px; height:580px; left:120px; top:110px;">
        <img src="{plates_base}/casestudy.jpg" alt="">
        <span class="ui-chip">Flagship Case Studies · Web &amp; App Dev</span>
      </div>
      <div class="ui-card" id="s4-c2" style="width:860px; height:540px; right:110px; top:160px;">
        <img src="{plates_base}/photography.jpg" alt="">
        <span class="ui-chip">19-Frame Editorial Photography Lightbox</span>
      </div>
      <div class="ui-card" id="s4-c3" style="width:960px; height:590px; left:480px; top:380px;">
        <img src="{plates_base}/contact.jpg" alt="">
        <span class="ui-chip">Live Time-Zone Overlap · Quick Brief Builder</span>
      </div>
    </div>
  </section>

  <!-- Scene 5: Global Institutional Trust (16.8 - 19.3s) -->
  <section class="scene" id="s5">
    <div class="k-eyebrow"><span class="k-dot"></span>International Proof</div>
    <h2 class="trust-title">Trusted <em>worldwide.</em></h2>
    <div class="marquee-row" id="s5-m1">
      <span class="org-pill blue">UNFPA</span>
      <span class="org-pill">UNICEF</span>
      <span class="org-pill blue">WORLD BANK</span>
      <span class="org-pill">IOM</span>
      <span class="org-pill blue">ECOWAS–EU</span>
      <span class="org-pill">MSI REPRODUCTIVE CHOICES</span>
      <span class="org-pill blue">ACCESS BANK</span>
    </div>
    <div class="marquee-row" id="s5-m2">
      <span class="org-pill">AFDB</span>
      <span class="org-pill blue">WAKA ABUJA</span>
      <span class="org-pill">GOMER FAITH LONDON</span>
      <span class="org-pill blue">AREMMIC</span>
      <span class="org-pill">TRINASOLAR 3D</span>
      <span class="org-pill blue">SID-US</span>
      <span class="org-pill">TETFAIR</span>
    </div>
  </section>

  <!-- Scene 6: Studio Outro (19.3 - 22.0s) -->
  <section class="scene" id="s6">
    <img class="outro-logo" id="s6-logo" src="{site_base}/assets/njd-mark.svg" alt="NotJustDave">
    <div class="outro-name" id="s6-name">NotJustDave</div>
    <div class="outro-role" id="s6-role">Multimedia Specialist · Web &amp; App Dev · AI-Enhanced Production</div>
    <div class="outro-url" id="s6-url">notjustdave.netlify.app ↗</div>
  </section>

  <div id="timeline-bar"></div>
  <div id="fade-overlay"></div>
</div>

<script>
const clamp = (v, a=0, b=1) => Math.max(a, Math.min(b, v));
const prog = (t, s, e) => clamp((t - s) / (e - s));
const easeOutExpo = (x) => x === 1 ? 1 : 1 - Math.pow(2, -10 * x);
const easeOutBack = (x) => {{ const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }};
const easeInOut = (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

const BLITZ = [
  ['01 / 07', 'Videography', 'Events · Corporate · Field Coverage', false],
  ['02 / 07', 'Film & Direction', 'Documentaries · Behaviour-Change Campaigns', false],
  ['03 / 07', 'Motion & 3D', 'After Effects · Blender · Cinema 4D', false],
  ['04 / 07', 'Brand & Design', 'Identity Systems · Editorial · Art Direction', false],
  ['05 / 07', 'Photography', 'Beauty · Fashion · Bridal · Studio Stills', false],
  ['06 / 07', 'Web & App Dev', 'Interactive Web Apps · Global Client Sites', false],
  ['07 / 07', 'AI-Enhanced Production', 'Runway · Midjourney · Firefly · ElevenLabs', true],
];

const $ = (id) => document.getElementById(id);

window.__renderFrame = (t) => {{
  // Global grid & orbs
  $('bg-grid').style.transform = `translate3d(${{-t * 18}}px, ${{-t * 12}}px, 0) scale(${{1 + Math.sin(t * 0.4) * 0.04}})`;
  $('orb-1').style.transform = `translate3d(${{Math.sin(t * 0.7) * 90}}px, ${{Math.cos(t * 0.5) * 60}}px, 0)`;
  $('orb-2').style.transform = `translate3d(${{Math.cos(t * 0.6) * -100}}px, ${{Math.sin(t * 0.4) * -70}}px, 0)`;
  $('timeline-bar').style.width = `${{(t / {DURATION}) * 100}}%`;

  // Global fade in/out
  let fade = 0;
  if (t < 0.35) fade = 1 - prog(t, 0, 0.35);
  else if (t > 21.1) fade = prog(t, 21.1, 22.0);
  $('fade-overlay').style.opacity = fade.toFixed(3);

  // Scene 1: 0.0 - 3.2s
  const s1In = easeOutExpo(prog(t, 0.0, 0.7));
  const s1Out = prog(t, 2.75, 3.2);
  $('s1').style.opacity = (s1In * (1 - s1Out)).toFixed(3);
  $('s1').style.transform = `scale(${{1 + s1Out * 0.12}})`;
  $('s1-eyebrow').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 0.05, 0.65))) * 30}}px)`;
  $('s1-l1').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 0.18, 0.9))) * 150}}px)`;
  $('s1-l2').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 0.55, 1.35))) * 150}}px)`;
  $('s1-sub').style.opacity = easeOutExpo(prog(t, 1.15, 1.85)).toFixed(3);
  $('s1-sub').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 1.15, 1.85))) * 28}}px)`;

  // Scene 2: 3.0 - 7.6s (3D Browser Hero + Pen Tool sweep)
  const s2In = easeOutExpo(prog(t, 3.05, 4.1));
  const s2Out = prog(t, 7.1, 7.6);
  $('s2').style.opacity = (s2In * (1 - s2Out)).toFixed(3);
  const s2Pan = easeInOut(prog(t, 3.1, 7.3));
  const rotY = -16 + s2Pan * 22;
  const rotX = 11 - s2Pan * 7;
  const scale2 = 0.84 + s2In * 0.16 + s2Out * 0.08;
  $('s2-browser').style.transform = `rotateY(${{rotY.toFixed(2)}}deg) rotateX(${{rotX.toFixed(2)}}deg) scale(${{scale2.toFixed(3)}})`;
  $('s2-sheen').style.transform = `translateX(${{-100 + s2Pan * 210}}%)`;

  const b1 = easeOutBack(prog(t, 3.7, 4.4));
  $('s2-badge1').style.opacity = clamp(b1).toFixed(3);
  $('s2-badge1').style.transform = `translateY(${{(1 - b1) * 40}}px)`;
  const b2 = easeOutBack(prog(t, 4.2, 4.9));
  $('s2-badge2').style.opacity = clamp(b2).toFixed(3);
  $('s2-badge2').style.transform = `translateY(${{(1 - b2) * 40}}px)`;

  // Pen Tool gliding across the hero mosaic
  const pSweep = easeInOut(prog(t, 3.8, 6.8));
  const px = 420 + pSweep * 960;
  const py = 540 - Math.sin(pSweep * Math.PI * 2) * 150;
  $('pen-svg').style.opacity = (prog(t, 3.6, 4.0) * (1 - s2Out)).toFixed(3);
  $('pen-svg').style.transform = `translate3d(${{px.toFixed(1)}}px, ${{py.toFixed(1)}}px, 80px) rotate(${{-8 + Math.sin(pSweep * 8) * 10}}deg)`;

  // Scene 3: 7.45 - 12.2s (Rapid Kinetic Discipline Blitz)
  const s3Vis = prog(t, 7.45, 7.7) * (1 - prog(t, 11.85, 12.2));
  $('s3').style.opacity = s3Vis.toFixed(3);
  const s3T = clamp((t - 7.5) / 4.5);
  // First 6 disciplines: 0.52s each, 7th (AI-Enhanced Production): holds last 1.4s
  let idx = 6;
  const rel = t - 7.5;
  if (rel < 3.12) idx = clamp(Math.floor(rel / 0.52), 0, 5);
  const [num, word, sub, isAi] = BLITZ[idx];
  const stepStart = idx < 6 ? idx * 0.52 : 3.12;
  const stepP = easeOutExpo(clamp((rel - stepStart) / 0.28));
  $('s3-num').textContent = num;
  $('s3-word').textContent = word;
  $('s3-word').className = isAi ? 'blitz-word ai-glow' : 'blitz-word';
  $('s3-word').style.transform = `scale(${{0.86 + stepP * 0.14}}) translateY(${{(1 - stepP) * 44}}px)`;
  $('s3-sub').textContent = sub;
  $('s3-sub').style.opacity = stepP.toFixed(3);
  $('s3-bar').style.width = `${{s3T * 100}}%`;

  // Scene 4: 12.05 - 16.8s (3D Parallax Multi-Card Stack)
  const s4Vis = prog(t, 12.05, 12.5) * (1 - prog(t, 16.35, 16.8));
  $('s4').style.opacity = s4Vis.toFixed(3);
  const c1 = easeOutExpo(prog(t, 12.1, 13.0));
  const c2 = easeOutExpo(prog(t, 12.8, 13.8));
  const c3 = easeOutExpo(prog(t, 13.6, 14.7));
  const drift = prog(t, 12.1, 16.7);
  $('s4-c1').style.opacity = c1.toFixed(3);
  $('s4-c1').style.transform = `translate3d(${{-180 * (1 - c1) - drift * 35}}px, ${{90 * (1 - c1)}}px, -80px) rotateY(12deg) rotateX(4deg)`;
  $('s4-c2').style.opacity = c2.toFixed(3);
  $('s4-c2').style.transform = `translate3d(${{180 * (1 - c2) + drift * 35}}px, ${{100 * (1 - c2)}}px, -30px) rotateY(-12deg) rotateX(4deg)`;
  $('s4-c3').style.opacity = c3.toFixed(3);
  $('s4-c3').style.transform = `translate3d(0px, ${{220 * (1 - c3) - drift * 30}}px, 60px) rotateX(${{12 - c3 * 8}}deg) scale(${{0.9 + c3 * 0.1}})`;

  // Scene 5: 16.65 - 19.35s (Global Trust Marquee)
  const s5Vis = prog(t, 16.65, 17.05) * (1 - prog(t, 18.95, 19.35));
  $('s5').style.opacity = s5Vis.toFixed(3);
  const mP = prog(t, 16.65, 19.35);
  $('s5-m1').style.transform = `translate3d(${{160 - mP * 320}}px, 0, 0)`;
  $('s5-m2').style.transform = `translate3d(${{-160 + mP * 320}}px, 0, 0)`;

  // Scene 6: 19.2 - 22.0s (Studio Outro)
  const s6Vis = easeOutExpo(prog(t, 19.2, 19.85));
  $('s6').style.opacity = s6Vis.toFixed(3);
  const logoS = easeOutBack(prog(t, 19.25, 20.0));
  $('s6-logo').style.transform = `scale(${{0.7 + logoS * 0.3}})`;
  $('s6-name').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 19.4, 20.1))) * 32}}px)`;
  $('s6-role').style.opacity = easeOutExpo(prog(t, 19.6, 20.25)).toFixed(3);
  const urlP = easeOutBack(prog(t, 19.85, 20.5));
  $('s6-url').style.opacity = clamp(urlP).toFixed(3);
  $('s6-url').style.transform = `scale(${{0.85 + urlP * 0.15}})`;
}};
</script>
</body>
</html>"""


def main() -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="njd-saas-"))
    plates_dir = tmp_dir / "plates"
    plates_dir.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)

    # Serve site/ and plates/ locally
    site_srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(SITE_DIR)))
    site_port = site_srv.server_address[1]
    threading.Thread(target=site_srv.serve_forever, daemon=True).start()

    plates_srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(plates_dir)))
    plates_port = plates_srv.server_address[1]
    threading.Thread(target=plates_srv.serve_forever, daemon=True).start()

    site_base = f"http://127.0.0.1:{site_port}"
    plates_base = f"http://127.0.0.1:{plates_port}"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
            print("Capturing live UI plates...")
            capture_ui_plates(site_base, plates_dir, browser)

            stage_page = browser.new_page(viewport={"width": 1920, "height": 1080})
            stage_page.set_content(build_motion_stage_html(site_base, plates_base), wait_until="networkidle")
            stage_page.wait_for_timeout(400)

            # Pipe deterministic 1920x1080 JPEG frames directly into FFmpeg for butter-smooth 30fps H.264
            ff = subprocess.Popen(
                [
                    "ffmpeg",
                    "-y",
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "mjpeg",
                    "-r",
                    str(FPS),
                    "-i",
                    "-",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "medium",
                    "-crf",
                    "20",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    "-an",
                    str(OUT_MP4),
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            sample_frames = {40: "saas-f1-hook.jpg", 150: "saas-f2-3dhero.jpg", 335: "saas-f3-ai.jpg", 440: "saas-f4-stack.jpg", 610: "saas-f5-outro.jpg"}
            print(f"Rendering {TOTAL_FRAMES} deterministic 1080p frames...")
            for frame_idx in range(TOTAL_FRAMES):
                t = frame_idx / FPS
                stage_page.evaluate(f"window.__renderFrame({t:.4f})")
                jpg = stage_page.screenshot(type="jpeg", quality=88)
                ff.stdin.write(jpg)
                if frame_idx in sample_frames:
                    (SCRATCH / sample_frames[frame_idx]).write_bytes(jpg)
                if (frame_idx + 1) % 150 == 0:
                    print(f"  rendered {frame_idx + 1}/{TOTAL_FRAMES} frames...")

            ff.stdin.close()
            ff.wait()
            if ff.returncode != 0:
                raise RuntimeError(f"FFmpeg exited with code {ff.returncode}")

            browser.close()
    finally:
        site_srv.shutdown()
        plates_srv.shutdown()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(f"SAAS PROMO READY: {OUT_MP4} ({OUT_MP4.stat().st_size // 1024} KB, {DURATION:.0f}s, 1920x1080 @ {FPS}fps)")


if __name__ == "__main__":
    main()
