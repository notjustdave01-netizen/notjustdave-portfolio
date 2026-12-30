#!/usr/bin/env python3
"""Migrate original/projects.json and assets into site/ for the redesigned portfolio."""

from __future__ import annotations

import concurrent.futures
import json
import re
import shutil
import struct
import urllib.request
from pathlib import Path

ROOT = Path("/home/antigravity/notjustdave")
ORIG = ROOT / "original"
SITE = ROOT / "site"
THUMBS_DIR = SITE / "assets" / "thumbs"

FILM_DIRECTION_IDS = {
    "1U8uevZIcjVn6qh7KskoejoG2TKJTeYNf",  # I Am Nigerian
    "1pesrAYF0cEODuo4tP1WbV7tI0z5ibBgJ",  # Administration of Muhammadu Buhari
    "1-UEVXSX3m73TBA_j9K6yJRt6HcSV-wYJ",  # HRDA Second Semester Programme Documentary
    "11U8G-4LxRHzh1YUKOzZ_piJgjyag4Xiz",  # End Hunger Promo
    "1oi6SeE4IumwohlE2GcXRagaA-mOhu-wU",  # Lessons from My Daughter
    "1CQJCb7gCrzZLnoplJofa3dXgGLCVHSWe",  # Women Pioneering IP
    "13l3JaB_qF9Thp_ZKsZ86btbtZvIPRWOf",  # Women and IP
    "1Zbpn48ZEy37hz3x0jciDbhVND8yx1kAL",  # NACETEM — G-STIC
}

UN_FILM_CROSS_TAG_IDS = {
    "1Q14SWp7pJ8BIR_pgG_ioAlB1oEEnFV-J",  # UNFPA Nigeria — Livelihoods
    "unicef-co-creation",
    "world-bank",
    "ecowas",
    "1ApoFkVegqy3HmQMjZhDjozk11pm50xzm",  # SCIDAR — NNRISP documentary
    "1FWoWJZ8ETQgO5dCJUGjKZQn-EVq9ChoD",  # LightEd — Sharja Award documentary
    "1bdqPgdr59RW5trrJ7GMI9tnUiaESeiIG",  # FlexiSAF — Back2School, Back2Life
}

EXACT_TITLE_OVERRIDES = {
    "1tn-jlG5aBZ2kB5O5DH-8pReTp358ZJ8p": "Bootcamp Highlights",
    "11U8G-4LxRHzh1YUKOzZ_piJgjyag4Xiz": "End Hunger — Campaign Promo",
    "1ZGI6ktPAqRhgvZGjVFVywlDGtfbI1yNc": "Based Outreach — Makurdi",
    "1NcLvSC7L3ZcqRdCQObygpvpVjssbpXgc": "Based Outreach — Maiduguri",
    "1-UEVXSX3m73TBA_j9K6yJRt6HcSV-wYJ": "HRDA Second Semester Programme Documentary",
    "1xFpOFk6vAAQTQYUVY4lhW0z-CGFy2q90": "Wella Engage",
    "1oi6SeE4IumwohlE2GcXRagaA-mOhu-wU": "Lessons from My Daughter (Part 2 Short)",
    "1Uym2g6HT_cUSqs_6Gu_GeQQEfkf6vxl7": "Neutratech Abuja",
    "18GW6rtcocOgkILNE933IcQ5mCZQKxEQv": "Team Good Health & Well-Being (R4i 6.0 Pitch)",
    "1HXsnLY6VaNRZ9dynjeUaZn5D4-bWJ-O4": "Innov8Tor Spotlight — Adedayo Sodiq",
    "1CQJCb7gCrzZLnoplJofa3dXgGLCVHSWe": "Women Pioneering Intellectual Property, Recycling & Innovation",
    "13l3JaB_qF9Thp_ZKsZ86btbtZvIPRWOf": "Women and Intellectual Property — Accelerating Innovation",
    "1MsZqFYIXwHS3QCUM1vRN-e2tZ02hi6Oc": "Hiking Motion Reel",
    "1zZGijB81T4zJBXVGJnuSQMtcSepDfeB9": "Intro Motion Opener",
    "1sl8q8IPtSyBqSZzK891NOUNZrrdNUxol": "Commercial Motion Ad",
}

