#!/usr/bin/env python3
"""Local pre-submit checks for the news-image Dec 5 v2 entry (14 checks).

Image gate rules, determinism, the stdlib-only copy program, README
badges/links, MIT licence, claim file, story count, scene/pin coverage,
date-check strip, per-story number/source/status, verified-numbers
allowlist (no invented numbers), and minimum font size. Exits 0 only
when all 14 pass.

Usage: python3 check_local.py
"""
import ast
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = os.path.join(HERE, "entry.png")
MAIN = os.path.join(HERE, "main.py")
README = os.path.join(HERE, "README.md")
LICENSE = os.path.join(HERE, "LICENSE")
OWNER = os.path.join(HERE, ".makefun", "owner.json")
RENDER = os.path.join(HERE, "render_v2.py")
SLUG = "news-image-20261205"
WALLET = "MBN7RU6k7FVGUv9i8vB8sskguKUD5ueuQ9QZAC6U5Yb"
MAX_BYTES = 1_048_576

# Every number that may appear in story text, verified against the brief
# or the Dec 5 top entries. Anything else is an invented number.
VERIFIED_NUMBERS = {
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12",
    "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23",
    "24", "25", "26", "27", "28", "29", "30", "48", "50", "123", "4000",
    "1.4", "1961", "2009", "1.14", "50000", "1000", "40500", "6000",
}
# Stories that happened 3-4 Dec: allowed ONLY in the date-check strip,
# never as a news story.
STALE_WORDS = ("Sarov", "Bolton")

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (" — " + detail if detail else ""))


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# 1. entry.png exists
check("1. entry.png exists", os.path.isfile(ENTRY))

# 2. PNG signature
sig_ok = False
if os.path.isfile(ENTRY):
    with open(ENTRY, "rb") as f:
        sig_ok = f.read(8) == b"\x89PNG\r\n\x1a\n"
check("2. PNG signature valid", sig_ok)

# 3. size cap
size = os.path.getsize(ENTRY) if os.path.isfile(ENTRY) else -1
check("3. size <= 1 MiB", 0 < size <= MAX_BYTES, "%d bytes" % size)

# 4-5. dimensions + mode
dims_ok, mode_ok, dims = False, False, ""
if os.path.isfile(ENTRY):
    from PIL import Image
    with Image.open(ENTRY) as im:
        dims = "%dx%d %s" % (im.width, im.height, im.mode)
        dims_ok = (im.width, im.height) == (1024, 1024)
        mode_ok = im.mode == "RGB"
check("4. dimensions exactly 1024x1024", dims_ok, dims)
check("5. colour mode RGB", mode_ok, dims)

# 6. renderer runs clean (exit 0)
tmp = tempfile.mkdtemp()
r1 = subprocess.run([sys.executable, RENDER, os.path.join(tmp, "a.png")],
                    capture_output=True, text=True)
check("6. renderer exits clean", r1.returncode == 0,
      (r1.stdout.strip().splitlines() or [""])[-1] if r1.stdout else r1.stderr[:120])

# 7. renderer deterministic (two runs, identical bytes)
r2 = subprocess.run([sys.executable, RENDER, os.path.join(tmp, "b.png")],
                    capture_output=True, text=True)
det_ok = (r1.returncode == 0 and r2.returncode == 0
          and sha256(os.path.join(tmp, "a.png")) == sha256(os.path.join(tmp, "b.png")))
check("7. renderer deterministic (2 runs identical)",
      det_ok, sha256(os.path.join(tmp, "a.png"))[:16] if det_ok else "mismatch")

# 8. main.py runs and copies byte-identical output
out_dir = os.path.join(tmp, "out")
env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
r3 = subprocess.run([sys.executable, MAIN], capture_output=True, text=True, env=env)
copy_ok = (r3.returncode == 0 and os.path.isfile(os.path.join(out_dir, "entry.png"))
           and sha256(os.path.join(out_dir, "entry.png")) == sha256(ENTRY))
check("8. main.py copies byte-identical entry.png", copy_ok,
      r3.stdout.strip() or r3.stderr.strip()[:120])

# 9. main.py imports stdlib only, no network
tree = ast.parse(open(MAIN).read())
imports = set()
for node in ast.walk(tree):
    if isinstance(node, ast.Import):
        imports.update(a.name.split(".")[0] for a in node.names)
    elif isinstance(node, ast.ImportFrom) and node.module:
        imports.add(node.module.split(".")[0])
