# NotJustDave Portfolio — Total Redesign & Restructuring Design

**Date:** 2026-12-30  
**Site:** `https://notjustdave.netlify.app/` (Netlify site ID `4ba9bb3b-d054-4c9e-85fd-ad271c41311c`)  
**Backup snapshot:** `~/notjustdave/original` (git commit `c873355`)

---

## 1. Intent & Why

Today, `notjustdave.netlify.app` reads almost exclusively as a documentary/development film portfolio: it opens with a cinema hero ("Make them feel something"), leads with UN & INGO films, and buries design, motion, photography, and other disciplines behind a filter bar. Worse, 13 featured entries belong to Divine-Creations Technology (software products), which no longer represent David's personal practice.

**Goal:** Reposition David Olabode Oluwatimilehin (**NotJustDave**, Abuja, Nigeria) for **international clients** (global agencies, NGOs, brands, and remote teams) as a **Multimedia Specialist** across six balanced disciplines—**Videography**, **Film & Direction**, **Motion & 3D**, **Brand & Graphic Design**, **Photography**, and **AI-Enhanced Production**—giving every discipline genuine visual weight rather than letting video dominate the page.

---

## 2. Goals, Non-Goals & Anti-Goals

### Goals
- **International positioning:** Immediate clarity on who David is, what he delivers across mediums, and how remote international clients can commission him (Abuja, WAT / UTC+1, available worldwide).
- **True multidisciplinary balance:** No single discipline (especially video) should monopolize the hero or first scroll. Visitors should see Videography, Film, Motion & 3D, Brand & Graphic Design, Photography, and AI-Enhanced Production represented proportionally.
- **Explicit Videography & AI-Enhanced Production presence:**
  - **Videography** stands as its own discipline/category (events, field coverage, corporate/commercial shoots, interviews, recaps) distinct from crafted **Film & Direction** (documentaries, narrative/campaign films).
  - **AI-Enhanced Production** appears as a dedicated capability card in the Skill Set / Disciplines section—framed honestly as integrating AI video and image tools (Runway, Midjourney, Adobe Firefly, ElevenLabs) into video production, motion, and graphic design—without fabricating standalone AI case studies.
- **Clean removal of Divine-Creations:** Remove all 13 `Software & AI` Divine-Creations projects from `projects.json`, remove `assets/divine-creations-portfolio.pdf`, and remove all links/references to Divine-Creations from the site.
- **Rich Photography presence using existing assets:** The existing `photography` entry contains 19 local `.webp` images across bridal, beauty, fashion, and studio portraiture. Surface these meaningfully (both as a visual showcase / curated sub-collections and inside the portfolio) so Photography carries real visual weight instead of looking like "1 lonely item."
- **Preserve existing working features:**
  - Netlify Forms contact form (`name="contact"`, `method="POST"`, `action="/thank-you"`, honeypot `company-website`, `thank-you.html` confirmation page).
  - `/wallpapers/` page (`wallpapers/index.html`) and any wallpaper redirect links.
  - Project detail modal (`<dialog>`) with URL hash deep-linking (`#project=<id>`) so existing shared links continue to work, including Google Drive video/document previews, galleries, and external links.
  - Reduced-motion support (`prefers-reduced-motion` + manual toggle).
  - Brand assets (`assets/njd-mark.svg`, `assets/njd-favicon.svg`, `assets/portrait-BvYDjIyY.jpg`, agency logos, software icons).

### Non-Goals
- Adding a CMS, backend server, database, or JavaScript build framework (React/Next/Astro/etc.).
- Creating new project media, shooting new photography, or inventing unverified client metrics/testimonials.
- Positioning David as a software engineer or AI systems/workflow developer.

### Anti-Goals (Failure Conditions)
- A redesigned page that still opens like a cinema/film reel site or lets video cards crowd out design, motion, and photography.
- Leaving any Divine-Creations project, PDF, or text reference behind.
- Overclaiming "AI Workflow Expert" or presenting fabricated AI product case studies.
- Breaking Netlify Forms, `/wallpapers/`, `#project=<id>` deep links, or mobile usability.

---

## 3. Approaches Considered

