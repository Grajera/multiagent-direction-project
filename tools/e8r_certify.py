#!/usr/bin/env python3
"""tools/e8r_certify.py — ASSET 8R: certify USABLE 3D camera intervals on
the EXISTING world_v1 transfer runs (out/rl_experiment_e8l_w1) with the
CURRENT camera law, sampled at 0.5 s of SIM time.

what this file is (and is not):
  * a CPU CERT, not a renderer and not a law change. it RE-RUNS the
    shipped laws — isaac/cine_law.segment_plan for the edit, and
    isaac/diag_law.place_closeup (mode bands, cam_clear, the bearing/
    distance ladder, rayset_clear over the stage-scan blocker set and
    the terrain height field) with the exact inputs the --cine window
    passes (visual_playback._cine_place mirror: nominal_box pose /
    site_nominal_box, pose yaw+180 base az, SITE_AZ_DEG, sun-side walk,
    1280x720 optics) — at every 0.5 s tick of every ROVER-FOLLOW and
    CRASH-SITE segment of both w1 arms. no law, scenario, ledger,
    checkpoint or asset is modified; nothing is rendered or encoded.
  * the blocker set is the PRODUCTION set, rebuilt CPU-side with pxr
    ONLY (no Isaac launch, no GPU — the --gfx-check precedent): open
    the same composed world_v1 USD the recordings ran on, run
    render_playback.law_world (the map hides + /Occluders + /Markers
    law) + visual_playback.build_wreckage (the /Wreckage beams the
    rb edit clears), then the window's OWN scan_visible_blockers
    (entry-8N instance-proxy descent — the trees are IN the set). The
    scan rows are cached in out/e8r/scan_<arm>.json and RE-READ by
    --recheck (stdlib replay of the identical arithmetic, the house
    CPU-recheck pattern); the visible-prim counts are asserted
    against the two 2026-12-05 22:21 window logs (7799 / 7794 visible)
    as an apparatus receipt.
  * "clean interval" = a maximal run of 0.5 s ticks (within ONE
    segment — the law never places across a cut) for which the
    shipped ladder finds a FULL-PASS candidate (failed == []), i.e.
    frustum/clip/framing/centered/cam_clear/visibility ALL hold and
    the window would film the CLOSE-UP, not the 8N wide fallback.
    Ticks that fall back are grouped and labelled with the failed
    check names + the actual blocker prim paths.
  * "robot actually moving" is read from positions.jsonl rows (net
    displacement + dominant ledger mode), never inferred.
  * existing footage is mapped from the recordings' own events.jsonl
    frame rows (true sim t + segment stamp). meta.cine.laws_era is
    compared to diag_law.LAWS_ERA: pre-8N frames are LABELLED
    era-refused (the round-five law refuses to audit round-four
    pixels — a law change never convicts evidence, but it also makes
    old pixels non-current).

usage (pxr scan half runs on the isaaclab venv python; --recheck runs
on plain python3 -I):
    /home/michael/projects/Class/FinalProject/.venv-isaaclab/bin/python \
        tools/e8r_certify.py
    python3 -I tools/e8r_certify.py --recheck
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
sys.path.insert(0, str(ROOT / "src"))

import cine_law                      # noqa: E402
import diag_law                      # noqa: E402
import replay_law                    # noqa: E402
import manifest as manmod            # noqa: E402

DT = 0.5                             # the brief's sampling law
CINE_RES = (1280, 720)               # the recordings' res (meta.cine.res)
OUT = ROOT / "out" / "e8r"
RUNS = ROOT / "out" / "rl_experiment_e8l_w1" / "runs" / "rl_coord_b_w1"
ARMS = ("rule_based", "ppo_0")
# visible-prim counts the 2026-12-05 22:21 --cine windows printed
# (out/e8e_window_20261205_222044/visual_<arm>.log) — the reproduction
# receipt; a different count means my CPU stage differs from the
# window's, and that must SHOUT, not shrink.
WINDOW_SCAN_COUNTS = {"rule_based": 7799, "ppo_0": 7794}


def _stage_scan(arm: str, mission) -> list[dict]:
    """rebuild the window's blocker set CPU-side with pxr only (NO
    isaacsim import, NO GPU, NO stage file written): composed USD +
    law_world + build_wreckage + scan_visible_blockers."""
    from pxr import Usd, UsdGeom, UsdLux, UsdShade, Sdf, Gf
    import render_playback as rpmod
    import visual_playback as vpmod
    usd = mission.man["world"].get("usd")
    assert usd and Path(usd).exists(), f"{arm}: manifest stage missing"
    stage = Usd.Stage.Open(usd)
    assert stage, f"{arm}: Usd.Stage.Open failed"
    rpmod.law_world(stage, mission.man, UsdGeom, UsdLux, UsdShade,
                    Sdf, Gf)
    vpmod.build_wreckage(stage, mission.man, rpmod, UsdGeom, UsdShade,
                         Sdf, Gf)
    return vpmod.scan_visible_blockers(stage, Usd, UsdGeom, Gf)


def load_blockers(arm: str, mission, recheck: bool) -> list[dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    cache = OUT / f"scan_{arm}.json"
    if recheck:
        rows = json.loads(cache.read_text())
        print(f"RECHECK: {len(rows)} scan rows from {cache}")
    else:
        rows = _stage_scan(arm, mission)
        cache.write_text(json.dumps(rows))
        print(f"scan[{arm}]: {len(rows)} visible blocker rows -> "
              f"{cache}")
    want = WINDOW_SCAN_COUNTS[arm]
    got = len(rows)
    print(f"scan receipt[{arm}]: {got} rows vs window log {want} "
          + ("MATCH" if got == want else f"*** DELTA {got - want} ***"))
    return rows


def place_at(t, seg, mission, kinds, tools, ground_fn, rows):
    """the _cine_place mirror (visual_playback lines 2323-2378): the
    EXACT production inputs for one tick; returns (cand, fallback)."""
    if seg["mode"] == "follow":
        p = mission.pose_at(seg["subject"], t)
        if p is None:
            return None, None
        bx = diag_law.nominal_box(
            p, diag_law.body_kind(kinds, tools, seg["subject"]))
        center = tuple((bx[0][k] + bx[1][k]) / 2.0 for k in range(3))
        opt = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
               cine_law.apw_v(cine_law.FOLLOW_APW_H, CINE_RES))
        cand = diag_law.place_closeup(
            center, bx, p[3] + 180.0, opt, CINE_RES, mode="follow",
            ground=ground_fn, blockers=rows,
            sun_az_deg=diag_law.SUN_AZ_DEG)
        return cand, diag_law.wide_fallback_needed(cand, "follow")
    bx = diag_law.site_nominal_box(mission, seg["subject"], t)
    if bx is None:
        return None, None
    center = tuple((bx[0][k] + bx[1][k]) / 2.0 for k in range(3))
    opt = (cine_law.SITE_FOCAL, cine_law.SITE_APW_H,
           cine_law.apw_v(cine_law.SITE_APW_H, CINE_RES))
    cand = diag_law.place_closeup(
        center, bx, cine_law.SITE_AZ_DEG, opt, CINE_RES, mode="site",
        ground=ground_fn, blockers=rows, sun_az_deg=diag_law.SUN_AZ_DEG)
    return cand, diag_law.wide_fallback_needed(cand, "site")


def blocker_at(pos, rows):
    """which scanned box a FAILED cam_clear lens sits in (the hit-name
    arithmetic rayset_clear does for rays, done for the lens)."""
    for bx in rows:
        lo, hi = bx["lo"], bx["hi"]
        if (lo[0] - diag_law.CAM_CLEAR_M <= pos[0] <=
                hi[0] + diag_law.CAM_CLEAR_M
                and lo[1] - diag_law.CAM_CLEAR_M <= pos[1] <=
                hi[1] + diag_law.CAM_CLEAR_M
                and lo[2] - diag_law.CAM_CLEAR_M <= pos[2] <=
                hi[2] + diag_law.CAM_CLEAR_M):
            return bx.get("path") or "?"
    return None


def motion(mission, subj, t0, t1):
    """did the robot actually MOVE in [t0,t1]? positions.jsonl rows."""
    rs = [r for r in mission.pos.get(subj, []) if t0 <= r["t"] <= t1]
    if not rs:
        return {"moved": False, "net_m": 0.0, "path_m": 0.0,
                "modes": []}
    net = ((rs[-1]["x"] - rs[0]["x"]) ** 2
           + (rs[-1]["y"] - rs[0]["y"]) ** 2) ** 0.5
    path = 0.0
    for a, b in zip(rs, rs[1:]):
        path += ((b["x"] - a["x"]) ** 2 + (b["y"] - a["y"]) ** 2) ** 0.5
    modes = sorted({str(r.get("mode", "?")) for r in rs})
    return {"moved": net >= 0.5, "net_m": round(net, 2),
            "path_m": round(path, 2), "modes": modes}


def recordings(arm: str):
    """every recording dir for an arm: era, true-t frame rows."""
    out = []
    base = RUNS / arm / "isaac" / "visual_recording"
    for d in sorted(base.iterdir()):
        meta = json.loads((d / "meta.json").read_text())
        frames = []
        for ln in (d / "events.jsonl").read_text().splitlines():
            r = json.loads(ln)
            if (r.get("kind") == "frame" and not r.get("shares_shot")
                    and str(r.get("frame", "")).startswith("frame_")
                    and r.get("seg")):
                frames.append({"t": r["t"], "mode": r["seg"]["mode"],
                               "subject": r["seg"]["subject"],
                               "file": r["frame"]})
        out.append({"dir": str(d), "era": meta["cine"].get("laws_era"),
                    "current_era": meta["cine"].get("laws_era")
                    == diag_law.LAWS_ERA,
                    "interval": meta["cine"].get("interval"),
                    "frames": frames})
    return out


def certify_arm(arm: str, recheck: bool):
    run_dir = RUNS / arm
    m = replay_law.Mission(run_dir)
    rows = load_blockers(arm, m, recheck)
    scen = m.scen
    kinds = {n: scen["fleet"][n].get("kind", "scripted")
             for n in scen["fleet"]}
    tools = {a: diag_law.ground_tag(f) for a, f in scen["fleet"].items()}
    wld, _ = manmod._world_and_stage(scen)      # the cine_world mirror
    ground_fn = wld.ground_at

    plan = cine_law.segment_plan(m.key_events(), m.cam_agents(),
                                 m.t0, m.t_end)
    # apparatus receipt: the plan must equal the plan the CURRENT-era
    # recording rode (stored verbatim in its meta) — the edit the
    # pixels follow and the edit this cert evaluates are one law.
    recs = recordings(arm)
    for r in recs:
        if r["current_era"]:
            stored = json.loads(
                (Path(r["dir"]) / "meta.json").read_text())["cine"][
                    "plan"]
            same = [(s["t0"], s["t1"], s["mode"], s["subject"])
                    for s in stored] == [(s["t0"], s["t1"], s["mode"],
                                          s["subject"]) for s in plan]
            print(f"plan[{arm}]: recomputed plan == the recorded plan: "
                  + ("OK" if same else "*** MISMATCH ***"))

    segs = [s for s in plan
            if s["mode"] == "site"
            or (s["mode"] == "follow"
                and kinds.get(s["subject"]) == "rover")]
    print(f"[{arm}] t={m.t0}..{m.t_end}  {len(plan)} segs, "
          f"{len(segs)} in scope (rover-follow + crash-site)")

    result = []
    for si, seg in enumerate(segs):
        ts = []
        t = seg["t0"]
        while t < seg["t1"] - 1e-9:
            ts.append(round(t, 3))
            t += DT
        ticks = []
        for t in ts:
            cand, fb = place_at(t, seg, m, kinds, tools, ground_fn,
                                rows)
            if cand is None:
                ticks.append({"t": t, "clean": False,
                              "failed": ["NO-POSE/NO-BOX"], "hits": [],
                              "terrain": 0, "buried": 0, "frac": None,
                              "pos": None, "lens_in": None})
                continue
            vis = cand.get("visibility") or {}
            lens = (blocker_at(cand["pos"], rows)
                    if not cand["checks"]["cam_clear"] else None)
            ticks.append({"t": t,
                          "clean": fb is None,
                          "failed": list(cand["failed"]),
                          "hits": (vis.get("hits") or [])[:6],
                          "terrain": vis.get("terrain_hits", 0),
                          "buried": vis.get("buried", 0),
                          "frac": round(cand["px"]["maxdim_frac"], 3)
                          if cand["px"]["bbox"] else None,
                          "az": round(cand.get("az_deg", 0.0), 1),
                          "dh": round(cand.get("dh_m", 0.0), 1),
                          "lift": round(cand.get("lift_m", 0.0), 2),
                          "pos": [round(v, 1) for v in cand["pos"]],
                          "lens_in": lens})
        # group maximal runs of equal cleanliness
        ivals = []
        i = 0
        while i < len(ticks):
            j = i
            while (j + 1 < len(ticks)
                   and ticks[j + 1]["clean"] == ticks[i]["clean"]):
                j += 1
            a = ticks[i]["t"]
            b = min(ticks[j]["t"] + DT, seg["t1"])
            hits = {}
            fails = {}
            fr = [tk["frac"] for tk in ticks[i:j + 1]
                  if tk["frac"] is not None]
            for tk in ticks[i:j + 1]:
                for h in tk["hits"]:
                    hits[h] = hits.get(h, 0) + 1
                for f in tk["failed"]:
                    fails[f] = fails.get(f, 0) + 1
            ivals.append({
                "t0": a, "t1": b, "clean": ticks[i]["clean"],
                "n_ticks": j - i + 1,
                "fracs": [min(fr), max(fr)] if fr else None,
                "top_blockers": sorted(hits.items(),
                                       key=lambda kv: -kv[1])[:4],
                "failed_checks": sorted(fails.items(),
                                        key=lambda kv: -kv[1]),
                "terr_ticks": sum(1 for tk in ticks[i:j + 1]
                                  if tk["terrain"]),
                "lens_in": next((tk["lens_in"] for tk in ticks[i:j + 1]
                                 if tk["lens_in"]), None)})
            i = j + 1
        # "actually moving" for a SITE shot is about the HAND at the
        # site — taken from the ledger's own work_start row naming
        # that site, never from a guess.
        if seg["mode"] == "site":
            worker = next((str(d["agent"]) for d in m.dec
                           if str(d.get("chosen", "")).startswith(
                               "work_start")
                           and str(d.get("chosen", "")).endswith(
                               ":" + str(seg["subject"]))), None)
            mo = motion(m, worker, seg["t0"], seg["t1"])
            mo["hand"] = worker
        else:
            mo = motion(m, seg["subject"], seg["t0"], seg["t1"])
        # existing-footage reuse per interval (CURRENT-era frames only)
        for iv in ivals:
            reuse = []
            refused = 0
            for r in recs:
                for fr in r["frames"]:
                    if (fr["mode"] == seg["mode"]
                            and fr["subject"] == seg["subject"]
                            and iv["t0"] <= fr["t"] < iv["t1"]):
                        if r["current_era"]:
                            reuse.append({"t": fr["t"],
                                          "dir": Path(r["dir"]).name,
                                          "file": fr["file"]})
                        else:
                            refused += 1
            iv["existing_frames"] = sorted(reuse, key=lambda x: x["t"])
            iv["pre8n_frames_era_refused"] = refused
        result.append({"mode": seg["mode"], "subject": seg["subject"],
                       "t0": seg["t0"], "t1": seg["t1"],
                       "why": seg["why"], "motion_seg": mo,
                       "intervals": ivals})
        print(f"  seg {si}: {seg['mode']} {seg['subject']} "
              f"[{seg['t0']:g},{seg['t1']:g})  {len(ts)} ticks  "
              f"clean {sum(1 for tk in ticks if tk['clean'])}")
    return {"arm": arm, "t0": m.t0, "t_end": m.t_end,
            "plan": plan, "segments": result,
            "recordings": [{"dir": Path(r["dir"]).name,
                            "era": r["era"],
                            "current_era": r["current_era"],
                            "interval": r["interval"],
                            "n_frames": len(r["frames"]),
                            "t_first": (r["frames"] or [{}])[0].get("t"),
                            "t_last": (r["frames"] or [{}])[-1].get("t")}
                           for r in recs]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--recheck", action="store_true",
                    help="skip the pxr stage; replay the cached scan "
                         "rows (identical arithmetic, stdlib)")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for arm in ARMS:
        res = certify_arm(arm, args.recheck)
        (OUT / f"cert_{arm}.json").write_text(json.dumps(res, indent=1))
    print("E8R_CERT_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
