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
    # entry 31: the Trained RL label NEVER borrows the Rule-Based
    # Baseline words, the controls name themselves as controls, and a
    # malformed trained-arm name RAISES (no silent mystery arm).
    rl = rx.engine_label("rl:1")
    assert "Trained RL" in rl and "Rule-Based Baseline" not in rl
    assert "CONTROL" in rx.engine_label("ctrl_shuf:0")
    assert "CONTROL" in rx.engine_label("ctrl_init:0")
    for bad in ("rl:", "rl:sx", "ctrl_bogus:0"):
        try:
            rx.engine_label(bad)
            raise AssertionError(f"malformed trained arm {bad!r} must "
                                 "RAISE")
        except ValueError:
            pass


def test_trained_rl_arm_answers_the_same_gates(tmp_path):
    """entry 31: the trained arm runs through the SAME shipped seam
    (it is a weights checkpoint — the format check), answers the
    SAME five gates, and obeys the causal law exactly like every
    other arm: popping ONLY the task_policy knob leaves byte-equal
    scenario.json files."""
    ri, _ro = rx.run_row("rl_coord_c", "inline", str(tmp_path / "i"))
    rr, _ro = rx.run_row("rl_coord_c", "rl:0", str(tmp_path / "r"))
    assert rr["gates_all_ok"] and ri["gates_all_ok"]
    assert "Trained RL" in rr["decision_engine"]
    assert rr["policy"]["origin"].startswith("RL_TRAIN")
    assert len(rr["policy"]["checkpoint_sha256"]) == 64
    assert rr["policy"]["n_select"] > 0
    assert rr["policy"]["select_ms_mean"] is not None

    def scen_of(d):
        with open(pathlib.Path(d) / "runs" / "rl_coord_c" / "rl_0"
                  / "scenario.json") as f:
            return json.load(f)["scen"]
    sr = scen_of(str(tmp_path / "r"))
    assert sr["fleet"]["uav"]["task_policy"]["name"] == "weights"
    sr["fleet"]["uav"].pop("task_policy", None)
    si = json.load(open(pathlib.Path(str(tmp_path / "i")) / "runs"
                        / "rl_coord_c" / "inline" / "scenario.json"))["scen"]
    si["fleet"]["uav"].pop("task_policy", None)
    assert si == sr, "the trained arm moved something OTHER than the " \
                     "knob — the comparison would be forged"


def test_missing_trained_checkpoint_refuses(tmp_path):
    """a trained arm WITHOUT its checkpoint REFUSES loudly, naming
    the path — it is never silently run as another policy."""
    try:
        rx.arm_spec("rl:99")
        raise AssertionError("rl:99 has no committed checkpoint")
    except FileNotFoundError as e:
        assert "qlearn_v1_s99.json" in str(e)


