#!/usr/bin/env python3
"""tools/e8w_certify.py — ASSET 8W: CPU proof (no GPU, no Isaac launch,
no rendering) that ONE CONTINUOUS hover-follow camera path exists for
ONE agent over ONE sim interval on the EXISTING world_v1 run — or an
explicit named REFUSAL (the author's brief: "if no usable continuous
camera path exists because of the trees, report that explicitly
instead of silently falling back to a distant overview").

what this file is (and is not):
  * a CPU CERT, not a renderer and not a law change. It runs the
    EXACT law the --follow-agent window runs —
    isaac/follow_law.hover_track, whose every candidate passes the
    shipped 8N diag_law checks (frustum / clip / follow band /
    centered / cam_clear / 9-ray rayset_clear + 2 m terrain) — with
    the exact inputs the session builds: FOLLOW optics
    (cine_law.FOLLOW_FOCAL/APW_H + apw_v(res)), res = --cine-res
    default 1280x720, terrain through the manifest loader mirror
    (manifest._world_and_stage -> World.ground_at, the SAME mirror as
    visual_playback.cine_world), the followed agent's paint key
    (diag_law.body_kind), and the 8T grid (cine_law.cine_grid_times)
    so pose_at is sampled at EXACTLY the times the window films —
    never between recorded rows.
  * the blocker set is the PRODUCTION set as cached by
    tools/e8r_certify.py (out/e8r/scan_<arm>.json — built CPU-side
    with pxr only from the same composed world_v1 USD through
    law_world + build_wreckage + scan_visible_blockers' instance-
    proxy descent: the trees ARE in the set). The row count is
    asserted against the 2026-12-05 window logs (rule_based 7799) as
    an apparatus receipt, same law as 8R. --rescan rebuilds it on the
    isaac venv python.
  * verdict: EVERY grid tick has a full-pass candidate (failed == [])
    -> E8W_FOLLOW_CERT_OK. ANY tick without one ->
    E8W_FOLLOW_CERT_FAILED + the failed check names + the actual
    blocker paths — the same refusal the session would print BEFORE
    rendering a frame. NO fallback exists here or there.
  * continuity is MEASURED and printed: per-step camera displacement
    and bearing step (track_stats), not "looks smooth".
  * the robot moving is read from positions.jsonl rows (net + path +
    ledger modes), never inferred.

usage:
    python3 -I tools/e8w_certify.py                     # stdlib replay
    python3 -I tools/e8w_certify.py --agent rover_a \
        --interval 39.3:45.8 --dt 0.25                  # explicit
    /home/michael/projects/Class/FinalProject/.venv-isaaclab/bin/python \
        tools/e8w_certify.py --rescan                   # rebuild scan

HUMAN VISUAL INSPECTION: this cert is arithmetic over the same laws
the renderer obeys — it is NOT a promise that a frame looks good.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
sys.path.insert(0, str(ROOT / "src"))

import cine_law                      # noqa: E402
import diag_law                      # noqa: E402
import follow_law                    # noqa: E402
import manifest as manmod            # noqa: E402
import replay_law                    # noqa: E402

OUT = ROOT / "out" / "e8w"
SCAN_OUT = ROOT / "out" / "e8r"       # 8R's cached production scans
DEFAULT_DIR = (ROOT / "out" / "rl_experiment_e8l_w1" / "runs" /
               "rl_coord_b_w1" / "rule_based")
# apparatus receipt: the 2026-12-05 22:21 --cine windows printed these
# visible-prim counts (out/e8e_window_20261205_222044/visual_<arm>.log,
# pinned in tools/e8r_certify.py WINDOW_SCAN_COUNTS).
SCAN_RECEIPTS = {"rule_based": 7799, "ppo_0": 7794}


def load_scan(arm: str, mission, rescan: bool) -> list[dict]:
    SCAN_OUT.mkdir(parents=True, exist_ok=True)
    cache = SCAN_OUT / f"scan_{arm}.json"
    if rescan:
        from pxr import Usd, UsdGeom, UsdLux, UsdShade, Sdf, Gf
        import render_playback as rpmod
        import visual_playback as vpmod
        usd = mission.man["world"].get("usd")
        assert usd and Path(usd).exists(), f"{arm}: manifest stage missing"
        stage = Usd.Stage.Open(usd)
        assert stage, f"{arm}: Usd.Stage.Open failed"
        rpmod.law_world(stage, mission.man, UsdGeom, UsdLux, UsdShade,
                        Sdf, Gf)
        vpmod.build_wreckage(stage, mission.man, rpmod, UsdGeom,
                             UsdShade, Sdf, Gf)
        rows = vpmod.scan_visible_blockers(stage, Usd, UsdGeom, Gf)
        cache.write_text(json.dumps(rows))
        print(f"scan[{arm}]: REBUILT {len(rows)} visible blocker rows "
              f"-> {cache}")
    else:
        if not cache.exists():
            print(f"FATAL: no cached stage scan at {cache}. The cert "
                  "refuses to certify visibility against an assumed "
                  "blocker set. Rebuild it first (pxr, no Isaac "
                  "launch): the isaac venv python + --rescan.")
            sys.exit(2)
        rows = json.loads(cache.read_text())
        print(f"scan[{arm}]: {len(rows)} rows replayed from {cache}")
    want = SCAN_RECEIPTS.get(arm)
    if want is not None:
        print(f"scan receipt[{arm}]: {len(rows)} rows vs window log "
              f"{want} " + ("MATCH" if len(rows) == want
                            else f"*** DELTA {len(rows) - want} ***"))
        if len(rows) != want:
            print("FATAL: the cached scan disagrees with the window's "
                  "own print — certify would certify a stage the "
                  "renderer does not see.")
            sys.exit(1)
    if not rows:
        print("FATAL: empty blocker set — a visibility cert over zero "
              "rows is a claim about a world the rays never saw.")
        sys.exit(1)
    return rows


def motion(mission, agent, t0, t1):
    """does the robot actually MOVE in [t0,t1]? positions.jsonl rows
    only (the 8R mirror: net displacement, walked path, ledger modes)."""
    rs = [r for r in mission.pos.get(agent, []) if t0 <= r["t"] <= t1]
    if not rs:
        return {"moved": False, "net_m": 0.0, "path_m": 0.0, "modes": []}
    net = ((rs[-1]["x"] - rs[0]["x"]) ** 2
           + (rs[-1]["y"] - rs[0]["y"]) ** 2) ** 0.5
    path = 0.0
    for a, b in zip(rs, rs[1:]):
        path += ((b["x"] - a["x"]) ** 2 + (b["y"] - a["y"]) ** 2) ** 0.5
    return {"moved": net >= 0.5, "net_m": round(net, 2),
            "path_m": round(path, 2),
            "modes": sorted({str(r.get("mode", "?")) for r in rs}),
            "n_rows": len(rs)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(DEFAULT_DIR),
                    help="run dir (ledger + manifest)")
    ap.add_argument("--agent", default="rover_a",
                    help="followed agent (must be a ledger agent)")
    ap.add_argument("--interval", default="39.3:45.8",
                    metavar="T0:T1",
                    help="sim-time window (brief's interval default: "
                         "the 8R-certified clean rule_based Rover A "
                         "interval, which is INSIDE the follow "
                         "segment [39.3,52.0) whose clean run 8R "
                         "measured as [39.3,45.8])")
    ap.add_argument("--dt", type=float, default=0.25,
                    help="fixed sim grid step (the window's "
                         "--follow-dt default)")
    ap.add_argument("--res", type=int, default=1280,
                    help="render width (16:9) — the --cine-res default")
    ap.add_argument("--rescan", action="store_true",
                    help="rebuild the stage scan with pxr on the isaac "
                         "venv python (NO isaac launch) before "
                         "certifying; default replays the cache")
    args = ap.parse_args()

    run_dir = Path(args.dir)
    arm = run_dir.name
    try:
        lo, hi = (float(x) for x in args.interval.split(":"))
    except ValueError:
        print(f"FATAL: --interval wants T0:T1, got {args.interval!r}")
        return 2
    if not (hi > lo >= 0.0):
        print(f"FATAL: --interval needs 0 <= T0 < T1, got "
              f"{args.interval!r}")
        return 2

    m = replay_law.Mission(run_dir)
    if args.agent not in m.agents():
        print(f"FATAL: --follow agent {args.agent!r} not in the ledger "
              f"fleet {', '.join(m.agents())}")
        return 2
    scen = m.scen
    kinds = {n: scen["fleet"][n].get("kind", "scripted")
             for n in scen["fleet"]}
    tools = {a: diag_law.ground_tag(f) for a, f in scen["fleet"].items()}
    wld, _ = manmod._world_and_stage(scen)      # cine_world mirror
    ground_fn = wld.ground_at

    rows_scan = load_scan(arm, m, args.rescan)
    res = (args.res, int(round(args.res * 9 / 16)))
    opt = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
           cine_law.apw_v(cine_law.FOLLOW_APW_H, res))
    grid = cine_law.cine_grid_times(lo, hi, args.dt)

    print("=" * 78)
    print(f"E8W HOVER-FOLLOW CERT — {arm} / {args.agent} over "
          f"[{lo:g},{hi:g}] at {args.dt:g} sim s -> {len(grid)} grid "
          f"ticks (cine_law.cine_grid_times, endpoint included — the "
          "SAME law the window drives)")
    print(f"optics {opt[0]:g} mm / {opt[1]:g} x "
          f"{opt[2]:.3g} mm aperture, res {res[0]}x{res[1]}, "
          f"clip [{follow_law.CLIP_NEAR:g},{follow_law.CLIP_FAR:g}], "
          f"follow band [26%,42%], checks = the shipped six "
          "(frustum/clip/framing/centered/cam_clear/visibility)")
    print(f"subject kind={diag_law.body_kind(kinds, tools, args.agent)} "
          f"blockers={len(rows_scan)} stage-scan rows (instance-proxy "
          "trees IN) terrain=World.ground_at (2 m field)")
    mo = motion(m, args.agent, lo, hi)
    print(f"motion ({args.agent}, positions.jsonl rows): net "
          f"{mo['net_m']:.2f} m, path {mo['path_m']:.2f} m, modes "
          f"{mo['modes']}, {mo['n_rows']} rows "
          + ("— the robot really MOVES here" if mo["moved"]
             else "— *** the robot does NOT move in this interval ***"))

    frows, fails = follow_law.hover_track(
        args.agent, m.pose_at,
        diag_law.body_kind(kinds, tools, args.agent), grid, opt, res,
        ground=ground_fn, blockers=rows_scan,
        near=follow_law.CLIP_NEAR, far=follow_law.CLIP_FAR)

    print("-" * 78)
    print("   t     subject(x,y)        cam pos              dh    az"
          "(off)  elev   fill   cam step  az step  checks")
    for i, r in enumerate(frows):
        step = (math.dist(r["pos"], frows[i - 1]["pos"]) if i else 0.0)
        az_now = r["az_deg"] % 360.0
        az_prev = frows[i - 1]["az_deg"] % 360.0 if i else az_now
        daz = abs(az_now - az_prev)
        daz = min(daz, 360.0 - daz)
        sub = (r["pose"][0], r["pose"][1])
        cp = (r["pos"][0], r["pos"][1], r["pos"][2])
        frac = r["px"]["maxdim_frac"]
        aoff = r["az_off_deg"]
        print(f"{r['t']:6.2f}  ({sub[0]:7.2f},{sub[1]:7.2f})  "
              f"({cp[0]:7.2f},{cp[1]:7.2f},{cp[2]:6.2f})  "
              f"{r['dh_m']:5.2f}  {az_now:6.1f}({aoff:4.0f})  "
              f"{r['elev_deg']:4.0f}  {frac:5.1%}  "
              f"{step:7.2f} m  {daz:5.1f} deg  ALL SIX PASS")
    st = follow_law.track_stats(frows)
    print(f"stats: n={st['n']} fill {st['frac_min']:.1%}.. "
          f"{st['frac_max']:.1%} (band 26-42%), standoff "
          f"{st['dh_min']:.2f}..{st['dh_max']:.2f} m, max camera step "
          f"{st['cam_step_max']:.2f} m/tick, max bearing step "
          f"{st['az_step_max']:.1f} deg/tick")

    OUT.mkdir(parents=True, exist_ok=True)
    cert = {"mode": "E8W hover-follow CPU cert — arithmetic over the "
                    "SAME laws the window runs; NO pixels were "
                    "rendered here",
            "run_dir": str(run_dir), "arm": arm, "agent": args.agent,
            "interval": [lo, hi], "dt": args.dt,
            "grid": [round(t, 9) for t in grid], "n_ticks": len(grid),
            "res": list(res), "optics": list(opt),
            "clip": [follow_law.CLIP_NEAR, follow_law.CLIP_FAR],
            "follow_band": [diag_law.FOLLOW_MIN_FRAC,
                            diag_law.FOLLOW_FRAC_HI],
            "scan_rows": len(rows_scan),
            "scan_receipt": SCAN_RECEIPTS.get(arm),
            "scan_cache": str(SCAN_OUT / f"scan_{arm}.json"),
            "motion": mo, "stats": st,
            "ticks": frows, "fails": fails,
            "clean": (not fails and len(frows) == len(grid))}
    # the file name CARRIES the certified window + cadence: the
    # brief's nominal interval (which the trees refuse at the tail)
    # and the certified clean sub-interval must be able to coexist
    # as honest artifacts, never overwrite each other.
    cf = OUT / (f"follow_cert_{arm}_{args.agent}_"
                f"{lo:g}_{hi:g}_dt{args.dt:g}.json")
    cf.write_text(json.dumps(cert, indent=1))
    print(f"cert -> {cf}")
    print("=" * 78)
    if cert["clean"]:
        print(f"E8W_FOLLOW_CERT_OK: all {len(grid)} grid ticks of "
              f"[{lo:g},{hi:g}] have a FULL-PASS continuous hover-"
              f"follow candidate for {args.agent} (the window's "
              "refusal branch cannot fire on this interval; the "
              "camera path is CONTINUOUS by construction — each "
              "tick's first candidate is the previous tick's own "
              "standoff/bearing)")
    else:
        print(f"E8W_FOLLOW_CERT_FAILED: {len(fails)} of {len(grid)} "
              f"ticks have NO full-pass candidate for {args.agent} "
              f"over [{lo:g},{hi:g}] — the window would print FOLLOW "
              "PATH REFUSED and record NOTHING (there is no wide "
              "fallback in this mode). Failed ticks:")
        for x in fails:
            hits = ((x.get("visibility") or {}).get("hits") or [])
            print(f"  t={x['t']:7.2f}  failed: "
                  f"{'+'.join(x['failed']):32} blockers: "
                  f"{', '.join(hits[:3]) or '-'}")
    print("HUMAN VISUAL INSPECTION: PENDING — this cert re-runs the "
          "placement laws on the production scan; it is not a look "
          "at pixels, and no look at pixels has happened in this "
          "session.")
    return 0 if cert["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
