#!/usr/bin/env python3
"""tools/e8x_assemble.py — ASSET 8X: TWO SEPARATE short robot clips for
PowerPoint (PPO demo + Rule-based demo), CPU-only, from RECORDED footage
already on disk. No Isaac Sim, no GPU, no re-render, no new evaluation,
no camera/sim/policy/ledger change, no interpolation, no invented motion.

what this file is (and is not):
  * a CPU PRESENTATION assembler. Every image pixel inside the footage
    panel is a recording's own PNG (crop + uniform LANCZOS scale, aspect
    preserved). It draws only its own label bands (controller name,
    per-tick sim clock, segment caption, ledger facts).
  * TWO clips, one per controller, so each can sit beside a graph:
      ppo_robot_demo.mp4   — PPO arm: the camera follows the flying UAV;
                             the WIDE frames show both rovers at their
                             spawn (the run's positions ledger says each
                             rover's TOTAL travel is 0.00 m — no rover
                             motion is manufactured anywhere).
      rule_robot_demo.mp4  — rule-based arm: UAV frames + the APPROVED
                             8W Rover A hover-follow recording
                             (continuous recorded track, sim t
                             39.30->45.30 s, 25 grid ticks, every tick
                             passed all six shipped camera checks — a
                             failing tick REFUSED the whole recording)
                             + the UAV's confirmation flight frames.
  * labels identify the CONTROLLER and the SIM-TIME on every frame;
    the burned-in HUD of the source frames is cropped away (HUD mask
    law below) so the clips carry minimal text.
  * HUD masking law (mirrors tools/e8v_assemble.py, proven there):
    the burned text is isaac/cine_law.burn_hud — top strip =
    len(wrapped top rows)*(max(14,w//84)+5) + 2*6, bottom strip =
    len(wrapped band rows)*(max(13,w//96)+5) + 2*6, w=1280. THIS tool
    RE-IMPLEMENTS that wrap from each sidecar row's hud_burned text and
    crops the WORST-CASE strips over the frames USED, asserted == the
    expected constants (cine 72/66, hover-follow 72/12), so the crop
    provably removes every burned diagnostic row (including the known
    8N-documented 2026-12-05 engine-label misprint, which is NEVER
    shown; the clip label comes from the grid's own results.json row
    plus the run dir's scenario.json). The agent-name tags (colored dot
    + name AT the agent) are KEPT — they answer "which robot is which"
    and are not edge text. Agent poses are NEVER altered, averaged,
    blended, interpolated or invented.
  * the honesty law: every number drawn (0.00 m rovers / 264.8 m /
    408.5 m / 15.00 m in window / 17.81 Wh / 105.65 Wh / goal t=60.0 s /
    UAV confirm t=52.0 s) is RE-DERIVED from the runs' own
    positions.jsonl + energy.jsonl + decisions.jsonl at runtime and the
    build REFUSES on if a printed literal disagrees. n = 1 per arm —
    no statistical claim is made or implied.
  * this session made NO pixel judgement: output carries
    HUMAN VISUAL INSPECTION: PENDING until the author watches it.

usage:
  .venv-rl/bin/python -I tools/e8x_assemble.py
  .venv-rl/bin/python -I tools/e8x_assemble.py --self-check
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "out/rl_experiment_e8l_w1/runs/rl_coord_b_w1"
VREC = "isaac/visual_recording"
RECS = {
    "ppo":    BASE / f"ppo_0/{VREC}/20261205_222106",       # cine, t 0.1-228.8
    "old":    BASE / f"rule_based/{VREC}/20261205_222153",  # cine (UAV opening)
    "dense":  BASE / f"rule_based/{VREC}/20261206_123549",  # cine 0.5 s cadence
    "follow": BASE / f"rule_based/{VREC}/20261206_153113",  # 8W Rover A hover-follow
}
VDIR = ROOT / "deliverables/presentation_assets/video"
OUTS = {"ppo": VDIR / "ppo_robot_demo.mp4",
        "rule": VDIR / "rule_robot_demo.mp4"}
EV = ROOT / "out/e8x"

FPS = 30
W, H = 1280, 720
# burn_hud geometry at w=1280 (cine_law, ROUND THREE sizes)
TOP_F, TOP_LH, PAD = 15, 20, 6      # max(14,1280//84), +5, pad
BAND_F, BAND_LH = 13, 18            # max(13,1280//96), +5
# crop law: crop = measured worst case over the frames USED from each
# recording (e8v law). Constants below are SHAPE bounds, asserted: every
# burned top strip is exactly 72 px (3 rows); bottoms are 48 or 66 for
# cine rows, 12 (empty band) for hover-follow rows.
EXP_TOP = 72
EXP_BOT = {"cine": (48, 66), "follow": (12,)}

# canvas layout: header y 6-38, caption y 40-58, image band y IMG_Y..IMG_Y+DISP_H,
# fact rows below (fixed rows, so both source crops share one layout)
IMG_Y, DISP_H = 62, 582
SUB_Y, FACT1_Y, FACT2_Y = 42, 660, 688

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fnt(px: int):
    return ImageFont.truetype(FONT, px)


def wrap(lines, font, maxw=1280 - 2 * PAD):
    """EXACT replication of cine_law.burn_hud's inner wrap()."""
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