stdlib = set(sys.stdlib_module_names)
bad = sorted(i for i in imports if i not in stdlib)
src = open(MAIN).read()
net = any(w in src for w in ("socket", "urllib", "requests", "http.client", "PIL"))
check("9. main.py stdlib-only, no network", not bad and not net,
      "imports: " + ", ".join(sorted(imports)))

# 10. README: 3 live make.fun badges with the slug
readme = open(README).read() if os.path.isfile(README) else ""
badges = re.findall(r"https://make\.fun/badge/%s[^\s)\"]*" % SLUG, readme)
check("10. README has 3 make.fun badges (slug %s)" % SLUG, len(badges) >= 3,
      "%d badges" % len(badges))

# 11. README: bounty link + referral link
check("11. README has bounty + referral links",
      "https://make.fun/bounty/%s" % SLUG in readme
      and "https://make.fun/r/th5rtzx4" in readme)

# 12. LICENSE is MIT
lic = open(LICENSE).read() if os.path.isfile(LICENSE) else ""
check("12. LICENSE is MIT", lic.startswith("MIT License"))

# 13. claim file names the public wallet
owner_ok, owner_detail = False, ""
if os.path.isfile(OWNER):
    try:
        data = json.load(open(OWNER))
        owner_ok = data.get("wallet") == WALLET
        owner_detail = "wallet %s" % data.get("wallet")
    except Exception as exc:  # noqa: BLE001 - report, don't crash
        owner_detail = "unparsable: %s" % exc
check("13. .makefun/owner.json names the wallet", owner_ok, owner_detail)

# 14. content: 30 stories, 13 scenes, 13 pins, date-check strip,
#     every story has number + source + status pill, no invented
#     numbers, no stale story in the news, min font >= 9px.
spec = importlib.util.spec_from_file_location("render_v2_check", RENDER)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
render_src = open(RENDER).read()

n_stories = len(mod.HEROES) + len(mod.SMALL) + len(mod.ALSO)
n_scenes = len(mod.SCENES)
n_pins = len(mod.PINS)
date_check = "DATE CHECK" in render_src and "NOT 5 DEC" in render_src

complete = True
for story in list(mod.HEROES) + list(mod.SMALL):
    n, tag, cat, head, body, *rest = story
    src_txt = rest[-2] if len(rest) >= 2 else ""
    status = rest[-1] if rest else ""
    if not (isinstance(n, int) and tag and cat and head and body
            and src_txt and status in mod.PILL_FILL):
        complete = False
for story in mod.ALSO:
    n, lead, text, src_txt = story
    if not (isinstance(n, int) and lead and text and src_txt):
        complete = False

story_text = " ".join(
    str(v) for lst in (mod.HEROES, mod.SMALL, mod.ALSO, mod.NUMBERS)
    for tup in lst for v in tup)
nums = [t.replace(",", "") for t in re.findall(r"\d[\d,\.]*\d|\d", story_text)]
bad_nums = sorted({t for t in nums if t not in VERIFIED_NUMBERS})
stale = [w for w in STALE_WORDS if w in story_text]

sizes = sorted({getattr(v, "size", None) for k, v in vars(mod).items()
                if k.startswith("F_") and hasattr(v, "size")})
min_font = getattr(mod, "MIN_FONT_PX", 0)
font_ok = sizes and min(sizes) >= min_font >= 9

detail = ("%d stories, %d scenes, %d pins, date-check=%s, complete=%s, "
          "bad-numbers=%s, stale-in-news=%s, fonts=%s"
          % (n_stories, n_scenes, n_pins, date_check, complete, bad_nums,
             stale, sorted(set(sizes))))
content_ok = (n_stories == 30 and n_scenes == 13 and n_pins == 13
              and date_check and complete and not bad_nums and not stale
              and font_ok)
check("14. 30 stories, 13 scenes, 13 pins, date-check, sourced+status, "
      "verified numbers only, min font >= 9px", content_ok, detail)

passed = sum(1 for _, ok, _ in results if ok)
print("\n%d/14 checks passed" % passed)
sys.exit(0 if passed == 14 else 1)
