"""run_mission.py — THE yaml loader: scenarios/*.yaml -> the scenario
dict Rollout eats, run it, dump the six ledgers + scenario.json,
print the summary.
The yaml knob names (SCENARIOS.md) are the contract; this module is
the ONLY place that translates them.

mapping rules (each is a law, tested by the gate + pytest):
  world:      passed through — Rollout/World already speak these keys;
              bounds_m, when stated, must equal the real grid (+-500).
  fleet.kind  must be registered in AGENT_KINDS (agent/uav/c2 imported
              here = registration). an unregistered kind is a typo or a
              not-yet-built brain (hider) -> loud error, never the
              Scripted fallback: a mission silently run by stand-ins
              is a lie.
  c2.uplink   radio fields (r_m/bitrate_bps/latency_s/hello_s) merge
              into spec["radio"] (comms reads that); "to" stays in
              uplink (c2.py reads uplink.to). radio wins on overlap.
  confirm     lock_secs -> lock_secs, law -> lock_law, injected onto
              every rover and uav spec UNLESS the spec states its own.
  authority   resolved by src/authority.py (DESIGN §12.5): absent or a
              flat six-key map = the CONTROL map the brains actually
              run (mission_goal c2 / assignment uav / route agent /
              discrimination agent / confirm_accept c2 / work_action
              uav — the s1/s2 digests are pinned to exactly these
              values); `policy: delegated` is that same map under an
              arm name; `policy: centralized` moves assignment +
              work_action to c2 and RUNS (step 2, 2026-11-20: the
              brains consult the ctx.holds seam; on the shipped
              scenario the mission stalls honestly because the link
              law min(r_m) never lets c2 HELLO the 250 m rovers —
              measured in the gate, not papered over); `policy:
              adaptive` = base map + scenario-declared time-window
              grants (comms can NEVER grant authority — authority.py's
              law; grants pass through to the scenario dict as
              authority_grants). A slot whose owner has no decision
              site (not in authority.ALLOWED_OWNERS — work_action:
              agent, s3's vote) raises NotImplementedError from the
              loader's unimplemented() check: the map answers MAY-
              DELEGATE; an owner with no brain is refused, never
              faked. A moved discrimination key is still a ValueError
              from authority.py — a lie about the world, not an
              unimplemented knob. Entry 49 (DESIGN §12.17) adds
              `agent_grants:` rows — named, issued, site-scoped,
              time-bounded delegations (issuer seat + klass bounds are
              authority.py's parse-time law); the LOADER validates the
              half only it can know: the grantee is a fleet member
              whose kind actually has a brain that consults a grant
              (today: rover — a grant no brain asks about is a claim
              without a mechanism, refused never faked), and the
              grant's SITES are declared sites. Agent grants NEVER
              move the flat map: policy: delegated and
              policy: delegated + agent_grants resolve to the same
              six-key "authority" in the trace — delegation is
              additive (the cert proves arm C == arm B's map plus
              named records, nothing else).
  seed        must be null (zero-RNG religion; a seed = a future law).
  need        confirm.need: "one" (shipped law) or "two_agents"
              (entry 26, DESIGN §4 — N-confirmer verification).
              "two_agents" translates to fleet.c2.confirm_required=2
              and arms relay_provenance on every uav (a relayed
              confirm that never names its reporter would silently
              under-count — see c2.py rule 3 / uav.py).
  sites       pos 2-D -> Rollout stands the marker at ground+0.6;
              beacon: true is NOT implemented (discovery is HELLO +
              own pixels — a site beacon would skip that law).
              Unknown site keys raise (a knob with no law is a typo).
              WRECK DECLARATIONS are law, not comments: a site may
              declare wreck_footprint [x0,y0,x1,y1] (the pile footprint
              — the loader verifies a real world box overlaps the
              marker xy) and rover_only_lock: true (pre-push the ONLY
              camera that can hold a 40 s lock is a ground rover — the
              loader itself runs world.aerial_blind STRICT (every hover
              altitude) AND on the exact plane this scenario's UAV
              spawn hovers at; any resolving angle = ValueError, the
              yaml lied about the world).
  work        the s2 work law in yaml form: work: {action:
              {secs, wh[, lane_r_m]}}. The loader DERIVES the power
              draw — draw_w[action] = wh*3600/secs, so 80 Wh over
              40 s lands as exactly 7200 W and the energy ledger can
              never disagree with the yaml — and when exactly ONE
              action states lane_r_m > 0 it injects
              spec["work_action"] = {kind, secs, lane_r_m} (the lane
              the push sweeps). A work block with no lane_r_m (s1's)
              stays inert BY LAW: work only fires when a TASK carries
              work_ok, which only exists when c2's ORDER named
              target_site.

determinism: seedless, dict-ordered, no clocks inside the sim. two
runs of the same yaml digest identical — the gate PROVES it on the
REAL s1 yaml end-to-end.

run `python3 -I src/run_mission.py` (no args) for
RUN_MISSION_CHECK_OK / _FAILED; with --scenario NAME it runs a mission.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np              # entry 47: _wreck_check mirrors
                                 # rollout's planted-box injection
import yaml

import agent as _agent_mod      # import = AGENT_KINDS registration
import uav as _uav_mod
import c2 as _c2_mod
import authority as _authority  # the control map + policy resolution (s3)
from rollout import AGENT_KINDS, Rollout
from world import World

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REAL_BOUNDS = [-500, -500, 500, 500]      # world_v1 grid: X0 -500, 201x5 m
SITE_KEYS = {"name", "kind", "pos", "beacon",            # s1 contract, plus
             "wreck_footprint", "rover_only_lock",       # the s2 declarations
             "task_cap"}                                 # s3 delegation (step 3)
# The loader validates TOP level the way it validates sites (step: an
# unknown top-level key is a typo pretending to be a law). variants and
# metrics are the descriptive blocks DESIGN §5 / SCENARIOS.md already
# carry — the loader reads neither, and always hasn't; they join the
# allowed set so s3/s5 load exactly as before. instrument is the
# observability knob (entry 14): Rollout turns it on, and NOTHING in the
# control path reads it — the same scenario re-digests byte-identical
# with it on or off (pinned in this file's own gate and in
# tests/test_observe.py).
TOP_KEYS = {"scenario", "variant", "variants", "seed", "mission_s", "dt_s",
            "world", "fleet", "sites", "faults", "authority", "confirm",
            "metrics", "instrument",
            # entry 35 (DESIGN §12.9.13): the ENERGY-BEACON knob —
            # scenario-declared, OFF by default, and Rollout/comms
            # carry its law (comms.py module docstring).
            "hello_battery"}
WRECK_GRID_M = 20.0        # vantage sampling for the loader's aerial_blind
SHOVE_MAST_M = 1.0         # an armed shovel's plane must clear the marker


def scenario_path(name: str) -> str:
    p = os.path.join(ROOT, "scenarios", f"{name}.yaml")
    if not os.path.exists(p):
        raise FileNotFoundError(
            f"no scenario {name!r}: expected {p} (see SCENARIOS.md)")
    return p


def _wreck_check(fleet: dict, sites: list, wcfg: dict) -> None:
    """the s2 declarations are LAW, not decoration: a site that declares
    rover_only_lock must actually be aerial-blind on the REAL map — the
    loader runs the very world.aerial_blind the search tool used to find
    the site (STRICT: every hover altitude; plus the EXACT plane this
    scenario's UAV spawn hovers at — move_mode hover keeps z fixed, and
    over lower ground that fixed z sits ABOVE the strict grid's
    ground+80 vantages, so the strict sweep alone is not enough).
    And an armed shovel's spawn must sit on ground whose SENSOR PLANE
    clears the marker: agent.py law says a rover drives ON its sensor
    plane (the mast never sinks to marker center — parking AT center
    would make every occlusion law vacuous), so a spawn whose plane
    sinks below the marker buries the camera inside the hill and the
    "the shove reopens the eye" story is fiction. (Found the hard way:
    s2's first layout put rover_b's plane 12.8 m UNDER the crash_w
    marker — only the UAV ever opened its eye, and the test caught it.)
    Raises ValueError: the yaml lied about the world."""
    wrecked = [s for s in sites
               if s.get("wreck_footprint") or s.get("rover_only_lock")]
    tgt = (fleet.get("c2") or {}).get("target_site")
    armed = [(n, s) for n, s in sorted(fleet.items())
             if s.get("kind") == "rover" and s.get("work_action")]
    if not wrecked and not (tgt and armed):
        return
    kw = {}
    if wcfg.get("terrain_heights_npy"):
        kw["terrain_npy"] = wcfg["terrain_heights_npy"]
    if wcfg.get("geom_npz"):
        kw["geom_npz"] = wcfg["geom_npz"]
    w = World(**kw)

    if wcfg.get("boxes"):
        # ENTRY 47 (DESIGN §12.15): the PLANTED-BOXES mirror of
        # rollout.py's law — a planted-world scenario states its
        # occluders in world.boxes, and the blindness claim MUST be
        # checked against THOSE boxes, never the open sky this
        # scenario never runs on. Without this, rover_only_lock on a
        # planted map is unverifiable at load: the loader would
        # silently test geometry the mission never sees — the
        # phantom-config family wearing a physics costume. No shipped
        # scenario is touched: the wrecked-site set (s2/s3/x1/x42) is
        # all real-map and carries no planted world.boxes; planted
        # maps (e45/x46) carry boxes but no blindness claims.
        lo = [b[0] for b in wcfg["boxes"]]
        hi = [b[1] for b in wcfg["boxes"]]
        for i in range(len(lo)):
            assert all(hi[i][a] > lo[i][a] for a in range(3)), \
                f"planted box {i} needs 3-D thickness"
        w.lo = np.concatenate([w.lo, np.asarray(lo, float)])
        w.hi = np.concatenate([w.hi, np.asarray(hi, float)])
        w.name += [f"planted_{i}" for i in range(len(lo))]

    if tgt and armed:                       # the SHOVELED-PLANE law
        site = next((s for s in sites if s["name"] == tgt), None)
        sx, sy = (float(v) for v in site["pos"])
        mz = w.ground_at(sx, sy) + 0.6      # Rollout's marker-center law
        for n, s in armed:
            plane = (w.ground_at(float(s["start"][0]), float(s["start"][1]))
                     + float(s.get("z_m", 2.0)))
            if plane < mz + SHOVE_MAST_M:
                raise ValueError(
                    f"fleet.{n} cannot shovel {tgt!r}: its sensor plane is "
                    f"z={plane:.2f} but the marker stands at z={mz:.2f} — a "
                    f"rover drives ON its sensor plane (agent.py: the mast "
                    f"never sinks to marker center), so this spawn buries "
                    f"the camera {mz + SHOVE_MAST_M - plane:.1f} m inside "
                    f"the ground on arrival: the push would happen with a "
                    f"BLIND shovel and 'the eye reopens' would be fiction. "
                    f"Move the spawn to ground that clears the marker by "
                    f">{SHOVE_MAST_M} m.")

    for s in wrecked:
        mx, my = (float(v) for v in s["pos"])
        m = (mx, my, w.ground_at(mx, my) + 0.6)      # Rollout's site law
        fp = s.get("wreck_footprint")
        if fp:
            x0, y0, x1, y1 = (float(v) for v in fp)
            if not (x0 <= mx <= x1 and y0 <= my <= y1):
                raise ValueError(
                    f"sites[{s['name']}].wreck_footprint {fp} does not "
                    f"contain the marker ({mx}, {my})")
            if not any(w.lo[i][0] <= mx <= w.hi[i][0]
                       and w.lo[i][1] <= my <= w.hi[i][1]
                       for i in range(len(w.lo))):
                raise ValueError(
                    f"sites[{s['name']}]: no world box overlaps the marker "
                    f"xy — 'buried' over open ground is a fiction")
        if s.get("rover_only_lock"):
            uav = fleet.get("uav")
            if not uav or "camera" not in uav:
                raise ValueError(
                    f"sites[{s['name']}].rover_only_lock: blindness is "
                    f"defined per camera — fleet.uav needs a camera block")
            cam = uav["camera"]
            zu = w.ground_at(float(uav["start"][0]),
                             float(uav["start"][1])) + 80.0
            blind, v = w.aerial_blind(m, cam, z=None, grid_m=WRECK_GRID_M)
            if not blind:
                raise ValueError(
                    f"sites[{s['name']}].rover_only_lock lies: a STRICT "
                    f"aerial sweep resolves the marker from "
                    f"{tuple(round(c, 1) for c in v)} — the air alone "
                    f"confirms, no push needed")
            blind, v = w.aerial_blind(m, cam, z=zu, grid_m=WRECK_GRID_M)
            if not blind:
                raise ValueError(
                    f"sites[{s['name']}].rover_only_lock lies on THIS "
                    f"scenario's hover plane z={zu:.1f}: resolved from "
                    f"{tuple(round(c, 1) for c in v)}")


def load_scenario(path: str) -> dict:
    """yaml text -> the scenario dict Rollout's docstring promises.
    Raises NotImplementedError (never silently ignores) for knobs whose
    law has no code yet — an honest error beats a fake run."""
    with open(path) as f:
        raw = yaml.safe_load(f)

    if raw.get("seed") is not None:
        raise NotImplementedError(
            "seed: only null is implemented — the sim is zero-RNG by law; "
            "a seed becomes lawful when there is randomness to order")

    authp = _authority.resolve(raw.get("authority"))
    bad = _authority.unimplemented(authp)
    if bad:
        raise NotImplementedError(
            f"authority policy {authp.name!r} seats {bad} on slots no "
            f"decision site runs — lawful owners per klass are "
            f"{_authority.ALLOWED_OWNERS} (grant tiers checked too); a "
            f"map slot whose owner has no brain is refused, never faked")

    # entry 14: the OBSERVABILITY knob rides the scenario dict into Rollout.
    # Unknown top-level keys die (the site-level law, promoted upward);
    # a truthy instrument is coerced to bool so a "true" yaml scalar can
    # never become a string that Rollout misreads.
    unknown = set(raw) - TOP_KEYS
    if unknown:
        raise NotImplementedError(
            f"unknown top-level key(s) {sorted(unknown)} (allowed: "
            f"{sorted(TOP_KEYS)}) — a knob the loader does not translate "
            f"is a typo pretending to be a law")
    instrument = bool(raw.get("instrument", False))

    conf = raw.get("confirm", {})
    if conf.get("need", "one") not in ("one", "two_agents"):
        raise NotImplementedError(
            f"confirm.need={conf.get('need')!r}: 'one' and 'two_agents' "
            "(entry 26, c2.rule3 + N distinct confirmers) are implemented; "
            "N>2 would need a stated law for what each extra witness "
            "adds — a knob without a law is a typo pretending to be one")
    if conf.get("law", "continuous") not in ("continuous", "cumulative"):
        raise ValueError(f"confirm.law must be continuous|cumulative, "
                         f"got {conf.get('law')!r}")

    world = dict(raw.get("world", {}))
    if world.get("bounds_m") is not None and list(world["bounds_m"]) != REAL_BOUNDS:
        raise ValueError(
            f"world.bounds_m {world['bounds_m']} != the real world_v1 grid "
            f"{REAL_BOUNDS} (X0=-500, CELL=5, N=201)")

    sites = [dict(s) for s in raw.get("sites", ())]
    for s in sites:
        unknown = set(s) - SITE_KEYS
        if unknown:
            raise NotImplementedError(
                f"sites[{s.get('name')}]: unknown key(s) {sorted(unknown)} "
                f"(allowed: {sorted(SITE_KEYS)}) — a knob the loader does "
                f"not translate is a typo pretending to be a law")
        if s.get("beacon"):
            raise NotImplementedError(
                f"sites[{s.get('name')}].beacon=true: site beacons are not "
                f"implemented — a site that announces itself would skip the "
                f"discovery law (HELLO fixes + own pixels)")
        if s.get("task_cap") is not None and not isinstance(s["task_cap"], str):
            raise ValueError(
                f"sites[{s.get('name')}].task_cap must be a capability NAME "
                f"(str, matched against the fleet's declared work by name), "
                f"got {s['task_cap']!r} — a non-str cap matches nothing and "
                f"silently un-tasks the site")

    fleet = {}
    for name, spec in raw["fleet"].items():
        spec = dict(spec)
        kind = spec.get("kind") or ("c2" if name == "c2" else
                                    "uav" if name == "uav" else "rover")
        if kind not in AGENT_KINDS:
            raise NotImplementedError(
                f"fleet.{name}.kind={kind!r} has no brain registered "
                f"(known: {sorted(AGENT_KINDS)}). hider.py/work.py land "
                f"with s5 — an unregistered kind must never fall through "
                f"to Scripted in a real mission")
        spec["kind"] = kind

        if kind == "c2":                      # uplink block carries the radio
            up = dict(spec.get("uplink", {}))
            rd = dict(spec.get("radio", {}))
            for k in ("r_m", "bitrate_bps", "latency_s", "hello_s"):
                if k in up:
                    rd[k] = up[k]            # uplink states the tier-1 link
            spec["radio"] = rd

        if kind in ("rover", "uav"):         # the 40 s law is scenario-level
            if "lock_secs" not in spec and "lock_secs" in conf:
                spec["lock_secs"] = conf["lock_secs"]
            if "lock_law" not in spec and "law" in conf:
                spec["lock_law"] = conf["law"]

        if kind == "rover" and "work" in spec:
            # energy derivation: wh over secs -> the watts the ledger bills.
            # 80 Wh over 40 s is EXACTLY 7200 W; the yaml states work in the
            # unit a human reasons in (a battery), physics gets the wattage.
            wblock = spec["work"]
            if not isinstance(wblock, dict):
                raise ValueError(
                    f"fleet.{name}.work must map action -> "
                    f"{{secs, wh[, lane_r_m]}}, got {wblock!r}")
            draw = dict(spec.get("draw_w", {}))
            granted = None
            for aname, act in wblock.items():
                secs, wh = float(act["secs"]), float(act["wh"])
                if secs <= 0 or wh <= 0:
                    raise ValueError(
                        f"fleet.{name}.work.{aname}: secs and wh must be > 0")
                draw[aname] = wh * 3600.0 / secs
                if "lane_r_m" in act:
                    lr = float(act["lane_r_m"])
                    if lr <= 0:
                        raise ValueError(
                            f"fleet.{name}.work.{aname}.lane_r_m must be > 0")
                    if granted is not None:
                        raise ValueError(
                            f"fleet.{name}.work: at most ONE action may state "
                            f"lane_r_m (the rover has one work lane)")
                    granted = {"kind": aname, "secs": secs, "lane_r_m": lr}
            spec["draw_w"] = draw
            if granted:                       # the lane knob ARMS the work
                spec["work_action"] = granted

        fleet[name] = spec

    c2spec = fleet.get("c2")
    if c2spec is not None and c2spec.get("target_site") is not None:
        known = {s["name"] for s in sites}
        if c2spec["target_site"] not in known:
            raise ValueError(
                f"fleet.c2.target_site={c2spec['target_site']!r} names no "
                f"site ({sorted(known)}) — an ORDER authorising work on a "
                f"site that does not exist is a lie, not a scenario")

    # entry 49 (DESIGN §12.17): agent grants — authority.py already
    # refused bad ISSUERS/ids/scopes/windows and demanded the issuer
    # HOLD the seat it delegates (parse-time, map-visible). What only
    # the loader can know: the grantee is a member of THIS fleet, its
    # kind has a brain that asks about grants at all (today Rover —
    # agent.py's rung; a grant no brain ever consults is the claim-
    # without-a-mechanism family, refused never faked), and every
    # granted site is a declared site (the scope of a bounded
    # delegation is checkable against the world it bounds, not
    # against the row that claims it).
    ag_grants = []
    for g in authp.agent_grants:
        gspec = fleet.get(g["agent"])
        if gspec is None:
            raise NotImplementedError(
                f"authority.agent_grants[{g['id']}]: grantee {g['agent']!r} "
                f"is not in the fleet ({sorted(fleet)}) — a delegation to a "
                f"ghost has no radio, no body and no decision row: it "
                f"cannot authorize or forbid anything")
        if gspec["kind"] != "rover":
            raise NotImplementedError(
                f"authority.agent_grants[{g['id']}]: grantee kind "
                f"{gspec['kind']!r} has no brain that consults an agent "
                f"grant (today only Rover grows the rung, agent.py "
                f"§12.17); a grant nobody asks about is an authority no "
                f"belt enforces — refused, never faked")
        snames = {s["name"] for s in sites}
        for sn in g["sites"]:
            if sn not in snames:
                raise ValueError(
                    f"authority.agent_grants[{g['id']}].sites: {sn!r} names "
                    f"no declared site ({sorted(snames)}) — a bounded scope "
                    f"over a site that does not exist is a lie, not a "
                    f"boundary")
        ag_grants.append(dict(g))

    # entry 26: TWO-AGENT VERIFICATION — confirm.need translates to the
    # c2 counting law AND arms relay_provenance on every uav: a relayed
    # confirm that never names its reporter would collide with the
    # relay's own confirm and silently under-count (the collision is
    # MEASURED in the uav gate; here the loader refuses to set a trap
    # the scenario author did not choose).
    if conf.get("need", "one") == "two_agents":
        if fleet.get("c2") is None:
            raise ValueError(
                "confirm.need=two_agents names no verifier: the fleet has "
                "no c2 to count confirmers (c2.py rule 3 needs an owner of "
                "confirm_accept)")
        fleet["c2"]["confirm_required"] = 2
        for nm, sp in fleet.items():
            if sp.get("kind") == "uav":
                sp["relay_provenance"] = True

    # entry 35 (DESIGN §12.9.13): the ENERGY-BEACON channel pairs its
    # two halves HERE, exactly as relay_provenance pairs with
    # confirm.need=two_agents: a scenario that declares hello_battery
    # puts remaining Wh on beacons (comms/rollout read the scen key),
    # and arms battery_watch on every uav so candidates may state the
    # last-heard level. A yaml that sets one half by hand gets the
    # OTHER half from the loader — the pair can never half-exist in a
    # replayed scenario.json (the refusal law in uav.py covers a
    # watch with no broadcast; this covers a broadcast with no watch
    # by simply arming the watch).
    hello_batt = bool(raw.get("hello_battery", False))
    if hello_batt:
        for nm, sp in fleet.items():
            if sp.get("kind") == "uav":
                sp["battery_watch"] = True

    _wreck_check(fleet, sites, world)

    scen = {
        "scenario": raw.get("scenario"),
        "variant": raw.get("variant", "base"),
        "mission_s": raw["mission_s"],
        "dt_s": raw["dt_s"],
        "world": world,
        "fleet": fleet,
        "sites": sites,
        "faults": list(raw.get("faults", ())),
        # Rollout ignores it, but the trace must carry the map that was in
        # force: check.py's AUTHORITY_OK gate scores against THIS, later
        # against whatever map a variant chose. authority_policy names the
        # POLICY that produced the map (scen is NOT in the rollout digest,
        # so naming it cannot move a single measured digest). Grants ride
        # along too: Rollout reads authority_grants for the time windows,
        # and check_determinism replays THIS dict, so a re-digest sees the
        # same windows the first run did.
        "authority": authp.map,
        "authority_policy": authp.name,
        "authority_grants": [list(g) for g in authp.grants],
        # entry 49 (DESIGN §12.17): named bounded delegations. The
        # flat "authority" map above is UNMOVED by them (additive
        # delegation) — the pair the grid cert proves (arm C == arm
        # B's map plus these records). Rollout feeds them to the
        # Policy (never to map_at/holds); check_determinism replays
        # THIS dict, so a replay's grants are the run's grants;
        # check.py re-scores every grant-basis decision row AND every
        # grant record (issuer seat, expiry, scope, capability/gauge
        # belts) FROM THE DUMP.
        "authority_agent_grants": ag_grants,
        # entry 14: the observability knob (see TOP_KEYS). Rollout reads
        # ONLY this to decide whether brains may record rule evaluations;
        # digest() never sees it, so the four pinned digests are frozen
        # no matter what the yaml says here.
        "instrument": instrument,
        # entry 35: the energy-beacon knob (comms.py module docstring;
        # comms/rollout read THIS). Unlike instrument it DOES move the
        # digests of the scenarios that set it — real bytes on the air
        # pay real airtime — and NO shipped scenario sets it.
        "hello_battery": hello_batt,
    }
    return scen


# ------------------------------------------------------------------ summary

def goal_met(ro: Rollout):
    """(agent_name, decision_t) of the mission_goal/goal_met latch, or
    (None, None)."""
    for d in ro.decisions:
        if d["klass"] == "mission_goal" and d["chosen"] == "goal_met":
            return d["agent"], d["t"]
    return None, None


def print_summary(ro: Rollout, outdir: str | None = None):
    gm_agent, gm_t = goal_met(ro)
    audit = ro.audit_decisions()
    print(f"digest      {ro.digest()}")
    print(f"mission     {ro.scen['scenario']} variant {ro.scen['variant']} "
          f"({ro.mission_s:g} s, dt {ro.dt:g})")
    print(f"goal_met    {'YES' if gm_t is not None else 'NO'}"
          + (f" accepted by {gm_agent} at t={gm_t:g}" if gm_t is not None else ""))
    print(f"audit       {'clean' if not audit else f'{len(audit)} VIOLATIONS'}"
          + (f"  {audit[:3]}" if audit else ""))
    klasses: dict[str, int] = {}
    for d in ro.decisions:
        klasses[d["klass"]] = klasses.get(d["klass"], 0) + 1
    print(f"decisions   {len(ro.decisions)}  "
          + "  ".join(f"{k}={v}" for k, v in sorted(klasses.items())))
    for n in sorted(ro.batteries):
        b = ro.batteries[n]
        print(f"energy      {n:8s} left {b.left:8.2f} / {b.capacity:.0f} Wh"
              f"  spent " + " ".join(f"{k}:{v:.2f}"
                                     for k, v in sorted(b.spent.items())))
    parts = [e for e in ro.net.ledger if e["ev"] == "partition"]
    downs = [e for e in ro.net.ledger if e["ev"] == "fault"
             and (e.get("kind") or "").startswith("node_down")]
    print(f"comms       {len(ro.net.ledger)} ledger rows, "
          f"{len(parts)} partition events, {len(downs)} node_down faults")
    print(f"world       {len(ro.world_edits)} world edits ledgered"
          + ("".join(f"  [{e['agent']} {e['kind']} {e['site']} "
                      f"t={e['t']:g}, {len(e['boxes'])} boxes]"
                      for e in ro.world_edits)))
    if outdir:
        print(f"out         {outdir}/  (6 .jsonl ledgers + scenario.json — "
              f"self-contained: `python3 -I src/check.py {outdir}` scores it)")


# --------------------------------------------------------------------- CLI

def run(scenario: str, variant: str | None, outdir: str | None) -> int:
    scen = load_scenario(scenario_path(scenario))
    if variant:
        scen["variant"] = variant
    stamp = time.strftime("%Y%m%d_%H%M%S")
    if outdir is None:
        outdir = os.path.join(ROOT, "out",
                              f"{scenario}_{scen['variant']}_{stamp}")
    ro = Rollout(scen).run()
    ro.dump(outdir)
    if ro.instrument:  # say so out loud: a 7th file landed next to the six
        print(f"notes       {len(ro.notes)} rule evaluations -> "
              f"{outdir}/notes.jsonl (NOT hashed: the six-ledger digest "
              f"is unchanged)")
    # the trace must be SELF-CONTAINED: check.py re-runs and re-scores
    # from this dir alone — no cli args, no hunting for the yaml.
    with open(os.path.join(outdir, "scenario.json"), "w") as f:
        json.dump({"source_path": scenario_path(scenario), "scen": scen},
                  f, sort_keys=True, indent=1)
    print_summary(ro, outdir)
    return 0 if not ro.audit_decisions() else 1


# ------------------------------------------------------------------- gate

def _check() -> int:
    """the loader gate loads the REAL s1 AND s2 yamls — not dict copies of
    them — runs the whole hierarchy on the REAL map (s2's buried wreck
    included), and demands the replay digests match, clean audits, the
    accepts, every mapping rule, and the s2 work law ONCE REMOVED."""
    ok: list[str] = []
    fail: list[str] = []

    def cond(msg, b):
        (ok if b else fail).append(msg)

    scen = load_scenario(scenario_path("s1_hier_control"))

    # mapping laws, on the REAL file:
    c2spec = scen["fleet"]["c2"]
    cond("c2 uplink radio merged (r 1500, 4800 bps, 0.5 s lat)",
         (c2spec["radio"]["r_m"], c2spec["radio"]["bitrate_bps"],
          c2spec["radio"]["latency_s"]) == (1500, 4800, 0.5))
    cond("c2 uplink.to kept for the brain", c2spec["uplink"]["to"] == "uav")
    cond("confirm block injected on uav+rovers (40 s continuous)",
         all(scen["fleet"][n].get("lock_secs") == 40
             and scen["fleet"][n].get("lock_law") == "continuous"
             for n in ("uav", "rover_a", "rover_b")))
    cond("uav hovers (move_mode: hover -> spawn z = ground+80)",
         scen["fleet"]["uav"].get("move_mode") == "hover")
    cond("uav fix window from yaml (max_fix_age_s 30)",
         scen["fleet"]["uav"].get("max_fix_age_s") == 30)
    cond("work blocks passed through inert",
         "work" in scen["fleet"]["rover_a"] and "work" in scen["fleet"]["rover_b"])
    cond("c2 carries the goal text", c2spec.get("goal") == "locate_and_confirm_crash")

    # honest refusals for knobs with no law yet (NotImplementedError) or
    # lies about the world (ValueError): mutate the RAW yaml, reload,
    # demand the loud error — never a silent half-run.
    def refuses2(label, yaml_mutate, base="s1_hier_control"):
        import tempfile
        with open(scenario_path(base)) as f:
            raw = yaml.safe_load(f)
        yaml_mutate(raw)
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
            yaml.safe_dump(raw, g)
            p = g.name
        try:
            load_scenario(p)
            cond(label, False)
        except (NotImplementedError, ValueError):
            cond(label, True)
        finally:
            os.unlink(p)

    refuses2("authority divergence (assignment: vote) -> NotImplementedError",
             lambda r: r["authority"].__setitem__("assignment", "vote"))
    refuses2("seed: 7 -> NotImplementedError", lambda r: r.__setitem__("seed", 7))
    refuses2("confirm.need: 'three' -> NotImplementedError (entry 26 "
             "implemented 'one' and 'two_agents'; more needs a stated "
             "law for what each extra witness adds)",
             lambda r: r["confirm"].__setitem__("need", "three"))

    # entry 26: the one refusal that BECAME a law. two_agents loads now,
    # and the loader TRANSLATES the research policy into the fleet knobs
    # the brains actually read — no scenario author can set need:two and
    # silently walk into the relay-name collision.
    import tempfile as _tv
    with open(scenario_path("s1_hier_control")) as f:
        _raw2 = yaml.safe_load(f)
    _raw2["confirm"]["need"] = "two_agents"
    with _tv.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
        yaml.safe_dump(_raw2, g)
        _p2 = g.name
    _s2 = load_scenario(_p2)
    os.unlink(_p2)
    cond("confirm.need: two_agents TRANSLATES (entry 26): c2.confirm_"
         "required=2 and every uav relay_provenance=True — the loader "
         "turns the verification policy into the fleet knobs c2.py rule "
         "3 and uav.py actually read (the un-provenanced collision is "
         "the stall the uav gate scores; the loader refuses to set it)",
         _s2["fleet"]["c2"].get("confirm_required") == 2
         and _s2["fleet"]["uav"].get("relay_provenance") is True)
    refuses2("site beacon: true -> NotImplementedError",
             lambda r: r["sites"][0].__setitem__("beacon", True))
    refuses2("unregistered kind (hider) -> NotImplementedError",
             lambda r: r["fleet"]["rover_a"].__setitem__("kind", "hider"))
    refuses2("site task_cap non-str (42) -> ValueError "
             "(a non-str cap matches nothing and silently un-tasks the "
             "site — the same typo-as-law refusal as every other knob)",
             lambda r: r["sites"][0].__setitem__("task_cap", 42))

    # capability tag passthrough (DESIGN §12.5 step 3, 2026-11-20):
    # task_cap names the capability a TASK must carry to work this
    # site. The loader CARRIES it (brains read it off ctx.sites and
    # match against the fleet's declared work via capability.registry)
    # and interprets NOTHING — and it is scenario data, so the digest
    # never sees it and s1/s2 replay untouched without one.
    import tempfile as _tf
    with open(scenario_path("s1_hier_control")) as f:
        _raw = yaml.safe_load(f)
    _raw["sites"][0]["task_cap"] = "push_debris"
    with _tf.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
        yaml.safe_dump(_raw, g)
        _p = g.name
    try:
        cond("sites[].task_cap (str) passes through the loader intact — "
             "a tagged s1 copy loads clean and keeps the tag for the "
             "brains; the loader never reads its meaning",
             load_scenario(_p)["sites"][0].get("task_cap") == "push_debris")
    except Exception:
        cond("sites[].task_cap (str) passes through the loader intact",
             False)
    finally:
        os.unlink(_p)

    # ENTRY 47 (DESIGN §12.15): the planted-boxes injection into
    # _wreck_check, tested BOTH ways on the real map's verified
    # box-free corner (world.py's own gate chooses it). The claim
    # under test is the scenario's: "no aerial vantage can ever
    # resolve this marker" — with the planted hangar it is true;
    # with the hangar removed it is a lie, and a loader that cannot
    # see the scenario's own occluders could never catch that.
    _fleet47 = {"uav": {"start": [-490.0, 490.0], "z_m": 80.0,
                        "camera": {"focal_mm": 8.0, "res_x": 1920,
                                   "apw_mm": 20.955, "min_px": 2.0,
                                   "marker_size_m": 1.2}}}
    _site47 = {"name": "hangar_site", "kind": "crash",
               "pos": [-490.0, 490.0], "task_cap": "survey",
               "wreck_footprint": [-515.0, 465.0, -465.0, 515.0],
               "rover_only_lock": True}
    _hangar = {"empty": True,
               "boxes": [[[-515.0, 465.0, 3.0], [-465.0, 515.0, 10.0]]]}
    try:
        _wreck_check(_fleet47, [dict(_site47)], _hangar)
        cond("_wreck_check HONEST planted case: hangar box over the "
             "marker -> rover_only_lock VERIFIED against the "
             "scenario's own occluders (entry 47's loader fix makes "
             "the blindness claim checkable on planted maps at all)",
             True)
    except Exception as e:
        cond(f"_wreck_check HONEST planted case must PASS (got {e!r})",
             False)
    try:
        _wreck_check(_fleet47, [dict(_site47)], {"empty": True,
                                                 "boxes": []})
        cond("hangar removed -> rover_only_lock must RAISE", False)
    except ValueError:
        cond("hangar removed -> rover_only_lock RAISES (open sky "
             "resolves it): the loader tests the claim against the "
             "world the mission actually runs on — an unverified "
             "'blind' marker is the phantom-config family in a "
             "physics costume", True)

    # the full mission, twice, on the real map and the real file:
    a = Rollout(scen).run()
    b = Rollout(load_scenario(scenario_path("s1_hier_control"))).run()
    cond("double-run digest identical (DETERMINISM over the real s1)",
         a.digest() == b.digest())
    cond("decision audit clean (every cite landed)",
         a.audit_decisions() == [])
    gm_ag, gm_t = goal_met(a)
    cond("goal_met accepted (the whole chain completed)",
         gm_t is not None and gm_ag == "c2")
    kl = {d["klass"] for d in a.decisions}
    cond("every decision klass of the chain present "
         "(mission_goal/assignment/local_distinction/confirm_accept)",
         {"mission_goal", "assignment", "local_distinction",
          "confirm_accept"} <= kl)
    ch = {d["chosen"] for d in a.decisions}
    has = lambda pre: any(c.startswith(pre) for c in ch)
    cond("the chain markers ran: order -> accept_order -> task -> "
         "confirmed -> accept",
         all(has(p) for p in ("order:", "accept_order:", "task:",
                              "confirmed:", "accept:")))
    # s1 geometry is the discovery law in yaml-land: rover_a sits 394 m
    # off the uav's start and 426 m from its park over the site — always
    # beyond the min(450,250) m link, so its HELLO is NEVER heard and it
    # can never lawfully be tasked; rover_b (194 m) is heard and tasked.
    tasks = [e for e in a.net.ledger if e["ev"] == "send"
             and e["kind"] == "TASK"]
    cond("rover_a never heard, never tasked (discovery law, yaml land)",
         not [e for e in tasks if e["to"] == "rover_a"])
    cond("rover_b heard (194 m) and tasked",
         bool([e for e in tasks if e["to"] == "rover_b"]))

    # ---- s2: the WORK law in yaml-land, on the real buried wreck ----
    s2 = load_scenario(scenario_path("s2_confirm40"))
    rb = s2["fleet"]["rover_b"]
    cond("s2 loads: the wreck asserts passed at load time (buried pile + "
         "STRICT and exact-plane aerial blindness on the real map)",
         bool([s for s in s2["sites"] if s.get("rover_only_lock")]))
    cond("work draw DERIVED from the yaml units: 80 Wh / 40 s -> 7200 W "
         "exactly (energy ledger can never contradict the yaml)",
         rb["draw_w"].get("push_debris") == 7200.0)
    cond("the lane_r_m knob ARMS spec work_action",
         rb.get("work_action") == {"kind": "push_debris", "secs": 40.0,
                                   "lane_r_m": 12.0})
    cond("rover_a's lane-less work block stays inert BY LAW (draw derived, "
         "no work_action — s1's work block proves the knob is what arms it)",
         "work_action" not in s2["fleet"]["rover_a"]
         and s2["fleet"]["rover_a"]["draw_w"].get("push_debris") == 7200.0)
    cond("c2 names target_site and the loader accepted the named site",
         s2["fleet"]["c2"].get("target_site") == "crash_w")

    y1 = Rollout(s2).run()
    y2 = Rollout(load_scenario(scenario_path("s2_confirm40"))).run()
    cond("double-run digest identical (DETERMINISM over the real wreck)",
         y1.digest() == y2.digest())
    cond("s2 decision audit clean", y1.audit_decisions() == [])
    gm2_ag, gm2_t = goal_met(y1)
    cond("s2 goal_met YES — accepted by c2 on radio evidence",
         gm2_t is not None and gm2_ag == "c2")
    cond("the work_start decision CITES the radio msg that authorised it",
         any(d for d in y1.decisions if d["chosen"].startswith("work_start:")
             and d.get("enabled_by")))
    cond("world edits ledgered: rover_b pushed crash_w (kind push_debris)",
         any(e["agent"] == "rover_b" and e["site"] == "crash_w"
             and e["kind"] == "push_debris" for e in y1.world_edits))
    t_ed = y1.world_edits[0]["t"]
    saw_t = {r["agent"]: r["t"] for r in y1.decisions
             if r["chosen"].startswith("saw:")}
    con_t = {r["agent"]: r["t"] for r in y1.decisions
             if r["chosen"].startswith("confirmed:")}
    cond("the shove opened BOTH eyes on the real map (no buried-shovel "
         "fiction): rover_b polls at the push instant, the uav at its "
         "next 2 s poll — the edit lands between its polls, honestly",
         set(saw_t) == {"rover_b", "uav"} and saw_t["rover_b"] == t_ed
         and t_ed < saw_t["uav"] <= t_ed + s2["fleet"]["uav"]["tempo_s"])
    cond("both eyes hold their OWN 40 s lock: each confirms exactly 40 s "
         "after its own saw (the confirm law credited twice, per tempo)",
         set(con_t) == {"rover_b", "uav"}
         and all(con_t[a] == saw_t[a] + 40.0 for a in con_t))

    # counterfactual on the REAL file: delete rover_b's work block. No
    # work_action, no push, the wreck never opens, NOTHING confirms,
    # the mission honestly ends unmet — s2's goal_met is not a given.
    import tempfile
    with open(scenario_path("s2_confirm40")) as f:
        raw2 = yaml.safe_load(f)
    del raw2["fleet"]["rover_b"]["work"]
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
        yaml.safe_dump(raw2, g)
        p2 = g.name
    try:
        n2 = Rollout(load_scenario(p2)).run()
        cond("NO work block -> no world edits -> goal_met NO: the confirm "
             "rides the shovel, and the loader proves it on the real map",
             n2.world_edits == [] and goal_met(n2)[1] is None
             and not [d for d in n2.decisions
                      if d["chosen"].startswith("confirmed:")])
    finally:
        os.unlink(p2)

    refuses2("unknown site key -> loud refusal",
             lambda r: r["sites"][0].__setitem__("buried", True))
    refuses2("c2 target_site naming a nonexistent site -> loud refusal",
             lambda r: r["fleet"]["c2"].__setitem__("target_site", "crash_q"),
             base="s2_confirm40")
    refuses2("wreck_footprint that does not hold the marker -> loud refusal",
             lambda r: r["sites"][0].__setitem__(
                 "wreck_footprint", [400.0, 400.0, 460.0, 460.0]),
             base="s2_confirm40")
    refuses2("a shovel spawn whose sensor plane buries it under the marker "
             "-> loud refusal (s2's FIRST layout, -76.24/256.96: plane 19.6 "
             "vs marker 32.4 — the test caught the buried-camera fiction)",
             lambda r: r["fleet"]["rover_b"].__setitem__(
                 "start", [-76.24, 256.96]),
             base="s2_confirm40")

    # ---- authority.py integration (DESIGN §12.5 step 1, 2026-11-20):
    # the map became DATA. The flat form s1/s2 shipped still resolves
    # (named "yaml"); policy: delegated is the SAME map under an arm
    # NAME — and the arm identity DESIGN §12.2 claims is PINNED HERE,
    # on the real yaml: s2 re-run under delegated redigests
    # BYTE-IDENTICAL. arms differ by policy data, not by physics.
    cond("the flat six-key yaml form still resolves, named 'yaml', to a "
         "map byte-identical to authority.CONTROL (s1/s2 yaml untouched, "
         "trace format unchanged)",
         s2["authority"] == _authority.CONTROL
         and s2["authority_policy"] == "yaml")
    with open(scenario_path("s2_confirm40")) as f:
        rawd = yaml.safe_load(f)
    rawd["authority"] = {"policy": "delegated"}
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
        yaml.safe_dump(rawd, g)
        pd = g.name
    try:
        s2d = load_scenario(pd)
        cond("policy: delegated VALIDATES AND RUNS — s2 under the named "
             "arm redigests BYTE-IDENTICAL to base (delegated IS the "
             "shipped map: the arms are configs over ONE sim, DESIGN "
             "§12.2, proven on the real wreck)",
             s2d["authority_policy"] == "delegated"
             and Rollout(s2d).run().digest() == y1.digest())
    finally:
        os.unlink(pd)
    refuses2("authority work_action: agent — a TIER that exists but owns "
             "no decision site for that slot (ALLOWED_OWNERS: c2|uav) -> "
             "NotImplementedError from the loader's unimplemented() check",
             lambda r: r.__setitem__("authority", {
                 **_authority.CONTROL, "work_action": "agent"}))

    # ---- entry 49 (DESIGN §12.17): agent grants on the REAL s2 stage.
    # THE PAIR PROOF the grid cert leans on: the delegated map and the
    # delegated map PLUS a named delegation resolve to a BYTE-IDENTICAL
    # six-key "authority" (delegation is additive, the seat does not
    # move) — and the LEDGER still shows a grant-basis row, so the
    # distinction "same map, different authority" is measurable, not
    # rhetorical. And the loader half of the laws: grantee is a real
    # rover brain, sites are declared.
    with open(scenario_path("s2_confirm40")) as f:
        rawg = yaml.safe_load(f)
    rawg["authority"] = {"policy": "delegated", "agent_grants": [
        {"id": "clear_w", "agent": "rover_a", "issuer": "uav",
         "klass": "work_action", "sites": ["crash_w"],
         "window_s": [0.0, 400.0]}]}
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
        yaml.safe_dump(rawg, g)
        pg = g.name
    try:
        s2g = load_scenario(pg)
        zg = Rollout(s2g).run()
        cond("agent_grants LOAD and RUN: the resolved flat map is BYTE-"
             "IDENTICAL to plain policy: delegated (the seat did NOT "
             "move — the cert pair: arm C == arm B's map plus records), "
             "the records ride the dump verbatim, the run audits clean, "
             "and the LEDGER carries self_task:crash_w:delegated (basis "
             "grant) — a hand acting under cited authority on a map "
             "byte-identical to the one where it could not: the "
             "enforceable distinction this entry exists for, measured",
             s2g["authority"] == _authority.CONTROL
             and s2g["authority_policy"] == "delegated"
             and len(s2g["authority_agent_grants"]) == 1
             and s2g["authority_agent_grants"][0]["id"] == "clear_w"
             and any(d["chosen"] == "self_task:crash_w:delegated"
                     and d["basis"] == "grant"
                     for d in zg.decisions)
             and zg.audit_decisions() == [])
        cond("the SAME flat map digests DIFFERENTLY with a grant and "
             "without one (s2's plain-delegated twin is already pinned "
             "byte-identical to base above, four items up) — authority "
             "here is the RECORDS the belts consult, not the six keys; "
             "and s2+grant re-runs digest-stable (zero-RNG law holds "
             "under the new rung)",
             zg.digest() != y1.digest()
             and Rollout(load_scenario(pg)).run().digest() == zg.digest())
    finally:
        os.unlink(pg)
    refuses2("agent grant ISSUED BY A ROVER -> NotImplementedError (an "
             "agent never signs its own authority — structural: the "
             "issuer field is a tier name)",
             lambda r: r.__setitem__("authority", {
                 "policy": "delegated", "agent_grants": [
                     {"id": "self1", "agent": "rover_a",
                      "issuer": "rover_a", "klass": "work_action",
                      "sites": ["crash_w"], "window_s": [0.0, 10.0]}]}),
             base="s2_confirm40")
    refuses2("agent grant ISSUED BY C2 under the delegated map -> "
             "ValueError (c2 does not hold work_action there — a grant "
             "cannot exceed the granting superior's own permissions, "
             "read from the map at parse time)",
             lambda r: r.__setitem__("authority", {
                 "policy": "delegated", "agent_grants": [
                     {"id": "up", "agent": "rover_a", "issuer": "c2",
                      "klass": "work_action", "sites": ["crash_w"],
                      "window_s": [0.0, 10.0]}]}),
             base="s2_confirm40")
    refuses2("agent grant to a grantee NOT IN THE FLEET -> "
             "NotImplementedError (a delegation to a ghost has no body, "
             "no radio and no decision row — the loader knows the fleet; "
             "authority.py alone cannot)",
             lambda r: r.__setitem__("authority", {
                 "policy": "delegated", "agent_grants": [
                     {"id": "ghost", "agent": "rover_z", "issuer": "uav",
                      "klass": "work_action", "sites": ["crash_w"],
                      "window_s": [0.0, 10.0]}]}),
             base="s2_confirm40")
    refuses2("agent grant to the UAV (a brain that never asks about "
             "grants) -> NotImplementedError (a grant no decision site "
             "consults is an authority no belt enforces — the claim- "
             "without-a-mechanism refusal family)",
             lambda r: r.__setitem__("authority", {
                 "policy": "delegated", "agent_grants": [
                     {"id": "nuav", "agent": "uav", "issuer": "uav",
                      "klass": "work_action", "sites": ["crash_w"],
                      "window_s": [0.0, 10.0]}]}),
             base="s2_confirm40")
    refuses2("agent grant whose sites name a NONEXISTENT site -> "
             "ValueError (a bounded scope over a site that does not "
             "exist is a lie, not a boundary)",
             lambda r: r.__setitem__("authority", {
                 "policy": "delegated", "agent_grants": [
                     {"id": "wide", "agent": "rover_a", "issuer": "uav",
                      "klass": "work_action", "sites": ["crash_zz"],
                      "window_s": [0.0, 10.0]}]}),
             base="s2_confirm40")
    refuses2("agent grant of the NON-delegable class mission_goal -> "
             "ValueError (goals and eyes are never granted, at any "
             "hand, by any tier — the bound that keeps a grant from "
             "becoming unrestricted mission control)",
             lambda r: r.__setitem__("authority", {
                 "policy": "delegated", "agent_grants": [
                     {"id": "goal", "agent": "rover_a", "issuer": "c2",
                      "klass": "mission_goal", "sites": ["crash_w"],
                      "window_s": [0.0, 10.0]}]}),
             base="s2_confirm40")

    # step 2 (2026-11-20): centralized NO LONGER REFUSES at the door —
    # it loads and RUNS on the real s2 stage, and the run says what
    # centralization costs on THIS geometry: assignment+work_action
    # move to C2, the UAV dispatcher leg goes OFF, C2's rule-4 direct
    # tasking needs a c2->rover link the min(r_m) law forbids at the
    # shipped 250 m rover radios, no fallback is invented, the mission
    # honest-STALLS. the directive's own words: do not fake centralized
    # behavior — score the stall.
    with open(scenario_path("s2_confirm40")) as f:
        rawc = yaml.safe_load(f)
    rawc["authority"] = {"policy": "centralized"}
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
        yaml.safe_dump(rawc, g)
        pc = g.name
    try:
        s2c = load_scenario(pc)
        zc = Rollout(s2c).run()
        cond("policy: centralized LOADS AND RUNS on the real s2 stage: "
             "zero TASK rows (the UAV dispatcher leg is OFF under this "
             "map), C2 cannot lawfully HELLO the 250 m rovers so rule 4 "
             "never fires, and the mission STALLS HONESTLY — goal_met "
             "None, digest differs from the control arm, audit clean, "
             "arm byte-reproducible. centralizing a commander that "
             "cannot reach the hands is MEASURED, not refused",
             s2c["authority_policy"] == "centralized"
             and not [e for e in zc.net.ledger if e["ev"] == "send"
                      and e["kind"] == "TASK"]
             and not [d for d in zc.decisions if d["agent"] == "uav"
                      and d["chosen"].startswith("task:")]
             and not zc.world_edits and goal_met(zc) == (None, None)
             and zc.digest() != y1.digest()
             and zc.audit_decisions() == []
             and Rollout(load_scenario(pc)).run().digest() == zc.digest())
    finally:
        os.unlink(pc)

    # entry 14: the OBSERVABILITY contract, loaded off the REAL yaml file.
    # The knob must be a loader citizen (unknown top-level keys die the
    # way unknown site keys always have) and it must be HARMLESS: the
    # same scenario re-digests byte-identical with it on, because notes
    # are recorded data, never a law the control path reads.
    refuses2("unknown top-level key (instrumentt: true) -> NotImplementedError "
             "(TOP level is validated the way site level always was)",
             lambda r: r.__setitem__("instrumentt", True))
    with open(scenario_path("s1_hier_control")) as f:
        rawi = yaml.safe_load(f)
    rawi["instrument"] = True
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
        yaml.safe_dump(rawi, g)
        pi = g.name
    try:
        si = load_scenario(pi)
        ri = Rollout(si).run()
        r0 = Rollout(load_scenario(scenario_path("s1_hier_control"))).run()
        cond("instrument: true on the REAL s1 yaml loads (coerced to bool), "
             "reaches Rollout, and the DIGEST DOES NOT MOVE: instrumented "
             "s1 == plain s1 digest exactly, audit clean — and the notes "
             "ledger is NON-EMPTY on the real mission (the rule "
             "evaluations were really recorded, not a stub knob). "
             "Instrumentation observes, it never acts.",
             si.get("instrument") is True and ri.instrument is True
             and ri.digest() == r0.digest()
             and ri.audit_decisions() == []
             and len(ri.notes) > 0)
    finally:
        os.unlink(pi)

    if fail:
        print("RUN_MISSION_CHECK_FAILED")
        for m in fail:
            print("  FAIL", m)
        return 1
    print(f"RUN_MISSION_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="run a scenario from scenarios/*.yaml (CPU-only)")
    ap.add_argument("--scenario", help="scenario name, e.g. s1_hier_control "
                                       "(no args = run the self-check gate)")
    ap.add_argument("--variant", help="override the yaml 'variant:' label")
    ap.add_argument("--out", help="output dir (default out/<name>_<variant>_<stamp>/)")
    a = ap.parse_args()
    if a.scenario is None:
        sys.exit(_check())
    sys.exit(run(a.scenario, a.variant, a.out))
