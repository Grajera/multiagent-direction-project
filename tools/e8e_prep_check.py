#!/usr/bin/env python3
"""tools/e8e_prep_check.py — ENTRY 8E PREP (CPU-only, no Isaac launch,
no GPU, model server untouched): prove, from the recorded runs the
spectator window is about to replay, that the EXISTING visual_playback
machinery shows all THREE agents and the crash-site geometry in ONE
scene — no invented motion, no changed ledgers.

RUN SET: default = the two PINNED stage-b runs the approved overhead
video (Asset 8, ppo_decision_demo.mp4) cites, exactly as the 8E/8F
sessions checked them. ENTRY 8M: the window passes its E8E_DIRS as
argv, so gate 3 verifies the runs it is ABOUT TO RECORD (e.g. the
world_v1 TRANSFER pair of entry 8L); the laws then branch on the
manifest's own world kind — "empty" (flat test grid + planted slab)
vs "map" (terrain heightfield + geom AABBs + the composed USD stage).

Laws this checks (all re-derived here, never remembered):
  * identity: the run dirs' isaac_manifest.json digest is reproduced
    from the SAME ledgers by an independent build in this process;
  * stage truth, per world kind:
      - empty: world {usd: None, empty: true} — the planted slab is
        the ONLY occluder, markers sit on flat ground z=0.6;
      - map (entry 8M): the manifest stage IS the ORIGINAL
        world_v1_composed.usd derived from the scenario's OWN terrain
        cache (imod.usd_for, the loader mirror — path exists), the
        occluder set equals the loader-mirror World's AABBs (geom
        cache in numpy order, EVERY map row citing its map-prop prim
        path) plus exactly the scenario's planted boxes; marker z IS
        the loader's ground_at+0.6 law ON that terrain; no law box
        contains a site marker, and no mobile spawn sits in a law
        box footprint (the entry-8L scan's box-free law, re-proved
        against the manifest the renderers build);
  * bodies: replay_law.Mission.agents() == all FOUR fleet members —
    the three MOBILE agents PLUS the stationary c2 station (c2 rides
    positions.jsonl with one fixed row per tick; the viewer gives it
    the radius-4 sphere). The approved 2-D video omits the c2
    station; the 3-D scene shows it, and the OVERHEAD fit law
    includes it in the action box — the composition proposal states
    that explicitly;
  * trajectories: positions rows for every agent span t0..t_end; the
    viewer drives bodies with pose_at (nearest-row law) — at every
    decision event time the pose_at answer EQUALS the recorded row
    at that t (no drift, no interpolation);
  * edits: every world_edits citation is inside the occluder count
    the manifest carries (the bridge's own law, re-scored here);
  * scene fits: the session's OWN overhead fit math (positions +
    markers -> center, fit_dim, fit_z) is recomputed here so the
    proposed spectator camera is a printed NUMBER, not a hope;
  * the --cine camera law ON THIS RUN'S OWN WORLD (entry 8G): the
    SAME production functions the window calls (vpmod.cine_world ->
    manifest._world_and_stage; diag_law.wide_box / place_wide /
    place_closeup; cine_law.segment_plan), never mirrors — the WIDE
    establishing placement must place on this world, and for the map
    world the visibility half runs against the manifest's OWN law
    boxes (terrain check always runs; a no-stage skip is STAMPED,
    never hidden). ENTRY 8M: with two runs checked in ONE call, the
    WIDE placements are compared — same spawns + markers at t0 ->
    the same box -> the SAME bisected camera pose on both arms. The
    event CUTS ride each arm's own ledger (honesty law) and every
    cut names its row; comparability of the VIEWPOINT is proven for
    the establishing shot, optics are one constant set for both.
  * timing: mission t0..t_end and every world_edit t ride the
    manifest the renderers read.

Prints E8E_PREP_CHECK_OK at the end, per-run facts beside every
assert. HUMAN VISUAL INSPECTION: PENDING — this proves data + framing
laws, never pixels.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from isaac import replay_law, manifest as imod  # noqa: E402
from isaac import visual_playback as vpmod      # noqa: E402  ENTRY
# 8G: the --cine world/placement laws are checked HERE with the
# window's OWN production functions (imported, never mirrored).
# visual_playback's module level is CPU-safe (pxr/isaacsim live
# inside functions); test_isaac.py imports the same way.

RUNS = [
    "out/rl_experiment_20261127_ppo_eval1/runs/rl_coord_b/rule_based",
    "out/rl_experiment_20261127_ppo_eval1/runs/rl_coord_b/ppo_0",
]

ok, fails = [], []


def say(cond, msg):
    (ok if cond else fails).append(msg)
    print(("  ok   " if cond else "  FAIL ") + msg)


def fit_overhead(mission):
    """the session's OWN overhead fit law (visual_playback _session),
    re-executed here: fit = every recorded position + every marker."""
    ax = [r["x"] for rs in mission.pos.values() for r in rs]
    ay = [r["y"] for rs in mission.pos.values() for r in rs]
    az = [r["z"] for rs in mission.pos.values() for r in rs]
    for m in mission.man["markers"]:
        ax.append(m["pos"][0])
        ay.append(m["pos"][1])
        az.append(m["pos"][2])
    x0, x1, y0, y1 = min(ax), max(ax), min(ay), max(ay)
    fit_dim = max(x1 - x0, y1 - y0)
    return {"cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2,
            "x0": x0, "x1": x1, "y0": y0, "y1": y1,
            "zmax": max(az), "fit_dim": fit_dim,
            "fit_z": max(az) + max(1.15 * fit_dim, 150.0)}


def _box_contains(oc, x, y, z):
    return (oc["lo"][0] <= x <= oc["hi"][0] and oc["lo"][1] <= y <= oc["hi"][1]
            and oc["lo"][2] <= z <= oc["hi"][2])


def _cine_probes(m, _dmod, _cmod, w15, is_map):
    """the --cine law ON THIS RUN, through the window's production
    functions. returns (wide_cand, n_shots). The follow/site probes
    take their time + subject from the run's OWN segment plan; the
    visibility blockers are the manifest's law boxes (the exact set
    law_world builds as solids — the map meshes they replace are
    HIDDEN by the same law) for the map world; for the empty world
    blockers=None STAMPS visibility_skipped honestly (this gate owns
    the ground half; --gfx-check item 15 owns the stage half)."""
    res = (1280, 720)
    kinds = {a: (fx or {}).get("kind", "scripted")
             for a, fx in m.scen["fleet"].items()}
    tools = {a: _dmod.ground_tag(fx) for a, fx in m.scen["fleet"].items()}

    wbox = _dmod.wide_box(m, kinds, tools, m.t0)
    wd = _dmod.place_wide(wbox, (_cmod.WIDE_FOCAL, _cmod.WIDE_APW_H,
                                 _cmod.apw_v(_cmod.WIDE_APW_H, res)),
                          res, az_deg=_dmod.SUN_AZ_DEG,
                          ground=w15.ground_at)
    say(wd["fit_ok"],
        "the WIDE bisected fit places on "
        + ("the world_v1 MAP terrain (terrain-checked)" if is_map else
           "the EMPTY world with the sim's own ground"))
    print(f"     wide box t0: lo={[round(v, 1) for v in wbox[0]]} "
          f"hi={[round(v, 1) for v in wbox[1]]} fills "
          f"{100 * wd['px']['maxdim_frac']:.1f}% of the frame "
          f"(law <= {100 * _dmod.WIDE_FIT_FRAC:g}%); camera pose "
          f"({wd['pos'][0]:.1f}, {wd['pos'][1]:.1f}, "
          f"{wd['pos'][2]:.1f}) m")

    plan = _cmod.segment_plan(m.key_events(), m.cam_agents(), m.t0,
                              m.t_end)
    say(len(plan) >= 1,
        f"{len(plan)} event-derived shots over "
        f"{m.t_end - m.t0:.0f} sim s ride the ledger's own beats "
        "(wide/follow/site; each cut names its row in meta)")
    for s2 in plan[:6]:
        print(f"     [{s2['t0']:6.1f} .. {s2['t1']:6.1f}] "
              f"{s2['mode']:<6} {str(s2.get('subject') or ''):<8} "
              f"because: {s2['why']}")
    if len(plan) > 6:
        print(f"     … ({len(plan) - 6} more shots, same law)")

    blockers = None
    if is_map:
        blockers = [{"path": o["name"], "lo": o["lo"], "hi": o["hi"]}
                    for o in m.man["occluders"]]
    for want_mode, probe_name in (("follow", "FOLLOW close-up"),
                                  ("site", "task-site SITE close-up")):
        seg = next((s for s in plan if s["mode"] == want_mode), None)
        if seg is None:
            say(True, f"no {want_mode} segment in this plan — nothing "
                      "to probe (law prints, never invents a shot)")
            continue
        t = seg["t0"]
        if want_mode == "follow":
            p = m.pose_at(seg["subject"], t)
            if p is None:
                say(False, f"follow subject {seg['subject']} has no pose "
                           f"at its own cut time {t}")
                continue
            bx = _dmod.nominal_box(p, _dmod.body_kind(kinds, tools,
                                                      seg["subject"]))
            base_az, opt = p[3] + 180.0, (
                _cmod.FOLLOW_FOCAL, _cmod.FOLLOW_APW_H)
        else:
            bx = _dmod.site_nominal_box(m, seg["subject"], t)
            if bx is None:
                say(False, f"site {seg['subject']} has no nominal box at "
                           f"its own cut time {t}")
                continue
            base_az, opt = _cmod.SITE_AZ_DEG, (
                _cmod.SITE_FOCAL, _cmod.SITE_APW_H)
        center = tuple((bx[0][k] + bx[1][k]) / 2.0 for k in range(3))
        cl = _dmod.place_closeup(
            center, bx, base_az,
            (opt[0], opt[1], _cmod.apw_v(opt[1], res)), res,
            mode=want_mode, ground=w15.ground_at, blockers=blockers,
            sun_az_deg=_dmod.SUN_AZ_DEG)
        say(cl["failed"] == [] and cl["terrain_skipped"] is False
            and cl["visibility_skipped"] is (blockers is None)
            and cl["checks"].get("cam_clear") is True,
            f"a {probe_name} places FULLY at its own cut time t={t:g} "
            f"({seg['subject']}): frustum/clip/framing/centered/"
            "cam_clear/visibility "
            "pass, the terrain check RAN"
            + (", blockers = the manifest's law boxes" if is_map else
               ", the no-stage visibility skip is STAMPED not hidden"))
        _lo, _hi, _tgt = _dmod.band_for(want_mode)
        print(f"     {probe_name}: subject fills "
              f"{100 * cl['px']['maxdim_frac']:.1f}% of its frame axis "
              f"(band [{100 * _lo:g}%, {100 * _hi:g}%], solves toward "
              f"{100 * _tgt:g}%); lens "
              f"({cl['pos'][0]:.1f}, {cl['pos'][1]:.1f}, "
              f"{cl['pos'][2]:.1f}) m, cam_clear vs "
              f"{len(blockers) if blockers else 0} box rows")
    return wd, len(plan)


def main() -> int:
    runs = sys.argv[1:] or RUNS
    print("E8E PREP CHECK — run set:")
    for r in runs:
        print(f"    {r}")
    wides = {}
    notes = {}      # ENTRY 8N: per-run engine provenance
    for rel in runs:
        d = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        print(f"\n== {rel}")
        man = json.loads((d / "isaac_manifest.json").read_text())
        # identity: rebuilding the manifest from the SAME ledgers gives
        # the SAME digest (two independent builds inside this process)
        say(imod.build(d)["digest"] == man["digest"],
            f"manifest digest stable across rebuilds: {man['digest'][:16]}")
        m = replay_law.Mission(str(d))  # the viewer's own preflight load
        scen = m.scen
        say(scen["scenario"] == "rl_coord" and scen["variant"] == "b",
            "scenario dump IS the rl_coord/b stage this video pair cites")
        w = m.man["world"]
        is_map = bool(w.get("usd"))
        planted = [o for o in m.man["occluders"] if o.get("planted")]
        wld, _ = imod._world_and_stage(scen)     # the loader mirror
        if is_map:
            u = Path(w["usd"])
            say(str(u) == imod.usd_for(scen["world"]["terrain_heights_npy"])
                and u.name == "world_v1_composed.usd" and u.exists(),
                f"manifest stage IS the ORIGINAL world_v1_composed.usd "
                f"derived from the scenario's OWN terrain cache: {u}")
            say(w["terrain_npy"] == scen["world"]["terrain_heights_npy"]
                and w["geom_npz"] == scen["world"]["geom_npz"]
                and w["bounds_m"] == scen["world"]["bounds_m"],
                "manifest world cites exactly the scenario's terrain/geom "
                "caches + bounds (no second environment)")
            say(len(m.man["occluders"]) == len(wld.lo),
                f"{len(m.man['occluders'])} occluders = the loader-mirror "
                "World's AABBs (geom cache, numpy-load order) + planted")
            say(len(planted) == len(scen["world"]["boxes"])
                and planted[0]["name"] == "planted_0"
                and planted[0]["lo"] == [float(v) for v in
                                         scen["world"]["boxes"][0][0]]
                and planted[0]["hi"] == [float(v) for v in
                                         scen["world"]["boxes"][0][1]],
                "the scenario's planted wreck slab rides as planted_0, "
                "at the TRANSLATED corners the stage ran on")
            say(all(o["name"].startswith("/root/World_v1/")
                    for o in m.man["occluders"] if not o.get("planted")),
                "every map AABB cites the prim path of the map prop it "
                "replaces (law_world hides that mesh, the cube plays it)")
            say(all(_box_contains(o, mk["pos"][0], mk["pos"][1],
                                  mk["pos"][2]) is False
                    for o in m.man["occluders"]
                    for mk in m.man["markers"]),
                "no law box contains a site marker — the marker cubes the "
                "render builds stand free of the law solids")
            for a in ("uav", "rover_a", "rover_b"):
                p0 = m.pos[a][0]
                bad = [o["i"] for o in m.man["occluders"]
                       if o["lo"][0] <= p0["x"] <= o["hi"][0]
                       and o["lo"][1] <= p0["y"] <= o["hi"][1]
                       and o["lo"][2] <= p0["z"] + 1.0 <= o["hi"][2]]
                say(not bad, f"{a}'s recorded spawn "
                             f"({p0['x']:.0f},{p0['y']:.0f}) sits free of "
                             "every law-box footprint (entry-8L box-free "
                             "law, re-proved on the manifest)")
        else:
            say(w["usd"] is None and w.get("empty") is True
                and w["bounds_m"] == [-500.0, -500.0, 500.0, 500.0],
                "manifest world: NO map stage; empty ground, bounds = sim grid")
            say(len(m.man["occluders"]) == 1 and len(planted) == 1
                and planted[0]["name"] == "planted_0",
                "the planted slab is the ONLY occluder the renderers build")
        # markers exist and their z rides the loader law for THIS world
        say(sorted(mk["name"] for mk in m.man["markers"])
            == sorted(s["name"] for s in scen["sites"]),
            f"both crash-site markers exist: "
            f"{sorted(mk['name'] for mk in m.man['markers'])}")
        if is_map:
            say(all(abs(mk["pos"][2] - (wld.ground_at(mk["pos"][0],
                                                      mk["pos"][1]) + 0.6))
                    < 1e-9 for mk in m.man["markers"]),
                "marker z IS the loader's ground_at+0.6 law ON world_v1 "
                "terrain (z varies with the real heightfield, not 0.6)")
        else:
            say(all(abs(mk["pos"][2] - 0.6) < 1e-9
                    for mk in m.man["markers"]),
                "both crash-site markers exist on flat ground z=0.6")
        # bodies: three mobile agents + the stationary c2 station
        say(m.agents() == ["c2", "rover_a", "rover_b", "uav"],
            f"bodies = {m.agents()} (c2 rides positions.jsonl as a "
            "fixed station; the viewer spheres it at radius 4)")
        c2r = m.pos["c2"]
        cx, cy = scen["fleet"]["c2"]["pos"]
        say(all(abs(r["x"] - cx) < 1e-9 and abs(r["y"] - cy) < 1e-9
                for r in c2r),
            f"c2 is STATIONARY at ({cx:.0f},{cy:.0f}) in every recorded "
            "row — a legible command post at the frame edge, never a mover")
        say(m.cam_agents() == ["rover_a", "rover_b", "uav"],
            "all three agents carry camera rigs in the manifest "
            "(eye cams exist but the recording rides the VIEW cams)")
        # trajectories span the mission; pose_at equals recorded rows
        # at every decision-event time (no drift, no invented pose)
        t_grid = {a: [r["t"] for r in m.pos[a]] for a in m.agents()}
        say(all(tg[0] <= 0.2 and tg[-1] >= m.t_end - 1e-9
                for tg in t_grid.values()),
            f"every trajectory spans t {m.t0}..{m.t_end:.1f} s "
            f"(dt {t_grid['uav'][1] - t_grid['uav'][0]:.2f} s rows)")
        checked = 0
        for row in m.dec:
            a = row.get("agent")
            if a in m.pos:
                t = row["t"]
                rs = m.pos[a]
                exact = [r for r in rs if abs(r["t"] - t) < 1e-9]
                p = m.pose_at(a, t)
                src = exact[0] if exact else min(
                    rs, key=lambda r: abs(r["t"] - t))
                if (p[0], p[1], p[2]) != (src["x"], src["y"], src["z"]):
                    say(False, f"pose_at drift at {t}: {a}")
                    break
                checked += 1
        else:
            say(True, f"pose_at == recorded row at all {checked} agent-"
                      "bearing decision times (nearest-row law, zero drift)")
        # timing + the edit-citation law
        edits = m.man["edits"]
        say(all(0 <= b < len(m.man["occluders"])
                for e in edits for b in e["boxes"]),
            f"world edits cite ONLY in-range law boxes: {edits}")
        # overhead spectator framing numbers (session's own fit law)
        f = fit_overhead(m)
        if not is_map:
            say(f["x0"] < -150.0 and f["x1"] > -10.0
                and f["y0"] < 10.0 and f["y1"] > 350.0,
                f"action box {f['x0']:.0f}..{f['x1']:.0f} x "
                f"{f['y0']:.0f}..{f['y1']:.0f} m contains spawn cluster AND "
                "both sites (slab +-10 m, crash_y at -150,380)")
        else:
            sites_xy = [(s["pos"][0], s["pos"][1]) for s in scen["sites"]]
            say(all(f["x0"] <= x <= f["x1"] and f["y0"] <= y <= f["y1"]
                    for x, y in sites_xy),
                f"action box {f['x0']:.0f}..{f['x1']:.0f} x "
                f"{f['y0']:.0f}..{f['y1']:.0f} m contains every site "
                f"{[(round(x), round(y)) for x, y in sites_xy]} "
                "AND every recorded position (fit law)")
        print(f"     overhead fit: center ({f['cx']:.0f},{f['cy']:.0f}), "
              f"fit_dim {f['fit_dim']:.0f} m, camera z {f['fit_z']:.0f} m "
              f"(uav max z {f['zmax']:.0f} rides the fit)")
        say(f["fit_z"] > f["zmax"] + 150.0,
            "elevated spectator cam clears the highest recorded body")
        # ---- ENTRY 8G/8M: the --cine world + placement law on THIS
        # run's world — the SAME production functions the window calls
        # (vpmod.cine_world -> manifest._world_and_stage: map
        # scenarios take World(terrain, geom) UNCHANGED; empty
        # scenarios take World.empty() + the scenario's PLANTED
        # boxes; imported, never reimplemented).
        w15 = vpmod.cine_world(scen)
        if is_map:
            say(len(w15.name) == len(m.man["occluders"])
                and "planted_0" in w15.name,
                f"--cine world: the loader mirror carries the FULL map "
                f"stage ({len(w15.name)} boxes incl. planted_0) — "
                "World(terrain_heights_npy, geom_npz) + planted slab, "
                "the exact world the ledgers were scored on")
            say(w15.ground_at(1.0e6, 0.0) >= 1e8,
                "--cine ground law off-grid: 1e9 (the sim's OWN "
                "World.ground_at, src/world.py), bilinear on it")
        else:
            say(w15.name == ["planted_0"]
                and [float(v) for v in w15.lo[0]] == [-10.0, -10.0, 0.0]
                and [float(v) for v in w15.hi[0]] == [10.0, 10.0, 3.0],
                "--cine world: the scenario's ONE planted slab is the "
                "loader-mirrored obstacle (World.empty + planted_0), "
                "exactly the box the renderers build")
            say(w15.ground_at(0.0, 0.0) == 0.0
                and w15.ground_at(400.0, 100.0) == 0.0
                and w15.ground_at(1.0e6, 0.0) >= 1e8,
                "--cine ground law: flat z=0 over the sim grid, 1e9 "
                "outside — the sim's OWN World.ground_at (src/world.py), "
                "not a re-implementation")
        _dmod, _cmod = vpmod.diag_law, vpmod.cine_law
        wd, _n = _cine_probes(m, _dmod, _cmod, w15, is_map)
        wides[rel] = wd
        # ENTRY 8N: the BURNED banner's source. engine_note() walks
        # scenario block -> the PARENT GRID's results.json row
        # (BOTH grid layouts: <grid>/runs/<scenario__arm> and the
        # 8L <grid>/runs/<scenario>/<arm>) -> run-dir name ->
        # presentation default. The 8L preview burned "Rule-Based
        # Baseline" over the PPO arm because layout (b) was unknown
        # and the default won. This gate re-derives the note HERE
        # and refuses a grid-sited run whose note fell to the
        # default:
        _note = m.engine_note()
        notes[rel] = _note
        _grid = (Path(str(d)).resolve().parent.parent.parent
                 / "results.json")
        say(_note.startswith("engine")
            and ("grid row" in _note or "scenario block" in _note
                 or not _grid.is_file()),
            f"engine banner provenance for {rel}: {_note}")
        # goal rows ride the same ledgers the picture replays
        goals = [r for r in m.dec if r.get("chosen") == "goal_met"]
        say(bool(goals), f"goal_met row(s) at "
            f"{[g['t'] for g in goals]} s in decisions.jsonl")
    # ---- ENTRY 8M: the MATCHED-CAMERA law across the pair. The WIDE
    # establishing shot is fit from spawns+markers at t0 — identical
    # for both arms of a matched pair -> the SAME bisected pose; the
    # follow/site CUTS ride each arm's OWN ledger by honesty law, but
    # the optics (24/30/30 mm on one 1280x720 sensor) and the
    # placement law (diag_law ladders, sun-side bearings) are ONE
    # constant set for both videos.
    if len(wides) == 2:
        (r1, r2) = wides.keys()
        v1, v2 = wides.values()
        same = (all(abs(v1["pos"][k] - v2["pos"][k]) < 1e-6
                    and abs(v1["look"][k] - v2["look"][k]) < 1e-6
                    for k in range(3))
                and v1["fit_ok"] and v2["fit_ok"])
        say(same,
            "MATCHED WIDE CAM across the pair: both arms' establishing "
            f"placement is ({v1['pos'][0]:.1f}, {v1['pos'][1]:.1f}, "
            f"{v1['pos'][2]:.1f}) m looking at "
            f"({v1['look'][0]:.1f}, {v1['look'][1]:.1f}, "
            f"{v1['look'][2]:.1f}) m — same t0 box -> same pose; event "
            "cuts differ per arm BY LAW (each names its own ledger row)")
    if len(notes) == 2:
        (r1, r2) = notes.keys()
        n1, n2 = notes.values()
        say(n1 != n2,
            "the pair's engine banners DIFFER, each cited to its OWN "
            f"grid record — {r1}: {n1[:78]} | {r2}: {n2[:78]} "
            "(ENTRY 8N: identical default labels over two DIFFERENT "
            "arms is the burned-banner bug returning; the HUD line, "
            "meta.decision_engine and this note all read the same "
            "engine_note() tiers)")
    print()
    if fails:
        print(f"E8E_PREP_CHECK FAILED ({len(fails)}/{len(ok) + len(fails)})")
        return 1
    print(f"E8E_PREP_CHECK_OK ({len(ok)} items)")
    print("HUMAN VISUAL INSPECTION: PENDING — data + framing laws only; "
          "no pixel was rendered or judged in this run.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
