#!/usr/bin/env python3
"""entry 41c (DESIGN 12.9.19d) — the LABELED CONTACT SHEET for the
five diagnostic stills (brief item 5: "the screenshots AND a labeled
contact sheet to an accessible output directory").

Why a sheet: the author uploads the stills to ChatGPT for the actual
visual inspection (brief: "I will upload those screenshots"). Five
loose PNGs make the reader guess which is which, what ledger moment
each carries, and what the mechanical checks already established; one
labeled mosaic carries the shot id, the author's own requested label,
the subject + sim t, the measured projected size, the per-shot
mechanical verdict, and the PENDING banner INK, so the human/LLM
reader can aim their eyes at the right things.

Honesty law (PRESENT-1, the entry-41 renderer lesson — "a card that
claims its label in code but not in pixels"): this module NEVER
re-derives claims — every caption string comes from report.json (the
CPU recheck has already bound those numbers to the ledgers), and the
self-check proves the labels land IN THE RENDERED BYTES: labeled vs
un-labeled renders MUST differ in bytes, and every caption band must
carry measurable ink. A cell for a refused/unrendered shot is a
LABELED dark panel — never a black hole the reader fills with a
guess, and never a stand-in image (brief item 1 lists five REQUESTED
views; the ledger may back fewer, and the sheet says so in ink).

usage:
  python3 -I tools/e41_diag_contact_sheet.py <diag dir> [--out PATH]
  python3 -I tools/e41_diag_contact_sheet.py --self-check
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
import diag_law                                        # noqa: E402

TILE_W, TILE_H = 640, 360        # 16:9 downscale of the 1280x720 stills
CAP_H = 96                      # 3 caption lines under each tile
BANNER_H = 84
PAD = 14
BG = (16, 18, 22)
INK = (235, 235, 235)
DIM = (150, 150, 155)
REFUSE_BG = (34, 22, 22)

# SAME PRIMARY font as isaac/presentation.py _CARD_FONTS (the house
# type the burned video cards use); the fallbacks differ DELIBERATELY
# — presentation's second entry is a legacy path absent on this box,
# ours is the regular DejaVuSans that exists. The pytest pin holds
# PRIMARY equality + dejavu-only lists, so no second font family can
# creep in across the two documents the author uploads:
FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")


def _font(size):
    for p in FONTS:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:            # ancient Pillow
        return ImageFont.load_default()


def _fit(im: Image.Image, w: int, h: int) -> Image.Image:
    """aspect-preserving fit into w x h on a BG canvas (letterbox,
    never a stretch — a stretched robot is a lie about proportions
    the reader would inherit)."""
    r = min(w / im.width, h / im.height)
    im2 = im.resize((max(1, int(im.width * r)),
                     max(1, int(im.height * r))), Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), BG)
    canvas.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2))
    return canvas


def _wrap(d, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def caption_lines(shot):
    """the per-tile caption, EVERY field read from report.json (this
    tool adds zero claims): author label, ledger moment, measured
    size, verdict."""
    if "refused" in shot:
        return [f"{shot['shot_id']} — {shot['author_label']}",
                "REFUSED by the ledger (no invented shot):",
                shot["refused"][:110]]
    if not shot.get("rendered"):
        return [f"{shot['shot_id']} — {shot['author_label']}",
                "NOT RENDERED in the window — see report.md",
                f"planned at t={shot.get('t')} subject="
                f"{shot.get('subject')}"]
    px = shot["subject_px"]
    size = (f"subject {shot.get('subject') or 'whole cluster'} "
            f"t={shot['t']:g} s -> {px['px_w']:.0f}x{px['px_h']:.0f} px "
            f"= {100 * px['maxdim_frac']:.1f}% across its fullest "
            "axis (per-axis law)")
    return [f"{shot['shot_id']} — {shot['author_label']}", size,
            shot["verdict"][:110]]


def build_sheet(diag_dir, out_path, labels=True):
    """compose the mosaic; returns the sidecar meta (never written
    when labels=False — the unlabeled variant is a TEST artifact for
    the byte-pair teeth, never a shippable document)."""
    diag_dir = Path(diag_dir)
    rep = json.loads((diag_dir / "report.json").read_text())
    meta, shots = rep["meta"], rep["shots"]
    if len(shots) != 5:
        raise SystemExit(f"REFUSED: report holds {len(shots)} shots, "
                         "not the five requested views — a sheet for "
                         "a half-built report would read like the "
                         "five the author asked for")
    cols, rows = 3, 2
    W = cols * TILE_W + (cols + 1) * PAD
    H = BANNER_H + rows * (TILE_H + CAP_H + PAD) + PAD
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    fbig, fmid, fsm = _font(30), _font(20), _font(17)

    banner = (f"entry 41c diagnostic stills — run {meta['run']} — "
              "HUMAN VISUAL INSPECTION: PENDING")
    d.text((PAD + 4, 16), banner, font=fbig, fill=INK)
    d.text((PAD + 4, BANNER_H - 30),
           "mechanical checks re-bound to the ledgers by "
           "tools/e41_diag_report.py; pixel LOOK is the reader's job",
           font=fsm, fill=DIM)

    tiles = []
    for i, s in enumerate(shots):
        cx = PAD + (i % cols) * (TILE_W + PAD)
        cy = BANNER_H + (i // cols) * (TILE_H + CAP_H + PAD)
        if s.get("rendered"):
            png = diag_dir / s["png"]
            if not png.is_file():
                raise SystemExit(f"REFUSED: report claims {s['png']} "
                                 "but the file is not on disk — never "
                                 "paint a placeholder over a missing "
                                 "stilled frame")
            tile = _fit(Image.open(png).convert("RGB"),
                        TILE_W, TILE_H)
            sheet.paste(tile, (cx, cy))
            tiles.append({"png": s["png"], "sha256": hashlib.sha256(
                png.read_bytes()).hexdigest()})
        else:
            d.rectangle([cx, cy, cx + TILE_W, cy + TILE_H],
                        fill=REFUSE_BG)
            msg = ("REFUSED — no still invented"
                   if "refused" in s else "NOT RENDERED — window gap")
            d.text((cx + 20, cy + TILE_H // 2 - 14), msg, font=fmid,
                   fill=INK)
            tiles.append({"png": None})
        if labels:
            y = cy + TILE_H + 4
            lines = []
            for ln in caption_lines(s):
                lines += _wrap(d, ln, fsm, TILE_W - 8)
            # 4 drawn lines max: CAP_H(96) + PAD(14) of gutter fits
            # 4*26+4 = 108 — an uncapped wrap could bleed the caption
            # of row 0 under row 1's tiles (labels climbing over
            # neighbors is how a labeled sheet becomes unreadable).
            for wr in lines[:4]:
                d.text((cx + 4, y), wr, font=fsm, fill=INK)
                y += 26
    sheet.save(out_path)
    return {"sheet": str(out_path),
            "sheet_sha256": hashlib.sha256(
                Path(out_path).read_bytes()).hexdigest(),
            "tiles": tiles,
            "from_report_sha256": hashlib.sha256(
                (diag_dir / "report.json").read_bytes()).hexdigest(),
            "banner": banner, "labels": labels}


def _self_check() -> int:
    import tempfile
    ok = []

    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    src = Path(__file__).resolve().read_text()

    def lit(*parts):
        return "".join(parts)

    say(lit("DejaVuSans-Bold") in src,
        "labels render with the SAME PRIMARY house font as the video "
        "cards (presentation.py); primary-equality + dejavu-only pins "
        "ride tests/test_e41c_diag.py")
    say(lit("labels=True") in src and lit("labels", "=False") in src,
        "the byte-pair teeth need a label-free control render built "
        "by the SAME compose path (PRESENT-1 law: the label must be "
        "proven IN THE OUTPUT, not in the code that intended it)")
    bad = {k: v for k, v in diag_law.lint_never_bound(
        src, ["build_sheet", "caption_lines", "_fit", "_wrap",
              "_font", "_self_check"]).items() if v}
    say(not bad, f"never-bound lint on this sheet builder: "
        f"{bad or 'clean'} — a NameError HERE would die in the "
        "author's post-window CPU step, after the GPU work was "
        "already paid for (same class entry 41c caught twice)")

    with tempfile.TemporaryDirectory() as tdp:
        td = Path(tdp)
        d = td / "diag"
        d.mkdir()
        shots = []
        for i in range(5):
            s = {"shot_id": ["overview", "uav", "camera_rover",
                             "push_rover", "crash_site"][i],
                 "author_label": ["full-scene overview", "UAV close-up",
                                  "camera rover close-up",
                                  "push/pull rover close-up",
                                  "crash-site close-up"][i]}
            if i == 3:      # one REFUSED cell: the sheet must label
                s["refused"] = ("the event plan cuts to 1 ground-level "
                                "hand(s); the 2-th requested hand has "
                                "no segment behind it — no invented "
                                "shot")
                shots.append(s)
                continue
            name = f"{i + 1:02d}_{s['shot_id']}.png"
            im = Image.new("RGB", (1280, 720),
                           (30 + 40 * i, 60, 90 - 10 * i))
            im.save(d / name)
            s.update({"t": 10.0 * (i + 1), "mode": "x",
                      "subject": ["", "uav", "rover_b", "", "crash_w"][i],
                      "rendered": True, "png": name,
                      "png_sha256": hashlib.sha256(
                          (d / name).read_bytes()).hexdigest(),
                      "png_bytes": (d / name).stat().st_size,
                      "subject_px": {"px_w": 150.0 + 50 * i,
                                     "px_h": 170.0 + 50 * i,
                                     "maxdim_frac": 0.2 + 0.1 * i,
                                     "onframe_frac": 1.0},
                      "verdict": "MECHANICALLY-OK"})
            shots.append(s)
        meta = {"run": "fixture_run",
                "human_visual_inspection": "PENDING"}
        (d / "report.json").write_text(json.dumps(
            {"meta": meta, "shots": shots}))

        out = d / "contact_sheet.png"
        side = build_sheet(d, out)
        say(out.is_file(), "sheet written")
        sheet = Image.open(out)
        say(sheet.width == 3 * TILE_W + 4 * PAD
            and sheet.height == BANNER_H + 2 * (TILE_H + CAP_H + PAD)
            + PAD, f"sheet dims {sheet.size} match the grid law")
        say(len(side["tiles"]) == 5
            and side["tiles"][3].get("png") is None,
            "sidecar: 5 tiles, the refused cell carries NO png — and "
            "the sheet painted a labeled panel, not a stand-in")
        # PRESENT-1 teeth: pair-renders that MUST differ in BYTES:
        out2 = d / "unlabeled.png"
        build_sheet(d, out2, labels=False)
        a, b = out.read_bytes(), out2.read_bytes()
        say(a != b,
            "labeled vs UNLABELED renders DIFFER IN BYTES — the "
            "labels are in the output, not just in the code path "
            "that was supposed to draw them")
        # ink teeth: caption bands and the refusal panel must carry
        # measurable light-on-dark ink where the text sits:
        gray = sheet.convert("L")
        px = gray.load()

        def ink_in(x0, y0, x1, y1):
            vals = [px[x, y] for y in range(y0, y1, 2)
                    for x in range(x0, x1, 2)]
            light = sum(1 for v in vals if v > 120)
            return light / max(1, len(vals))

        c2 = 1 * (TILE_W + PAD) + PAD
        band_y = BANNER_H + TILE_H + 4
        say(ink_in(c2, band_y, c2 + TILE_W, band_y + CAP_H) > 0.01,
            "the uav tile's caption band carries REAL ink (light "
            "pixels on the dark band) — band label ink MEASURED")
        # refused fixture shot is index 3 -> row 1, col 0 (i % cols):
        rx = PAD
        ryy = BANNER_H + 1 * (TILE_H + CAP_H + PAD)
        say(ink_in(rx, ryy + TILE_H + 4, rx + TILE_W,
                   ryy + TILE_H + CAP_H) > 0.01
            and ink_in(rx, ryy, rx + TILE_W, ryy + TILE_H) > 0.005,
            "the refused cell carries ink in the PANEL and its "
            "caption — a refusal the reader cannot see is the "
            "invisible-gap class the report law already refuses")
        say(ink_in(PAD, 10, sheet.width - PAD, BANNER_H - 8) > 0.005,
            "the PENDING banner is INK on the sheet, not only a "
            "string in the sidecar")
        # sidecar hashes bind the sheet to the pngs it actually used:
        say(side["tiles"][0]["sha256"] == shots[0]["png_sha256"],
            "sidecar tile hash == report png hash (the sheet and the "
            "recheck hashed the SAME bytes the author will upload)")
        r2 = Image.open(out2).convert("L").load()
        band2 = [r2[x, y] for y in range(band_y, band_y + CAP_H, 2)
                 for x in range(c2, c2 + TILE_W, 2)]
        say(sum(1 for v in band2 if v > 120) == 0,
            "the UNLABELED control has NO caption-band ink — proves "
            "the ink the previous items counted came from the labels")
    print(f"CONTACT_SHEET_SELFCHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    diag_dir = Path(sys.argv[1])
    out = (Path(sys.argv[sys.argv.index("--out") + 1])
           if "--out" in sys.argv else diag_dir / "contact_sheet.png")
    side = build_sheet(diag_dir, out)
    (out.with_suffix(".meta.json")).write_text(json.dumps(side,
                                                          indent=2))
    print(f"CONTACT_SHEET_OK {out} ({side['sheet_sha256'][:16]}…; "
          "labels in-rendered, self-check proves the ink) — HUMAN "
          "VISUAL INSPECTION still PENDING")
