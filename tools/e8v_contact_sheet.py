#!/usr/bin/env python3
"""tools/e8v_contact_sheet.py — ASSET 8V verification step 6: ONE
contact sheet of representative frames from the FINAL assembled video,
for human review.

what this file is (and is not):
  * the tiles are DECODED FRAMES OF THE OUTPUT MP4 (extracted with the
    bundled ffmpeg, never the source PNGs re-composited) — what the
    author will SEE is what is ON this sheet.
  * every caption is mechanical: wall time + clock t from the encode's
    own tick index; left/right source file + t from provenance.json,
    which tools/e8v_verify.py independently re-derived from the
    recording sidecars; cert-CLEAN tags from out/e8r/cert_rule_based.json.
  * this session made NO pixel judgement: HUMAN VISUAL INSPECTION
    PENDING is inked on the sheet itself.

usage: .venv-rl/bin/python -I tools/e8v_contact_sheet.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "deliverables/presentation_assets/video/ppo_world_v1_comparison.mp4"
SHEET = ROOT / "deliverables/presentation_assets/video/contact_sheet_ppo_world_v1_comparison.png"
FF = ROOT / ".venv-rl/lib/python3.14/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"
CERT = ROOT / "out/e8r/cert_rule_based.json"

TILE_W, TILE_H = 640, 360
CAP_H = 74
BANNER_H = 116
GAP = 8
COLS = 4
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fnt(px):
    return ImageFont.truetype(FONT, px)


def main() -> int:
    prov = json.loads((ROOT / "out/e8v/provenance.json").read_text())
    ticks = prov["ticks"]
    starts, gi = [], 0
    for e in ticks:
        starts.append((gi, e))
        gi += e["frames"]
    by_clock = {e["clock"]: (f, e) for f, e in starts}

    cert = json.loads(CERT.read_text())
    clean = [(s["subject"], iv["t0"], iv["t1"])
             for s in cert["segments"] if s["mode"] == "follow"
             for iv in s["intervals"] if iv["clean"]]

    def clean_tag(e):
        if e["clock"] <= 10.1:
            return "opening (pre-outage wide/follow)"
        subj = e["right"]["subject"]
        t = e["clock"]
        okc = any(subj == s and t0 <= t < t1 for s, t0, t1 in clean)
        return f"cert {'CLEAN' if okc else 'fallback-boundary'} {subj}"

    samples = [0.1, 10.1, 39.5, 42.5, 45.0, 91.0, 92.5, 93.5, 96.5, 99.5, 102.5, 105.0]
    with tempfile.TemporaryDirectory() as td:
        frames = []
        for k, c in enumerate(samples):
            fidx, e = by_clock[c]
            png = Path(td) / f"s{k}.png"
            r = subprocess.run([str(FF), "-ss", f"{(fidx + e['frames'] // 2) / prov['fps']:.4f}",
                                "-y", "-i", str(OUT), "-frames:v", "1", str(png)],
                               capture_output=True)
            assert r.returncode == 0, r.stderr[-300:]
            frames.append((c, e, Image.open(png).convert("RGB").resize((TILE_W, TILE_H)), fidx))

    n = len(frames)
    cols = min(COLS, n)
    rws = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * TILE_W + (cols + 1) * GAP,
                              BANNER_H + rws * (TILE_H + CAP_H) + (rws + 1) * GAP), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    d.text((GAP, 10), "ASSET 8V FINAL — PPO vs Rule-based, world_v1 side-by-side "
           "(tiles are DECODED FRAMES OF THE OUTPUT MP4)", font=fnt(22), fill=(235, 235, 235))
    d.text((GAP, 40), f"{OUT.name}: 1920x1080 H.264 High yuv420p 30 fps "
           f"{prov['duration_s']} s · panels aligned by SIMULATED TIME · "
           f"HUD strips cropped {prov['crop'][0]}/{prov['crop'][1]} px",
           font=fnt(16), fill=(180, 200, 230))
    d.text((GAP, 62), "left = PPO (newest frame <= clock; rovers travel 0.00 m per ledger)   |   "
           "right = rule-based (dense 0.5 s grid drives the clock)   |   n = 1 per arm, no statistical claim",
           font=fnt(16), fill=(180, 200, 230))
    d.text((GAP, 84), "HUMAN VISUAL INSPECTION: PENDING — captions are mechanical "
           "(sidecars + provenance + 8R cert); this session judged no pixels",
           font=fnt(16), fill=(255, 190, 90))
    for k, (c, e, im, fidx0) in enumerate(frames):
        col, row = k % cols, k // cols
        x = GAP + col * (TILE_W + GAP)
        y = BANNER_H + GAP + row * (TILE_H + CAP_H + GAP)
        sheet.paste(im, (x, y))
        d.rectangle([x, y, x + TILE_W, y + TILE_H], outline=(90, 90, 110))
        fs = fnt(14)
        wall = (fidx0 + e["frames"] // 2) / prov["fps"]
        d.text((x + 4, y + TILE_H + 4),
               f"video wall {wall:.1f} s · SIM t={c:g} s   ·   {clean_tag(e)}", font=fs,
               fill=(210, 235, 210))
        lag = e["left"]["lag"]
        d.text((x + 4, y + TILE_H + 24),
               f"L  PPO {e['left']['frame']} @ t={e['left']['t']:g}"
               + ("" if lag < 0.15 else f"  (lag {lag:.2f} s)"),
               font=fs, fill=(190, 190, 200))
        d.text((x + 4, y + TILE_H + 44),
               f"R  rule {e['right']['frame']} @ t={e['right']['t']:g}",
               font=fs, fill=(190, 190, 200))
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET)
    # PRESENT-1: the banner must carry REAL ink
    import numpy as np
    a = np.asarray(sheet)[:BANNER_H]
    ink = int((np.abs(a.astype(int) - 16) > 40).sum())
    assert ink > 4000, f"banner ink check failed ({ink})"
    print(f"E8V_SHEET_OK {SHEET}  tiles={n}  banner ink={ink}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