1. **Fresh static HTML/CSS/JS rebuild on Netlify (Chosen):** Rewrite the layout, visual system, copy, and project taxonomy from scratch as a clean static site (`index.html`, modular CSS/JS, cleaned `projects.json`), reusing existing visual assets, `/wallpapers/`, and `thank-you.html`.
   - *Why chosen:* Delivers a genuine total redesign with zero film-first architectural baggage, fast global load times for international clients, and direct deployment to the existing Netlify site.
2. **Restyle and reorder the existing codebase (Rejected):** Faster, but the current HTML/CSS (`cinematic.css`, cinema hero, UN-film-first structure) is structurally built for a film portfolio and would still read like one.
3. **Migrate to a static-site framework (Rejected):** Adds build tooling and maintenance overhead unnecessary for a ~70-item static portfolio.

---

## 4. Information Architecture & Page Structure

The site will be a clean, editorial, international-grade portfolio organized around **multidisciplinary balance**:

1. **Header / Navigation (sticky, minimal)**
   - Brand mark + `NotJustDave`
   - Links: `Disciplines` (`#disciplines`), `Selected Work` (`#work`), `Photography` (`#photography`), `Global Impact` (`#impact`), `About` (`#about`), `Wallpapers` (`/wallpapers/`), and primary CTA `Start a Project` (`#contact`).
   - Mobile-friendly menu (accessible toggle, keyboard navigable).

2. **Hero — Multidisciplinary Positioning (not film-only)**
   - Eyebrow: `NOTJUSTDAVE · MULTIMEDIA SPECIALIST · ABUJA / WORLDWIDE`
   - Headline communicating multidisciplinary breadth + craft (e.g., *One creative partner across film, motion, design & stills.* — builder may refine copy within this positioning).
   - Subheadline: David Olabode Oluwatimilehin — partnering with international agencies, brands, and development organizations across videography, film, motion, brand design, photography, and AI-enhanced production.
   - **Balanced Visual Mosaic / Bento Hero:** Instead of a single full-bleed film still, display a curated 4-panel visual composition pairing existing high-res assets from *different* disciplines (e.g., UNFPA film frame, Aremmic / Afrojazz design artwork, 3D/Motion artwork such as 9ja Drone Show or TrinaSolar spatial, and an editorial portrait from Photography) so visitors immediately *see* the breadth above the fold.
   - Primary CTAs: `Explore Work` (`#work`) and `Book a Project` (`#contact`).
   - Subtle international trust bar directly below: `UNFPA · UNICEF · IOM · World Bank · ECOWAS–EU · MSI · Access Bank`.

3. **01 / Disciplines & Skill Set (`#disciplines`)**
   - A clean **6-card grid** giving equal billing to every core capability:
     1. **Videography** — Event coverage, corporate & commercial shoots, interviews, field capture, and fast-turnaround recaps.
     2. **Film & Direction** — Documentaries, behaviour-change campaigns, and narrative-led visual storytelling.
     3. **Motion & 3D** — Motion graphics, title sequences, brand animations, and 3D spatial visuals (After Effects, Blender, Cinema 4D).
     4. **Brand & Graphic Design** — Visual identities, campaign systems, editorial print, packaging, and art direction.
     5. **Photography** — Studio portraiture, beauty, fashion, bridal, and editorial photography.
     6. **AI-Enhanced Production** *(dedicated skill card, per user direction)* — Integrating AI video and image tools (Runway, Midjourney, Adobe Firefly, ElevenLabs) into video production, motion, and graphic design to accelerate concepts and elevate output.
   - Each card (except AI-Enhanced Production, which can link to the toolkit or contact) can click through to filter the Selected Work grid directly to that discipline.
   - Compact **Production Toolkit** strip underneath showcasing the existing software icons (`assets/software/*.svg`) grouped cleanly: *Video & Motion* (Premiere Pro, After Effects, Audition), *Design & 3D* (Photoshop, Illustrator, Blender, Cinema 4D, WordPress), and *AI Production Tools* (Runway, Midjourney, Adobe Firefly, ElevenLabs).