def strip_heights(hud):
    """(top_px, bottom_px) of the burned strips for one sidecar row."""
    top = len(wrap(hud["top"], fnt(TOP_F))) * TOP_LH + 2 * PAD
    bot = len(wrap(hud["band"], fnt(BAND_F))) * BAND_LH + 2 * PAD
    return top, bot


def load_frames(rec: Path, view: str):
    """t -> sidecar row, for ONE view kind. Follow grid ticks come from
    the recording's OWN events.jsonl (kind frame, view follow)."""
    out = {}
    for ln in (rec / "events.jsonl").read_text().splitlines():
        r = json.loads(ln)
        if (r.get("kind") == "frame" and str(r.get("frame", "")).startswith("frame_")
                and r.get("view") == view):
            out[round(float(r["t"]), 3)] = r
    return out


CROPS = {}  # rec_key -> (top, bot), filled by the crop law before composing


def panel_img(rec_key, row):
    """source PNG -> cropped + uniformly scaled image (aspect preserved)."""
    png = Image.open(RECS[rec_key] / row["frame"]).convert("RGB")
    assert png.size == (1280, 720), f"{row['frame']} is not 1280x720"
    top, bot = CROPS[rec_key]
    crop = png.crop((0, top, 1280, 720 - bot))
    cw, ch = crop.size
    if ch == DISP_H and cw == 1280:
        return crop, 0
    w2 = round(cw * DISP_H / ch)
    assert abs(w2 / DISP_H - cw / ch) < 0.01, "non-uniform scale"
    return crop.resize((w2, DISP_H), Image.LANCZOS), (1280 - w2) // 2


