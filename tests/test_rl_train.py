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

ENTRY 32 additions (DESIGN §12.9.10 — the SARSA comparison):

  * the ONE experimental variable is the TD target: sarsa bootstraps
    Q(s', the action EXECUTED at s') — never the mask max — and that
    a' is the RECORDED executed action (never resampled); terminals
    bootstrap under neither algo;
  * the pre-declared divergence alarms separate entry 31's committed
    evidence when REPLAYED on it: every diverged run flags, the
    stable run never does;
  * the committed sarsa runs mirror their qlearn twins config-for-
    config (same seeds/budget/alpha/reward/mask — only algo differs),
    origin strings are honest (including flag consistency with the
    training block), and the paired no-learning control is ONE byte-
    identical theta across both families.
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


# ---- ENTRY 32: SARSA vs Q-learning (DESIGN §12.9.10) --------------
# The hypothesis: replacing the off-policy MAX bootstrap with the
# on-policy bootstrap of the EXECUTED next action cuts the entry-31
# divergence. SARSA STILL BOOTSTRAPS — these pins test the
# mechanism's definition and the committed evidence's honesty, never
# a stability promise.

def test_sarsa_target_is_the_executed_action_not_the_max():
    """on REAL captured transitions (committed init theta, eps=1.0
    exploration — the pin is NON-VACUOUS by construction: explored
    actions sit strictly below the max):
      td_target(qlearn) == r + gamma*max_a Q(s', a)
      td_target(sarsa)  == r + gamma*Q(s', a_executed)
    and the two targets DIFFER wherever a_executed < max; a terminal
    transition bootstraps under NEITHER algo (gamma=1 is sound only
    because the end is absorbing — entry 31's argument, re-pinned
    for the new algo)."""
    th = json.loads((CK / "qlearn_init_v1_s2.json").read_text())["weights"]
    trs = rt.DecisionEnv().episode("rl_coord_c", th, 1.0, 13)["transitions"]
    assert len(trs) >= 5 and trs[-1]["terminal"]
    strict = 0
    for i, tr in enumerate(trs):
        for a in ("qlearn", "sarsa"):
            tt = rt.td_target(th, tr, a)
            if tr["terminal"]:
                assert tt == tr["reward"], (
                    f"transition {i} bootstrapped past the end under "
                    f"{a} — gamma=1 would leak value")
            else:
                mx = rt.greedy_q(th, tr["next_obs"])
                qn = rt.q_eval(th, tr["next_obs"], tr["next_action"])
                want = tr["reward"] + rt.GAMMA * (mx if a == "qlearn"
                                                  else qn)
                assert tt == want, (i, a, tt, want)
                if a == "sarsa" and qn < mx:
                    strict += 1
    assert strict > 0, ("no explored next action undercut the mask max "
                        "— SARSA and Q-learning saw identical targets on "
                        "this episode: the comparison would be testing "
                        "NOTHING, and this pin would be lying")


def test_sarsa_next_action_is_recorded_not_resampled():
    """the (s, a, r, s', a') tuple must be the transition that REALLY
    happened: every non-terminal transition's next_action EQUALS the
    next recorded EXECUTED action and lies in its legal mask; the
    terminal transition carries NO next action. If the env grew a
    parallel resampled a', this pin breaks."""
    th = json.loads((CK / "qlearn_init_v1_s1.json").read_text())["weights"]
    trs = rt.DecisionEnv().episode("rl_coord_b", th, 0.3, 4242)["transitions"]
    assert trs
    for i, tr in enumerate(trs[:-1]):
        assert tr["next_action"] == trs[i + 1]["action"], (
            "next_action drifted from the executed next action — the "
            "SARSA update would train a transition that never happened")
        assert tr["next_action"] in trs[i + 1]["legal"], (
            "SARSA's a' left the legal mask — the authority law would "
            "be violated inside the learner (requirement 4)")
    assert trs[-1]["next_action"] is None


def test_predeclared_alarms_separate_entry31_evidence_replayed():
    """the divergence criteria were declared BEFORE any SARSA run,
    from entry-31's committed numbers only. This pin REPLAYS the
    declared function on exactly that evidence: decisions-per-episode
    == TD-updates-per-episode (every transition of every collected
    episode gets exactly one update — for BOTH algos), and the final
    theta norms from the committed checkpoints. The declared alarms
    must flag EVERY diverged entry-31 run and NEVER the stable one —
    if a threshold were tuned to flatter SARSA instead of separating
    the data that named it, this pin breaks."""
    W = rt.DIVERGENCE["window_episodes"]
    zero = {k: 0.0 for k in rt.THETA_KEYS}
    fams = [f"qlearn_v1_s{k}" for k in SEEDS] + \
           [f"qlearn_shuf_v1_s{k}" for k in SEEDS]
    for fam in fams:
        dec = [e["decisions"]
               for e in json.loads((CK / f"{fam}.curves.json")
                                   .read_text())["curves"]["episodes"]]
        th = json.loads((CK / f"{fam}.json").read_text())["weights"]
        window_hit = next((i for i in range(len(dec))
                           if rt.divergence_hit(zero, dec[max(0, i - W + 1):
                                                          i + 1])), None)
        norm_hit = rt.divergence_hit(th, []) is not None
        if fam == "qlearn_v1_s2":           # the STABLE run
            assert window_hit is None and not norm_hit, (
                "the stable entry-31 run would false-flag — the alarm "
                "thresholds are miscalibrated against their own "
                "justifying evidence")
        else:                                # the five diverged runs
            assert window_hit is not None or norm_hit, (
                "a diverged entry-31 run would ESCAPE the declared "
                "alarms — the pre-declared criteria fail on the very "
                "data that motivated them")


