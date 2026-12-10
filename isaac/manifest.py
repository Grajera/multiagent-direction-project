"""isaac/manifest.py — the bridge: an out dir -> exactly what Isaac renders.

the CONTRACT (why this file is CPU and boring on purpose):
    direction-2 decides headless; Isaac only RENDERS. This turns an out
    dir (its ledgers + scenario.json) into isaac_manifest.json —
      * marker placements: the loader's OWN ground+0.6 law, imported
        from src/world.py (the loader is the law; the bridge obeys it),
      * each camera agent's rig straight from the scenario yaml
        (focal_mm / res_x / apw_mm / min_px / marker_size_m),
      * a pose stream from positions.jsonl (yaw DERIVED from motion —
        the ledgers store no heading, and inventing one would be a lie),
      * and the CAPTURES: one evidence frame per claim the ledgers made.
        saw/confirmed pairs -> frames sampled every CLAIM_STEP across the
        credited window, expect "resolvable"; pre-saw controls -> frames
        from while the sim claimed blindness, expect "not_resolvable".
        The controls are the whole point: s2's sim says crash_w is blind
        BEHIND a real pile from every angle — if a control frame shows
        the marker anyway, the GEOMETRY lied, not the detector.
      * the LAW's world rides the manifest: geom_npz's AABB occluders —
        the exact boxes world.los_blocked slab-tests, numpy-load order
        and law indices kept, each WITH its obs_name prim path so the
        renderer can SWAP the map prop it was measured from for the
        law's cube — plus world_edits.jsonl's timed removals.
        The first full audit (2026-11-20) failed 12 of 22 precisely
        because the stage held the map's POROUS rubble MESH while the
        law slab-tests AABBs (the marker center sits INSIDE box 569):
        pixels must agree with the LEDGER's world, not the scenery.
    isaac/render_playback.py (AUTHOR-run, isaaclab venv, Strata-down
    window) renders exactly these frames; isaac/pixel_audit.py (CPU)
    reads the PNGs with an INDEPENDENT copy of the resolve law and
    demands the pixels agree with the ledger. The sim never waits for
    video: frames are evidence, never physics.

run:  python3 -I isaac/manifest.py out/<dir>   # writes isaac_manifest.json
      python3 -I isaac/manifest.py             # self-check (prints *_OK)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from world import World  # noqa: E402  (the loader's terrain + marker law)
import world as wmod     # noqa: E402  (flat-grid constants for empty worlds)

CLAIM_STEP_S = 10.0      # evidence samples across a credited window
CONTROL_MAX = 6          # pre-saw blindness frames per agent+site
MARKER_COLOR01 = [0.85, 0.12, 0.10]   # the material LAW: renderer uses it,
MARKER_EMISSIVE = 6.0    # pixel_audit thresholds chroma against it


def _world_and_stage(cfg):
    """MIRROR of the loader's own law (rollout.Rollout.__init__:
    world.empty -> World.empty(); else World(terrain, geom); then
    scenario-declared boxes are PLANTED with names planted_i and the
    3-D-thickness assert). Stage-b-style worlds (world: {empty: true,
    boxes: [...]}) declare NO terrain assets: the truth is flat ground
    plus the planted slab — so the stage choice is declared here too:
    usd = None, and the renderers build a bare ground plane, NEVER the
    class map (which would depict a different environment).
    Worlds that DO declare terrain take the unchanged legacy path."""
    wcfg = cfg.get("world", {})
    if wcfg.get("empty"):
        w, usd = World.empty(), None
    else:
        w = World(wcfg["terrain_heights_npy"], wcfg["geom_npz"])
        usd = usd_for(wcfg["terrain_heights_npy"])
    if wcfg.get("boxes"):
        lo = [b[0] for b in wcfg["boxes"]]
        hi = [b[1] for b in wcfg["boxes"]]
        for i in range(len(lo)):
            if not all(hi[i][a] > lo[i][a] for a in range(3)):
                raise ValueError(f"planted box {i} needs 3-D thickness")
        w.lo = np.concatenate([w.lo, np.asarray(lo, float)])
        w.hi = np.concatenate([w.hi, np.asarray(hi, float)])
        w.name += [f"planted_{i}" for i in range(len(wcfg["boxes"]))]
    return w, usd


def _world_dict(cfg, usd):
    """the manifest's world block. LEGACY shape stays byte-identical
    (pinned x1 digests prove it); an EMPTY world pins usd=None plus the
    flat-grid extent of World.empty's own heightfield (CELL/X0/YMAX/N,
    the same constants the sim samples) — no map path, no fake assets."""
    wcfg = cfg.get("world", {})
    if usd is None:
        return {"usd": None, "empty": True,
                "bounds_m": [wmod.X0, wmod.YMAX - (wmod.N - 1) * wmod.CELL,
                             wmod.X0 + (wmod.N - 1) * wmod.CELL, wmod.YMAX]}
    return {"usd": usd,
            "terrain_npy": wcfg["terrain_heights_npy"],
            "geom_npz": wcfg["geom_npz"],
            "bounds_m": wcfg["bounds_m"]}


def usd_for(terrain_npy: str) -> str:
    """<snapshot>/assets/world_v1/environment/terrain_heights.npy ->
    <snapshot>/assets/world_v1/world_v1_composed.usd — the stage the
    cache (and this manifest) both came from."""
    p = Path(terrain_npy)
    u = p.parent.parent / "world_v1_composed.usd"
    if not u.exists():
        raise FileNotFoundError(f"stage next to the cache not found: {u}")
    return str(u)


def frame_name(site: str, t: float) -> str:
    """the naming convention renderer and auditor share (format string
    duplicated on purpose: the auditor must not import the manifest to
    find its own frames)."""
    return f"{site}_t{t:08.2f}.png"


def _yaw_stream(rows):
    """positions rows -> [(t,x,y,z,yaw_deg)]; yaw = atan2 of the motion
    in x/y, CARRIED across stops (no motion -> last heading; the very
    first stop -> 0.0)."""
    out, yaw, prev = [], 0.0, None
    for r in rows:
        p = (r["x"], r["y"])
        if prev is not None and (p[0] - prev[0], p[1] - prev[1]) != (0.0, 0.0):
            yaw = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
        prev = p
        out.append((r["t"], r["x"], r["y"], r["z"], yaw))
    return out


def _pose_at(stream, t):
    """nearest recorded pose to t (ledgers carry every dt row, so a
    10 s-grid t is exact in practice)."""
    best = min(stream, key=lambda r: abs(r[0] - t))
    return best


def _occluders(w: World):
    """geom_npz's AABBs in numpy-load order — the law's occluders.
    world.los_blocked slab-tests EXACTLY these boxes, so the stage must
    hold them as real solids or pixels can never agree with the ledger.
    index i is the law's own index — what world_edits.jsonl cites —
    and numpy load order is deterministic (rollout's own rule).
    name is obs_name: the prim path of the exact MAP PROP this AABB was
    measured from (the cache was built by traversing the map) — the
    renderer hides that mesh and lets the law's cube play its role, so
    stage and ledger hold ONE world, not two pretending to match."""
    # planted_i names come from _world_and_stage (scenario-declared
    # AABBs, rollout's own names): the law's cube IS the prop there —
    # no map mesh exists to hide behind.
    out = []
    for i in range(len(w.lo)):
        oc = {"i": i, "name": w.name[i],
              "lo": [round(float(v), 3) for v in w.lo[i]],
              "hi": [round(float(v), 3) for v in w.hi[i]]}
        if w.name[i].startswith("planted_"):
            oc["planted"] = True   # key present ONLY for planted boxes:
        out.append(oc)             # x1 occluder dicts stay byte-identical
    return out                     # (pinned digests unchanged)


def _edits(out_dir: Path, n_boxes: int):
    """world_edits.jsonl -> [{"t":..,"boxes":[..]}] in ledger order: a
    shove the trace LEDGERED must be visible in the stage from its t on
    (the ledgers land the saw AT t_edit, so t_edit belongs to the CLEAR
    side). a box index outside geom_npz is a broken bridge -> raise;
    never render a fiction."""
    p = out_dir / "world_edits.jsonl"
    if not p.exists():
        return []
    rows = []
    for line in p.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            bad = [b for b in r["boxes"] if not 0 <= b < n_boxes]
            if bad:
                raise ValueError(f"world_edits t={r['t']} cites boxes "
                                 f"{bad} outside geom_npz ({n_boxes})")
            rows.append({"t": r["t"], "boxes": r["boxes"]})
    return rows


def build(out_dir: str | Path, live_eye_t: dict | None = None) -> dict:
    """live_eye_t (STAGE B, entry 24; None = the SHIPPED plan, every
    shipped digest and pinned manifest unchanged): for agents whose
    BELIEF arrives late on purpose — an isaac-eyes run (isaac/
    live_seam.py) lets pixels from a shove land on the agent AFTER
    the sim already changed state — the control law's premise
    "the sim never resolved this site before the saw row" is no
    longer the evidence plan: the PIXELS resolved it from the edit
    on, and that gap is exactly what the live run measures. For
    those agents the plan becomes: controls sample the PRE-SHOVE
    window [first_t+5, edit_t-2] (expect not_resolvable — the
    evidence controls for the shove), plus a RESPONSE-WITNESS grid
    at [edit_t, saw_t) every CLAIM_STEP (expect resolvable — the
    sim's reaction, painted from the LIVE pose, before the fed
    belief lights), plus the usual credited samples [saw_t,
    confirmed_t]. Nothing else in the manifest law moves."""
    out_dir = Path(out_dir)
    scen = json.loads((out_dir / "scenario.json").read_text())
    cfg = yaml.safe_load(Path(scen["source_path"]).read_text())
    pos_rows, dec_rows = {}, []
    for line in (out_dir / "positions.jsonl").read_text().splitlines():
        r = json.loads(line)
        pos_rows.setdefault(r["name"], []).append(r)
    for line in (out_dir / "decisions.jsonl").read_text().splitlines():
        dec_rows.append(json.loads(line))

    w, stage_usd = _world_and_stage(cfg)
    markers = []
    for s in cfg["sites"]:
        x, y = float(s["pos"][0]), float(s["pos"][1])
        z = (float(s["pos"][2]) if len(s["pos"]) > 2
             else w.ground_at(x, y) + 0.6)            # Rollout's marker law
        markers.append({"name": s["name"], "pos": [x, y, z]})

    agents = {}
    for name, ac in cfg["fleet"].items():
        if "camera" not in ac:                        # c2 has no eye
            continue
        rig = {k: ac["camera"][k] for k in
               ("focal_mm", "res_x", "apw_mm", "min_px", "marker_size_m")}
        stream = _yaw_stream(pos_rows.get(name, []))
        agents[name] = {"rig": rig, "stream": stream}
    sizes = {v["rig"]["marker_size_m"] for v in agents.values()}
    if len(sizes) > 1:
        print(f"note: rigs disagree on marker_size_m {sorted(sizes)}; the "
              "render scene holds ONE cube per site -> min wins")
    for m in markers:
        m["size_m"] = min(sizes) if sizes else 1.2

    saw, conf = {}, {}
    for r in dec_rows:
        ch = r["chosen"]
        if ch.startswith("saw:") and (r["agent"], ch[4:]) not in saw:
            saw[(r["agent"], ch[4:])] = r["t"]
        elif ch.startswith("confirmed:") and (r["agent"], ch[10:]) not in conf:
            conf[(r["agent"], ch[10:])] = r["t"]
    first_t = min([r["t"] for r in dec_rows] + [s[0][0] for s in
                  [agents[a]["stream"] for a in agents] if s])
    mpos = {m["name"]: m["pos"] for m in markers}

    captures = []
    def add(agent, t, site, expect, why):
        stream = agents[agent]["stream"]
        _, x, y, z, yaw = _pose_at(stream, t)
        mx, my, mz = mpos[site]
        dist = math.dist((x, y, z), (mx, my, mz))
        rig = agents[agent]["rig"]
        px = (rig["focal_mm"] * rig["marker_size_m"] / max(dist, 1.0)
              * rig["res_x"] / rig["apw_mm"])        # world.pixels' formula
        captures.append({"agent": agent, "t": round(t, 2), "site": site,
                         "pose": [round(v, 3) for v in (x, y, z)],
                         "yaw_deg": round(yaw, 1), "aim_at": mpos[site],
                         "dist_m": round(dist, 1), "px_pred": round(px, 2),
                         "min_px": rig["min_px"], "expect": expect,
                         "why": why, "frame": frame_name(site, t)})

    for (a, s), tc in sorted(conf.items()):
        ts = saw.get((a, s))
        if ts is None:
            print(f"note: confirmed {a}/{s} t={tc} has no saw row; skipped")
            continue
        grid, t = [], ts
        while t < tc:
            grid.append(t)
            t += CLAIM_STEP_S
        grid.append(tc)
        for t in grid:
            add(a, t, s, "resolvable",
                f"credited window sample (saw t={ts}, confirmed t={tc})")
    live = live_eye_t or {}
    for (a, s), ts in sorted(saw.items()):
        edit_t = (live.get(a) or {}).get("edit_t")
        if a in live and edit_t is not None and edit_t < ts:
            # response witness: the shove happened (the live ledger
            # says so); the fed belief has not landed yet. The pixels
            # from the LIVE pose in this window are the closed-loop
            # proof that the sim reacted BEFORE the agent knew.
            t, first = edit_t, True
            while t < ts - 1e-9:
                add(a, t, s, "resolvable",
                    ("response witness: the live world_edit cleared "
                     f"{s} at t={edit_t:g} — pixels from the LIVE pose "
                     f"paint the sim's reaction before the isaac-fed "
                     f"belief lights at t={ts:g}" if first else
                     f"latency-zone sample t={t:g}: pixels already show "
                     f"the shove's result; the fed belief lights at "
                     f"t={ts:g} (sensor Δ by design — the sim reacted "
                     "first, the agent learned after)"))
                t += CLAIM_STEP_S
                first = False
        lo = first_t + 5.0
        hi = ts - 2.0
        why = f"control: sim never resolved {s} for {a} before t={ts}"
        if a in live and edit_t is not None and edit_t < ts:
            hi = edit_t - 2.0
            why = (f"evidence control: pixels show NOTHING resolvable "
                   f"for {a}/{s} before the live shove at t={edit_t:g}")
        if hi <= lo:
            continue
        n = min(CONTROL_MAX, max(2, int((hi - lo) // CLAIM_STEP_S) + 1))
        for i in range(n):
            t = lo + (hi - lo) * i / (n - 1)
            add(a, t, s, "not_resolvable", why)

    man = {"out_dir": str(out_dir),
           "world": _world_dict(cfg, stage_usd),
           "marker_material": {"color01": MARKER_COLOR01,
                               "emissive": MARKER_EMISSIVE},
           "markers": markers,
           "occluders": _occluders(w),
           "edits": _edits(out_dir, len(w.lo)),
           "agents": {a: {"rig": v["rig"]} for a, v in agents.items()},
           "poses": {a: [[round(r[0], 3)] + [round(f, 3) for f in r[1:]]
                         for r in v["stream"]] for a, v in agents.items()},
           "captures": captures}
    body = json.dumps({k: man[k] for k in
                       ("world", "marker_material", "markers", "occluders",
                        "edits", "agents", "captures")}, sort_keys=True)
    man["digest"] = hashlib.sha256(body.encode()).hexdigest()
    return man


# ------------------------------------------------------------- self-check

def _self_check() -> int:
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        yc = td / "mini.yaml"
        yc.write_text(f"""
world:
  terrain_heights_npy: {World.__init__.__defaults__[0]}
  geom_npz: {World.__init__.__defaults__[1]}
  bounds_m: [-500, -500, 500, 500]
fleet:
  c2: {{pos: [0, 0], tempo_s: 10}}
  rover_b:
    start: [130.0, 105.0]
    camera: {{focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}}
sites:
  - name: crash_w
    kind: crash
    pos: [75.0, 275.0]
""")
        od = td / "out"
        od.mkdir()
        (od / "scenario.json").write_text(json.dumps(
            {"scen": "mini", "source_path": str(yc)}))
        rows = []
        for i in range(0, 170):                    # drive (130,105)->(75,275)
            f = min(1.0, i / 70.0)
            rows.append({"name": "rover_b", "t": 0.5 * i,
                         "x": 130.0 - 55.0 * f, "y": 105.0 + 170.0 * f,
                         "z": 39.96})
        (od / "positions.jsonl").write_text("\n".join(
            json.dumps(r) for r in rows))
        dec = [{"agent": "c2", "chosen": "order:go", "t": 10.0},
               {"agent": "rover_b", "chosen": "saw:crash_w", "t": 125.0},
               {"agent": "rover_b", "chosen": "confirmed:crash_w",
                "t": 165.0}]
        (od / "decisions.jsonl").write_text("\n".join(
            json.dumps(d) for d in dec))
        (od / "world_edits.jsonl").write_text(json.dumps(
            {"agent": "rover_b", "boxes": [537, 538, 539, 569],
             "kind": "push_debris", "site": "crash_w", "t": 125.0}) + "\n")

        m1, m2 = build(od), build(od)
        say(m1["digest"] == m2["digest"], "manifest digest stable x2")
        res = [c for c in m1["captures"] if c["expect"] == "resolvable"]
        ctrl = [c for c in m1["captures"] if c["expect"] == "not_resolvable"]
        say([c["t"] for c in res] == [125.0, 135.0, 145.0, 155.0, 165.0],
            "credited window sampled exactly at saw..confirmed every 10 s")
        say(all(c["agent"] == "rover_b" and c["site"] == "crash_w"
                for c in ctrl) and all(c["t"] < 125.0 for c in ctrl),
            f"{len(ctrl)} pre-saw controls, all before the sim's first saw")
        w = World()
        mx, my = 75.0, 275.0
        say(abs(m1["markers"][0]["pos"][2] - (w.ground_at(mx, my) + 0.6))
            < 1e-9, "marker z IS the loader's ground+0.6 law")
        c0 = res[0]
        say(0.0 < c0["px_pred"] and c0["min_px"] == 2.0
            and abs(c0["px_pred"] - (8.0 * 1.2 / max(
                math.dist(c0["pose"], m1["markers"][0]["pos"]), 1.0)
                * 960 / 20.955)) < 0.01, "px_pred = the pinhole law")
        stream = m1["poses"]["rover_b"]
        say(stream[0][4] == 0.0, "first row's yaw is 0 (no motion yet)")
        y_move = round(math.degrees(math.atan2(170.0, -55.0)), 3)  # drive vector
        say(stream[40][4] == y_move, "yaw IS atan2 of the motion")
        say(stream[-1][4] == y_move,
            "yaw CARRIED across the stop (rows past i=70 do not move)")
        say(Path(m1["world"]["usd"]).exists(),
            "stage path derived from the cache and exists")
        say(m1["edits"] == [{"t": 125.0, "boxes": [537, 538, 539, 569]}],
            "world_edits.jsonl rides the manifest (timed AABB removal)")
        say(len(m1["occluders"]) == len(w.lo)
            and m1["occluders"][0]["i"] == 0,
            f"{len(m1['occluders'])} occluders = geom_npz AABBs, numpy order")
        mz = m1["markers"][0]["pos"]
        cov = sorted(o["i"] for o in m1["occluders"]
                     if all(o["lo"][k] <= mz[k] <= o["hi"][k]
                            for k in range(3)))
        say(cov and all(i in (537, 538, 539, 569) for i in cov),
            f"the marker sits INSIDE law AABBs {cov} (pile really covers it)")
        # ---- STAGE B (entry 24): the live_eye_t overlay, both edges.
        ml = build(od, live_eye_t={"rover_b": {"edit_t": 125.0}})
        say(ml["digest"] == m1["digest"],
            "edit_t == the sim's saw t -> the capture plan is BYTE-IDENTICAL "
            "to the shipped one: a Δ=0 live run asks for nothing the law "
            "does not already sample — the overlay cannot quietly perturb "
            "shipped evidence")
        ml2 = build(od, live_eye_t={"rover_b": {"edit_t": 100.0}})
        res2 = [c for c in ml2["captures"] if c["expect"] == "resolvable"]
        ctrl2 = [c for c in ml2["captures"] if c["expect"] == "not_resolvable"]
        wit = [c for c in res2 if "live world_edit cleared" in c["why"]
               or "latency-zone" in c["why"]]
        say([c["t"] for c in wit] == [100.0, 110.0, 120.0]
            and "response witness" in wit[0]["why"]
            and [c["t"] for c in res2 if c not in wit]
            == [125.0, 135.0, 145.0, 155.0, 165.0]
            and all(c["t"] < 100.0 for c in ctrl2),
            "a live edit EARLIER than the sim's first saw (100 < 125): "
            "the [edit..saw) zone rides as RESOLVE-WITNESS samples "
            "100/110/120 — pixels from the LIVE pose paint the sim's "
            "reaction before the fed belief lights — and every evidence "
            "control moves BEFORE the edit: pre-shove blindness is "
            "demanded in pixels, never assumed")
        say(all(o["name"].startswith("/root/World_v1/")
                for o in m1["occluders"])
            and m1["occluders"][569]["name"].endswith("/Pads/Pad_H6"),
            "every AABB cites the prim path of the map prop it replaces")

        # ---- EMPTY GROUND (stage-b family): the loader's law mirrored
        # (rollout: World.empty() + planted boxes named planted_i);
        # the ONE scenario slab is the ONLY occluder; NO map stage.
        yc2 = td / "mini_empty.yaml"
        yc2.write_text("""
world:
  empty: true
  boxes:
    - [[-10.0, -10.0, 0.0], [10.0, 10.0, 3.0]]
fleet:
  c2: {pos: [0, 0], tempo_s: 10}
  rover_b:
    start: [130.0, 105.0]
    camera: {focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}
sites:
  - name: crash_w
    kind: crash
    pos: [75.0, 275.0]
""")
        od2 = td / "out2"
        od2.mkdir()
        (od2 / "scenario.json").write_text(
            json.dumps({"scen": "mini", "source_path": str(yc2)}))
        for f in ("positions.jsonl", "decisions.jsonl"):
            (od2 / f).write_text((od / f).read_text())
        (od2 / "world_edits.jsonl").write_text(json.dumps(
            {"agent": "rover_b", "boxes": [0], "kind": "push_debris",
             "site": "crash_w", "t": 125.0}) + "\n")
        m3, m3b = build(od2), build(od2)
        say(m3["digest"] == m3b["digest"],
            "empty-world manifest digest stable x2")
        say(m3["world"]["usd"] is None and m3["world"].get("empty") is True,
            "empty world: NO map stage pinned; truth = bare ground plane")
        say(m3["world"]["bounds_m"] == [-500.0, -500.0, 500.0, 500.0],
            "empty-world bounds ARE World.empty's own flat-grid extent")
        say(len(m3["occluders"]) == 1
            and m3["occluders"][0]["name"] == "planted_0"
            and m3["occluders"][0]["planted"] is True
            and m3["occluders"][0]["lo"] == [-10.0, -10.0, 0.0]
            and m3["occluders"][0]["hi"] == [10.0, 10.0, 3.0],
            "the scenario's ONE slab is the ONLY occluder — nothing else")
        say(abs(m3["markers"][0]["pos"][2] - 0.6) < 1e-9,
            "empty ground: marker z IS World.empty ground(0) + 0.6")
        say(m3["edits"] == [{"t": 125.0, "boxes": [0]}],
            "world_edits scores against the PLANTED count (box 0 exists)")
        (od2 / "world_edits.jsonl").write_text(json.dumps(
            {"agent": "rover_b", "boxes": [1], "kind": "push_debris",
             "site": "crash_w", "t": 125.0}) + "\n")
        refused = False
        try:
            build(od2)
        except ValueError:
            refused = True
        say(refused, "an edit citing box 1 when only ONE box is planted "
                     "REFUSES — the bridge never renders a fiction")
        say([(c["t"], c["expect"]) for c in m3["captures"]]
            == [(c["t"], c["expect"]) for c in m1["captures"]],
            "capture PLAN identical on the empty world: the stage changed, "
            "the evidence law did not")
    print(f"ISAAC_MANIFEST_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        m = build(sys.argv[1])
        p = Path(m["out_dir"]) / "isaac_manifest.json"
        p.write_text(json.dumps(m, indent=1))
        print(f"isaac_manifest.json -> {p}")
        print(f"digest {m['digest'][:16]}…  {len(m['captures'])} captures "
              f"({sum(1 for c in m['captures'] if c['expect'] == 'resolvable')} "
              f"resolvable / {sum(1 for c in m['captures'] if c['expect'] == 'not_resolvable')} "
              f"not-resolvable), {len(m['markers'])} markers, "
              f"{len(m['occluders'])} law occluders, "
              f"{len(m['edits'])} ledger edits, {len(m['agents'])} cams")
        sys.exit(0)
    sys.exit(_self_check())