# Exactly 12 featured projects (2 per discipline), interleaved so no adjacent cards share a discipline.
FEATURED_ORDER = [
    "1Q14SWp7pJ8BIR_pgG_ioAlB1oEEnFV-J",  # 1. UN & Development (UNFPA)
    "aremmic",                            # 2. Brand & Design (Aremmic)
    "1IsrTeKP4s1uTFuwaOLd-5mSgM_Sib5Pl",  # 3. Videography (TETFAIR recap)
    "photo-beauty",                       # 4. Photography (Beauty & Editorial)
    "184QORwJ4UDn9owcwRAXoHMmFNnQtatpd",  # 5. Motion & 3D (9ja Drone Show)
    "1U8uevZIcjVn6qh7KskoejoG2TKJTeYNf",  # 6. Film & Direction (I Am Nigerian)
    "spatial",                            # 7. Brand & Design (Spatial & 3D)
    "17O-GiDPLpNXyc1Vf1GPiaHKY9sUFtx-t",  # 8. Videography (SID-US Annual Dinner)
    "photo-fashion",                      # 9. Photography (Fashion Studies)
    "138bPJhCy7ZQrCePsfGhny4LOfPGVTaZt",  # 10. Motion & 3D (ElectHER Edo Decides)
    "unicef-co-creation",                 # 11. UN & Development (UNICEF)
    "1-UEVXSX3m73TBA_j9K6yJRt6HcSV-wYJ",  # 12. Film & Direction (HRDA Documentary)
]

MIN_VIDEO_THUMB_BYTES = 16000

CASE_STUDIES = {
    "1Q14SWp7pJ8BIR_pgG_ioAlB1oEEnFV-J": {
        "client": "UNFPA Nigeria",
        "role": "Director, Cinematographer & Editor",
        "deliverables": "Documentary film · Field interviews · Broadcast & web masters",
        "challenge": "Translate a field-level livelihoods programme into a clear, human-centred documentary that resonates with both international development stakeholders and local communities.",
        "approach": "Directed on-location field coverage and interviews with grounded visual framing, natural soundscapes, and a structured narrative edit designed for global programme reporting and advocacy.",
        "outcome": "Delivered a polished documentary film supporting UNFPA Nigeria’s programme communications across stakeholder and public channels.",
    },
    "aremmic": {
        "client": "Aremmic",
        "role": "Creative & Visual Director",
        "deliverables": "Release cover artwork · Event visuals · Multi-format promotional assets",
        "challenge": "Build a cohesive visual world around the Sweet Communion release and live event that stands out across streaming platforms, stage visuals, and social channels.",
        "approach": "Combined editorial photography direction, layered graphic composition, and bespoke typographic styling to create one unified visual language spanning cover art and event collateral.",
        "outcome": "Delivered a complete 10-piece visual direction suite ready for digital distribution, event promotion, and social rollout.",
    },
    "spatial": {
        "client": "Spatial & Exhibition Concepts (incl. TrinaSolar)",
        "role": "3D & Spatial Designer",
        "deliverables": "3D booth & exhibition renders · Aerial layout views · Visual presentation stills",
        "challenge": "Help brands and exhibitors visualize physical booths, visitor flow, and brand presence accurately before committing budget to physical fabrication.",
        "approach": "Modeled architectural exhibition spaces in 3D with realistic lighting, brand signage placement, and aerial perspectives so stakeholders can review spatial layout from every angle.",
        "outcome": "Produced presentation-ready 3D spatial concepts that accelerate client sign-off and guide on-site build teams.",
    },
}


def get_image_dimensions(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24:
        return None
    if data[:32].lstrip().startswith((b"<html", b"<!DOCTYPE", b"<!doctype")):
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return (w, h)
            if marker == 0xD9:
                break
            if marker in (0xD8, 0x01) or (0xD0 <= marker <= 0xD7):
                i += 2
            else:
                seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
                if seg_len < 2:
                    return None
                i += 2 + seg_len
        return None
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8 ":
            w = struct.unpack("<H", data[26:28])[0] & 0x3FFF
            h = struct.unpack("<H", data[28:30])[0] & 0x3FFF
            return (w, h)
        if chunk == b"VP8L":
            bits = struct.unpack("<I", data[21:25])[0]
            return ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1)
        if chunk == b"VP8X":
            return (int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1)
    return None


def fetch_drive_thumb(drive_id: str, out_path: Path, is_video: bool = False) -> bool:
    min_bytes = MIN_VIDEO_THUMB_BYTES if is_video else 4000
    if out_path.exists():
        raw = out_path.read_bytes()
        dims = get_image_dimensions(raw)
        if dims and dims[0] >= 400 and len(raw) >= min_bytes:
            return True
        out_path.unlink(missing_ok=True)
    url = f"https://drive.google.com/thumbnail?id={drive_id}&sz=w1200"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
            dims = get_image_dimensions(data)
            if not dims or dims[0] < 400 or len(data) < min_bytes:
                return False
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(data)
            return True
        except Exception:
            if attempt == 2:
                return False
    return False


