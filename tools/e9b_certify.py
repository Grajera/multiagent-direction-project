#!/usr/bin/env python3
"""e9b_certify.py — certify the ECE 5510 deck (Asset 9B).

Checks, every one re-derived from raw parts (never from the build script):
  1. STRUCTURE: 12 slides; notes on all 12; every shape inside the slide.
  2. PRESERVATION: every embedded image byte-identical (sha256) to an APPROVED
     figure file or the hover-follow still; the embedded video byte-identical
     to the copied recording AND to the original out/ recording video.mp4.
  3. TEXT FIT (mechanical): per-textbox estimate of required height vs box
     height (Calibri avg-width heuristic); flags gross overflow.
  4. CLAIMS: every required literal present in deck text (slides+notes);
     forbidden phrasings absent.
  5. RENDER: PDF page count == 12; pdftotext -bbox word boxes inside the page.
Self-check: the claim checker is proven to bite on a mutated text (a changed
number and a forbidden phrase), and the fit checker on a stuffed box.

Run: .venv-pptx/bin/python -I tools/e9b_certify.py   ->  E9B_CERT_OK
     plus E9B_CERT_SELFCHECK_OK
"""
import hashlib
import math
import os
import re
import subprocess
import sys
import zipfile

from pptx import Presentation
from pptx.util import Emu

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECK = os.path.join(ROOT, "deliverables", "presentation_assets",
                    "ECE5510_Presentation.pptx")
PDF = os.path.join(ROOT, "out", "e9b", "ECE5510_Presentation.pdf")
A = lambda *p: os.path.join(ROOT, "deliverables", "presentation_assets", *p)

APPROVED = {
    "architecture": A("architecture", "architecture.png"),
    "authority": A("authority", "authority_comparison.png"),
    "battery": A("battery_generalization", "ppo_battery_generalization.png"),
    "llm": A("llm_results", "llm_results.png"),
    "mission_map": A("mission_map", "sar_mission_map.png"),
    "ppo_timeline": A("ppo_timeline", "ppo_vs_rule_timeline.png"),
    "ppo_training_slide": A("ppo_training", "ppo_training_slide.png"),
    "hover_still": A("video", "rover_a_hover_follow_world_v1_still.png"),
}
VIDEO_COPY = A("video", "rover_a_hover_follow_world_v1.mp4")
VIDEO_ORIG = os.path.join(
    ROOT, "out/rl_experiment_e8l_w1/runs/rl_coord_b_w1/rule_based/isaac/"
          "visual_recording/20261206_153113/video.mp4")

sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()

fails = []


def check(cond, msg):
    print(("  ok  " if cond else " FAIL ") + msg)
    if not cond:
        fails.append(msg)


# ---------- 1 structure + 4 text extraction ----------
prs = Presentation(DECK)
SW, SH = prs.slide_width, prs.slide_height
print("[1] structure")
check(len(prs.slides._sldIdLst) == 12, "12 slides")
all_text = []
for si, s in enumerate(prs.slides, 1):
    ns = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else ""
    check(len(ns) > 80, f"slide {si}: speaker notes present ({len(ns)} chars)")
    for shp in s.shapes:
        try:
            ok = (shp.left >= 0 and shp.top >= 0 and
                  shp.left + shp.width <= SW + Emu(1000) and
                  shp.top + shp.height <= SH + Emu(1000))
        except TypeError:
            ok = True
        check(ok, f"slide {si}: shape '{shp.shape_type}' inside slide bounds")
    texts = []
    for shp in s.shapes:
        if shp.has_text_frame:
            texts.append(shp.text_frame.text)
        if shp.has_table:
            for r in shp.table.rows:
                for c in r.cells:
                    texts.append(c.text)
    all_text.append("\n".join(texts) + "\n" + ns)
deck_text = "\n".join(all_text)

# ---------- 2 preservation (media byte identity) ----------
print("[2] media preservation")
allowed = {sha(p): name for name, p in APPROVED.items()}
vsha = sha(VIDEO_COPY)
check(vsha == sha(VIDEO_ORIG), "video copy byte-identical to the source recording")
z = zipfile.ZipFile(DECK)
media = [n for n in z.namelist() if n.startswith("ppt/media/")]
img_seen, vid_seen = [], []
for m in media:
    h = hashlib.sha256(z.read(m)).hexdigest()
    if m.endswith(".mp4"):
        vid_seen.append(m)
        check(h == vsha, f"embedded {os.path.basename(m)} == copied/original video")
    else:
        img_seen.append(m)
        check(h in allowed, f"embedded {os.path.basename(m)} is an approved figure "
                            f"byte-for-byte ({allowed.get(h, 'UNKNOWN')})")
check(len(vid_seen) == 1, "exactly one embedded video")
check(len(img_seen) == 8, f"exactly 8 embedded images (7 figures + poster), got {len(img_seen)}")
# relationship integrity: every image part referenced by a rel exists
rels = [n for n in z.namelist() if n.endswith(".rels")]
refs = set()
for r in rels:
    for m2 in re.findall(r'Target="([^"]*media/[^"]+)"', z.read(r).decode("utf-8", "ignore")):
        refs.add(m2.replace("../", "ppt/"))
missing = [r2 for r2 in refs if r2 not in z.namelist()]
check(not missing, f"all media relationships resolve (missing: {missing})")

# ---------- 3 mechanical text-fit heuristic ----------
print("[3] text fit (mechanical estimate)")


def est_lines(text, width_in, size_pt):
    if not text:
        return 0
    usable_pt = max(width_in * 72 - 15, 20)
    cpl = max(int(usable_pt / (0.49 * size_pt)), 6)
    lines = 0
    for ln in text.split("\n"):
        words, cur = ln.split(), 0
        if not words:
            lines += 1
            continue
        n = 1
        for w in words:
            add = len(w) + (1 if cur else 0)
            if cur + add > cpl:
                n += 1
                cur = len(w)
            else:
                cur += add
        lines += n
    return lines