def compose(clip, seg, row, src_t, facts):
    im = Image.new("RGB", (W, H), (10, 10, 12))
    d = ImageDraw.Draw(im)
    head = ("PPO arm  ·  world_v1 map stage  ·  isaac replay of RECORDED decisions"
            if clip == "ppo" else
            "Rule-based arm  ·  world_v1 map stage  ·  isaac replay of RECORDED decisions")
    d.text((16, 6), head, font=fnt(22), fill=(235, 235, 235))
    d.text((W - 16, 6), f"sim t = {src_t:.2f} s", font=fnt(26),
           fill=(255, 235, 80), anchor="ra")
    d.text((16, SUB_Y), seg["cap"], font=fnt(18), fill=(200, 206, 222))
    img, x0 = panel_img(seg["rec"], row)
    im.paste(img, (x0, IMG_Y))
    f1, f2 = facts[clip]
    d.text((W // 2, FACT1_Y), f1, font=fnt(19), fill=(178, 188, 204), anchor="ma")
    d.text((W // 2, FACT2_Y), f2, font=fnt(17), fill=(150, 156, 168), anchor="ma")
    return im


def ledger_facts():
    out = {}
    for arm, key in (("ppo_0", "ppo"), ("rule_based", "rule")):
        d = BASE / arm
        pos = {}
        for ln in (d / "positions.jsonl").read_text().splitlines():
            r = json.loads(ln)
            pos.setdefault(r["name"], []).append(r)

        def wpose(a, t):
            return min(pos[a], key=lambda r: abs(r["t"] - t))
        for a in ("rover_a", "rover_b"):
            rows = sorted(pos[a], key=lambda r: r["t"])
            out[f"{key}_{a}_travel"] = sum(
                math.hypot(q["x"] - p["x"], q["y"] - p["y"])
                for p, q in zip(rows, rows[1:]))
        out[f"{key}_ra_move_39.30_45.30"] = math.hypot(
            *(lambda p, q: (q["x"] - p["x"], q["y"] - p["y"]))(
                wpose("rover_a", 39.3), wpose("rover_a", 45.3)))
        tot = 0.0
        for ln in (d / "energy.jsonl").read_text().splitlines():
            r = json.loads(ln)
            tot += r["wh_move"] + r["wh_tx"]
        out[f"{key}_energy"] = tot
        dec = [json.loads(l) for l in (d / "decisions.jsonl").read_text().splitlines()]
        out[f"{key}_goal_t"] = max(r["t"] for r in dec if r.get("chosen") == "goal_met")
        out[f"{key}_uav_confirm_w_t"] = [
            r["t"] for r in dec
            if r.get("agent") == "uav" and r.get("chosen") == "confirmed:crash_w"]
    return out


def build_clips(frames, facts):
    """(clip -> segment list). Every tick cites (rec, exact sidecar t)."""
    def seg(rec, view, cap, ts, per):
        s = dict(rec=rec, view=view, cap=cap, ticks=[], per=per)
        pool = frames[rec]
        for t in ts:
            assert t in pool, f"{rec}: sidecar has no {view} frame at t={t}"
            s["ticks"].append(t)
        return s

    clips = {
        "ppo": [
            seg("ppo", "cine", "WIDE — mission start; every robot at its recorded spawn position",
                [0.1], 75),
            seg("ppo", "cine", "SIM-TIME JUMP 0.1→5.1 s · camera FOLLOWS THE UAV — "
                "sim t 5.10→10.10 s (UAV discovers crash_w and REPORTs at t=2 s)",
                [5.1, 10.1], 60),
            seg("ppo", "cine", "SIM-TIME JUMP 10.1→64.5 s · WIDE after goal_met t=60.0 s — "
                "both rovers never moved (total travel 0.00 m, positions ledger)",
                [64.492, 71.044, 77.919, 84.667], 51),
            seg("ppo", "cine", "SIM-TIME JUMP 84.7→95.7 s · camera FOLLOWS THE UAV — "
                "sim t 95.70→100.53 s (UAV still operating after the goal latched)",
                [95.703, 100.526], 60),
        ],
        "rule": [
            seg("old", "cine", "camera FOLLOWS THE UAV — sim t 5.10→10.10 s "
                "(UAV discovers crash_w; tasks both rovers at t=12.0 s)",
                [5.1, 10.1], 60),
            seg("follow", "follow", "SIM-TIME JUMP 10.1→39.3 s · ROVER A HOVER-FOLLOW — the "
                "approved continuous recorded track, sim t 39.30→45.30 s, 25/25 ticks passed "
                "all six shipped camera checks; Rover A walked "
                f"{facts['rule_ra_move_39.30_45.30']:.2f} m in this window (ledger)",
                [round(39.3 + 0.25 * k, 3) for k in range(25)], 12),
            seg("dense", "cine", "SIM-TIME JUMP 45.3→52.0 s · camera FOLLOWS THE UAV — "
                "the UAV confirmed crash_w at t=52.0 s (decisions ledger)",
                [52.0, 52.5, 53.0], 51),
        ],
    }
    return clips


def main() -> int:
    selfcheck = "--self-check" in sys.argv
    frames = {
        "ppo": load_frames(RECS["ppo"], "cine"),
        "old": load_frames(RECS["old"], "cine"),
        "dense": load_frames(RECS["dense"], "cine"),
        "follow": load_frames(RECS["follow"], "follow"),
    }
    facts = ledger_facts()

    # --- ledger law: printed literals must equal re-derived values -----
    assert facts["ppo_rover_a_travel"] == 0.0 and facts["ppo_rover_b_travel"] == 0.0, \
        "PPO rovers NOT stationary — the PPO clip premise would be false"
    assert abs(facts["rule_rover_a_travel"] - 264.8) < 0.1
    assert abs(facts["rule_rover_b_travel"] - 408.5) < 0.1
    assert abs(facts["rule_energy"] - 105.65) < 0.01
    assert abs(facts["ppo_energy"] - 17.81) < 0.01
    assert facts["ppo_goal_t"] == 60.0 == facts["rule_goal_t"]
    assert facts["ppo_uav_confirm_w_t"] == [52.0] == facts["rule_uav_confirm_w_t"]
    assert facts["rule_ra_move_39.30_45.30"] > 1.0, "Rover A not moving in its window"
    assert facts["ppo_ra_move_39.30_45.30"] == 0.0

    # engine identity law: labels come from the GRID's own results.json rows
    # (the 2026-12-05 burned engine row is the known 8N misprint and is cropped)
    rows = json.loads((ROOT / "out/rl_experiment_e8l_w1/results.json").read_text())
    arms = {r["arm"] for r in rows if r.get("scenario") == "rl_coord_b_w1"}
    assert arms == {"rule_based", "ppo:0"}, f"grid rows: {arms}"
    scen = json.loads((BASE / "ppo_0/scenario.json").read_text())
    assert "ppo_v1_s0" in json.dumps(scen), "ppo_0 scenario dump has no PPO model ref"

    clips = build_clips(frames, facts)

    facts_lines = {
        "ppo": (f"rovers TOTAL travel 0.00 m  ·  goal_met t = {facts['ppo_goal_t']:.1f} s  ·  "
                f"total simulated energy {facts['ppo_energy']:.2f} Wh  (run's own ledgers)",
                "isaac-rendered replay of RECORDED headless decisions — NOT live control  ·  "
                "world_v1 transfer eval, n = 1, no statistical claim  ·  NOT the flat test grid"),
        "rule": (f"rover A {facts['rule_rover_a_travel']:.1f} m  ·  "
                 f"rover B {facts['rule_rover_b_travel']:.1f} m total travel  ·  "
                 f"goal_met t = {facts['rule_goal_t']:.1f} s  ·  "
                 f"{facts['rule_energy']:.2f} Wh  (run's own ledgers)",
                 "isaac-rendered replay of RECORDED headless decisions — NOT live control  ·  "
                 "world_v1 eval, n = 1, no statistical claim  ·  NOT the flat test grid"),
    }

    # --- crop law: worst-case strips over EVERY used frame --------------
    used = {k: [] for k in RECS}
    for clip in clips.values():
        for s in clip:
            for t in s["ticks"]:
                used[s["rec"]].append(frames[s["rec"]][t])
    measured = {}
    for rk, rws in used.items():
        view = "follow" if rk == "follow" else "cine"
        tops, bots = set(), set()
        for r in rws:
            tp, bt = strip_heights(r["hud_burned"])
            assert tp == EXP_TOP and bt in EXP_BOT[view], \
                f"{rk}: burned strip ({tp},{bt}) outside the known shape {EXP_BOT[view]}"
            tops.add(tp), bots.add(bt)
        CROPS[rk] = measured[rk] = (max(tops), max(bots))

    # --- duration law ----------------------------------------------------
    for clip, segs in clips.items():
        n = sum(len(s["ticks"]) * s["per"] for s in segs)
        assert 10.0 <= n / FPS <= 20.0, f"{clip}: {n / FPS:.2f} s out of the 10-20 s brief"
        prev = None
        for s in segs:
            for t in s["ticks"]:
                assert prev is None or t > prev, f"{clip}: sim t not increasing ({prev}->{t})"
                prev = t

    if selfcheck:
        # the wrap law BITES (a long top row -> extra row -> taller strip)
        th, bh = strip_heights({"top": ["x " * 300, "a", "b"], "band": ["a", "b"]})
        assert th > 3 * TOP_LH + 2 * PAD, "wrap law must grow the strip"
        # the crop law: measured == worst-case cited frame, and a 48-row
        # frame's burned bottom edge (720-48=672) stays inside the crop
        tp, bt = strip_heights(used["dense"][0]["hud_burned"])
        assert CROPS["dense"][0] == 72 and CROPS["dense"][1] >= bt, "crop must cover strips"
        assert bt in EXP_BOT["cine"]
        # the duration law rejects a clip outside 10-20 s
        bad = sum(len(s["ticks"]) * s["per"] for s in clips["ppo"]) + 30 * 200
        assert not (10.0 <= bad / FPS <= 20.0)
        print("E8X_SELFCHECK_OK crop/wrap/duration/monotonic laws bite "
              f"(crops {measured}, durations "
              f"{ {c: sum(len(s['ticks'])*s['per'] for s in segs)/FPS for c, segs in clips.items()} } s)")
        return 0

    # --- compose + encode -------------------------------------------------
    import imageio_ffmpeg
    EV.mkdir(parents=True, exist_ok=True)
    VDIR.mkdir(parents=True, exist_ok=True)
    prov = {"fps": FPS, "size": [W, H], "crops": measured, "clips": {}}
    for clip, segs in clips.items():
        out = OUTS[clip]
        writer = imageio_ffmpeg.write_frames(
            str(out), (W, H), pix_fmt_in="rgb24", pix_fmt_out="yuv420p",
            fps=FPS, codec="libx264", macro_block_size=8,
            output_params=["-crf", "18", "-preset", "medium", "-profile:v", "high",
                           "-level", "4.1", "-movflags", "+faststart"])
        writer.send(None)
        wall, ticks = 0.0, []
        timeline = []
        for i, s in enumerate(segs):
            w0 = wall
            for t in s["ticks"]:
                row = frames[s["rec"]][t]
                img = compose(clip, s, row, t, facts_lines)
                tw0 = wall
                for _ in range(s["per"]):
                    writer.send(img.tobytes())
                    wall += 1.0 / FPS
                ticks.append(dict(clip=clip, seg=i, sim_t=t,
                                  rec=str(RECS[s["rec"]].relative_to(BASE)),
                                  frame=row["frame"], view=s["view"],
                                  hold_frames=s["per"],
                                  wall_start=round(tw0, 4)))
            timeline.append(dict(clip=clip, seg=i, cap=s["cap"],
                                 wall_start=w0, wall_end=wall,
                                 sim_from=s["ticks"][0], sim_to=s["ticks"][-1],
                                 ticks=len(s["ticks"]), per_tick_frames=s["per"]))
        writer.close()
        prov["clips"][clip] = dict(out=str(out.relative_to(ROOT)),
                                   duration_s=round(wall, 3),
                                   frames=sum(len(s["ticks"]) * s["per"] for s in segs),
                                   timeline=timeline, ticks=ticks)

    (EV / "provenance_8x.json").write_text(json.dumps(dict(
        prov, recs={k: str(v) for k, v in RECS.items()},
        ledger_facts={k: (v if isinstance(v, list) else round(v, 6))
                      for k, v in facts.items()}), indent=1))
    print("E8X_ASSEMBLE_OK", OUTS["ppo"], OUTS["rule"])
    for clip, segs in clips.items():
        tl = prov["clips"][clip]
        print(f"  {clip}: {tl['duration_s']:.2f} s, {tl['frames']} frames @ {FPS} fps")
        for t in tl["timeline"]:
            print(f"    seg{t['seg']}: wall {t['wall_start']:5.2f}-{t['wall_end']:5.2f} s"
                  f"  sim {t['sim_from']}->{t['sim_to']} s"
                  f"  {t['ticks']} ticks x {t['per_tick_frames']} f")
    print(f"  crops {measured}; facts ppo_energy={facts['ppo_energy']:.4f} "
          f"rule_energy={facts['rule_energy']:.4f} Wh; "
          f"HUMAN VISUAL INSPECTION: PENDING")
    return 0


if __name__ == "__main__":
    sys.exit(main())
