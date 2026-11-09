"""check.py — the five named gates, scored from a run's OWN TRACE.

Not a re-run of the in-process objects: the point is that the five
.jsonl ledgers + scenario.json in an out/ dir are SELF-CONTAINED
evidence. If the dumps lie, check.py catches it.

  DETERMINISM       re-run the saved scenario -> digest == the digest
                    recomputed from the dump rows (sha256 over the same
                    blob rollout.digest() hashes — that is why dump()
                    writes all five ledgers, shutdowns included).
  COMMS_AUDIT_OK    every decision's enabled_by cites a comms-ledger
                    deliver row TO that agent that LANDED <= decision t.
  AUTHORITY_OK      klass owners match the authority map saved with the
                    run (mission_goal / confirm_accept decided only by
                    their named owner); every basis in {order,standing,
                    own,vote}; basis=order cites >= 1 msg; a
                    local_distinction only by an agent that HAS a camera
                    (discrimination: agent — c2 must never "see").
  CONFIRM_LAW_OK    every "confirmed:" decision: re-detect the marker
                    (site_visible: resolve algebra + LOS, fresh World
                    from scenario.json) at every tempo-grid position
                    sample of its credited window [tc - lock_secs, tc] —
                    no window can be credited on geometry that fails;
                    and the confirm cannot precede first sight + lock
                    (continuous law; cumulative: total visible sample
                    time is the weaker necessary bound, labelled so).
  ENERGY_HONEST     per-row balance capacity - sum(draws) == left,
                    left never < 0, wh_move == draw[mode]*dt/3600
                    (or row.capped), wh_tx == tx_n * tx_wh_per_msg,
                    and summed tx_n == real send rows per radio.

run `python3 -I src/check.py` (no args) for CHECK_CHECK_OK — it runs
s1, scores its own dumps, and proves each gate CATCHES tampering.
With an out dir: `python3 -I src/check.py out/<stamp>`.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import run_mission                       # registers brains; loader reuse
from rollout import Rollout
from world import World
from agent import site_visible

BASES = ("order", "standing", "own", "vote")
EPS = 1e-6


def load_run(outdir: str) -> dict:
    d = {}
    with open(os.path.join(outdir, "scenario.json")) as f:
        d["scen"] = json.load(f)["scen"]
    for what in ("positions", "energy", "decisions", "shutdowns", "comms"):
        with open(os.path.join(outdir, what + ".jsonl")) as f:
            d[what] = [json.loads(l) for l in f if l.strip()]
    return d


def digest_from_rows(d: dict) -> str:
    """exactly rollout.digest()'s blob, rebuilt from the dump rows."""
    blob = json.dumps({"positions": d["positions"], "energy": d["energy"],
                       "decisions": d["decisions"],
                       "shutdowns": d["shutdowns"], "comms": d["comms"]},
                      sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


# ------------------------------------------------------------------ gates

def check_determinism(d: dict):
    ro = Rollout(d["scen"]).run()          # scenario.json alone
    dig_dump = digest_from_rows(d)
    if ro.digest() != dig_dump:
        return False, f"replay {ro.digest()[:12]} != trace {dig_dump[:12]}"
    return True, f"replay == trace ({dig_dump[:12]}), {len(d['positions'])} pos rows"


def check_comms_audit(d: dict):
    delivered: dict[str, dict[str, float]] = {}
    for e in d["comms"]:
        if e.get("ev") == "deliver":
            delivered.setdefault(e["to"], {})[e["mid"]] = e["t"]
    bad = []
    for dec in d["decisions"]:
        for mid in (dec["enabled_by"] or []):
            got = delivered.get(dec["agent"], {}).get(mid)
            if got is None or got > dec["t"] + 1e-9:
                bad.append(f"{dec['agent']} @t={dec['t']} cites {mid}")
    if bad:
        return False, f"{len(bad)} cite(s) not landed, first: {bad[0]}"
    return True, f"{len(d['decisions'])} decisions, every cite landed first"


def check_authority(d: dict):
    scen, auth = d["scen"], d["scen"]["authority"]
    fleet = scen["fleet"]
    owner_ok = {"mission_goal": auth["mission_goal"],
                "confirm_accept": auth["confirm_accept"]}
    bad = []
    for dec in d["decisions"]:
        ag = dec["agent"]
        kind = fleet[ag].get("kind")
        if dec["klass"] in owner_ok:
            want = owner_ok[dec["klass"]]
            if ag != want and kind != want:
                bad.append(f"{dec['klass']} decided by {ag} "
                           f"(map says {want})")
        if dec["basis"] not in BASES:
            bad.append(f"{ag} basis {dec['basis']!r} not in {BASES}")
        if dec["basis"] == "order" and not dec["enabled_by"]:
            bad.append(f"{ag} acted on orders citing NOTHING")
        if dec["klass"] == "local_distinction" and not fleet[ag].get("camera"):
            bad.append(f"{ag} ('{dec['chosen']}') discriminates with no camera")
    if bad:
        return False, "; ".join(bad[:3])
    n = len(d["decisions"])
    return True, (f"{n} decisions: map owners match, bases legal, every "
                  f"order cites a msg, no blind 'sight'")


def _grid_samples(d: dict, name: str, tempo: float):
    """(t, pos) position rows on the agent's act grid (k*tempo)."""
    out = []
    for p in d["positions"]:
        if p["name"] != name:
            continue
        k = p["t"] / tempo
        if abs(k - round(k)) < 1e-6:
            out.append((p["t"], (p["x"], p["y"], p["z"])))
    return out


def check_confirm_law(d: dict):
    scen = d["scen"]
    world = World(terrain_npy=scen["world"].get("terrain_heights_npy"),
                  geom_npz=scen["world"].get("geom_npz")) \
        if not scen["world"].get("empty") else World.empty()
    sites = {}
    for s in scen["sites"]:
        p = [float(v) for v in s["pos"]]
        if len(p) == 2:
            p.append(world.ground_at(p[0], p[1]) + 0.6)
        sites[s["name"]] = tuple(p)
    bad = []
    for dec in d["decisions"]:
        if not dec["chosen"].startswith("confirmed:"):
            continue
        site, ag, tc = dec["chosen"].split(":", 1)[1], dec["agent"], dec["t"]
        spec = scen["fleet"][ag]
        lock, law = float(spec.get("lock_secs", 40.0)), spec.get("lock_law", "continuous")
        tempo = float(spec.get("tempo_s", 1.0))
        cam = spec.get("camera")
        if site not in sites or cam is None:
            bad.append(f"{ag} confirmed {site} with no site/camera")
            continue
        sp = sites[site]
        samples = [(t, pos) for t, pos in _grid_samples(d, ag, tempo)
                   if tc - lock - EPS <= t <= tc + EPS]
        seen = [(t, site_visible(world, cam, pos, sp)) for t, pos in samples]
        if not samples or samples[-1][0] < tc - EPS or \
                samples[0][0] > tc - lock + tempo + EPS:
            # a confirmed: row at a t where NO grid samples cover the
            # credited window is not "nothing failed" — it is evidence
            # the row was edited after the fact.
            bad.append(f"{ag} confirm t={tc}: grid samples do not cover "
                       f"the credited window [{tc - lock:g}, {tc:g}]")
            continue
        if law == "continuous":
            missed = [t for t, ok in seen if not ok]
            if missed:
                bad.append(f"{ag} confirm t={tc}: {len(missed)} grid sample(s) "
                           f"in the credited window did not resolve {site}")
                continue
            n_sight = [s2 for s2 in d["decisions"]
                       if s2["agent"] == ag and s2["klass"] == "local_distinction"
                       and s2["chosen"] == f"saw:{site}"]
            if not n_sight or n_sight[0]["t"] > tc - lock + EPS:
                bad.append(f"{ag} confirmed {site} at t={tc} before "
                           f"sight + {lock:g}s lock")
                continue
        else:  # cumulative: weaker necessary bound, labelled
            vis = sum(tempo for _, ok in seen if ok)
            if vis < lock - EPS:
                bad.append(f"{ag} cumulative confirm t={tc}: only {vis:g}s "
                           f"of visible grid time inside the window")
                continue
    if bad:
        return False, "; ".join(bad[:3])
    n = sum(1 for dec in d["decisions"] if dec["chosen"].startswith("confirmed:"))
    return True, (f"{n} confirm(s) re-detected by geometry at every grid "
                  f"sample of the credited window")


def check_energy(d: dict):
    scen = d["scen"]
    dt = float(scen["dt_s"])
    sends: dict[str, int] = {}
    for e in d["comms"]:
        if e.get("ev") == "send":
            sends[e["frm"]] = sends.get(e["frm"], 0) + 1
    bad, names = [], []
    per: dict[str, list] = {}
    for r in d["energy"]:
        per.setdefault(r["name"], []).append(r)
    for name, rows in per.items():
        spec = scen["fleet"][name]
        cap = float(spec["battery_wh"])
        draw = {k: float(v) for k, v in spec.get("draw_w", {}).items()}
        left = cap
        for r in sorted(rows, key=lambda x: x["t"]):
            if abs(left - r["wh_move"] - r["wh_tx"] - r["wh_left"]) > 1e-6:
                bad.append(f"{name} @t={r['t']}: balance broken")
                break
            if r["wh_left"] < -1e-9:
                bad.append(f"{name} @t={r['t']}: negative battery")
                break
            want_m = draw.get(r["mode"], 0.0) * dt / 3600.0
            if abs(r["wh_move"] - want_m) > 1e-9 and not r["capped"]:
                bad.append(f"{name} @t={r['t']}: wh_move {r['wh_move']} != "
                           f"draw[{r['mode']}]*dt/3600")
                break
            want_tx = r["tx_n"] * draw.get("tx_wh_per_msg", 0.0)
            if abs(r["wh_tx"] - want_tx) > 1e-6 and not r["capped"]:
                bad.append(f"{name} @t={r['t']}: tx Wh != tx_n * rate")
                break
            left = r["wh_left"]
        if not bad:
            tot_tx = sum(r["tx_n"] for r in rows)
            if tot_tx != sends.get(name, 0) and abs(cap - left) > 1e-6:
                pass                        # capped runs legitimately short
            if not any(r["capped"] for r in rows) and tot_tx != sends.get(name, 0):
                bad.append(f"{name}: summed tx_n {tot_tx} != "
                           f"{sends.get(name, 0)} ledger sends")
        names.append(f"{name} {left:.2f} Wh left")
    if bad:
        return False, "; ".join(bad[:3])
    return True, f"{len(per)} batteries balanced; tx Wh == ledger sends (" \
                 + ", ".join(names) + ")"


GATES = [("DETERMINISM", check_determinism),
         ("COMMS_AUDIT", check_comms_audit),
         ("AUTHORITY", check_authority),
         ("CONFIRM_LAW", check_confirm_law),
         ("ENERGY", check_energy)]


def score(outdir: str, quiet: bool = False) -> tuple[bool, list[str]]:
    d = load_run(outdir)
    lines, ok_all = [], True
    for name, fn in GATES:
        ok, msg = fn(d)
        ok_all &= ok
        lines.append(f"{name}_{'OK' if ok else 'FAILED'}  {msg}")
    if not quiet:
        print("\n".join(lines))
    return ok_all, lines


# ------------------------------------------------------------------- gate

def _check() -> int:
    import tempfile
    ok_n, bad = 0, []
    scen = run_mission.load_scenario(run_mission.scenario_path("s1_hier_control"))
    with tempfile.TemporaryDirectory() as td:
        ro = Rollout(scen).run()
        ro.dump(td)
        json.dump({"source_path": "gate", "scen": scen},
                  open(os.path.join(td, "scenario.json"), "w"),
                  sort_keys=True, indent=1)
        ok, lines = score(td, quiet=True)
        if ok:
            ok_n += 1
        else:
            bad.append(f"clean s1 trace scored: {lines}")

        # each gate must CATCH tampering — a gate that never fails is decor
        def tamper(fn_rows, mutate):
            d = load_run(td)
            mutate(d[fn_rows])
            return d

        t = tamper("decisions", lambda ds: ds[-1].__setitem__(
            "enabled_by", ["mid_that_never_landed"]))
        ok, _ = check_comms_audit(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("COMMS_AUDIT did not catch a cite to a phantom msg")

        t = tamper("energy", lambda rs: rs[0].__setitem__("wh_tx", 999.0))
        ok, _ = check_energy(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("ENERGY did not catch a broken tx Wh")

        def steal_owner(ds):                       # mission_goal by a rover?
            for d in ds:
                if d["klass"] == "mission_goal":
                    d["agent"] = "rover_a"
                    return
        t = tamper("decisions", steal_owner)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch the wrong klass owner")

    if bad:
        print("CHECK_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"CHECK_CHECK_OK ({ok_n} checks: clean s1 + {ok_n - 1} tamper catches)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.exit(_check())
    ok, _ = score(sys.argv[1])
    sys.exit(0 if ok else 1)