def normalize_title(pid: str, raw: str) -> str:
    if pid in EXACT_TITLE_OVERRIDES:
        return EXACT_TITLE_OVERRIDES[pid]
    t = raw.strip()
    t = t.replace("Progamme", "Programme")
    t = re.sub(r"\s*\(Horizontal\)\s*", " ", t, flags=re.IGNORECASE)
    t = re.sub(r"\s*\(Updated\)\s*", " ", t, flags=re.IGNORECASE)
    t = re.sub(r"\bFinal1?\b", "", t, flags=re.IGNORECASE)
    t = t.replace("_", " ")
    t = re.sub(r"\s{2,}", " ", t).strip(" -—:")
    return t


def classify_project(item: dict) -> tuple[str, list[str], str]:
    pid = item["id"]
    orig_cat = item.get("category", "")
    fmt = item.get("format") or orig_cat

    if orig_cat == "Film & Video":
        if pid in FILM_DIRECTION_IDS:
            return ("Film & Direction", ["Film & Direction"], "Film & Direction")
        return ("Videography", ["Videography"], "Videography")

    if orig_cat == "Motion & Animation":
        return ("Motion & 3D", ["Motion & 3D"], "Motion & 3D" if fmt == "Motion / Animation" else fmt)

    if orig_cat == "Brand & Graphic Design":
        cats = ["Brand & Design"]
        if pid == "spatial":
            cats.append("Motion & 3D")
        return ("Brand & Design", cats, fmt)

    if orig_cat == "Digital & Social":
        return ("Brand & Design", ["Brand & Design"], fmt)

    if orig_cat == "UN & Development":
        cats = ["UN & Development"]
        if pid in UN_FILM_CROSS_TAG_IDS:
            cats.append("Film & Direction")
        return ("UN & Development", cats, fmt)

    if orig_cat == "Photography":
        return ("Photography", ["Photography"], fmt)

    return ("Brand & Design", ["Brand & Design"], fmt)


def copy_assets() -> None:
    dest_assets = SITE / "assets"
    dest_assets.mkdir(parents=True, exist_ok=True)
    orig_assets = ORIG / "assets"
    for src in orig_assets.rglob("*"):
        if src.is_dir():
            continue
        if src.name.lower() == "divine-creations-portfolio.pdf":
            continue
        rel = src.relative_to(orig_assets)
        dst = dest_assets / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def build_photo_subcollections(photo_item: dict) -> list[dict]:
    gallery = photo_item.get("gallery") or []
    beauty = [g for g in gallery if any(k in g["title"].lower() for k in ("beauty", "floral", "monochrome"))]
    fashion = [g for g in gallery if "fashion" in g["title"].lower() and "bridal" not in g["title"].lower()]
    bridal = [g for g in gallery if any(k in g["title"].lower() for k in ("bridal", "wedding"))]
    studio = [g for g in gallery if any(k in g["title"].lower() for k in ("studio", "outdoor", "kevin"))]

    specs = [
        (
            "photo-beauty",
            "Beauty & Editorial Portraiture",
            "Close-up beauty, floral, and monochrome editorial portraits crafted with sculptural studio lighting.",
            beauty,
            "P1",
        ),
        (
            "photo-fashion",
            "Fashion Studies & Lookbooks",
            "Colour-driven fashion and editorial portraiture exploring styling, movement, and spatial framing.",
            fashion,
            "P2",
        ),
        (
            "photo-bridal",
            "Bridal & Wedding Portraiture",
            "Timeless bridal and wedding portraits balancing natural intimacy with editorial polish.",
            bridal,
            "P3",
        ),
        (
            "photo-studio",
            "Studio & Personal Portraits",
            "Clean studio and outdoor portraits for artists, founders, and creative campaigns.",
            studio,
            "P4",
        ),
    ]
    out = []
    for sid, title, desc, items, num in specs:
        if not items:
            continue
        out.append(
            {
                "id": sid,
                "title": title,
                "category": "Photography",
                "categories": ["Photography"],
                "format": f"Photography / {len(items)} frames",
                "description": desc,
                "image": items[0]["image"],
                "featured": sid in FEATURED_ORDER,
                "featuredOrder": FEATURED_ORDER.index(sid) + 1 if sid in FEATURED_ORDER else None,
                "priorityGroup": 1,
                "gallery": items,
                "coverNumber": num,
            }
        )
    return out


def resolve_asset_path(rel_path: str | None) -> str | None:
    if not rel_path:
        return None
    direct = SITE / rel_path
    if direct.exists():
        return rel_path
    lower = rel_path.lower()
    if (SITE / lower).exists():
        return lower
    return rel_path


