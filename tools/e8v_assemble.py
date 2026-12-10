#!/usr/bin/env python3
"""tools/e8v_assemble.py — ASSET 8V: the FINAL side-by-side PPO vs
Rule-based 3D presentation video, CPU-only, from APPROVED recorded
frames only (the 8U contact sheet was visually reviewed and approved).

what this file is (and is not):
  * a CPU PRESENTATION assembler. It renders NO pixels of its own beyond
    label bands + a results table: every image pixel inside the panels is
    a recording's own PNG (crop + LANCZOS downscale, aspect preserved).
    NO Isaac Sim, NO camera/sim/policy/ledger changes, NO re-render,
    NO interpolation, NO alternate versions.
  * the frame map (every output tick -> source frame per panel) is
    derived from the recordings' OWN events.jsonl sidecars. Panels are
    aligned by SIMULATED TIME, never frame index:
      - the RIGHT (rule-based) panel drives the clock where its dense
        0.5 s recording exists; its source frame's t EQUALS the clock;
      - the LEFT (PPO) panel takes the newest PPO frame with t <= clock
        (a panel never shows footage LATER than the shared clock);
      - per-panel sublabels print each panel's actual source frame t,
        and every sim-time gap between segments carries an on-screen
        JUMP label. Nothing is ever shown "as simultaneous" that isn't.
  * HUD masking law: the burned HUD is isaac/cine_law.burn_hud — top
    strip = len(wrapped top rows)*(max(14,w//84)+5) + 2*6, bottom strip
    = len(wrapped band rows)*(max(13,w//96)+5) + 2*6, w=1280. THIS tool
    RE-IMPLEMENTS that exact wrap from each sidecar row's hud_burned
    text and crops the WORST-CASE strips over ALL used frames (72 top /
    66 bottom at 1280 px, MEASURED, asserted == expected), so the crop
    provably removes every burned diagnostic row while the robot-name
    tags (cine_law.draw_tags: a colored dot + the agent's name AT the
    agent — the "which robot is which" answer, never edge text) stay.
    Agent poses are NEVER altered, averaged, blended or invented.
  * every number drawn (264.8 m / 408.5 m / 17.81 Wh / 105.65 Wh /
    goal t=60.0 s / 0.00 m PPO rovers) is RE-DERIVED from the run's own
    positions.jsonl + energy.jsonl + decisions.jsonl at runtime and
    REFUSED on if a printed literal disagrees. (the 8V brief's table
    showed PPO energy "17.82"; the ledger sums to 17.8133 -> screen and
    report show the MEASURED 17.81, the 0.01 gap stated in the report.)
  * the honesty law: this session made NO pixel judgement; the output
    carries HUMAN VISUAL INSPECTION: PENDING until the author watches it.

usage:
  .venv-rl/bin/python -I tools/e8v_assemble.py
  .venv-rl/bin/python -I tools/e8v_assemble.py --self-check
"""
from __future__ import annotations

import bisect
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "out/rl_experiment_e8l_w1/runs/rl_coord_b_w1"
RECS = {
    "ppo":  BASE / "ppo_0/isaac/visual_recording/20261205_222106",
    "old":  BASE / "rule_based/isaac/visual_recording/20261205_222153",
    "new":  BASE / "rule_based/isaac/visual_recording/20261206_123549",
}
OUT = ROOT / "deliverables/presentation_assets/video/ppo_world_v1_comparison.mp4"
EV = ROOT / "out/e8v"

FPS = 30
W, H = 1920, 1080
PANEL_W = 924                       # (1920 - 3*24)/2
# burn_hud geometry at w=1280 (cine_law, ROUND THREE sizes)
TOP_F, TOP_LH, PAD = 15, 20, 6      # max(14,1280//84), +5, pad
BAND_F, BAND_LH = 13, 18            # max(13,1280//96), +5
EXP_CROP = (72, 66)                 # 3*20+12, 3*18+12  (asserted at runtime)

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


