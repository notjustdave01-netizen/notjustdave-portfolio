import json
import struct
from pathlib import Path

ROOT = Path("/home/antigravity/notjustdave")
ORIG = ROOT / "original"
SITE = ROOT / "site"

VALID_CATEGORIES = {
    "Videography",
    "Film & Direction",
    "Motion & 3D",
    "Brand & Design",
    "Photography",
    "Web & App Dev",
    "UN & Development",
}


def get_image_dimensions(path: Path) -> tuple[int, int]:
    """Return (width, height) for JPEG, PNG, WebP, or SVG; raise if invalid/HTML."""
    data = path.read_bytes()
    head = data[:32]
    if head.lstrip().startswith((b"<html", b"<!DOCTYPE", b"<!doctype")):
        raise AssertionError(f"File {path} is HTML, not an image")
    # PNG
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    # JPEG
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return w, h
            if marker == 0xD9:
                break
            if marker in (0xD8, 0x01) or (0xD0 <= marker <= 0xD7):
                i += 2
            else:
                seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
                i += 2 + seg_len
        raise AssertionError(f"Could not parse JPEG dimensions: {path}")
    # WebP
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8 ":
            w = struct.unpack("<H", data[26:28])[0] & 0x3FFF
            h = struct.unpack("<H", data[28:30])[0] & 0x3FFF
            return w, h
        if chunk == b"VP8L":
            bits = struct.unpack("<I", data[21:25])[0]
            w = (bits & 0x3FFF) + 1
            h = ((bits >> 14) & 0x3FFF) + 1
            return w, h
        if chunk == b"VP8X":
            w = int.from_bytes(data[24:27], "little") + 1
            h = int.from_bytes(data[27:30], "little") + 1
            return w, h
        raise AssertionError(f"Unknown WebP chunk {chunk}: {path}")
    # SVG
    if b"<svg" in data[:512]:
        return (512, 512)
    raise AssertionError(f"Unrecognized image format for {path}: {head!r}")


def load_projects():
    p_file = SITE / "projects.json"
    assert p_file.exists(), "site/projects.json does not exist"
    return json.loads(p_file.read_text(encoding="utf-8"))


def test_project_count_and_no_divine_creations():
    projects = load_projects()
    assert len(projects) >= 69
    raw = json.dumps(projects).lower()
    assert "divine" not in raw, "Found Divine-Creations reference in projects.json"
    assert not (SITE / "assets" / "divine-creations-portfolio.pdf").exists()


def test_all_original_non_divine_ids_preserved():
    orig = json.loads((ORIG / "projects.json").read_text(encoding="utf-8"))
    expected_ids = {p["id"] for p in orig if p.get("category") != "Software & AI"}
    new_ids = {p["id"] for p in load_projects()}
    missing = expected_ids - new_ids
    assert not missing, f"Missing preserved project IDs: {missing}"
    assert "photography" in new_ids
    assert "social-management" in new_ids


def test_categories_schema_and_multidiscipline_tagging():
    projects = load_projects()
    by_id = {p["id"]: p for p in projects}
    for p in projects:
        assert p["category"] in VALID_CATEGORIES, f"Invalid category {p['category']} on {p['id']}"
        assert isinstance(p.get("categories"), list) and len(p["categories"]) >= 1
        assert p["category"] in p["categories"]
        for c in p["categories"]:
            assert c in VALID_CATEGORIES, f"Invalid tag {c} on {p['id']}"

    assert {"UN & Development", "Film & Direction"}.issubset(
        set(by_id["1Q14SWp7pJ8BIR_pgG_ioAlB1oEEnFV-J"]["categories"])
    )
    assert {"UN & Development", "Film & Direction"}.issubset(
        set(by_id["world-bank"]["categories"])
    )
    assert {"Motion & 3D", "Brand & Design"}.issubset(set(by_id["spatial"]["categories"]))
    assert "Brand & Design" in by_id["social-management"]["categories"]


def test_balanced_featured_mix():
    projects = load_projects()
    featured = [p for p in projects if p.get("featured")]
    assert len(featured) == 14, f"Expected 14 featured projects, got {len(featured)}"
    counts = {c: 0 for c in VALID_CATEGORIES}
    for p in featured:
        counts[p["category"]] += 1
    for c, n in counts.items():
        assert n == 2, f"Expected 2 featured in {c}, got {n}"


def test_titles_normalized():
    projects = load_projects()
    for p in projects:
        title = p["title"]
        assert "Progamme" not in title, f"Unfixed typo in {title}"
        assert "Final1" not in title, f"Unstripped suffix in {title}"
        assert "(Horizontal)" not in title, f"Unstripped orientation in {title}"
        assert "_" not in title, f"Raw underscore in {title}"


def test_assets_and_highres_photography():
    projects = load_projects()
    for p in projects:
        if p.get("image"):
            img_path = SITE / p["image"]
            assert img_path.exists(), f"Missing image {p['image']} for {p['id']}"
            get_image_dimensions(img_path)
        for logo in p.get("logos") or []:
            logo_path = SITE / logo["src"]
            assert logo_path.exists(), f"Missing logo {logo['src']} for {p['id']}"
        for g in p.get("gallery") or []:
            g_path = SITE / g["image"]
            assert g_path.exists(), f"Missing gallery image {g['image']} for {p['id']}"
            get_image_dimensions(g_path)

    photo = next(p for p in projects if p["id"] == "photography")
    highres_count = 0
    for g in photo["gallery"]:
        w, _ = get_image_dimensions(SITE / g["image"])
        if w >= 400:
            highres_count += 1
    assert highres_count >= 15, f"Expected >=15 high-res photography frames, got {highres_count}"


def test_no_blank_video_thumbnails():
    projects = load_projects()
    for p in projects:
        img = p.get("image") or ""
        if img.startswith("assets/thumbs/vid-"):
            size = (SITE / img).stat().st_size
            assert size >= 16000, f"Blank/low-detail video thumbnail ({size} B) on {p['id']}: {img}"


def test_unavailable_and_preview_note_preserved():
    projects = load_projects()
    by_id = {p["id"]: p for p in projects}
    assert by_id["msi"].get("unavailable") is True, "msi.unavailable not preserved"
    assert by_id["iom-education"].get("unavailable") is True, "iom-education.unavailable not preserved"
    assert by_id["1Q14SWp7pJ8BIR_pgG_ioAlB1oEEnFV-J"].get("previewNote"), "UNFPA previewNote not preserved"


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for fn in tests:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except Exception as exc:
            failed += 1
            print(f"FAIL  {fn.__name__}: {exc}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    raise SystemExit(1 if failed else 0)