def test_rl_arm_status_run_when_trained_arms_present(tmp_path):
    """honesty law, both directions: RUN exactly when trained
    checkpoints ride the run (with their sha + the trainer code sha),
    NOT RUN otherwise — the meta matches the rows."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        rows, meta = rx.experiment(["rl_coord_a"], ["rule_based", "rl:0",
                                                    "ctrl_init:0"], [0], td)
        assert meta["rl_arm"]["status"] == "RUN"
        assert len(meta["rl_arm"]["checkpoints"]["rl:0"]["sha256"]) == 64
        assert meta["rl_arm"]["checkpoints"]["rl:0"]["origin"] \
            .startswith("RL_TRAIN")
        assert len(meta["rl_arm"]["trainer"]["sha256"]) == 64
        assert (pathlib.Path(td) / "uncertainty.json").exists()
        for r in rows:
            if r["arm"] == "rl:0":
                assert "Trained RL" in r["decision_engine"]
            if r["arm"] == "ctrl_init:0":
                assert "NO-LEARNING CONTROL" in r["decision_engine"]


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


def test_sarsa_family_labels_and_paths_honest():
    """entry 32 (§12.9.10): the SARSA arms are NAMED honestly — the
    label says ON-POLICY and STILL BOOTSTRAPS (SARSA removes the
    off-policy MAX, never bootstrapping itself — a label claiming
    stability would be a claim the rows cannot support), controls
    name themselves, the paired init label says the theta is shared
    with the Q-learning init (byte-identical); the checkpoint path
    law points the sarsa arms at the sarsa FILES, and a missing one
    REFUSES loudly by name."""
    lab = rx.engine_label("rl_sarsa:0")
    assert "Trained RL" in lab and "SARSA" in lab
    assert "STILL bootstraps" in lab and "EXECUTED" in lab
    assert "Rule-Based Baseline" not in lab
    assert "max" in lab  # says WHAT was dropped
    assert "SARSA" in rx.engine_label("ctrl_shuf_sarsa:1") and \
        "CONTROL" in rx.engine_label("ctrl_shuf_sarsa:1")
    assert "BYTE-IDENTICAL" in rx.engine_label("ctrl_init_sarsa:2")
    assert rx.trained_ckpt_path("rl_sarsa:0").endswith("sarsa_v1_s0.json")
    assert rx.trained_ckpt_path("ctrl_shuf_sarsa:2").endswith(
        "sarsa_shuf_v1_s2.json")
    try:
        rx.arm_spec("rl_sarsa:99")
        raise AssertionError("rl_sarsa:99 has no committed checkpoint — "
                             "must REFUSE, never run a mystery policy")
    except FileNotFoundError as e:
        assert "sarsa_v1_s99.json" in str(e)
    # the paired-init comparison is honest at the ARTIFACT level too:
    # a sarsa-init arm and a qlearn-init arm for the same seed carry
    # the SAME weights — the rows show it while the labels say it
    for k in (0, 1, 2):
        q = json.load(open(pathlib.Path(rx.CK_DIR)
                           / f"qlearn_init_v1_s{k}.json"))["weights"]
        s = json.load(open(pathlib.Path(rx.CK_DIR)
                           / f"sarsa_init_v1_s{k}.json"))["weights"]
        assert q == s, (f"seed {k}: the paired no-learning control "
                        "diverged between families — the paired "
                        "comparison would be broken")


def test_ppo_family_labels_specs_and_refusals():
    """entry 34: the ppo families carry honest engine labels (the ppo
    label STATES learner+representation changed together; ablations
    name the one knob; ppo_init names itself NO-LEARNING), the arm
    spec is the two-file identity (zip + stats sidecar), and a
    missing checkpoint refuses loudly naming the trainer command."""
    import pytest
    import rl_experiment as R
    lbl = R.engine_label("ppo:0")
    assert "LEARNER AND REPRESENTATION together" in lbl
    assert "MaskablePPO" in lbl and "capacity, never" in lbl
    assert "ONLY change gamma 1.0 -> 0.99" in R.engine_label("ppo_g99:0")
    assert "ONLY change gae_lambda 0.95 -> 1.00" \
        in R.engine_label("ppo_l100:0")
    assert "ZERO episodes" in R.engine_label("ppo_init:0")
    missing = False
    try:
        R.arm_spec("ppo:99")           # seed 99: never trained
    except FileNotFoundError as e:
        missing = "rl_ppo.py" in str(e) and ".stats.json" in str(e)
    assert missing, "ppo arm without files must refuse, naming paths+cmd"


# ------------------------------------------------------------- entry 35
# (DESIGN §12.9.13): the resource-aware PAIR — labels and the
# pairing guard.

def test_entry35_family_labels_are_honest():
    ra = rx.engine_label("ppo_ra:0")
    ev = rx.engine_label("ppo_ev:0")
    assert "RESOURCE-AWARE OBJECTIVE" in ra
    assert "-0.02 -> -0.05" in ra, "the label NAMES the one moved term"
    assert "ENERGY-VISIBLE OBSERVATION" in ev
    assert "hello_battery" in ev and "never PRICING" in ev
    assert rx.TRAINED_FAMILIES["ppo_ra"] == "ppo_ra"
    assert rx.TRAINED_FAMILIES["ppo_ev"] == "ppo_ev"
    assert {"ppo_ra", "ppo_ev"} <= set(rx.PPO_FAMILIES)


def test_ppo_ev_pairing_guard_blocks_blind_stage(tmp_path):
    """a battery-demanding checkpoint on a battery-LESS stage is
    REFUSED before the rollout (structural pairing law, §12.9.13) —
    staged with fake files in a TEMP ck dir; the real checkpoint
    dir untouched."""
    import pytest
    (tmp_path / "ppo_ev_v1_s9.zip").write_text("x")
    (tmp_path / "ppo_ev_v1_s9.stats.json").write_text(
        json.dumps({"cand_extra": ["battery_wh"]}))
    old = rx.CK_DIR
    rx.CK_DIR = str(tmp_path)
    try:
        with pytest.raises(ValueError) as e:
            rx.run_row("rl_coord_a", "ppo_ev:9", str(tmp_path / "runs"))
        assert "battery_wh" in str(e.value)
    finally:
        rx.CK_DIR = old


# ------------------------------------------------------------- entry 37
# (DESIGN §12.9.15): the crossover PAIR — labels, the hand-set arm
# SPECS (no checkpoints exist to stage: these arms ARE code), and
# the ppo_bc arm meeting the SAME guard on the e2h mirror.

def test_entry37_family_labels_and_hand_set_specs():
    import rl_train
    bc = rx.engine_label("ppo_bc:0")
    bh = rx.engine_label("ppo_bh:0")
    assert "BATTERY-CROSSOVER" in bc
    assert "PRICING" in bc, ("the label says the entry-35 knob was "
                             "NOT moved — the distribution + channel "
                             "are the whole treatment")
    assert "BATTERY-HIDDEN" in bh and "e2h" in bh
    assert "ppo_bc" in rx.TRAINED_FAMILIES and "ppo_bh" in \
        rx.TRAINED_FAMILIES
    assert {"ppo_bc", "ppo_bh"} <= set(rx.PPO_FAMILIES)
    # hand-set arms: SPECS are pure dicts, no checkpoint to refuse —
    # the rover NAME rides (a bare letter would silently task no one)
    assert rx.arm_spec("fixed_a") == {"name": "fixed",
                                      "rover": "rover_a"}
    assert rx.arm_spec("fixed_b") == {"name": "fixed",
                                      "rover": "rover_b"}
    fe = rx.engine_label("feas")
    assert "Battery-Feasibility Heuristic" in fe and "NOT RL" in fe
    assert rx.arm_spec("feas")["bill_wh"] == rl_train.FEAS_BILL
    assert rl_train.FEAS_BILL == 85.0, ("the declared bill is ONE "
                                        "constant (entry 36's "
                                        "measured bracket), never "
                                        "tuned per-grid")
    assert "Fixed-Rover Constant" in rx.engine_label("fixed_a")
    assert "NOT RL" in rx.engine_label("fixed_b")


def test_entry37_bc_guard_blocks_hidden_mirror(tmp_path):
    """the ppo_bc checkpoint on the e2h MIRROR (battery-demanding
    net, battery-less stage) rides the SAME structural guard as
    ppo_ev — the entry-37 pairing law is code, not prose."""
    import pytest
    (tmp_path / "ppo_bc_v1_s9.zip").write_text("x")
    (tmp_path / "ppo_bc_v1_s9.stats.json").write_text(
        json.dumps({"cand_extra": ["battery_wh"]}))
    old = rx.CK_DIR
    rx.CK_DIR = str(tmp_path)
    try:
        with pytest.raises(ValueError) as e:
            rx.run_row("rl_coord_e2h", "ppo_bc:9",
                       str(tmp_path / "runs"))
        assert "battery_wh" in str(e.value)
    finally:
        rx.CK_DIR = old