def test_committed_sarsa_runs_mirror_the_qlearn_twins_exactly():
    """requirement: keep the comparison EXACT. For every seed the
    committed sarsa run's training block equals its qlearn twin
    field-for-field on every config law (stages, budget, alpha,
    gamma, eps schedule, init range, reward terms, selection rule,
    seed, control, comms law) — only algo/kind (and the numbers the
    algorithm itself produces) may differ; the divergence criteria
    are the same declared constants on both families; the origin
    string and the training block AGREE on whether the run was
    flagged (a flag stamped silently, or a flag claimed without the
    block, breaks this pin)."""
    cfg_fields = ("train_stages", "heldout_stages", "episodes_per_stage",
                  "episodes_total", "alpha", "gamma", "eps0", "eps_min",
                  "eps_decay_frac", "init_theta_range", "reward_terms",
                  "selection_rule", "seed", "control", "comms_counting")
    for k in SEEDS:
        for suffix in ("", "_shuf", "_init"):
            ck_q = json.loads((CK / f"qlearn{suffix}_v1_s{k}.json")
                              .read_text())
            ck_s = json.loads((CK / f"sarsa{suffix}_v1_s{k}.json")
                              .read_text())
            tq, ts = ck_q["training"], ck_s["training"]
            for f in cfg_fields:
                assert tq[f] == ts[f], (f, suffix, k)
            assert ts["algo"] == "sarsa"
            assert "STILL BOOTSTRAPS" in ts["kind"]
            assert "ON-POLICY" in ts["kind"]
            dv = ts["divergence"]
            assert dv["pre_declared"] is True
            assert dv["criteria"] == {
                "theta_norm_l2": {">": rt.DIVERGENCE["theta_norm_l2"]},
                "td_updates_per_episode": {
                    ">": rt.DIVERGENCE["updates_per_ep"],
                    "rolling_window_episodes":
                        rt.DIVERGENCE["window_episodes"]}}
            assert ("DIVERGENCE FLAGGED" in ck_s["origin"]) == \
                dv["flagged"], "origin/training-block flag mismatch"
            if suffix == "_init":
                assert dv["flagged"] is False and ts["updates"] == 0


def test_committed_sarsa_checkpoints_are_honest_and_paired():
    """the committed entry-32 artifacts tell the truth about
    themselves: trained sarsa origins say RL_TRAIN + SARSA + STILL
    BOOTSTRAPS (never 'stable', never 'no bootstrap'); controls say
    CONTROL; the paired no-learning control carries the SAME theta
    for both families (the init draw is algo-free — one control
    serves the paired comparison of BOTH learners); held-out stages
    never trained; curves ride git."""
    for k in SEEDS:
        ck = json.loads((CK / f"sarsa_v1_s{k}.json").read_text())
        assert ck["origin"].startswith("RL_TRAIN:")
        assert "SARSA" in ck["origin"] and "STILL BOOTSTRAPS" in ck["origin"]
        tr = ck["training"]
        assert tr["algo"] == "sarsa" and tr["control"] == "none"
        assert tr["train_stages"] == rt.TRAIN_STAGES
        assert not set(tr["train_stages"]) & set(rt.HELDOUT_STAGES)
        assert set(ck["weights"]) == set(rt.THETA_KEYS)
        assert tr["episodes_total"] > 0 and tr["updates"] > 0
        assert (CK / f"sarsa_v1_s{k}.curves.json").exists()
        for fam in ("sarsa_shuf", "sarsa_init"):
            cp = json.loads((CK / f"{fam}_v1_s{k}.json").read_text())
            assert cp["origin"].startswith("CONTROL"), cp["origin"]
        # the paired init law AT ARTIFACT LEVEL: sarsa-init == qlearn-
        # init theta, byte-for-byte (json equality), for every seed
        assert (json.loads((CK / f"sarsa_init_v1_s{k}.json")
                           .read_text())["weights"]
                == json.loads((CK / f"qlearn_init_v1_s{k}.json")
                              .read_text())["weights"]), (
            "the paired no-learning control differs across families — "
            "a paired trained-vs-init comparison per seed would be "
            "comparing two different inits")