4. **02 / Selected Work — Balanced Showcase (`#work`)**
   - **Curated Default View ("All / Featured"):** Shows a strictly balanced initial grid (e.g., 12 cards: 2–3 from each discipline—Videography, Film & Direction, Motion & 3D, Brand & Graphic Design, Photography, and UN & Development) so no single discipline dominates the default view.
   - **Category Filters:**
     - `Featured` (balanced curated mix)
     - `Videography`
     - `Film & Direction`
     - `Motion & 3D`
     - `Brand & Design`
     - `Photography`
     - `UN & Development`
     - `All Work` (full archive of all ~69+ items, with search and "Show more" pagination)
   - **Project Cards:** High-craft cards with clean aspect ratios, clear discipline tag, crisp visual covers (using project artwork, organization logos, or refined typographic editorial covers where no thumbnail exists), and smooth open into the `<dialog>` project viewer.
   - **Project Detail Modal (`<dialog id="project-dialog">`):** Preserves `#project=<id>` deep-linking, displays full description, discipline/format metadata, Google Drive embedded preview (for videos/docs), multi-image gallery lightbox (for collections like Photography, Brand Design, Print, Spatial), and external links (e.g., Instagram accounts in Social Media Management).

5. **03 / Photography Showcase (`#photography`)**
   - Dedicated editorial gallery strip/grid highlighting a curated selection (e.g., 6–8 strongest frames) from the 19 existing local `.webp` portraits (Bridal, Beauty, Fashion, Studio, Monochrome), with click-to-zoom lightbox or modal view and a button to view the full 19-image collection.
   - Gives stills photography a real visual anchor on the page, balancing the moving-image work.

6. **04 / International & Development Impact (`#impact`)**
   - Reframed from "the main film section" into a focused **credibility & social-proof section** for international buyers: highlights work with global institutions (UNICEF, IOM, UNFPA, World Bank, ECOWAS–EU, MSI Reproductive Choices, AfDB) across *multiple* mediums (films, radio/campaign design, print/reports, social media), with 4–6 spotlight cards and a button to filter all UN & Development work.

7. **05 / About & How I Work Remotely (`#about`)**
   - David's portrait (`assets/portrait-BvYDjIyY.jpg`) alongside a concise, international-facing bio: Abuja-based (WAT / UTC+1), collaborating remotely with teams in Europe, North America, and across Africa, plus on-location production in Nigeria and West Africa.
   - Brief 3-step remote collaboration strip (*Brief & Concept → Production & AI-Accelerated Iteration → Multi-Format Delivery*) to reassure international clients about process and reliability.

8. **06 / Contact (`#contact`)**
   - Direct contact details: `notjustdave01@gmail.com`, `+234 703 914 1502`, `Abuja, Nigeria · Available Worldwide (UTC+1)`.
   - Preserved **Netlify Form** (`name="contact"`, `method="POST"`, `action="/thank-you"`, `data-netlify="true"`, `netlify-honeypot="company-website"`) with optional project-type selector (Videography, Film & Direction, Motion & 3D, Brand & Design, Photography, Multi-Discipline / AI-Enhanced Production) so international leads can scope their enquiry immediately.

9. **Footer**
   - Brand mark, copyright (`© 2026 NotJustDave`), quick links (including `/wallpapers/`), `Reduce motion` toggle, and `Back to top`.

---

## 5. Data & Content Restructuring (`projects.json`)

- **Remove** all 13 projects where `category === "Software & AI"` (all Divine-Creations entries).
- **Remove** `assets/divine-creations-portfolio.pdf` from the deployable site directory (it remains safely archived in `~/notjustdave/original`).
- **Multi-discipline tagging (`categories: [...]`) *(agent call)*:** Each project keeps a primary `category` (for display badge and counts) and an array of `categories` so cross-disciplinary work appears wherever international clients expect it:
  - Flagship UN/NGO documentary films (`UNFPA Nigeria — Livelihoods`, `UNICEF — Co-creation`, `World Bank — ANRIN`, `ECOWAS–EU — Peace & security`, `SCIDAR — NNRISP documentary`, `LightEd — Sharja Award documentary`, `FlexiSAF — Back2School, Back2Life`) appear in both **`UN & Development`** and **`Film & Direction`**, ensuring `Film & Direction` leads with David's strongest work.
  - `spatial` (`Spatial & exhibition design`, TrinaSolar 3D/Exhibition) appears in both **`Motion & 3D`** and **`Brand & Design`**.
  - `social-management` (`Digital & Social`) folds into **`Brand & Design`** (eliminating a 1-item filter tab while keeping `#project=social-management` working).
