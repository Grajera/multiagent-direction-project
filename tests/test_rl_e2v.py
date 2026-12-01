"""entry 40 (DESIGN §12.9.18) — the rl_coord_e2v_* GENERALIZATION
family. STRUCTURAL pins ride the pre-registration commit (this file
as committed); OUTCOME pins — certified brackets, both polarities,
the rule's OBSERVED pick on the new maps, the hold-vs-die ledger —
land here WITH the cert measurement (out/e40_cert_*), entry 30/37's
law: certify the stage before any checkpoint row reads it, and never
pin a PREDICTED number as a fact.

WHAT THE FAMILY IS: four variants of e2's CERTIFIED battery-crossover
mechanism that move the MANDATORY BILL while the observation language
stays EXACTLY battery_wh (no policy is ever TOLD the bill):
  rl_coord_e2v_e60 / rl_coord_e2v_e100 — the ENERGY factor:
    push_debris {secs:40, wh:60|100} (e2: 80); map, spawns, 250 m,
    packs, hello_battery, confirm, authority — verbatim e2.
  rl_coord_e2v_d180 / rl_coord_e2v_d300 — the GEOMETRY factor: both
    hands EXACTLY 180.0 / 300.0 m from the site; push 80 UNMOVED.
The d stages carry the RECORDED bearing swap (rover_a 168.0°, rover_b
4.0°) forced by the REAL map's shoveled-plane law at r != 250 (the
176° bearing sits at ground 1.40-2.01 m for r <= 230 — a buried
sensor plane; the loader REFUSES), applied at BOTH radii so the d
family's ONE factor is the radius.

STRUCTURAL pins here (pure python, zero outcomes):
  * the LOADER ACCEPTS every e2v spawn — the load ITSELF is the
    shoveled-plane check against the REAL terrain map (entry 36's
    CORRECTION-#2 law), and it would RAISE on a buried spawn;
  * the ONE-FACTOR laws on the DECLARED (raw yaml) fields — the
    loaded dict ADDS loader-derived fields (draw_w.push_debris is
    derived from the declared work {secs,wh}), so the exact set-
    equality law runs on the raw dicts: e60/e100 vs e2 differ ONLY
    in the two work.push_debris.wh fields (+ variant); d180/d300
    vs e2 differ ONLY in the two fleet starts (+ variant); d180 vs
    d300 differ ONLY in the starts (+ variant) — and the loaded
    dicts then differ ONLY in those fields PLUS the loader-derived
    draw fields they imply (checked as a SUPERSET law: no loaded-
    only drift beyond what the declared delta forces);
  * the EQUAL-DISTANCE law: |start| == the declared radius within
    1e-2 for BOTH hands (the cost of a CHOICE is the PACK, not the
    map — the e1/e2 law, carried into the d family);
  * the FIX-ASYMMETRY geometry: rover_a is the NEARER fix from the
    uav's start on EVERY e2v stage (250 m: 312.4 vs 317.2 — e2's
    certified margin; 180: 247.1 vs 252.8; 300: 333.2 vs 340.2) —
    the map that LICENSES the shipped rule's constant pick; the
    OBSERVED pick is a cert pin, not this test;
  * hello_battery TRUE on all four stages AND the loader PAIRED
    battery_watch on the uav (entry 35's law: the pair can never
    half-exist — the channel is ON, never half-on);
  * BOTH rovers ARMED on every stage: work.push_debris present with
    the 12.0 m lane and secs 40 (an unarmed stage dies at
    reject_task:unarmed, not at the bill — the e1 DRAFT's law);
  * the yaml baseline pair is (150,150) on every stage — grid packs
    mutate IN MEMORY only (entry-35 sweep law; a mutated yaml would
    be a hidden, committed second factor).
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import run_mission                          # noqa: E402

E2V = ["rl_coord_e2v_e60", "rl_coord_e2v_e100",
       "rl_coord_e2v_d180", "rl_coord_e2v_d300"]
RADIUS = {"rl_coord_e2v_d180": 180.0, "rl_coord_e2v_d300": 300.0}
PUSH_WH = {"rl_coord_e2v_e60": 60.0, "rl_coord_e2v_e100": 100.0}


import yaml                                 # noqa: E402


def _raw(name):
    with open(run_mission.scenario_path(name)) as f:
        return yaml.safe_load(f)


def _load(name):
    return run_mission.load_scenario(run_mission.scenario_path(name))


def _diff(a, b, path=""):
    """the set of leaf paths where two loaded scenario dicts differ —
    the entry-37 mirror-law tool, generalized to the one-factor law."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = set()
        for k in set(a) | set(b):
            out |= _diff(a.get(k), b.get(k), f"{path}.{k}")
        return out
    if (isinstance(a, list) and isinstance(b, list) and len(a) == len(b)):
        out = set()
        for i, (x, y) in enumerate(zip(a, b)):
            out |= _diff(x, y, f"{path}[{i}]")
        return out
    return set() if a == b else {path}