def load_frames(rec: Path):
    out = {}
    for ln in (rec / "events.jsonl").read_text().splitlines():
        r = json.loads(ln)
        if (r.get("kind") == "frame" and str(r.get("frame", "")).startswith("frame_")
                and r.get("view") == "cine"):
            out[round(float(r["t"]), 3)] = r
    return out


def r1(x):
    return f"{x:.1f}"


def ledger_facts():
    """every number the video prints, re-derived from the run's own
    ledgers (positions/energy/decisions), never from the brief."""
    out = {}
    for arm, key in (("ppo_0", "ppo"), ("rule_based", "rule")):
        d = BASE / arm
        pos = {}
        for ln in (d / "positions.jsonl").read_text().splitlines():
            r = json.loads(ln)
            pos.setdefault(r["name"], []).append(r)
        for a in ("rover_a", "rover_b"):
            rows = sorted(pos[a], key=lambda r: r["t"])
            out[f"{key}_{a}_travel"] = sum(
                math.hypot(q["x"] - p["x"], q["y"] - p["y"])
                for p, q in zip(rows, rows[1:]))

        def wpose(a, t):
            return min(pos[a], key=lambda r: abs(r["t"] - t))
        out[f"{key}_ra_move_39.5_45.0"] = math.hypot(
            *(lambda p, q: (q["x"] - p["x"], q["y"] - p["y"]))(
                wpose("rover_a", 39.5), wpose("rover_a", 45.0)))
        out[f"{key}_rb_move_91.0_92.5"] = math.hypot(
            *(lambda p, q: (q["x"] - p["x"], q["y"] - p["y"]))(
                wpose("rover_b", 91.0), wpose("rover_b", 92.5)))
        tot = 0.0
        for ln in (d / "energy.jsonl").read_text().splitlines():
            r = json.loads(ln)
            tot += r["wh_move"] + r["wh_tx"]
        out[f"{key}_energy"] = tot
        dec = [json.loads(l) for l in (d / "decisions.jsonl").read_text().splitlines()]
        g = [r["t"] for r in dec if r.get("chosen") == "goal_met"]
        out[f"{key}_goal_t"] = max(g)
        out[f"{key}_uav_confirm_w_t"] = [
            r["t"] for r in dec
            if r.get("agent") == "uav" and r.get("chosen") == "confirmed:crash_w"]
    return out


def build_timeline(ppo_rows, old_rows, new_rows):
    """(segments, per-panel source map) — aligned by SIMULATED TIME.
    segment dict: name, caption, jump, wall_s, ticks [(rec_key, clock_t)]"""
    def t2(start, n, step=0.5):
        return [round(start + i * step, 1) for i in range(n)]
    pt = sorted(ppo_rows)

    def ppo_src(clock):
        i = bisect.bisect_right(pt, clock) - 1
        assert i >= 0, f"no PPO frame at or before clock {clock}"
        return pt[i]

    segs = [
        dict(n=1, wall=5.0,
             caption="1/4 OPENING — world_v1, both arms, identical sim clock "
                     "t=0.1→10.1 s, existing recordings",
             jump=None,
             ticks=[("old", t) for t in (0.1, 5.1, 10.1)]),
        dict(n=2, wall=10.0,
             caption=None,          # set after ledger moves are known
             jump="SIM-TIME JUMP: 10.1 s → 39.5 s (dense 0.5 s recording starts at t=39.0 s)",
             ticks=[("new", t) for t in t2(39.5, 12)]),
        dict(n=3, wall=8.0,
             caption=None,
             jump="SIM-TIME JUMP: 45.0 s → 91.0 s",
             ticks=[("new", t) for t in (91.0, 91.5, 92.0, 92.5)]),
        dict(n=4, wall=12.0,
             caption="4/4 CONCLUSION — comparison continues to t=105.0 s; results below",
             jump="SIM-TIME JUMP: 92.5 s → 93.5 s (93.0 s skipped: camera fallback boundary)",
             ticks=[("new", t) for t in t2(93.5, 24)]),
    ]
    for s in segs:
        for i, (rk, c) in enumerate(s["ticks"]):
            assert c in ({"ppo": ppo_rows, **{"old": old_rows, "new": new_rows}}[rk]), \
                f"segment {s['n']}: sidecar has no frame_ at t={c} in {rk}"
        s["per"] = int(s["wall"] * FPS / len(s["ticks"]))
        assert s["per"] * len(s["ticks"]) == int(s["wall"] * FPS)
        for _, c in s["ticks"]:
            lag = c - ppo_src(c)
            assert 0.0 <= lag <= 5.1, f"segment {s['n']} clock {c}: PPO lag {lag}"
    return segs, ppo_src


