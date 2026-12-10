#!/usr/bin/env python3
"""tools/e8u_contact_sheet.py — ASSET 8U: ONE small labeled contact
sheet of the BEST ACTUAL 3D ROVER MOVEMENT frames in the entry-8T
fixed-cadence recording.

what this file is (and is not):
  * a CPU PRESENTATION mosaic (the entry-41c contact-sheet pattern),
    NOT a renderer and NOT a law change. Every pixel it adds is a
    label band; the frame tiles are the recording's own PNGs.
  * every caption string comes from MECHANICAL SOURCES, never from a
    visual judgement this tool cannot make:
      - t, frame name, segment mode/subject  <- the recording's OWN
        events.jsonl frame rows (the 8T sidecar);
      - CLEAN / fallback-at-boundary         <- out/e8r/cert_rule_based.json
        (the 8R cert: the shipped placement ladder re-run at 0.5 s
        ticks — the exact inputs the --cine window passes);
      - "moved N m"                          <- the run's OWN
        positions.jsonl rows through replay_law (net XY displacement,
        never inferred);
      - the cadence receipt (361 frames @ 0.5 s) <- events.jsonl,
        recomputed at runtime and REFUSED on if false.
  * the sheet INKS the terminal honesty line: HUMAN VISUAL INSPECTION
    PENDING — this session made NO pixel judgement anywhere; a frame
    is on this sheet because the LAWS say the close-up was filmable
    and the LEDGERS say the robot was moving, not because anyone saw
    it. (self-check proves the label bands carry real ink.)

usage:
  python3 -I tools/e8u_contact_sheet.py <recording dir> \
      [--cert out/e8r/cert_rule_based.json] [--out PATH]
  python3 -I tools/e8u_contact_sheet.py --self-check
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
import replay_law                                        # noqa: E402

TILE_W, TILE_H = 480, 270      # 16:9 downscale of the 1280x720 frames
CAP_H = 66                     # 2 caption lines under each tile
BANNER_H = 92                  # title + receipts + PENDING line
GAP = 8
COLS = 4


def _font(px: int):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def load_frames(rec: Path):
    rows = {}
    for ln in (rec / "events.jsonl").read_text().splitlines():
        r = json.loads(ln)
        if r.get("kind") == "frame" and str(r.get("frame", "")).startswith("frame_"):
            rows[round(float(r["t"]), 3)] = r
    return rows


def cadence_receipt(rows):
    ts = sorted(rows)
    assert len(ts) >= 2, "no cadence frame rows"
    gaps = {round(b - a, 9) for a, b in zip(ts, ts[1:])}
    assert len(ts) == 361 and gaps == {0.5} and ts[0] == 39.0 and ts[-1] == 219.0, \
        f"8T cadence REFUSED: n={len(ts)} first={ts[0]} last={ts[-1]} gaps={sorted(gaps)[:4]}"
    return f"CADENCE OK: {len(ts)} frames, 0.5 s spacing, t {ts[0]}..{ts[-1]}"


def clean_intervals(cert):
    """cert CLEAN ticks per follow segment -> (t0, t1, subject)."""
    out = []
    for s in json.loads(Path(cert).read_text())["segments"]:
        if s["mode"] == "follow":
            for iv in s["intervals"]:
                if iv["clean"]:
                    out.append((iv["t0"], iv["t1"], s["subject"]))
    return out


def is_clean(certs, subject, t):
    # half-open [t0,t1): the cert's clean/fallback intervals share
    # their boundary ticks (93.0 is the START of the fallback run)
    return any(sub == subject and t0 <= t < t1 for t0, t1, sub in certs)


def _find_log(rec: Path):
    """the session console that wrote THIS recording (RECORDING: line
    names the dir) — the CINE FALLBACK flips ride it; absent -> None
    and the sheet labels cert law only, saying so."""
    import glob
    for lg in sorted(glob.glob(str(ROOT / "out/e8e_window_*/visual_*.log"))):
        txt = Path(lg).read_text(errors="replace")
        if f"visual_recording/{rec.name}" in txt:
            return Path(lg)
    return None


def logged_fallback_ts(log):
    """t values where the window SHOUTED its first fallback for a
    (segment, check-set) pair. NOT a complete fallback map (the law
    prints once per pair) — used only to correct labels at the exact
    shouted times, never to infer the rest."""
    if log is None:
        return set()
    import re
    return {round(float(m), 3) for m in re.findall(
        r"CINE FALLBACK t=\s*([\d.]+)", Path(log).read_text(errors="replace"))}


def pick_frames(rows, certs):
    """the 8U brief's windows; keep only cert-CLEAN ticks with the
    right subject stamp; rover_a thinned to every 1.0 s for a small
    sheet (the brief says SMALL)."""
    want = []
    for t in sorted(rows):
        r = rows[t]
        seg = r.get("seg") or {}
        subj, mode = seg.get("subject"), seg.get("mode")
        if mode != "follow" or subj not in ("rover_a", "rover_b"):
            continue
        win = ((subj == "rover_a" and 39.3 <= t <= 45.8)
               or (subj == "rover_b" and 91.0 <= t <= 93.0)
               or (subj == "rover_b" and 177.9 <= t <= 179.0))
        if win and is_clean(certs, subj, t):
            want.append(r)
    thin = []
    for r in want:
        t = round(float(r["t"]), 3)
        if r["seg"]["subject"] == "rover_a" and (t * 2) % 2 != 0 and t != 39.5:
            continue                     # rover_a every 1.0 s (39.5 kept as opener)
        thin.append(r)
    return thin


def main() -> int:
    if "--self-check" in sys.argv:
        return _self_check()
    rec = Path(sys.argv[1])
    ci = next((i for i, a in enumerate(sys.argv) if a == "--cert"), None)
    cert = sys.argv[ci + 1] if ci else str(ROOT / "out/e8r/cert_rule_based.json")
    li = next((i for i, a in enumerate(sys.argv) if a == "--log"), None)
    log = Path(sys.argv[li + 1]) if li else _find_log(rec)
    out = next((sys.argv[i + 1] for i, a in enumerate(sys.argv)
                if a == "--out"), str(ROOT / "out/e8u/contact_sheet_rule_based_20261206_123549.png"))
    rows = load_frames(rec)
    receipt = cadence_receipt(rows)
    certs = clean_intervals(cert)
    fbs = logged_fallback_ts(log)
    frames = pick_frames(rows, certs)
    assert frames, "no frames selected — selection law or recording moved"

    # motion per selected frame's WINDOW, from the run's own pose rows
    misl = replay_law.Mission(str(rec.parents[2]))
    def moved(a, t0, t1):
        p, q = misl.pose_at(a, t0), misl.pose_at(a, t1)
        return math.hypot(p[0] - q[0], p[1] - q[1])
    win_move = {
        "rover_a": moved("rover_a", 39.3, 45.8),
        ("rover_b", 91): moved("rover_b", 91.0, 93.0),
        ("rover_b", 177): moved("rover_b", 177.9, 179.0)}

    n = len(frames)
    cols = min(COLS, n)
    wsheet = cols * TILE_W + (cols + 1) * GAP
    rows_n = (n + cols - 1) // cols
    hsheet = BANNER_H + rows_n * (TILE_H + CAP_H) + (rows_n + 1) * GAP
    sheet = Image.new("RGB", (wsheet, hsheet), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    fb, fs = _font(20), _font(15)
    d.text((GAP, 8), "ENTRY 8U — best ACTUAL 3D rover MOVEMENT frames "
           "(rule_based w1)", font=fb, fill=(235, 235, 235))
    d.text((GAP, 34), receipt + f"   |   recording {rec.name}"
           "   |   close-up CLEAN ticks from the 8R cert (out/e8r)",
           font=fs, fill=(180, 200, 230))
    d.text((GAP, 58), "selection = cert CLEAN tick + correct subject stamp + "
           "ledger MOVEMENT; a frame's pixels were NOT judged by this session",
           font=fs, fill=(180, 200, 230))
    d.text((GAP, 75), "HUMAN VISUAL INSPECTION: PENDING (mechanical checks only)",
           font=fs, fill=(255, 190, 90))
    for k, r in enumerate(frames):
        t = round(float(r["t"]), 3)
        subj = r["seg"]["subject"]
        mv = (win_move["rover_a"] if subj == "rover_a"
              else win_move[("rover_b", 91 if t < 100 else 177)])
        cell = k // cols, k % cols
        x = GAP + cell[1] * (TILE_W + GAP)
        y = BANNER_H + GAP + cell[0] * (TILE_H + CAP_H + GAP)
        im = Image.open(rec / r["frame"]).resize((TILE_W, TILE_H))
        sheet.paste(im, (x, y))
        d.rectangle([x, y, x + TILE_W, y + TILE_H], outline=(90, 90, 110))
        # the cert says the tick was filmable; the session log says
        # what the window ACTUALLY did at the boundary — when the two
        # disagree at a SHOUTED fallback time, the LOG wins the label
        # (cert ticks sit at 0.3/0.8 here, the recording grid at 0.0/
        # 0.5: the same tree boundary, sampled half a second apart).
        tag = ("LOG: SAFE WIDER (cert-boundary)" if t in fbs
               else "cert CLEAN")
        d.text((x + 4, y + TILE_H + 4),
               f"t={t:g} s  {subj} follow  {tag}", font=fs,
               fill=(210, 235, 210) if t not in fbs else (255, 190, 90))
        d.text((x + 4, y + TILE_H + 26),
               f"{r['frame']}   window moved {mv:.1f} m (positions.jsonl)",
               font=fs, fill=(190, 190, 200))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"E8U_SHEET_OK {out}  tiles={n}  {receipt}")
    return 0


def _self_check() -> int:
    ok = []
    def say(c, m):
        ok.append((bool(c), m))
    import tempfile
    im = Image.new("RGB", (640, 120), (16, 16, 18))
    d = ImageDraw.Draw(im)
    d.text((4, 4), "t=91 s rover_b follow cert CLEAN", font=_font(15),
           fill=(210, 235, 210))
    import numpy as np
    a = np.asarray(im)
    say(int((np.abs(a.astype(int) - 16) > 40).sum()) > 800,
        "caption bands carry REAL ink (a label that exists only in code "
        "is not a label — the entry-41 PRESENT-1 law)")
    bad = [m for c, m in ok if not c]
    print(("E8U_SELFCHECK_OK (%d)" % len(ok)) if not bad else "E8U_SELFCHECK_FAILED:")
    for m in bad:
        print("  FAIL:", m)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
