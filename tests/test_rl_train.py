"""entry 31 — the first REAL training run's laws (DESIGN §12.9.9).

tools/rl_train.py's own --self-check (RL_TRAIN_CHECK_OK, 11 items)
executes the algorithmic laws on tiny runs; THIS file holds the laws
that must survive as pytests against the COMMITTED artifacts:

  * the committed trained checkpoints exist, are honest about their
    origin ("RL_TRAIN:" / "CONTROL"), carry the full training config,
    and NEVER trained on the held-out stages;
  * the format check at DIGEST level: the trained theta run through
    the SHIPPED weights arm produces BYTE-IDENTICAL digests to the
    injected greedy training policy on every stage — the learned
    mapping lives entirely inside the shipped checkpoint format
    (no extension was needed, and if one is ever added, this pin
    says so LOUDLY);
  * the env's observation is the field-exact lawful-channels-only
    dict (a hidden-truth field added later breaks LOUDLY here too);
  * the uncertainty aggregation is arithmetic-truthful (mean/std/
    paired deltas recomputed by hand).
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "src"))

import rl_train as rt                      # the trainer
import rl_experiment as rx                 # the runner (labels/unc)
import policy as policy_mod

CK = ROOT / "tools" / "checkpoints"
SEEDS = (0, 1, 2)


def test_train_gate_executes():
    r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "rl_train.py"),
                        "--self-check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "RL_TRAIN_CHECK_OK" in r.stdout, r.stdout


def test_committed_trained_checkpoints_are_honest():
    for k in SEEDS:
        p = CK / f"qlearn_v1_s{k}.json"
        assert p.exists(), f"trained checkpoint {p.name} must ride git"
        ck = json.loads(p.read_text())
        assert ck["origin"].startswith("RL_TRAIN:"), ck["origin"]
        assert "NOT hand-set" in ck["origin"]
        tr = ck["training"]
        assert tr["seed"] == k and tr["control"] == "none"
        assert tr["train_stages"] == rt.TRAIN_STAGES
        assert not set(tr["train_stages"]) & set(rt.HELDOUT_STAGES), \
            "a trained checkpoint that trained on held-out stages " \
            "destroys the generalization test"
        assert set(ck["weights"]) == set(rt.THETA_KEYS)
        assert tr["reward_terms"] == rt.REWARD
        assert tr["selection_rule"].startswith("NONE")
        assert tr["episodes_total"] > 0 and tr["updates"] > 0
        assert (CK / f"qlearn_v1_s{k}.curves.json").exists(), \
            "requirement 10: learning curves are EVIDENCE, committed " \
            "next to the checkpoint"
        # the controls are honest about being controls
        for fam, kw in (("qlearn_shuf", "CONTROL"), ("qlearn_init", "CONTROL")):
            cp = json.loads((CK / f"{fam}_v1_s{k}.json").read_text())
            assert cp["origin"].startswith(kw), cp["origin"]


def test_format_check_at_digest_level_every_stage(tmp_path):
    """the author's format question, PINNED at the strongest level:
    theta trained by rl_train, evaluated (a) as the shipped weights
    arm via its checkpoint file and (b) as the injected greedy
    training policy — the six ledgers digest BYTE-IDENTICAL on every
    stage. Same theta -> same choices -> same bytes; the learned
    mapping is fully representable in the shipped checkpoint."""
    ck = json.loads((CK / "qlearn_v1_s0.json").read_text())
    theta = ck["weights"]
    env = rt.DecisionEnv()
    for stage in rt.TRAIN_STAGES + rt.HELDOUT_STAGES:
        row, _ro = rx.run_row(stage, "rl:0",
                              str(tmp_path / "runs" / stage))
        ep = env.episode(stage, theta, 0.0, 12345)
        assert row["digest"] == ep["digest"], (
            stage, row["digest"][:12], ep["digest"][:12])


def test_env_observation_is_field_exact_no_hidden_truth():
    """a second witness to §12.9.3's honesty law, on the TRAINING
    env itself: exact key sets, and nothing battery/armed/energy/
    link-shaped enters the training state."""
    th, _ = rt.train(11, "init", 0, 0.05, 0)
    ep = rt.DecisionEnv().episode("rl_coord_c", th, 0.6, 5)
    assert ep["transitions"], "stage c offers policy decisions"
    for t in ep["transitions"]:
        assert set(t["obs"]) == {"t", "agent", "site", "task_cap",
                                 "goal_in_hand", "beliefs_unconfirmed",
                                 "dispatched", "ineligible", "candidates"}
        for c in t["obs"]["candidates"]:
            assert set(c) == {"rover", "grade", "fix_age_s", "dist_m",
                              "site_dist_m", "cap_declared", "banned",
                              "already_tasked"}
            assert t["action"] in t["legal"]
    banned_words = ("battery", "armed", "energy", "wh", "link", "work_state")
    blob = json.dumps([t["obs"] for t in ep["transitions"]]).lower()
    assert not any(w in blob for w in banned_words), \
        "a privileged field entered the TRAINING observation"


def test_episodes_terminate_exactly_once_both_outcomes():
    """the author's verification (entry 31): episodic termination is
    REAL, and gamma=1 is sound BECAUSE of it — a failed mission ends
    at the mission clock (end_t == mission_s, the sim's fixed tick
    loop is the terminal event; NEVER is a terminal outcome, never an
    arbitrary completion_s), a succeeded mission ends at the
    goal_met latch; EXACTLY ONE transition per episode carries
    terminal=True and it is the last; decisions per episode stay
    bounded by the tempo law (the hold-loop upper bound: each site
    is consulted at most once per uv act, uav tempo 2 s over 300 s
    over 2 beliefs + the dispatch consults)."""
    init2 = json.loads((CK / "qlearn_init_v1_s2.json").read_text())
    env = rt.DecisionEnv()
    ep = env.episode("rl_coord_a", init2["weights"], 0.0, 9)   # NEVER arm
    assert ep["success"] is False and ep["completion_s"] is None
    assert ep["end_t"] == 300.0 == float(ep["ro"].scen["mission_s"])
    assert sum(1 for t in ep["transitions"] if t["terminal"]) == 1
    assert ep["transitions"] and ep["transitions"][-1]["terminal"]
    # every reward after the terminal one is the outcome term's own
    # (no transition exists past the end); and the terminal transition
    # carries the FAIL term (the reward decomposition already pinned
    # the sum; here: the terminal one really is the outcome-bearing
    # one — it is the ONLY one with terminal True).
    ok = json.loads((CK / "qlearn_v1_s2.json").read_text())
    ep2 = env.episode("rl_coord_a", ok["weights"], 0.0, 9)     # stable arm
    assert ep2["success"] and ep2["completion_s"] < 300.0
    assert ep2["end_t"] == ep2["completion_s"]
    assert sum(1 for t in ep2["transitions"] if t["terminal"]) == 1
    assert ep2["transitions"][-1]["terminal"]
    for e in (ep, ep2):
        # bounded consults: 2 beliefs x (300/2 acts) + slack 4
        assert e["decisions"] <= 2 * 151 + 4, (
            "hold-loop decisions grew past the tempo-law bound — the "
            "episode did not terminate as the sim's clock says")


def test_gamma_one_bounded_by_the_terminal_flag():
    """gamma=1 is appropriate for THIS formulation precisely because
    termination is absorbing and the horizon is fixed: the bootstrapped
    target at a terminal transition is the reward ALONE (no next-state
    term), so no episode can chain value past its own end. The pin:
    sum of rewards == outcome term + coefficients over (t_first, end]
    EXACTLY — no phantom tail value — for a diverging init as well as
    a healthy one (audited via the recorded decomposition in the gate;
    here at the episode level for both outcome kinds)."""
    init2 = json.loads((CK / "qlearn_init_v1_s2.json").read_text())
    env = rt.DecisionEnv()
    for th, must_succeed in ((init2["weights"], False),
                             (json.loads((CK / "qlearn_v1_s2.json")
                                         .read_text())["weights"], True)):
        ep = env.episode("rl_coord_c", th, 0.0, 13)
        assert ep["success"] is must_succeed
        tot = sum(t["reward"] for t in ep["transitions"])
        t_first = ep["transitions"][0]["t"]
        alt = ((rt.REWARD["success"] if ep["success"] else rt.REWARD["fail"])
               + rt.REWARD["time_per_s"] * (ep["end_t"] - t_first)
               + rt.REWARD["energy_per_wh"] * sum(
                   r["wh_move"] + r["wh_tx"] for r in ep["ro"].energy
                   if t_first < r["t"] <= ep["end_t"])
               + rt.REWARD["comms_per_send"] * sum(
                   1 for e in ep["ro"].net.ledger
                   if e.get("ev") == "send" and e.get("kind") != "HELLO"
                   and t_first < e["t_sent"] <= ep["end_t"]))
        assert abs(tot - alt) < 1e-6, (
            "with gamma=1 an unabsorbing terminal would leak value "
            "past the episode end — the two sums above must agree")


def test_uncertainty_aggregation_is_arithmetic_truthful():
    rows = [{"scenario": "s", "arm": "rl:0", "success": True,
             "completion_s": 60.0, "energy_wh_total": 10.0, "comms_sends": 20},
            {"scenario": "s", "arm": "rl:1", "success": True,
             "completion_s": 80.0, "energy_wh_total": 20.0, "comms_sends": 30},
            {"scenario": "s", "arm": "rl:2", "success": False,
             "completion_s": None, "energy_wh_total": 30.0, "comms_sends": 40},
            {"scenario": "s", "arm": "rule_based", "success": True,
             "completion_s": 70.0, "energy_wh_total": 15.0, "comms_sends": 25}]
    unc = rx.uncertainty(rows, ["rl:0", "rl:1", "rl:2", "rule_based"])
    u = unc["rl"]["s"]
    assert u["n_train_seeds"] == 3 and u["successes"] == 2
    assert u["completion_s_mean"] == 70.0 and u["completion_s_min"] == 60.0
    assert u["completion_s_max"] == 80.0 and u["completion_s_std"] == 10.0
    assert u["paired_delta_vs_rule_based"] == [-10.0, 10.0, None]
