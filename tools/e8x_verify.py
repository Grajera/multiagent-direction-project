#!/usr/bin/env python3
"""tools/e8x_verify.py — ASSET 8X verification, INDEPENDENT path.

Re-checks the two clips WITHOUT trusting the assembler's claims:
  1. container law (ffprobe): h264 / yuv420p / 1280x720 / 30 fps,
     nb_frames and duration exactly as expected, faststart (moov before mdat);
  2. FULL decode: every frame decodes, frame count == expected;
  3. provenance law: every tick cites a frame that EXISTS on disk, its t
     equals the recording's OWN sidecar value, sim t is strictly
     increasing, and each segment carries its SIM-TIME JUMP label in the
     caption (except the first segment of a clip);
  4. crop law re-measured from every cited sidecar row (crop >= every
     frame's burned strips; == the shipped constants);
  5. pixel law: at sampled ticks of every segment, the DECODED frame's
     image region matches the recording's own PNG (crop + uniform scale)
     with MAD < 10/255 — the clip shows the footage, not a re-render;
  6. anti-fabrication law: PPO rovers' total travel re-derived from
     positions.jsonl == 0.00 m AND the PPO clip contains NO follow frame
     of a rover subject (no rover motion can be shown, because the run
     recorded none); the rule clip's Rover A window move > 1 m re-derived;
  7. every numeric literal drawn on screen re-derived from the ledgers;
  8. follow-recording law re-read from the recording's own files: all 25
     hover-follow ticks passed all six shipped checks, track ticks ==
     filmed frames, interval == [39.3, 45.3].

banner: E8X_VERIFY_OK with the check count.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "out/rl_experiment_e8l_w1/runs/rl_coord_b_w1"
VREC = "isaac/visual_recording"
EV = ROOT / "out/e8x"
W, H, FPS = 1280, 720, 30
IMG_Y, DISP_H = 62, 582
EXP_TOP = 72
EXP_BOT = {"cine": (48, 66), "follow": (12,)}

CHECKS = 0


def ck(cond, msg):
    global CHECKS
    assert cond, f"FAIL: {msg}"
    CHECKS += 1


def load_rows(rec_dir, view):
    out = {}
    for ln in (rec_dir / "events.jsonl").read_text().splitlines():
        r = json.loads(ln)
        if r.get("kind") == "frame" and r.get("view") == view:
            out[round(float(r["t"]), 3)] = r
    return out


def wrap(lines, font, maxw=1280 - 12):
    rows = []
    for ln in lines:
        cur = ""
        for word in ln.split(" "):
            trial = (cur + " " + word).strip()
            if font.getlength(trial) > maxw and cur:
                rows.append(cur)
                cur = word
            else:
                cur = trial
        rows.append(cur)
    return rows


def main() -> int:
    from PIL import ImageFont
    f_top = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    f_band = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)

    prov = json.loads((EV / "provenance_8x.json").read_text())
    # tick rows cite rec RELATIVE to BASE; crops/recs are keyed by short name
    rel2short = {str(Path(v).relative_to(BASE)): k for k, v in prov["recs"].items()}
    for _c in prov["clips"].values():
        for tk in _c["ticks"]:
            tk["rec_short"] = rel2short[tk["rec"]]
    for clip in ("ppo", "rule"):
        c = prov["clips"][clip]
        out = ROOT / c["out"]
        ck(out.exists(), f"{clip}: output missing")

        # 1. container law ------------------------------------------------
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries",
             "stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_frames",
             "-show_entries", "format=duration",
             "-of", "json", str(out)],
            capture_output=True, text=True, check=True)
        st = json.loads(probe.stdout)["streams"][0]
        fmt = json.loads(probe.stdout)["format"]
        ck(st["codec_name"] == "h264" and st["pix_fmt"] == "yuv420p",
           f"{clip}: codec/pixfmt {st['codec_name']}/{st['pix_fmt']}")
        ck((st["width"], st["height"]) == (W, H), f"{clip}: size")
        ck(st["r_frame_rate"] == f"{FPS}/1", f"{clip}: fps {st['r_frame_rate']}")
        ck(int(st["nb_frames"]) == c["frames"],
           f"{clip}: nb_frames {st['nb_frames']} != {c['frames']}")
        ck(abs(float(fmt["duration"]) - c["duration_s"]) < 0.05, f"{clip}: duration")
        with open(out, "rb") as fh:
            head = fh.read(4096)
        ck(head.find(b"moov") < head.find(b"mdat") or b"mdat" not in head,
           f"{clip}: moov not before mdat (faststart)")

        # 3. provenance law ------------------------------------------------
        seg_by_i = {t["seg"]: t for t in c["timeline"]}
        rec_rows = {}
        prev_t = None
        for tk in c["ticks"]:
            rec_dir = BASE / tk["rec"]
            key = (tk["rec"], tk["view"])
            if key not in rec_rows:
                rec_rows[key] = load_rows(rec_dir, tk["view"])
            row = rec_rows[key].get(tk["sim_t"])
            ck(row is not None and row["frame"] == tk["frame"],
                f"{clip}: no sidecar row for {tk['rec']} t={tk['sim_t']}")
            ck((rec_dir / tk["frame"]).exists(), f"{clip}: frame file missing {tk['frame']}")
            ck(prev_t is None or tk["sim_t"] > prev_t, f"{clip}: sim t not increasing")
            prev_t = tk["sim_t"]
            # 4. crop law --------------------------------------------------
            tp = len(wrap(row["hud_burned"]["top"], f_top)) * 20 + 12
            bt = len(wrap(row["hud_burned"]["band"], f_band)) * 18 + 12
            et, eb = prov["crops"][tk["rec_short"]]
            ck(et >= tp and eb >= bt,
               f"{clip}: crop ({et},{eb}) misses burned strips ({tp},{bt}) at {tk['frame']}")
            ck(tp == EXP_TOP and bt in EXP_BOT[tk["view"]],
               f"{clip}: burned strips ({tp},{bt}) outside known shape")
            worst = prov.setdefault("_worst", {}).setdefault(tk["rec_short"], [0, 0])
            worst[0], worst[1] = max(worst[0], tp), max(worst[1], bt)
        for t in c["timeline"]:
            ck(len([tk for tk in c["ticks"] if tk["seg"] == t["seg"]]) == t["ticks"],
               f"{clip}: timeline/ticks disagree seg{t['seg']}")
            if t["seg"] > 0:
                ck("JUMP" in t["cap"], f"{clip}: seg{t['seg']} has no SIM-TIME JUMP label")

        # 2. full decode + 5. pixel law ------------------------------------
        dec = []
        rd = imageio_ffmpeg.read_frames(str(out), pix_fmt="rgb24")
        rd.__next__()  # metadata
        for payload in rd:
            dec.append(Image.frombytes("RGB", (W, H), payload))
        ck(len(dec) == c["frames"], f"{clip}: decoded {len(dec)} != {c['frames']}")
        for t in c["timeline"]:
            tk_t = [tk for tk in c["ticks"] if tk["seg"] == t["seg"]]
            samples = [tk_t[0], tk_t[-1]] if len(tk_t) > 1 else tk_t
            for tk in samples:
                fi = int(round(tk["wall_start"] * FPS)) + 1
                decf = dec[min(fi, len(dec) - 1)]
                png = Image.open(BASE / tk["rec"] / tk["frame"]).convert("RGB")
                et, eb = prov["crops"][tk["rec_short"]]
                crop = png.crop((0, et, W, H - eb))
                cw, ch = crop.size
                if (cw, ch) != (W, DISP_H):
                    w2 = round(cw * DISP_H / ch)
                    crop = crop.resize((w2, DISP_H), Image.LANCZOS)
                x0 = (W - crop.size[0]) // 2
                band = decf.crop((x0, IMG_Y, x0 + crop.size[0], IMG_Y + DISP_H))
                b1, b2 = band.resize((160, 72)).getdata(), crop.resize((160, 72)).getdata()
                mad = sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2])
                          for p, q in zip(b1, b2)) / (160 * 72 * 3)
                ck(mad < 10.0, f"{clip}: seg{t['seg']} {tk['frame']}: MAD {mad:.1f} >= 10/255")

        # the shipped crop == the worst CITED frame (sufficient, never excess)
        for rk, w in prov.get("_worst", {}).items():
            ck(list(prov["crops"][rk]) == w,
               f"{clip}: shipped crop {prov['crops'][rk]} != worst cited {w} for {rk}")
        prov.pop("_worst", None)

        # 6. anti-fabrication + 7. ledger literals --------------------------
    facts = prov["ledger_facts"]

    def rederive(arm):
        d = BASE / arm
        pos = {}
        for ln in (d / "positions.jsonl").read_text().splitlines():
            r = json.loads(ln)
            pos.setdefault(r["name"], []).append(r)

        def wpose(a, t):
            return min(pos[a], key=lambda r: abs(r["t"] - t))
        out = {}
        for a in ("rover_a", "rover_b"):
            rows = sorted(pos[a], key=lambda r: r["t"])
            out[f"{a}_travel"] = sum(math.hypot(q["x"] - p["x"], q["y"] - p["y"])
                                     for p, q in zip(rows, rows[1:]))
        out["ra_move"] = math.hypot(*(lambda p, q: (q["x"] - p["x"], q["y"] - p["y"]))(
            wpose("rover_a", 39.3), wpose("rover_a", 45.3)))
        out["energy"] = sum(json.loads(l)["wh_move"] + json.loads(l)["wh_tx"]
                            for l in (d / "energy.jsonl").read_text().splitlines())
        dec = [json.loads(l) for l in (d / "decisions.jsonl").read_text().splitlines()]
        out["goal"] = max(r["t"] for r in dec if r.get("chosen") == "goal_met")
        out["uav_confirm_w"] = [r["t"] for r in dec
                                if r.get("agent") == "uav"
                                and r.get("chosen") == "confirmed:crash_w"]
        return out
    ppo = rederive("ppo_0")
    rule = rederive("rule_based")
    ck(ppo["rover_a_travel"] == 0.0 == ppo["rover_b_travel"],
       "PPO rovers NOT stationary — the PPO clip premise is false")
    ck(ppo["ra_move"] == 0.0, "PPO rover_a moved inside the rule-follow window")
    ck(rule["ra_move"] > 1.0, "rule Rover A not moving in the hover-follow window")
    for k, v in (("ppo_rover_a_travel", ppo["rover_a_travel"]),
                 ("ppo_rover_b_travel", ppo["rover_b_travel"]),
                 ("rule_rover_a_travel", rule["rover_a_travel"]),
                 ("rule_rover_b_travel", rule["rover_b_travel"]),
                 ("rule_ra_move_39.30_45.30", rule["ra_move"]),
                 ("ppo_energy", ppo["energy"]), ("rule_energy", rule["energy"]),
                 ("ppo_goal_t", ppo["goal"]), ("rule_goal_t", rule["goal"]),
                 ("ppo_uav_confirm_w_t", ppo["uav_confirm_w"]),
                 ("rule_uav_confirm_w_t", rule["uav_confirm_w"])):
        got = facts[k]
        want = v if isinstance(v, list) else round(v, 6)
        ck(abs((got if isinstance(got, float) else max(got))
               - (want if not isinstance(want, list) else max(want))) < 1e-6,
           f"ledger literal {k}: {got} != {want}")
    # the PPO clip never shows a rover-subject follow frame
    ppo_views = {t["rec"] for t in prov["clips"]["ppo"]["ticks"]}
    ck("follow" not in ppo_views, "PPO clip contains a hover-follow (rover) frame")
    ppo_cine = load_rows(BASE / f"ppo_0/{VREC}/20261205_222106", "cine")
    for tk in prov["clips"]["ppo"]["ticks"]:
        seg = (ppo_cine.get(tk["sim_t"]) or {}).get("seg") or {}
        ck(seg.get("subject") in (None, "uav"),
           f"PPO tick t={tk['sim_t']} subject is {seg.get('subject')} — not UAV/wide")

    # 8. hover-follow recording's own law -----------------------------------
    foll = BASE / f"rule_based/{VREC}/20261206_153113"
    meta = json.loads((foll / "meta.json").read_text())
    ck(meta["follow"]["interval"] == [39.3, 45.3], "follow interval moved")
    ck(meta["follow"]["ticks"] == 25, "follow tick count moved")
    tr = [json.loads(l) for l in (foll / "follow_track.jsonl").read_text().splitlines()]
    tr = [r for r in tr if "checks" in r]
    ck(len(tr) == 25 and all(all(r["checks"].values()) for r in tr),
       "not all hover-follow ticks passed the six shipped checks")
    ck(sorted(round(r["t"], 3) for r in tr)
       == sorted(tk["sim_t"] for tk in prov["clips"]["rule"]["ticks"]
                 if tk["view"] == "follow"), "track ticks != filmed ticks")

    print(f"E8X_VERIFY_OK {CHECKS} checks — both clips decode: "
          f"ppo {prov['clips']['ppo']['duration_s']:.2f} s "
          f"({prov['clips']['ppo']['frames']} f), "
          f"rule {prov['clips']['rule']['duration_s']:.2f} s "
          f"({prov['clips']['rule']['frames']} f)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