def test_loader_accepts_every_spawn():
    # THE shoveled-plane law runs at LOAD time for armed rovers
    # against the REAL terrain map (entry 36 CORRECTION #2): these
    # loads PASSING is the legality proof; a buried spawn RAISES.
    for n in E2V:
        scen = _load(n)
        assert scen["fleet"]["rover_a"]["work"]["push_debris"], n
        assert scen["fleet"]["rover_b"]["work"]["push_debris"], n


DERIVED_OK = {".fleet.rover_a.draw_w.push_debris",
              ".fleet.rover_b.draw_w.push_debris"}


def test_one_factor_energy_stages():
    e2 = _raw("rl_coord_e2")
    for n, wh in PUSH_WH.items():
        raw = _raw(n)
        d = _diff(e2, raw)
        assert d == {".variant",
                     ".fleet.rover_a.work.push_debris.wh",
                     ".fleet.rover_b.work.push_debris.wh"}, (n, d)
        # the loaded dicts then differ by AT MOST the declared delta
        # plus the loader-derived draw fields it forces — no loaded-
        # only drift is lawful:
        dl = _diff(_load("rl_coord_e2"), _load(n))
        assert dl <= (d | DERIVED_OK), (n, dl - d)
        scen = _load(n)
        assert scen["fleet"]["rover_a"]["work"]["push_debris"]["wh"] == wh
        assert scen["fleet"]["rover_b"]["work"]["push_debris"]["wh"] == wh
        assert scen["fleet"]["rover_a"]["start"] == [250.0, 0.0]
        assert scen["fleet"]["rover_b"]["start"] == [-249.392, 17.445]


def test_one_factor_geometry_stages():
    e2 = _raw("rl_coord_e2")
    starts = {f".fleet.rover_{c}.start[{i}]"
              for c in "ab" for i in (0, 1)}
    for n in ("rl_coord_e2v_d180", "rl_coord_e2v_d300"):
        d = _diff(e2, _raw(n))
        assert d == {".variant"} | starts, (n, d)
        dl = _diff(_load("rl_coord_e2"), _load(n))
        assert dl <= ({".variant"} | starts) | DERIVED_OK, (n, dl)
    # the d FAMILY's one factor is the RADIUS: between the twins,
    # ONLY the starts (+ the variant NAME) differ — the bearing swap
    # is a constant the design carries at both radii.
    d = _diff(_raw("rl_coord_e2v_d180"), _raw("rl_coord_e2v_d300"))
    assert d == {".variant"} | starts, d
    dl = _diff(_load("rl_coord_e2v_d180"), _load("rl_coord_e2v_d300"))
    assert dl <= ({".variant"} | starts) | DERIVED_OK, dl


def test_equal_distance_law():
    for n, r in RADIUS.items():
        scen = _load(n)
        for ag in ("rover_a", "rover_b"):
            x, y = (float(v) for v in scen["fleet"][ag]["start"])
            assert abs(math.hypot(x, y) - r) <= 1e-2, (n, ag, math.hypot(x, y))


def test_fix_asymmetry_geometry():
    # rover_a is the NEARER fix from the uav's start on every e2v
    # stage (and on e2 itself) — the asymmetry the shipped law reads
    # and the CERT log shows it picking rover_a (outcome pin there).
    for n in ["rl_coord_e2"] + E2V:
        scen = _load(n)
        ux, uy = (float(v) for v in scen["fleet"]["uav"]["start"])
        fa = math.hypot(*(float(v) - u for v, u in
                          zip(scen["fleet"]["rover_a"]["start"], (ux, uy))))
        fb = math.hypot(*(float(v) - u for v, u in
                          zip(scen["fleet"]["rover_b"]["start"], (ux, uy))))
        assert fa < fb, (n, round(fa, 1), round(fb, 1))


def test_battery_channel_is_on_and_paired():
    for n in E2V:
        scen = _load(n)
        assert scen.get("hello_battery") is True, n
        # the loader PAIRS battery_watch (entry 35 law): the pair can
        # never half-exist in a loaded scenario — the channel is ON.
        assert scen["fleet"]["uav"].get("battery_watch") is True, n


def test_both_hands_armed_with_the_declared_push():
    for n in ["rl_coord_e2"] + E2V:
        scen = _load(n)
        for ag in ("rover_a", "rover_b"):
            w = scen["fleet"][ag]["work"]["push_debris"]
            assert w["secs"] == 40 and w["lane_r_m"] == 12.0, (n, ag)


def test_baseline_pair_is_the_yaml_constant():
    for n in E2V:
        scen = _load(n)
        assert scen["fleet"]["rover_a"]["battery_wh"] == 150
        assert scen["fleet"]["rover_b"]["battery_wh"] == 150