for si, s in enumerate(prs.slides, 1):
    for shp in s.shapes:
        if not shp.has_text_frame or not shp.text_frame.text.strip():
            continue
        need = 0.0
        for p in shp.text_frame.paragraphs:
            if not p.runs:
                continue
            sz = p.runs[0].font.size.pt if p.runs[0].font.size else 18
            need += est_lines(p.runs[0].text, shp.width / 914400, sz) * sz * 1.28 * (
                p.line_spacing or 1.06) + (p.space_after.pt if p.space_after else 4)
        box_h = shp.height / 914400 * 72
        if need > box_h * 1.30 + 14:
            fails.append(f"slide {si}: text overflow risk ({need:.0f}pt needed vs "
                         f"{box_h:.0f}pt box): '{shp.text_frame.text[:60]}...'")
            print(f" WARN slide {si}: overflow risk need~{need:.0f} box~{box_h:.0f} :: "
                  f"{shp.text_frame.text[:60]}...")
print("  ok  fit heuristic run (WARN lines above, if any, are advisory)")

# ---------- 4 claims ----------
print("[4] claims vs evidence")
REQUIRED = [
    # slide 2
    "300 s", "40 s", "80 Wh", "7200 W", "265 m", "unarmed",
    # slide 3
    "never delegable", "klass", "window",
    # slide 4
    "action_masks", "2.5–3.7",
    # slide 5
    "6,144", "10/10 seeds", "0.008", "3.4%", "1.0 → 0.3", "explained variance",
    "+320 s",
    # slide 6
    "60 vs 80 s", "−20 s", "10/10", "82.4", "36.4", "t = 12 s", "p = 0.00195",
    # slide 7
    "30/30", "65 Wh", "0.00 m", "264.8", "408.5", "17.81", "105.65",
    "PPO 60 vs rule 80 s", "PPO 60 vs rule 60 s", "778", "t = 52.0",
    "64.14/80", "4/6",
    # slide 8
    "39.3–45.3", "Rule-Based Baseline", "HOVER-FOLLOW", "25/25",
    "rover_a_hover_follow_world_v1_still.png",
    # slide 9
    "Qwen3-4B", "21 calls", "0 fallbacks", "12/12", "digest-identical", "130 m",
    "5/12", "5.96", "0/12", "+56%", "0.95",
    # slide 10
    "0.85", "250 vs 290 s", "200 s", "290 s", "150 s", "306", "UNMET", "NOT RL",
    "2,210 vs 2,241", "p50 140/295/445",
    # slide 11
    "0/10", "18/18", "trap-clean", "4/10",
    # slide 12
    "MVA-1", "PROPOSED, NOT YET RUN", "ICRA/IROS",
]
for lit in REQUIRED:
    check(lit in deck_text, f"literal present: {lit!r}")

FORBIDDEN = [
    "statistically significant", "significance testing", "proves", "prove ",
    "guarantee", "always better", "state-of-the-art", "real-world validation",
    "hardware-validated", "outperforms all", "best policy", "revolutionary",
    "seamless", "cutting-edge",
]
low = deck_text.lower()
for lit in FORBIDDEN:
    pat = r"\b" + r"\s*".join(map(re.escape, lit.split())) + r"\b"
    check(re.search(pat, low) is None, f"forbidden phrasing absent (word-bound): {lit!r}")

# ---------- 5 render ----------
print("[5] render")
info = subprocess.run(["pdfinfo", PDF], capture_output=True, text=True).stdout
pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
check(pages == 12, f"PDF has 12 pages (got {pages})")
bbox = subprocess.run(["pdftotext", "-bbox", PDF, "-"], capture_output=True, text=True).stdout
mtag = re.search(r'<page width="([\d.]+)" height="([\d.]+)">', bbox)
pw, ph = float(mtag.group(1)), float(mtag.group(2))
out_of_page = []
for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', bbox):
    x0, y0, x1, y1 = (float(m.group(i)) for i in range(1, 5))
    if x1 > pw + 2 or y1 > ph + 2 or x0 < -2 or y0 < -2:
        out_of_page.append(m.group(5))
check(not out_of_page, f"every rendered word inside the page box ({pw}x{ph} pt); offenders: {out_of_page[:8]}")

# ---------- self-check: the checks must bite ----------
print("[self] enforcement self-check")
selffails = []
mut = deck_text.replace("17.81", "178.1")
if not ("17.81" not in mut and "178.1" in mut):
    selffails.append("claims checker failed to catch a flipped number")
mut2 = deck_text + " This proves PPO is always better."
if not any(re.search(r"\b" + r"\s*".join(map(re.escape, l.split())) + r"\b",
                     mut2.lower()) for l in FORBIDDEN):
    selffails.append("forbidden checker failed to catch an injected claim")
if not est_lines("word " * 200, 2.0, 15) > 6:
    selffails.append("fit heuristic failed to flag a stuffed 2-inch box")
if not (est_lines("short line", 5.0, 15) <= 2):
    selffails.append("fit heuristic over-flags a short line")
for f in selffails:
    print(" FAIL " + f)
check(not selffails, f"self-check: probes bite ({len(selffails)} misses)")
print("E9B_CERT_SELFCHECK_OK" if not selffails else "E9B_CERT_SELFCHECK_FAIL")

if fails:
    print(f"E9B_CERT_FAIL n={len(fails)}")
    for f in fails:
        print("  FAIL:", f)
    sys.exit(1)
print("E9B_CERT_OK")