def compose(seg, rk, clock, ppo_t, facts, rows_by_key):
    """one 1920x1080 frame: two cropped source images + labels + table."""
    im = Image.new("RGB", (W, H), (10, 10, 12))
    d = ImageDraw.Draw(im)

    def panel(rec_key, src_t, x0):
        r = rows_by_key[rec_key][src_t]
        png = Image.open(RECS[rec_key] / r["frame"]).convert("RGB")
        assert png.size == (1280, 720)
        crop = png.crop((0, EXP_CROP[0], 1280, 720 - EXP_CROP[1]))
        im_ = crop.resize((PANEL_W, PANEL_IMG_H), Image.LANCZOS)
        im.paste(im_, (x0, IMG_Y))
        d.rectangle([x0, IMG_Y, x0 + PANEL_W, IMG_Y + PANEL_IMG_H],
                    outline=(70, 75, 90))
        segd = r.get("seg") or {}
        sub = (f"camera {segd.get('mode')}"
               f"{' ' + segd['subject'] if segd.get('subject') else ''}"
               f"  ·  source frame t={r1(src_t)} s"
               f"{'' if abs(src_t - clock) < 0.15 else f'  (clock − {r1(clock - src_t)} s)'}")
        d.text((x0, SUB_Y), sub, font=fnt(22), fill=(175, 185, 200))

    # headers + context
    d.text((W // 2, 12), "world_v1 TRANSFER EVAL — scenario rl_coord variant b — "
           "isaac-rendered replay of RECORDED headless decisions (NOT live control)",
           font=fnt(22), fill=(160, 170, 185), anchor="ma")
    d.text((24 + PANEL_W // 2, HEAD_Y), "PPO", font=fnt(40),
           fill=(235, 235, 235), anchor="ma")
    d.text((W - 24 - PANEL_W // 2, HEAD_Y), "Rule-based", font=fnt(40),
           fill=(235, 235, 235), anchor="ma")

    panel("ppo", ppo_t, 24)
    panel(rk, clock, W - 24 - PANEL_W)

    # shared sim-time clock (ONE label, centered between panels)
    d.text((W // 2, CLOCK_Y), f"SIM t = {r1(clock)} s", font=fnt(34),
           fill=(255, 235, 80), anchor="ma")
    d.text((W // 2, CAP_Y), seg["caption"], font=fnt(24),
           fill=(210, 215, 225), anchor="ma")
    if seg["jump"]:
        d.text((W // 2, JUMP_Y), seg["jump"], font=fnt(26),
               fill=(255, 190, 90), anchor="ma")

    if seg["n"] == 4:
        rows = [("Metric", "PPO", "Rule-based"),
                ("Mission completion", f"{r1(facts['ppo_goal_t'])} s",
                 f"{r1(facts['rule_goal_t'])} s"),
                ("Rover A travel", "0.0 m", f"{facts['rule_rover_a_travel']:.1f} m"),
                ("Rover B travel", "0.0 m", f"{facts['rule_rover_b_travel']:.1f} m"),
                ("Total simulated energy", f"{facts['ppo_energy']:.2f} Wh",
                 f"{facts['rule_energy']:.2f} Wh")]
        y = TAB_Y
        for i, (a, b, c) in enumerate(rows):
            fill = (235, 235, 235) if i == 0 else (210, 215, 225)
            d.text((210, y), a, font=fnt(30), fill=fill)
            d.text((1050, y), b, font=fnt(30), fill=(255, 255, 255), anchor="ma")
            d.text((1520, y), c, font=fnt(30), fill=(255, 255, 255), anchor="ma")
            if i == 0:
                d.line([(200, y + 40), (1720, y + 40)], fill=(90, 95, 110))
            y += 42
        for i, ln in enumerate((
                "single matched world_v1 transfer scenario — n = 1 per arm, no statistical claim",
                "PPO trained on the flat test grid, evaluated UNCHANGED on world_v1; "
                "the policy selects tasks, NOT navigation",
                f"goal_met t = {r1(facts['ppo_goal_t'])} s both arms — the UAV confirmed "
                f"crash_w at {r1(facts['ppo_uav_confirm_w_t'][0])} s; goal latched one C2 cycle later")):
            d.text((W // 2, NOTE_Y + i * 30), ln, font=fnt(22),
                   fill=(170, 180, 195), anchor="ma")

    d.text((W // 2, H - 28), "source frames: three isaac visual_recording dirs · "
           "HUD strips cropped · poses never interpolated · n = 1 per arm",
           font=fnt(20), fill=(150, 155, 165), anchor="ma")
    return im


# layout rows (set once; asserted non-overlapping below)
HEAD_Y, IMG_Y, SUB_Y, CLOCK_Y, CAP_Y, JUMP_Y, TAB_Y, NOTE_Y = 62, 112, 536, 584, 630, 662, 710, 940
PANEL_IMG_H = round(PANEL_W * (720 - EXP_CROP[0] - EXP_CROP[1]) / 1280)  # 420


def main() -> int:
    selfcheck = "--self-check" in sys.argv
    ppo, old, new = (load_frames(RECS[k]) for k in ("ppo", "old", "new"))
    facts = ledger_facts()

    # --- ledger law: printed literals must equal re-derived values -----
    assert facts["ppo_rover_a_travel"] == 0.0 and facts["ppo_rover_b_travel"] == 0.0, \
        "PPO rovers NOT stationary — video premise (0.00 m) would be false"
    assert abs(facts["rule_rover_a_travel"] - 264.8) < 0.1
    assert abs(facts["rule_rover_b_travel"] - 408.5) < 0.1
    assert abs(facts["rule_energy"] - 105.65) < 0.01
    assert abs(facts["ppo_energy"] - 17.81) < 0.01
    assert facts["ppo_goal_t"] == 60.0 and facts["rule_goal_t"] == 60.0
    assert facts["ppo_uav_confirm_w_t"] == [52.0] == facts["rule_uav_confirm_w_t"]
    # movements INSIDE the shown windows (the "genuine movement" claim)
    assert facts["rule_ra_move_39.5_45.0"] > 1.0, "Rover A not moving in its window"
    assert facts["rule_rb_move_91.0_92.5"] > 1.0, "Rover B not moving in its window"
    assert facts["ppo_ra_move_39.5_45.0"] == 0.0 == facts["ppo_rb_move_91.0_92.5"]

    segs, ppo_src = build_timeline(ppo, old, new)
    segs[1]["caption"] = (f"2/4 ROVER A MOVEMENT — rule-based Rover A walking "
                          f"{facts['rule_ra_move_39.5_45.0']:.1f} m in the shown window; "
                          f"PPO rovers stationary (0.00 m total)")
    segs[2]["caption"] = (f"3/4 ROVER B MOVEMENT — rule-based Rover B walking "
                          f"{facts['rule_rb_move_91.0_92.5']:.1f} m in the shown window; "
                          f"PPO rovers stationary")

    rows_by_key = {"ppo": ppo, "old": old, "new": new}

    # --- crop law: worst-case strips over EVERY used frame -------------
    used = []
    for s in segs:
        used += [rows_by_key[rk][c] for rk, c in s["ticks"]]
        used += [ppo[ppo_src(c)] for _, c in s["ticks"]]
    tops, bots = set(), set()
    for r in used:
        t, b = strip_heights(r["hud_burned"])
        tops.add(t), bots.add(b)
    crop = (max(tops), max(bots))
    assert crop == EXP_CROP, f"crop law: measured {crop} != expected {EXP_CROP}"

    if selfcheck:
        # self-check: the wrap law BITES (a long top row -> extra row -> taller)
        longline = "x " * 300
        th, bh = strip_heights({"top": [longline, "a", "b"], "band": ["a", "b"]})
        assert th > 3 * TOP_LH + 2 * PAD, "wrap law must grow the strip"
        th3, bh3 = strip_heights({"top": ["a", "b", "c"], "band": ["a", "b", "c"]})
        assert (th3, bh3) == EXP_CROP, "3-row strips must be exactly 72/66"
        # total duration law
        tot = sum(s["wall"] for s in segs)
        assert 30.0 <= tot <= 40.0 and tot == 35.0
        print("E8V_SELFCHECK_OK crop law + wrap law + duration law bite "
              f"(crop {crop}, duration {tot} s)")
        return 0

    # --- compose + encode ----------------------------------------------
    EV.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    import imageio_ffmpeg
    writer = imageio_ffmpeg.write_frames(
        str(OUT), (W, H), pix_fmt_in="rgb24", pix_fmt_out="yuv420p",
        fps=FPS, codec="libx264", macro_block_size=8,
        output_params=["-crf", "18", "-preset", "medium", "-profile:v", "high",
                       "-level", "4.1", "-movflags", "+faststart"])
    writer.send(None)
    prov, wall = [], 0.0
    timeline = []
    for s in segs:
        w0 = wall
        for _, c in s["ticks"]:
            p = ppo_src(c)
            img = compose(s, "new" if s["n"] > 1 else "old", c, p, facts, rows_by_key)
            for _ in range(s["per"]):
                writer.send(img.tobytes())
                wall += 1.0 / FPS
            prov.append(dict(clock=c,
                             left=dict(rec=str(RECS["ppo"].relative_to(BASE)),
                                       frame=ppo[p]["frame"], t=p, lag=round(c - p, 3),
                                       mode=(ppo[p].get("seg") or {}).get("mode"),
                                       subject=(ppo[p].get("seg") or {}).get("subject")),
                             right=dict(rec=str(RECS[s["ticks"][0][0]].relative_to(BASE)),
                                        frame=rows_by_key[s["ticks"][0][0]][c]["frame"],
                                        t=c, lag=0.0,
                                        mode=(rows_by_key[s["ticks"][0][0]][c].get("seg") or {}).get("mode"),
                                        subject=(rows_by_key[s["ticks"][0][0]][c].get("seg") or {}).get("subject")),
                             frames=s["per"]))
        timeline.append(dict(segment=s["n"], wall_start=w0, wall_end=wall,
                             sim_from=s["ticks"][0][1], sim_to=s["ticks"][-1][1],
                             ticks=len(s["ticks"]), per_tick_frames=s["per"],
                             jump=s["jump"], caption=s["caption"]))
    writer.close()

    (EV / "provenance.json").write_text(json.dumps(dict(
        fps=FPS, size=[W, H], crop=list(EXP_CROP),
        duration_s=round(wall, 3),
        recs={k: str(v) for k, v in RECS.items()},
        ledger_facts={k: (v if isinstance(v, list) else round(v, 6))
                      for k, v in facts.items()},
        timeline=timeline, ticks=prov), indent=1))
    print("E8V_ASSEMBLE_OK", OUT)
    for t in timeline:
        print(f"  seg{t['segment']}: wall {t['wall_start']:5.1f}-{t['wall_end']:5.1f} s"
              f"  sim {t['sim_from']}→{t['sim_to']} s  ticks={t['ticks']} "
              f"x{t['per_tick_frames']} frames  jump={t['jump'] or 'none'}")
    print(f"  total {wall:.1f} s @ {FPS} fps; crop {EXP_CROP}; "
          f"measured energy ppo={facts['ppo_energy']:.4f} rule={facts['rule_energy']:.4f} Wh")
    return 0


if __name__ == "__main__":
    sys.exit(main())
