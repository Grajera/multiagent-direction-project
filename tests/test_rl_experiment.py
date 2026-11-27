"""entry 30 — the FIRST RL COORDINATION EXPERIMENT's laws (DESIGN §12.9).

tools/rl_experiment.py's own --self-check (RL_EXPERIMENT_CHECK_OK)
executes the small end-to-end pin; THIS file holds the laws that
must survive as pytests — above all the CAUSAL law:

    the ONLY thing allowed to differ between a baseline row and a
    policy row is the task_policy knob. Three arms on the same REAL
    yaml produce three scenario.json files that are equal in EVERY
    field except fleet.uav.task_policy — so when the digests and the
    completion times differ, the POLICY caused it, not a hidden
    simulator condition (the entry's test law, §12.9.8).

plus: every arm answers the SAME five shipped gates; the seed law
(same seed byte-identical, different seed moves only the policy's
draws); and the honesty law on decision-engine labels (the Rule-
Based Baseline label never moves, the heuristic arm says NOT RL, an
unlabeled arm RAISES).
"""
import copy
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import rl_experiment as rx                # the runner


def test_self_check_gate_executes():
    r = subprocess.run([sys.executable, "-I",
                        str(ROOT / "tools" / "rl_experiment.py"),
                        "--self-check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "RL_EXPERIMENT_CHECK_OK" in r.stdout, r.stdout


def test_causal_policy_swap_only_the_knob_moved(tmp_path):
    ri, _ro = rx.run_row("rl_coord_a", "inline", str(tmp_path / "i"))
    rr, _ro = rx.run_row("rl_coord_a", "rule_based", str(tmp_path / "r"))
    rw, _ro = rx.run_row("rl_coord_a", "weights", str(tmp_path / "w"))

    # (1) the seam cannot move the baseline: same law through the
    # seam digests BYTE-IDENTICAL to the shipped inline law.
    assert ri["digest"] == rr["digest"]

    # (2) the CAUSAL law: read back each arm's scenario.json and
    # remove ONLY the policy knob — what remains is the identical
    # world, fleet, faults, authority, confirm law.
    def scen_of(d):
        with open(pathlib.Path(tmp_path) / d / "runs" / "rl_coord_a"
                  / {"i": "inline", "r": "rule_based",
                     "w": "weights"}[d] / "scenario.json") as f:
            return json.load(f)["scen"]
    si, sr, sw = (scen_of(d) for d in ("i", "r", "w"))
    for s in (si, sr, sw):
        s["fleet"]["uav"].pop("task_policy", None)
    assert si == sr == sw, ("an arm changed something OTHER than "
                            "task_policy — the comparison is forged")

    # (3) with ONLY the knob different, outcomes differ MEASURED:
    # same mask, different choice, earlier completion, different
    # digest, both succeed, every row answers all five gates.
    assert rw["digest"] != ri["digest"]
    assert rw["success"] and rr["success"]
    assert rw["completion_s"] < rr["completion_s"]
    assert rw["energy_wh_total"] != rr["energy_wh_total"]
    for row in (ri, rr, rw):
        assert row["gates_all_ok"], row["gates"]


def test_stochastic_arm_seed_law(tmp_path):
    a, _ro = rx.run_row("rl_coord_a", "random:2", str(tmp_path / "a"))
    b, _ro = rx.run_row("rl_coord_a", "random:2", str(tmp_path / "b"))
    c, _ro = rx.run_row("rl_coord_a", "random:1", str(tmp_path / "c"))
    assert a["digest"] == b["digest"]      # same seed replays
    assert c["digest"] != a["digest"]      # seed moves the
    # POLICY's draws, and check.py's DETERMINISM gate re-ran each
    # from scenario.json alone (the streams rebuild from the spec):
    assert a["gates_all_ok"] and c["gates_all_ok"]


def test_decision_engine_labels_honest():
    assert "Rule-Based Baseline" in rx.engine_label("inline")
    assert "Rule-Based Baseline" in rx.engine_label("rule_based")
    lab = rx.engine_label("weights")
    assert "NOT RL" in lab and "Hand-Set" in lab
    assert "seed 3" in rx.engine_label("random:3")
    try:
        rx.engine_label("q_net_v2")
        raise AssertionError("an unlabeled arm must RAISE, never "
                             "default to a label (no implied RL)")
    except ValueError:
        pass


def test_rl_arm_declared_not_run_everywhere():
    """honesty law: until a LEARNING process produces a checkpoint,
    every experiment meta says the RL arm is NOT RUN with a reason."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        rows, meta = rx.experiment(["rl_coord_a"],
                                   ["inline", "weights"], [0], td)
        assert meta["rl_arm"]["status"] == "NOT RUN"
        assert meta["rl_arm"]["reason"]
        # no row anywhere claims RL: the heuristic says NOT RL,
        # the baseline keeps the Rule-Based Baseline label.
        for r in rows:
            assert ("NOT RL" in r["decision_engine"]
                    or "Rule-Based Baseline" in r["decision_engine"])
        # weights arm identity rides the row: checkpoint sha + id +
        # origin + MEASURED inference cost (never a claimed number).
        w = [r for r in rows if r["arm"] == "weights"][0]
        assert len(w["policy"]["checkpoint_sha256"]) == 64
        assert w["policy"]["origin"].startswith("hand_set")
        assert w["policy"]["n_select"] > 0
        assert w["policy"]["select_ms_mean"] is not None


def test_decision_surface_reports_real_choices():
    """§12.9.8's training gate shape: the audit reads the notes ledger
    and must SHOW >=2 lawful hands at multiple decisions — the
    measurement that licenses (or refuses) future training."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        _, meta = rx.experiment(["rl_coord_a", "rl_coord_c"],
                                ["weights"], [0], td)
        for s in ("rl_coord_a", "rl_coord_c"):
            su = meta["decision_surface_audit"][s]
            assert su["decisions"] >= 2
            assert su["decisions_with_2plus_hands"] >= 2
            assert len(su["sites"]) == 2