def main() -> None:
    SITE.mkdir(parents=True, exist_ok=True)
    THUMBS_DIR.mkdir(parents=True, exist_ok=True)
    copy_assets()

    orig_projects = json.loads((ORIG / "projects.json").read_text(encoding="utf-8"))
    kept = [p for p in orig_projects if p.get("category") != "Software & AI"]

    # Collect Drive IDs to fetch high-res thumbnails for:
    # 1) All 19 photography gallery frames
    # 2) All video/motion/UN projects with a driveId and no existing local image (skip document-only items)
    drive_targets: dict[str, tuple[Path, bool]] = {}
    for p in kept:
        if p.get("id") == "photography":
            for g in p.get("gallery") or []:
                did = g.get("driveId")
                if did:
                    drive_targets[did] = (THUMBS_DIR / f"photo-{did}.jpg", False)
        elif p.get("driveId") and not p.get("image") and not p.get("logos") and not p.get("isDocument"):
            did = p["driveId"]
            drive_targets[did] = (THUMBS_DIR / f"vid-{did}.jpg", True)

    fetched: dict[str, str] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        future_map = {
            pool.submit(fetch_drive_thumb, did, path, is_vid): (did, path)
            for did, (path, is_vid) in drive_targets.items()
        }
        for fut in concurrent.futures.as_completed(future_map):
            did, path = future_map[fut]
            if fut.result():
                fetched[did] = f"assets/thumbs/{path.name}"

    print(f"Fetched {len(fetched)}/{len(drive_targets)} high-res Drive thumbnails")

    transformed: list[dict] = []
    photo_item_transformed = None

    for idx, p in enumerate(kept, start=1):
        pid = p["id"]
        primary_cat, cats, fmt = classify_project(p)
        title = normalize_title(pid, p.get("title", ""))

        image = resolve_asset_path(p.get("image"))
        if not image and p.get("driveId") and p["driveId"] in fetched:
            image = fetched[p["driveId"]]

        logos = p.get("logos")
        if logos:
            logos = [{**l, "src": resolve_asset_path(l.get("src"))} for l in logos]

        gallery = p.get("gallery")
        if gallery:
            new_gallery = []
            for g in gallery:
                g_copy = dict(g)
                did = g_copy.get("driveId")
                if did and did in fetched:
                    g_copy["image"] = fetched[did]
                else:
                    g_copy["image"] = resolve_asset_path(g_copy.get("image"))
                new_gallery.append(g_copy)
            gallery = new_gallery
            if pid == "photography" and gallery:
                cover_match = next(
                    (g["image"] for g in gallery if g.get("driveId") == "14Y8VJB0cyDvQPGu7ZLm7JVkON05gNzMd"),
                    gallery[0]["image"],
                )
                image = cover_match

        entry = {
            "id": pid,
            "title": title,
            "category": primary_cat,
            "categories": cats,
            "format": fmt,
            "description": (p.get("description") or "").strip(),
            "agency": p.get("agency"),
            "featured": pid in FEATURED_ORDER,
            "featuredOrder": FEATURED_ORDER.index(pid) + 1 if pid in FEATURED_ORDER else None,
            "priorityGroup": 1 if (p.get("description") or logos or gallery or image) else 2,
            "image": image,
            "logos": logos,
            "driveId": p.get("driveId"),
            "isDocument": bool(p.get("isDocument", False)),
            "unavailable": True if p.get("unavailable") else None,
            "previewNote": p.get("previewNote"),
            "url": p.get("url"),
            "gallery": gallery,
            "links": p.get("links"),
            "items": p.get("items"),
            "caseStudy": CASE_STUDIES.get(pid),
            "coverNumber": f"{idx:02d}",
        }
        # Drop None keys to keep JSON clean
        entry = {k: v for k, v in entry.items() if v is not None}
        if pid == "photography":
            photo_item_transformed = entry
        transformed.append(entry)

    if photo_item_transformed:
        transformed.extend(build_photo_subcollections(photo_item_transformed))

    # Sort cleanly: featured first (in interleaved featuredOrder), then priorityGroup 1, then 2
    transformed.sort(
        key=lambda x: (
            0 if x.get("featured") else 1,
            x.get("featuredOrder") or 999,
            x.get("priorityGroup", 2),
            0 if x.get("description") else 1,
        )
    )

    (SITE / "projects.json").write_text(
        json.dumps(transformed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(transformed)} projects to {SITE / 'projects.json'}")


if __name__ == "__main__":
    main()
