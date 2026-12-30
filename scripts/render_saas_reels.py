#!/usr/bin/env python3
"""Render a 22-second 1080x1920 (9:16) vertical SaaS-style Reels/TikTok motion-graphics promo for NotJustDave."""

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
OUT_MP4 = SITE_DIR / "assets" / "notjustdave-saas-reels-9x16.mp4"
SCRATCH = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/f1c41502-2a3f-415f-9799-5d3426fd6ce4/scratch"
)

FPS = 30
DURATION = 22.0
TOTAL_FRAMES = int(FPS * DURATION)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def capture_mobile_plates(base: str, plates_dir: Path, browser) -> None:
    """Capture crisp 2x retina mobile UI plates (430x880) of the redesigned site for 9:16 compositing."""
    ctx = browser.new_context(viewport={"width": 430, "height": 880}, device_scale_factor=2)
    page = ctx.new_page()
    page.goto(base + "/", wait_until="networkidle")
    page.wait_for_selector("#portfolio .project-card")
    page.wait_for_selector("#photo-showcase .photo-tile")
    page.evaluate("document.querySelectorAll('[data-reveal]').forEach(n => n.classList.add('is-visible'))")
    page.wait_for_timeout(300)

    # 1. Mobile Hero (top + mosaic)
    page.screenshot(path=str(plates_dir / "m-hero.jpg"), type="jpeg", quality=90)

    # 2. Waka Abuja Case Study modal on mobile
    page.evaluate("window.location.hash = '#project=web-waka-abuja'")
    page.wait_for_selector("#project-dialog[open] .case-study-box")
    page.wait_for_timeout(300)
    page.screenshot(path=str(plates_dir / "m-casestudy.jpg"), type="jpeg", quality=90)
    page.keyboard.press("Escape")
    page.wait_for_timeout(200)

    # 3. Mobile Photography Showcase
    page.evaluate("document.querySelector('#photography').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(300)
    page.screenshot(path=str(plates_dir / "m-photo.jpg"), type="jpeg", quality=90)

    # 4. Mobile Contact (Time-Zone Overlap + Quick Brief Builder)
    page.evaluate("document.querySelector('#contact').scrollIntoView({behavior:'instant'})")
    page.locator('#brief-builder button[data-value="Videography"]').click()
    page.locator('#brief-builder button[data-value="Web & App Development"]').click()
    page.locator('#brief-builder button[data-value="AI-Enhanced Production"]').click()
    page.locator("#apply-brief").click()
    page.wait_for_timeout(250)
    page.evaluate("document.querySelector('#tz-card').scrollIntoView({behavior:'instant'})")
    page.wait_for_timeout(150)
    page.screenshot(path=str(plates_dir / "m-contact.jpg"), type="jpeg", quality=90)

    ctx.close()


def build_reels_stage_html(site_base: str, plates_base: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background: #06070a;
    color: #f4f1ea;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  #stage {{
    position: relative;
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    perspective: 1800px;
    background: radial-gradient(circle at 50% 38%, #10192b 0%, #06070a 68%);
  }}
  .bg-grid {{
    position: absolute;
    inset: -240px;
    background-image:
      linear-gradient(rgba(77, 156, 255, 0.085) 1px, transparent 1px),
      linear-gradient(90deg, rgba(77, 156, 255, 0.085) 1px, transparent 1px);
    background-size: 68px 68px;
    mask-image: radial-gradient(circle at 50% 50%, black 22%, transparent 72%);
    will-change: transform;
  }}
  .orb {{
    position: absolute;
    border-radius: 50%;
    filter: blur(95px);
    pointer-events: none;
    will-change: transform;
  }}
  .orb-1 {{ width: 720px; height: 720px; background: rgba(77, 156, 255, 0.30); left: -140px; top: 180px; }}
  .orb-2 {{ width: 660px; height: 660px; background: rgba(124, 183, 255, 0.20); right: -140px; bottom: 260px; }}

  /* Keep primary content inside Reels/TikTok safe zone (top 180px / bottom 280px clear) */
  .scene {{
    position: absolute;
    inset: 0;
    padding: 180px 72px 260px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    opacity: 0;
    pointer-events: none;
    will-change: transform, opacity;
  }}

  /* Scene 1: Vertical Kinetic Hook */
  .k-eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
    padding: 12px 24px;
    border-radius: 999px;
    background: rgba(77, 156, 255, 0.16);
    border: 1px solid rgba(77, 156, 255, 0.48);
    color: #7cb7ff;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    margin-bottom: 42px;
  }}
  .k-dot {{ width: 11px; height: 11px; border-radius: 50%; background: #4d9cff; box-shadow: 0 0 18px #4d9cff; }}
  .mask-line {{ overflow: hidden; padding: 6px 12px; }}
  .k-big {{
    font-family: 'Instrument Serif', Georgia, serif;
    font-weight: 400;
    font-size: 144px;
    line-height: 0.94;
    letter-spacing: -0.025em;
    text-align: center;
    will-change: transform;
  }}
  .k-big em {{
    font-style: italic;
    background: linear-gradient(110deg, #7cb7ff, #4d9cff 52%, #d4e8ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  .k-sub {{
    margin-top: 40px;
    font-size: 26px;
    font-weight: 500;
    color: #a8b2c4;
    text-align: center;
    line-height: 1.5;
    max-width: 28ch;
  }}

  /* Scene 2: 3D Floating Phone Bezel */
  .phone-wrap {{
    width: 660px;
    height: 1320px;
    padding: 18px;
    border-radius: 64px;
    background: linear-gradient(145deg, #252b3b, #0e1118 55%, #1d2433);
    border: 2px solid rgba(124, 183, 255, 0.42);
    box-shadow:
      0 70px 140px -25px rgba(0, 0, 0, 0.92),
      0 0 100px -20px rgba(77, 156, 255, 0.4);
    position: relative;
    transform-style: preserve-3d;
    will-change: transform;
  }}
  .phone-island {{
    position: absolute;
    top: 32px;
    left: 50%;
    transform: translateX(-50%);
    width: 150px;
    height: 32px;
    border-radius: 999px;
    background: #06070a;
    z-index: 5;
  }}
  .phone-screen {{
    width: 100%;
    height: 100%;
    border-radius: 48px;
    overflow: hidden;
    position: relative;
    background: #0b0c0f;
  }}
  .phone-screen img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: top center;
  }}
  .sheen {{
    position: absolute;
    inset: 0;
    background: linear-gradient(118deg, transparent 34%, rgba(255,255,255,0.18) 49%, transparent 64%);
    pointer-events: none;
    will-change: transform;
  }}
  .float-badge {{
    position: absolute;
    padding: 16px 26px;
    border-radius: 18px;
    background: rgba(14, 18, 28, 0.94);
    border: 1px solid rgba(77, 156, 255, 0.5);
    box-shadow: 0 24px 55px rgba(0, 0, 0, 0.72);
    font-size: 20px;
    font-weight: 700;
    color: #f4f1ea;
    display: flex;
    align-items: center;
    gap: 12px;
    will-change: transform, opacity;
  }}
  .float-badge .accent {{ color: #7cb7ff; }}
  #pen-svg {{
    position: absolute;
    width: 62px;
    height: 62px;
    z-index: 30;
    filter: drop-shadow(0 8px 20px rgba(77, 156, 255, 0.8));
    pointer-events: none;
    will-change: transform, opacity;
  }}

  /* Scene 3: Vertical Kinetic Discipline Blitz */
  .blitz-num {{
    font-size: 30px;
    font-weight: 800;
    letter-spacing: 0.24em;
    color: #4d9cff;
    margin-bottom: 24px;
  }}
  .blitz-word {{
    font-family: 'Instrument Serif', Georgia, serif;
    font-size: 148px;
    line-height: 0.94;
    letter-spacing: -0.025em;
    text-align: center;
  }}
  .blitz-word.ai-glow {{
    font-style: italic;
    background: linear-gradient(110deg, #ffffff, #7cb7ff 45%, #4d9cff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 0 44px rgba(77, 156, 255, 0.6));
  }}
  .blitz-sub {{
    margin-top: 28px;
    font-size: 26px;
    color: #9ba5b8;
    font-weight: 500;
    text-align: center;
  }}
  .blitz-bar-wrap {{
    position: absolute;
    bottom: 320px;
    width: 640px;
    height: 5px;
    border-radius: 999px;
    background: rgba(244, 241, 234, 0.14);
    overflow: hidden;
  }}
  .blitz-bar {{
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #4d9cff, #7cb7ff);
  }}

  /* Scene 4: 3-Layer Vertical Mobile UI Cascade */
  .stack-stage {{
    position: relative;
    width: 1080px;
    height: 1920px;
    perspective: 1800px;
  }}
  .ui-card {{
    position: absolute;
    border-radius: 34px;
    overflow: hidden;
    background: #141822;
    border: 2px solid rgba(124, 183, 255, 0.38);
    box-shadow: 0 50px 100px -20px rgba(0, 0, 0, 0.9), 0 0 60px -15px rgba(77, 156, 255, 0.28);
    will-change: transform, opacity;
  }}
  .ui-card img {{ width: 100%; height: 100%; object-fit: cover; object-position: top center; display: block; }}
  .ui-chip {{
    position: absolute;
    left: 20px;
    bottom: 20px;
    padding: 12px 20px;
    border-radius: 999px;
    background: rgba(8, 10, 15, 0.9);
    border: 1px solid rgba(77, 156, 255, 0.55);
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #7cb7ff;
  }}

  /* Scene 5: Global Trust */
  .trust-title {{
    font-family: 'Instrument Serif', serif;
    font-size: 132px;
    line-height: 0.95;
    margin-bottom: 54px;
    text-align: center;
  }}
  .trust-title em {{ font-style: italic; color: #7cb7ff; }}
  .marquee-row {{
    display: flex;
    gap: 20px;
    white-space: nowrap;
    margin-bottom: 22px;
    will-change: transform;
  }}
  .org-pill {{
    padding: 20px 38px;
    border-radius: 999px;
    background: #141822;
    border: 1px solid rgba(244, 241, 234, 0.18);
    font-size: 28px;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: #f4f1ea;
  }}
  .org-pill.blue {{
    background: rgba(77, 156, 255, 0.18);
    border-color: rgba(77, 156, 255, 0.52);
    color: #7cb7ff;
  }}

  /* Scene 6: Studio Outro */
  .outro-logo {{
    height: 128px;
    width: auto;
    margin-bottom: 36px;
    filter: drop-shadow(0 0 42px rgba(77, 156, 255, 0.6));
  }}
  .outro-name {{
    font-size: 74px;
    font-weight: 800;
    letter-spacing: -0.03em;
    margin-bottom: 16px;
    text-align: center;
  }}
  .outro-role {{
    font-size: 28px;
    color: #a8b2c4;
    margin-bottom: 48px;
    text-align: center;
    line-height: 1.4;
    max-width: 24ch;
  }}
  .outro-url {{
    padding: 22px 46px;
    border-radius: 999px;
    background: #4d9cff;
    color: #06070a;
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -0.01em;
    box-shadow: 0 22px 64px rgba(77, 156, 255, 0.55);
  }}

  #timeline-bar {{
    position: absolute;
    top: 0;
    left: 0;
    height: 6px;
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
    <div class="k-eyebrow" id="s1-eyebrow"><span class="k-dot"></span>NotJustDave · 2026</div>
    <div class="mask-line"><div class="k-big" id="s1-l1">One creative</div></div>
    <div class="mask-line"><div class="k-big" id="s1-l2">partner.</div></div>
    <div class="mask-line" style="margin-top:16px;"><div class="k-big" id="s1-l3"><em>Seven</em></div></div>
    <div class="mask-line"><div class="k-big" id="s1-l4">disciplines.</div></div>
    <p class="k-sub" id="s1-sub">Film · Videography · Motion &amp; 3D · Design · Photography · Web &amp; App · AI Production</p>
  </section>

  <!-- Scene 2: 3D Floating Mobile Reveal (3.2 - 7.6s) -->
  <section class="scene" id="s2">
    <div class="phone-wrap" id="s2-phone">
      <div class="phone-island"></div>
      <div class="phone-screen">
        <img src="{plates_base}/m-hero.jpg" alt="">
        <div class="sheen" id="s2-sheen"></div>
      </div>
    </div>
    <div class="float-badge" id="s2-badge1" style="left:60px; top:240px;">
      <span class="k-dot"></span> Multimedia Specialist · <span class="accent">Worldwide</span>
    </div>
    <div class="float-badge" id="s2-badge2" style="right:60px; bottom:290px;">
      <span class="accent">✦</span> Pen Tool &amp; Living 3D Cards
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

  <!-- Scene 4: 3-Layer Vertical Mobile UI Cascade (12.2 - 16.8s) -->
  <section class="scene" id="s4" style="padding:0;">
    <div class="stack-stage">
      <div class="ui-card" id="s4-c1" style="width:620px; height:860px; left:68px; top:190px;">
        <img src="{plates_base}/m-casestudy.jpg" alt="">
        <span class="ui-chip">Case Studies · Web &amp; App</span>
      </div>
      <div class="ui-card" id="s4-c2" style="width:600px; height:840px; right:68px; top:480px;">
        <img src="{plates_base}/m-photo.jpg" alt="">
        <span class="ui-chip">19-Frame Photography</span>
      </div>
      <div class="ui-card" id="s4-c3" style="width:660px; height:860px; left:210px; top:820px;">
        <img src="{plates_base}/m-contact.jpg" alt="">
        <span class="ui-chip">Time-Zone Overlap · Brief Builder</span>
      </div>
    </div>
  </section>

  <!-- Scene 5: Global Trust (16.8 - 19.3s) -->
  <section class="scene" id="s5">
    <div class="k-eyebrow"><span class="k-dot"></span>International Proof</div>
    <h2 class="trust-title">Trusted<br><em>worldwide.</em></h2>
    <div class="marquee-row" id="s5-m1">
      <span class="org-pill blue">UNFPA</span>
      <span class="org-pill">UNICEF</span>
      <span class="org-pill blue">WORLD BANK</span>
      <span class="org-pill">IOM</span>
      <span class="org-pill blue">ECOWAS–EU</span>
    </div>
    <div class="marquee-row" id="s5-m2">
      <span class="org-pill">MSI</span>
      <span class="org-pill blue">ACCESS BANK</span>
      <span class="org-pill">AFDB</span>
      <span class="org-pill blue">WAKA ABUJA</span>
      <span class="org-pill">GOMER FAITH LONDON</span>
    </div>
    <div class="marquee-row" id="s5-m3">
      <span class="org-pill blue">AREMMIC</span>
      <span class="org-pill">TRINASOLAR 3D</span>
      <span class="org-pill blue">SID-US</span>
      <span class="org-pill">TETFAIR</span>
      <span class="org-pill blue">MOURITHA</span>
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
  ['02 / 07', 'Film &\\nDirection', 'Documentaries · Global Campaigns', false],
  ['03 / 07', 'Motion\\n& 3D', 'After Effects · Blender · Cinema 4D', false],
  ['04 / 07', 'Brand &\\nDesign', 'Identity · Editorial · Art Direction', false],
  ['05 / 07', 'Photography', 'Beauty · Fashion · Bridal · Studio', false],
  ['06 / 07', 'Web &\\nApp Dev', 'Interactive Web Apps · Global Sites', false],
  ['07 / 07', 'AI-Enhanced\\nProduction', 'Runway · Midjourney · Firefly · ElevenLabs', true],
];

const $ = (id) => document.getElementById(id);

window.__renderFrame = (t) => {{
  $('bg-grid').style.transform = `translate3d(${{-t * 14}}px, ${{-t * 22}}px, 0) scale(${{1 + Math.sin(t * 0.4) * 0.04}})`;
  $('orb-1').style.transform = `translate3d(${{Math.sin(t * 0.7) * 70}}px, ${{Math.cos(t * 0.5) * 90}}px, 0)`;
  $('orb-2').style.transform = `translate3d(${{Math.cos(t * 0.6) * -75}}px, ${{Math.sin(t * 0.4) * -90}}px, 0)`;
  $('timeline-bar').style.width = `${{(t / {DURATION}) * 100}}%`;

  let fade = 0;
  if (t < 0.35) fade = 1 - prog(t, 0, 0.35);
  else if (t > 21.1) fade = prog(t, 21.1, 22.0);
  $('fade-overlay').style.opacity = fade.toFixed(3);

  // Scene 1: 0.0 - 3.2s
  const s1In = easeOutExpo(prog(t, 0.0, 0.65));
  const s1Out = prog(t, 2.75, 3.2);
  $('s1').style.opacity = (s1In * (1 - s1Out)).toFixed(3);
  $('s1').style.transform = `scale(${{1 + s1Out * 0.12}})`;
  $('s1-eyebrow').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 0.05, 0.6))) * 30}}px)`;
  $('s1-l1').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 0.12, 0.8))) * 150}}px)`;
  $('s1-l2').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 0.28, 0.95))) * 150}}px)`;
  $('s1-l3').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 0.52, 1.25))) * 150}}px)`;
  $('s1-l4').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 0.68, 1.4))) * 150}}px)`;
  $('s1-sub').style.opacity = easeOutExpo(prog(t, 1.2, 1.9)).toFixed(3);
  $('s1-sub').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 1.2, 1.9))) * 28}}px)`;

  // Scene 2: 3.05 - 7.6s (3D Floating Mobile Reveal + Pen Tool)
  const s2In = easeOutExpo(prog(t, 3.05, 4.1));
  const s2Out = prog(t, 7.1, 7.6);
  $('s2').style.opacity = (s2In * (1 - s2Out)).toFixed(3);
  const s2Pan = easeInOut(prog(t, 3.1, 7.3));
  const rotY = -18 + s2Pan * 28;
  const rotX = 10 - s2Pan * 7;
  const sc2 = 0.82 + s2In * 0.14 + s2Out * 0.08;
  $('s2-phone').style.transform = `rotateY(${{rotY.toFixed(2)}}deg) rotateX(${{rotX.toFixed(2)}}deg) scale(${{sc2.toFixed(3)}})`;
  $('s2-sheen').style.transform = `translateX(${{-100 + s2Pan * 220}}%)`;

  const b1 = easeOutBack(prog(t, 3.65, 4.35));
  $('s2-badge1').style.opacity = clamp(b1).toFixed(3);
  $('s2-badge1').style.transform = `translateY(${{(1 - b1) * 40}}px)`;
  const b2 = easeOutBack(prog(t, 4.15, 4.85));
  $('s2-badge2').style.opacity = clamp(b2).toFixed(3);
  $('s2-badge2').style.transform = `translateY(${{(1 - b2) * 40}}px)`;

  const pSweep = easeInOut(prog(t, 3.8, 6.8));
  const px = 220 + pSweep * 580;
  const py = 920 + Math.sin(pSweep * Math.PI * 2) * 240;
  $('pen-svg').style.opacity = (prog(t, 3.6, 4.0) * (1 - s2Out)).toFixed(3);
  $('pen-svg').style.transform = `translate3d(${{px.toFixed(1)}}px, ${{py.toFixed(1)}}px, 90px) rotate(${{-8 + Math.sin(pSweep * 8) * 10}}deg)`;

  // Scene 3: 7.45 - 12.2s (Rapid Kinetic Discipline Blitz)
  const s3Vis = prog(t, 7.45, 7.7) * (1 - prog(t, 11.85, 12.2));
  $('s3').style.opacity = s3Vis.toFixed(3);
  const s3T = clamp((t - 7.5) / 4.5);
  let idx = 6;
  const rel = t - 7.5;
  if (rel < 3.12) idx = clamp(Math.floor(rel / 0.52), 0, 5);
  const [num, word, sub, isAi] = BLITZ[idx];
  const stepStart = idx < 6 ? idx * 0.52 : 3.12;
  const stepP = easeOutExpo(clamp((rel - stepStart) / 0.28));
  $('s3-num').textContent = num;
  $('s3-word').innerHTML = word.replace('\\n', '<br>');
  $('s3-word').className = isAi ? 'blitz-word ai-glow' : 'blitz-word';
  $('s3-word').style.transform = `scale(${{0.85 + stepP * 0.15}}) translateY(${{(1 - stepP) * 46}}px)`;
  $('s3-sub').textContent = sub;
  $('s3-sub').style.opacity = stepP.toFixed(3);
  $('s3-bar').style.width = `${{s3T * 100}}%`;

  // Scene 4: 12.05 - 16.8s (3-Layer Vertical Mobile Cascade)
  const s4Vis = prog(t, 12.05, 12.5) * (1 - prog(t, 16.35, 16.8));
  $('s4').style.opacity = s4Vis.toFixed(3);
  const c1 = easeOutExpo(prog(t, 12.1, 13.0));
  const c2 = easeOutExpo(prog(t, 12.85, 13.85));
  const c3 = easeOutExpo(prog(t, 13.65, 14.7));
  const drift = prog(t, 12.1, 16.7);
  $('s4-c1').style.opacity = c1.toFixed(3);
  $('s4-c1').style.transform = `translate3d(${{-220 * (1 - c1) - drift * 25}}px, ${{80 * (1 - c1) - drift * 35}}px, -80px) rotateY(14deg) rotateX(4deg)`;
  $('s4-c2').style.opacity = c2.toFixed(3);
  $('s4-c2').style.transform = `translate3d(${{220 * (1 - c2) + drift * 25}}px, ${{90 * (1 - c2) - drift * 20}}px, -20px) rotateY(-14deg) rotateX(4deg)`;
  $('s4-c3').style.opacity = c3.toFixed(3);
  $('s4-c3').style.transform = `translate3d(0px, ${{240 * (1 - c3) - drift * 45}}px, 60px) rotateX(${{12 - c3 * 8}}deg) scale(${{0.9 + c3 * 0.1}})`;

  // Scene 5: 16.65 - 19.35s (Global Trust 3-row Marquee)
  const s5Vis = prog(t, 16.65, 17.05) * (1 - prog(t, 18.95, 19.35));
  $('s5').style.opacity = s5Vis.toFixed(3);
  const mP = prog(t, 16.65, 19.35);
  $('s5-m1').style.transform = `translate3d(${{180 - mP * 360}}px, 0, 0)`;
  $('s5-m2').style.transform = `translate3d(${{-180 + mP * 360}}px, 0, 0)`;
  $('s5-m3').style.transform = `translate3d(${{140 - mP * 280}}px, 0, 0)`;

  // Scene 6: 19.2 - 22.0s (Studio Outro)
  const s6Vis = easeOutExpo(prog(t, 19.2, 19.85));
  $('s6').style.opacity = s6Vis.toFixed(3);
  const logoS = easeOutBack(prog(t, 19.25, 20.0));
  $('s6-logo').style.transform = `scale(${{0.7 + logoS * 0.3}})`;
  $('s6-name').style.transform = `translateY(${{(1 - easeOutExpo(prog(t, 19.4, 20.1))) * 34}}px)`;
  $('s6-role').style.opacity = easeOutExpo(prog(t, 19.6, 20.25)).toFixed(3);
  const urlP = easeOutBack(prog(t, 19.85, 20.5));
  $('s6-url').style.opacity = clamp(urlP).toFixed(3);
  $('s6-url').style.transform = `scale(${{0.85 + urlP * 0.15}})`;
}};
</script>
</body>
</html>"""


def main() -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="njd-reels-"))
    plates_dir = tmp_dir / "plates"
    plates_dir.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)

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
            print("Capturing vertical mobile UI plates...", flush=True)
            capture_mobile_plates(site_base, plates_dir, browser)

            stage_page = browser.new_page(viewport={"width": 1080, "height": 1920})
            stage_page.set_content(build_reels_stage_html(site_base, plates_base), wait_until="networkidle")
            stage_page.wait_for_timeout(400)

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

            sample_frames = {45: "reels-f1-hook.jpg", 150: "reels-f2-phone.jpg", 440: "reels-f4-cascade.jpg", 615: "reels-f5-outro.jpg"}
            print(f"Rendering {TOTAL_FRAMES} vertical 1080x1920 frames...", flush=True)
            for frame_idx in range(TOTAL_FRAMES):
                t = frame_idx / FPS
                stage_page.evaluate(f"window.__renderFrame({t:.4f})")
                jpg = stage_page.screenshot(type="jpeg", quality=88)
                ff.stdin.write(jpg)
                if frame_idx in sample_frames:
                    (SCRATCH / sample_frames[frame_idx]).write_bytes(jpg)
                if (frame_idx + 1) % 165 == 0:
                    print(f"  rendered {frame_idx + 1}/{TOTAL_FRAMES} frames...", flush=True)

            ff.stdin.close()
            ff.wait()
            if ff.returncode != 0:
                raise RuntimeError(f"FFmpeg exited with code {ff.returncode}")

            browser.close()
    finally:
        site_srv.shutdown()
        plates_srv.shutdown()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(f"REELS PROMO READY: {OUT_MP4} ({OUT_MP4.stat().st_size // 1024} KB, {DURATION:.0f}s, 1080x1920 @ {FPS}fps)", flush=True)


if __name__ == "__main__":
    main()