- **Split `Film & Video` (24 items) into `Videography` and `Film & Direction`:**
  - **`Videography`:** Event recaps, outreach/field shoots, corporate/commercial/brand videos, interviews, pitches, and spotlights (e.g., *Tasty Tom — Kaduna & Kano*, *Based Outreach Makurdi*, *Based Outreach Maiduguri*, *SID-US — Annual dinner*, *TETFAIR — The showcase recap*, *TETFAIR 2026 Application Summary*, *Innov8 — Simulation lab*, *Innov8Tor Spotlight*, *Team Good Health & Well-Being Pitch*, *Mount 8 Enterprise*, *City Mart*, *Wella Engage*, *Neutratech Abuja*, *Jesus House Chicago*, *Bootcamp Highlights*, *Additional video work*).
  - **`Film & Direction`:** Documentary, narrative, advocacy, and campaign films (e.g., *I Am Nigerian*, *Administration of Muhammadu Buhari*, *HRDA Second Semester Programme Documentary*, *End Hunger Promo*, *Lessons from My Daughter*, *Women Pioneering Intellectual Property*, *Women and Intellectual Property*, *NACETEM — G-STIC*, plus the flagship UN/NGO documentaries tagged above).
- **Title normalization & archive ordering *(agent call)*:** Lightly clean raw export filenames without inventing facts—fixing obvious typos (`Progamme` → `Programme`), removing technical suffixes (`Final1`, `(Horizontal)`, underscores), and applying consistent title casing (`neutratech abuja` → `Neutratech Abuja`). Keep all ~69 non-Divine-Creations projects intact and searchable under `All Work`, while ordering curated, well-described projects ahead of brief/undescribed clips.
- **High-resolution local thumbnails from existing public Drive links *(agent call)*:** 18 of the 19 local photography `.webp` files in `original/assets/` are 200×190 px thumbnails, and most video/motion items have no local poster image. During the build, fetch crisp higher-resolution thumbnails (`sz=w1200`) from the existing public Google Drive `driveId`s already in `projects.json` (verified working: photos ~828×1035 px, videos 1200×675 px), optimize them into `site/assets/thumbs/`, and fall back gracefully to typographic/logo covers if any Drive ID fails.
- **Photography (19 local images):** Keep `#project=photography` intact for backward compatibility, and also expose 4 curated sub-collections in the `Photography` filter (*Beauty & Editorial*, *Fashion Studies*, *Bridal & Wedding*, *Studio Portraiture* — drawn from the 19 existing images) so the `Photography` filter displays 4 rich visual cards alongside the dedicated `#photography` editorial gallery.
- **Preserve all existing `id` values** on kept projects so `#project=<id>` URLs never break.

---

## 6. Visual Direction & Technical Standards (Left to Builder)

The user explicitly granted creative/technical discretion ("I trust"). Key guardrails for the builder:
- **Aesthetic:** Contemporary international creative-director / editorial studio aesthetic — refined dark-or-warm-obsidian palette with crisp high-contrast typography, generous whitespace, subtle hairline borders, and restrained motion (no heavy cinema-trailer gimmicks). Light/dark contrast must meet WCAG AA.
- **Typography:** Clean modern pairing (e.g., editorial display serif or expressive grotesk + crisp geometric sans) loaded efficiently with `font-display: swap` and system fallbacks.
- **Secondary pages (`/wallpapers/` and `thank-you.html`) *(agent call)*:** Restyle both `/wallpapers/index.html` and `thank-you.html` to share the new site header, footer, and design system while preserving all wallpaper artwork, download links, and confirmation copy—avoiding broken legacy stylesheet links or mismatched navigation.
- **Performance & Accessibility:** Semantic HTML5, keyboard-accessible nav/filters/modal, `loading="lazy"` on below-the-fold images, `fetchpriority="high"` on hero images, `prefers-reduced-motion` support, zero external JS frameworks required.
- **Clean workspace & deployment:** Build the new site in `~/notjustdave/site/` (keeping `~/notjustdave/original/` untouched as backup). Verify visually in a headless browser / local server before deploying to Netlify site `4ba9bb3b-d054-4c9e-85fd-ad271c41311c` via the Netlify API (`NETLIFY_AUTH_TOKEN`).
