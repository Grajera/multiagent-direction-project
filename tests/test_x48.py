"""entry 48 — authority-under-comms-failure laws (DESIGN §12.16).

The brief's demand, made permanent: THE SIMULATOR ENFORCES AUTHORITY
INDEPENDENTLY OF POLICY OUTPUTS. This file pins:

1. the x48 FAMILY law (reuses tools/e48_cert.check_family — the same
   guard the grid cert runs): every member vs the x47_c parent leaves
   ONLY the declared arm+condition knobs, and the parsed shapes
   (exact authority dict, roe/grace/revoke per arm, DARK seams,
   INVARIANT two_agents confirm) hold on the on-disk yamls;
2. the GRANT-WINDOW replay: arms D/D2's adaptive policy maps seat
   assignment/work_action to the uav INSIDE the declared window and
   to c2 OUTSIDE it, at any comms condition — the window is a
   scenario constant, comms can never open it;
3. the ANCHOR (unconditional): x48_e_B differs from x47_c by the
   variant string ONLY, and running BOTH yamls in-process produces
   BYTE-IDENTICAL digests — the entry-47 x47_c row IS entry-48's
   B-at-e cell (the grid cert only checks this when the old out/ dir
   exists; a fresh clone runs this every time);
4. the TAMPER laws — the enforcement claim as a pytest, both
   directions: the clean x48_e_A0 dump passes check.check_authority,
   and a RELABELED task seat (uav deciding assignment on a
   centralized map), a FORGED revoke row (no revoke_on_unseat knob),
   and a work row with basis own each FAIL the gate. The simulator
   said no; a trace claiming otherwise is refused, in tests.
"""
import copy
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import check                      # noqa: E402
import run_mission                # noqa: E402
import authority                  # noqa: E402
import e48_cert                   # noqa: E402
import yaml                       # noqa: E402


def test_family_law_on_disk():
    fails = []
    e48_cert.check_family(fails)
    assert not fails, fails


def test_grant_window_replay_is_comms_blind():
    d = yaml.safe_load((ROOT / "scenarios" / "x48_e_D.yaml").read_text())
    pol = authority.resolve(d["authority"])
    assert pol.map_at(104.0)["assignment"] == "uav"
    assert pol.map_at(104.9)["assignment"] == "uav"
    assert pol.map_at(105.0)["assignment"] == "c2"   # half-open window
    assert pol.map_at(106.0)["work_action"] == "c2"
    assert pol.holds("uav", "uav", "assignment", 104.0)
    assert not pol.holds("uav", "uav", "assignment", 105.0)
    assert pol.holds("c2", "c2", "assignment", 105.0)
    # the window is a scenario constant: a comms condition change
    # (l/n twins) replays IDENTICALLY — comms never opens a grant:
    for other in ("x48_l_D", "x48_n_D"):
        d2 = yaml.safe_load((ROOT / "scenarios" / f"{other}.yaml"
                             ).read_text())
        p2 = authority.resolve(d2["authority"])
        assert p2.map_at(104.0) == pol.map_at(104.0)
        assert p2.map_at(106.0) == pol.map_at(106.0)
    a = authority.resolve({"policy": "centralized"})
    assert a.map_at(0.0)["assignment"] == "c2"
    assert a.map_at(1e9)["work_action"] == "c2"
    ctrl = authority.resolve(e48_cert.AUTH_PARENT)
    assert ctrl.map_at(50.0)["assignment"] == "uav"


def _run(tmp_path, name):
    scen = run_mission.load_scenario(run_mission.scenario_path(name))
    out = tmp_path / name
    check._run_to(scen, str(out))
    return str(out)


def test_anchor_digest_e_B_equals_x47_c(tmp_path):
    a = _run(tmp_path, "x47_c")
    b = _run(tmp_path, "x48_e_B")
    da = check.digest_from_rows(check.load_run(a))
    db = check.digest_from_rows(check.load_run(b))
    assert da == db, (da, db)


def test_authority_enforced_not_described(tmp_path):
    d0 = check.load_run(_run(tmp_path, "x48_e_A0"))
    ok, msg = check.check_authority(d0)
    assert ok, msg                       # the clean dump passes

    # (a) relabel c2's direct task as a UAV decision (arm A0 seats
    #     assignment at c2 ONLY — the uav never may):
    d1 = copy.deepcopy(d0)
    row = next(r for r in d1["decisions"]
               if r.get("chosen") == "task:rover_b:crash_n"
               and r.get("agent") == "c2")
    row["agent"] = "uav"
    ok, msg = check.check_authority(d1)
    assert not ok, f"relabeled seat PASSED the gate: {msg}"

    # (b) forge a revoke row where NO revoke_on_unseat knob exists
    #     (entry-17 knob-pairing law: the row's existence requires
    #     the fleet knob — the arm A0 map alone does not grant it):
    d2 = copy.deepcopy(d0)
    w0 = next(r for r in d2["decisions"]
              if str(r.get("chosen", "")).startswith("work_start"))
    forge = copy.deepcopy(w0)
    forge["chosen"] = "revoke_task:crash_n"
    forge["t"] = 105.0
    forge["klass"] = "work"
    d2["decisions"].append(forge)
    ok, msg = check.check_authority(d2)
    assert not ok, f"forged revoke PASSED: {msg}"

    # (c) a work row claiming basis=own where the run's work rode an
    #     ORDER (the shipped basis law check.py enforces):
    d3 = copy.deepcopy(d0)
    w = next(r for r in d3["decisions"]
             if str(r.get("chosen", "")).startswith("work_start"))
    w["basis"] = "own"
    ok, msg = check.check_authority(d3)
    assert not ok, f"basis flip PASSED: {msg}"
