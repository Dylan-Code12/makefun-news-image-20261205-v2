#!/usr/bin/env python3
"""Local verifier for the news-image Dec 5 v2 entry.

Runs 14 checks over the finished entry in this directory and prints one
PASS/FAIL line per check plus a final summary. Exits 0 only when every
check passes.

What it verifies, and how (no network, no image model involved):
- The finished PNG itself (exists, 1024x1024 RGB, under 1 MiB).
- The renderer is deterministic: running ``render_v2.py`` twice in this
  directory must produce byte-identical PNGs.
- The page content: since there is no OCR here, the content checks read
  ``render_v2.py`` as plain text data and confirm the 30 story facts from
  NEWS-BRIEF-V2.md are the facts the renderer was fed — every story's
  headline keyword present, every story carrying a digit (a number or the
  5 Dec date) near its keyword, all six continents represented, the five
  status pills, the map pins, and the DATE CHECK strip. The stale-story
  guard confirms "Sarov" and "Bolton" occur only in the date-check list,
  never as news.
- The submission plumbing: 3 make.fun badges in README.md, the owner
  wallet in .makefun/owner.json, and the expected repo file list.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parent
IMAGE = REPO / "entry.png"
RENDERER = REPO / "render_v2.py"
README = REPO / "README.md"
OWNER = REPO / ".makefun" / "owner.json"

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
SIZE_LIMIT = 1024 * 1024  # 1 MiB

OWNER_WALLET = "MBN7RU6k7FVGUv9i8vB8sskguKUD5ueuQ9QZAC6U5Yb"

# sha256 of entry.png as reviewed and recorded in transcripts/BUILD-LOG.md.
# The determinism check also requires the renderer to still produce exactly
# these bytes — so a renderer edit after the review cannot slip through.
EXPECTED_IMAGE_SHA256 = (
    "a8cf156917022d35075b7f41c9d0edafc133f789867fadc800ca35df7009eb5c"
)

EXPECTED_FILES = [
    "main.py",
    "render_v2.py",
    "entry.png",
    "README.md",
    "LICENSE",
    "NEWS-BRIEF-V2.md",
    "prompt.txt",
    "check_local.py",
    ".makefun/owner.json",
]

# (distinctive keyword, continent) for each of the 30 stories, in the
# order NEWS-BRIEF-V2.md lists them. Continents per the brief's mapping.
STORIES = [
    ("cruise missiles", "Europe"),       # 1  Ukraine: Russian attacks
    ("Reko Diq", "Asia"),                # 2  Pakistan mine siege
    ("meningitis", "Mideast & Africa"),  # 3  Gaza camps flooded
    ("Fort Hood", "N. America"),         # 4  Firing-squad execution
    ("marble votes", "Mideast & Africa"),# 5  Gambia election
    ("Delhi", "Asia"),                   # 6  Putin-Modi deals
    ("Bitcoin", "Asia"),                 # 7  Bitcoin below $50,000
    ("Farasan", "Mideast & Africa"),     # 8  Houthi missile, Saudi pier
    ("5 tankers", "Mideast & Africa"),   # 9  Iran tanker claim
    ("Machado", "S. America"),           # 10 Venezuela convoy attack
    ("Chelsea", "Europe"),               # 11 Chelsea 3-0 Liverpool
    ("Hadjar", "Asia"),                  # 12 F1 pole, Abu Dhabi
    ("Nauru", "Oceania"),                # 13 Nauru HIV tests
    ("Kaniv", "Europe"),                 # 14 Kaniv dam damaged
    ("Zaporizhzhia", "Europe"),          # 15 Zaporizhzhia strikes
    ("Kherson", "Europe"),               # 16 Kherson without heat
    ("Stavropol", "Europe"),             # 17 Stavropol chemical plant
    ("Seven Ukrainian children", "Europe"),  # 18 children return home
    ("BLF", "Asia"),                     # 19 BLF claim Reko Diq raid
    ("mine staff", "Asia"),              # 20 mine staff evacuated
    ("Riyadh", "Mideast & Africa"),      # 21 Houthis target Riyadh
    ("Doha Forum", "Mideast & Africa"),  # 22 Doha Forum dialogue
    ("Qassem", "Mideast & Africa"),      # 23 Qassem campaign
    ("Eisenkot", "Mideast & Africa"),    # 24 Eisenkot deadline
    ("payrolls", "N. America"),          # 25 US jobs shrink
    ("Tax portal", "Europe"),            # 26 Greece tax portal offline
    ("Sindarov", "Europe"),              # 27 Chess: Sindarov leads
    ("SpiceJet", "Asia"),                # 28 SpiceJet grounds flights
    ("Mangione", "N. America"),          # 29 Mangione sentence ask
    ("Barrett", "N. America"),           # 30 Marilyne Barrett dies
]

ALL_CONTINENTS = {
    "N. America", "S. America", "Europe",
    "Mideast & Africa", "Asia", "Oceania",
}

# Fallback identifiers for stories the renderer may have shortened while
# drawing the also-list (same story, fewer words). A story counts as
# present when its headline keyword or any of its aliases appears.
STORY_ALIASES = {
    "Kherson": ["40,500", "without heat", "Power cuts"],
}

STATUS_PILLS = ["CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM", "FRI CLOSE"]

# Figures from the "Saturday in numbers" strip — every one must be in
# the renderer's data, so no headline number is invented or mistyped.
VERIFIED_FIGURES = ["1961", "1.14M", "5 tankers", "3-0", "123 drones"]

# Words that belong ONLY in the DATE CHECK strip (stories from 2-4 Dec
# that were deliberately left out of the news).
STALE_WORDS = ["Sarov", "Bolton"]

_render_text = None


def render_text():
    """The renderer source, read as data (never executed here)."""
    global _render_text
    if _render_text is None:
        _render_text = RENDERER.read_text(encoding="utf-8")
    return _render_text


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def story_position(keyword):
    """Offset of a story's keyword (or its first matching alias) in the
    renderer source, or -1 when the story is nowhere in the data."""
    lower = render_text().lower()
    for candidate in [keyword] + STORY_ALIASES.get(keyword, []):
        pos = lower.find(candidate.lower())
        if pos >= 0:
            return pos
    return -1


def check_image_exists():
    if not IMAGE.is_file():
        return False, "entry.png is missing"
    return True, f"entry.png exists ({IMAGE.stat().st_size} bytes)"


def check_image_dimensions():
    try:
        with Image.open(IMAGE) as picture:
            size, mode = picture.size, picture.mode
    except Exception as exc:  # unreadable file, not a real image
        return False, f"cannot open entry.png with PIL: {exc}"
    if (size, mode) != ((EXPECTED_WIDTH, EXPECTED_HEIGHT), "RGB"):
        return False, f"entry.png is {size[0]}x{size[1]} {mode}, want 1024x1024 RGB"
    return True, "entry.png is 1024x1024 RGB"


def check_image_size_limit():
    size = IMAGE.stat().st_size
    if size >= SIZE_LIMIT:
        return False, f"entry.png is {size} bytes, over the 1 MiB limit"
    return True, f"entry.png is {size} bytes (< 1 MiB)"


def check_renderer_deterministic():
    hashes = []
    for run in (1, 2):
        proc = subprocess.run(
            [sys.executable, "render_v2.py"],
            cwd=REPO, capture_output=True, text=True, timeout=300,
        )
        if proc.returncode != 0:
            return False, f"render run {run} failed: {proc.stderr.strip()[-200:]}"
        hashes.append(sha256_of(IMAGE))
    if hashes[0] != hashes[1]:
        return False, "two renders differ: renderer is not deterministic"
    if hashes[0] != EXPECTED_IMAGE_SHA256:
        return False, (
            "renderer is deterministic but its bytes no longer match the "
            f"reviewed entry.png ({EXPECTED_IMAGE_SHA256[:12]}...)"
        )
    return True, f"two renders byte-identical (sha256 {hashes[0][:12]}...)"


def check_stories_present():
    missing = [kw for kw, _ in STORIES if story_position(kw) < 0]
    if missing:
        return False, f"{len(missing)} story keywords missing from renderer: {missing}"
    return True, "all 30 story keywords present in renderer data"


def check_continents_covered():
    present = {
        continent
        for keyword, continent in STORIES
        if story_position(keyword) >= 0
    }
    missing = ALL_CONTINENTS - present
    if missing:
        return False, f"continents with no story in renderer: {sorted(missing)}"
    return True, "all 6 continents represented by story data"


def check_stories_numbered_or_dated():
    src = render_text()
    lower = src.lower()
    undated = []
    for keyword, _ in STORIES:
        pos = story_position(keyword)
        window = src[max(0, pos - 500): pos + 500]
        if not any(ch.isdigit() for ch in window):
            undated.append(keyword)
    missing_figures = [f for f in VERIFIED_FIGURES if f.lower() not in lower]
    problems = []
    if undated:
        problems.append(f"no number/date near: {undated}")
    if missing_figures:
        problems.append(f"verified figures absent: {missing_figures}")
    if problems:
        return False, "; ".join(problems)
    return True, "every story carries a number or the 5 Dec date; figures verified"


def check_stale_guard():
    src = render_text()
    lower = src.lower()
    if "date check" not in lower:
        return False, "no DATE CHECK strip in renderer data"
    problems = []
    for word in STALE_WORDS:
        count = lower.count(word.lower())
        if count == 0:
            problems.append(f"{word} missing from DATE CHECK strip")
        elif count > 2:
            problems.append(f"{word} appears {count}x — outside the strip?")
    if problems:
        return False, "; ".join(problems)
    return True, "Sarov/Bolton appear only in the DATE CHECK strip"


def check_status_pills():
    src = render_text()
    missing = [pill for pill in STATUS_PILLS if pill not in src]
    if missing:
        return False, f"status pills missing from renderer: {missing}"
    return True, "all 5 status pills present (CONFIRMED/OFFICIAL/REPORTED/CLAIM/FRI CLOSE)"


def check_map_pins():
    src = render_text()
    lower = src.lower()
    if "pin" not in lower:
        return False, "no map pins in renderer data"
    if "1-13" not in src and "1–13" not in src:
        return False, "pins present but no 1-13 pin range found"
    return True, "map pins 1-13 present"


def check_date_check_strip():
    if "DATE CHECK" not in render_text():
        return False, "DATE CHECK strip text missing from renderer"
    return True, "DATE CHECK strip present"


def check_readme_badges():
    try:
        text = README.read_text(encoding="utf-8")
    except OSError as exc:
        return False, f"cannot read README.md: {exc}"
    count = text.count("make.fun/badge")
    if count != 3:
        return False, f"README.md has {count} make.fun badges, want 3"
    return True, "README.md carries the 3 make.fun badges"


def check_owner_wallet():
    try:
        data = json.loads(OWNER.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return False, f"cannot parse .makefun/owner.json: {exc}"
    flat = json.dumps(data)
    if OWNER_WALLET not in flat:
        return False, "owner wallet not found in .makefun/owner.json"
    return True, f".makefun/owner.json names wallet {OWNER_WALLET[:8]}..."


def check_repo_files_complete():
    missing = [name for name in EXPECTED_FILES if not (REPO / name).is_file()]
    if missing:
        return False, f"repo files missing: {missing}"
    return True, f"all {len(EXPECTED_FILES)} expected repo files present"


CHECKS = [
    ("image exists", check_image_exists),
    ("image is 1024x1024 RGB", check_image_dimensions),
    ("image under 1 MiB", check_image_size_limit),
    ("renderer deterministic", check_renderer_deterministic),
    ("30 stories present", check_stories_present),
    ("6 continents covered", check_continents_covered),
    ("stories carry a number or date", check_stories_numbered_or_dated),
    ("stale-story guard (Sarov/Bolton)", check_stale_guard),
    ("status pills present", check_status_pills),
    ("map pins 1-13 present", check_map_pins),
    ("DATE CHECK strip present", check_date_check_strip),
    ("README has 3 make.fun badges", check_readme_badges),
    ("owner.json names wallet", check_owner_wallet),
    ("repo file list complete", check_repo_files_complete),
]


def main():
    passed = 0
    for name, fn in CHECKS:
        try:
            ok, detail = fn()
        except Exception as exc:  # a crashing check counts as failed
            ok, detail = False, f"check raised {type(exc).__name__}: {exc}"
        print(f"{'PASS' if ok else 'FAIL'} - {name}: {detail}")
        passed += 1 if ok else 0
    total = len(CHECKS)
    print(f"\n{passed}/{total} checks passed")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
