#!/usr/bin/env python3
"""tools/e8x_contact_sheet.py — ASSET 8X human-review sheet.

Decodes the SHIPPED mp4s and lays sampled frames on one PNG per clip.
These are DECODED FRAMES OF THE MP4 (what the audience sees), not the
source PNGs. This tool makes NO pixel judgement: the sheet exists so the
author can eyeball both clips in one image. HUMAN VISUAL INSPECTION:
PENDING until watched.
"""
from __future__ import annotations

import json
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / "out/e8x"
VDIR = ROOT / "deliverables/presentation_assets/video"
W, H, FPS = 1280, 720, 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def main() -> int:
    prov = json.loads((EV / "provenance_8x.json").read_text())
    for clip in ("ppo", "rule"):
        c = prov["clips"][clip]
        out = ROOT / c["out"]
        # one frame per tick, first + last of every segment
        ticks = c["ticks"]
        byseg: dict[int, list] = {}
        for tk in ticks:
            byseg.setdefault(tk["seg"], []).append(tk)
        picks = []
        for seg, tks in sorted(byseg.items()):
            picks += [tks[0]] if len(tks) == 1 else [tks[0], tks[len(tks) // 2], tks[-1]]
        # decode ONCE, keep only needed indices
        need = {int(round(tk["wall_start"] * FPS)) + 1 for tk in picks}
        got = {}
        rd = imageio_ffmpeg.read_frames(str(out), pix_fmt="rgb24")
        rd.__next__()
        for i, payload in enumerate(rd):
            if i in need:
                got[i] = Image.frombytes("RGB", (W, H), payload)
        assert len(got) == len(need), f"{clip}: missing decoded samples"

        ncol = 3
        nrow = (len(picks) + ncol - 1) // ncol
        tw, th = 640, 385
        sheet = Image.new("RGB", (ncol * tw, nrow * (th + 26)), (10, 10, 12))
        d = ImageDraw.Draw(sheet)
        for i, tk in enumerate(picks):
            f = got[int(round(tk["wall_start"] * FPS)) + 1]
            x, y = (i % ncol) * tw, (i // ncol) * (th + 26)
            sheet.paste(f.resize((tw, th)), (x, y))
            d.text((x + 4, y + th + 4),
                   f"wall {tk['wall_start']:5.2f} s · sim t={tk['sim_t']:.2f} s · "
                   f"{tk['rec'].split('/')[0]}/{Path(tk['rec']).name} · "
                   f"{tk['frame']}",
                   font=ImageFont.truetype(FONT, 15), fill=(220, 225, 235))
        sheet_path = VDIR / f"contact_sheet_{clip}_robot_demo.png"
        sheet.save(sheet_path)
        print(f"E8X_SHEET_OK {sheet_path} ({len(picks)} decoded frames) — "
              "HUMAN VISUAL INSPECTION: PENDING")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
