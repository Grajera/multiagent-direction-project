"""entry 34 (DESIGN §12.9.12) — the PPO coordination experiment's
laws, as PYTEST failure modes.

Runs ONLY under the repo's .venv-rl (gymnasium + stable-baselines3 +
sb3-contrib). Under the system python3 (no sb3) the module SKIPS —
honestly, with a reason — and RUN.md's STAGE-C block runs these
tests with `.venv-rl/bin/python3 -m pytest tests/test_rl_ppo.py`.
The pure-python half of the ppo arm laws (refusal chain, vector law,
index law) lives in test_policy.py and runs EVERYWHERE.

Laws pinned here (mirrors tools/rl_ppo.py --self-check):
  * SEQUENTIAL EQUIVALENCE — the interleaved env replayed with a
    scripted sequence gives BYTE-IDENTICAL digests to the
    synchronous run, and its step rewards sum to the entry-31/32
    decomposition re-derived from the raw ledgers (the env is the
    sim paused, never a wrapper around finished episodes);
  * observation honesty at every consult (field-exact §12.9.3);
  * hold-loop pressure: all-wait FAILS at the clock with a strictly
    worse return (the loop cannot farm return); truncated NEVER;
  * the mask is enforced at the env (dead-slot step RAISES) and at
    sampling (masked predict never reaches a dead slot);
  * tiny-budget training determinism (same seed -> identical
    episode digest streams; torch pinned to 1 thread);
  * the trained checkpoint loads through the SHIPPED loader and
    replays byte-identically (the DETERMINISM-gate path); the
    sidecar identity is complete and the reward constants are the
    rl_train ones (ONE objective, three algorithms).
"""
import copy
import json
import pathlib
import sys

import pytest

sb3 = pytest.importorskip(
    "stable_baselines3",
    reason="PPO tests need the repo's .venv-rl "
           "(gymnasium+stable-baselines3+sb3-contrib) — run "
           ".venv-rl/bin/python3 -m pytest tests/test_rl_ppo.py")

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import os
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")   # CPU-only law

import policy as pmod                               # noqa: E402
import run_mission                                  # noqa: E402
import rl_train                                     # noqa: E402
import rl_ppo                                       # noqa: E402


def _sync_capture(stage="rl_coord_b"):
    """one synchronous run with a capturing first-hand policy;
    returns (rollout, [(obs, legal)...])."""
    ro = run_mission.Rollout(run_mission.load_scenario(
        run_mission.scenario_path(stage)))

    class Spy(pmod.Policy):
        kind = "spy"

        def __init__(self):
            pmod.Policy.__init__(self, {"name": "spy"})
            self.rows = []

        def select(self, obs, legal):
            self.rows.append((copy.deepcopy(obs), tuple(sorted(legal))))
            hands = [c["rover"] for c in obs["candidates"]]
            return hands[0] if hands else "wait"

    spy = Spy()
    ro.agents["uav"].task_policy = spy
    ro.run()
    return ro, spy


@pytest.fixture(scope="module")
def replay(tmp_path_factory):
    """the env-vs-sync replay, built ONCE, shared by the pins that
    need it (each full rollout is a sim run; sharing keeps the
    module honest and quick)."""
    ro, spy = _sync_capture("rl_coord_b")
    seq = [hands[0] if (hands := [c["rover"] for c in o["candidates"]])
           else "wait" for o, _ in spy.rows]
    log = []
    env = rl_ppo.CoordEnv(stages=["rl_coord_b"], episode_log=log)
    env.reset()
    rs, ts = [], []
    while True:
        cur = env._cur
        k = len(rs)
        want = seq[k] if k < len(seq) else "wait"
        mask = env.action_masks()
        names = [pmod.ppo_index_name(cur["obs"], i)
                 for i in range(env.cand_slots + 1) if mask[i]]
        ts.append(cur["obs"]["t"])
        _o, r, term, trunc, _i = env.step(names.index(want))
        rs.append(r)
        if term:
            break
        assert trunc is False
    alt, _ = _ledger_return(ro, spy.rows[0][0]["t"])
    return dict(ro=ro, spy=spy, log=log, rs=rs, ts=ts, alt=alt)


def _ledger_return(ro, t_first):
    _ag, t_goal = run_mission.goal_met(ro)
    end = t_goal if t_goal is not None else float(ro.scen["mission_s"])
    return ((rl_ppo.REWARD["success"] if t_goal is not None
             else rl_ppo.REWARD["fail"])
            + rl_ppo.REWARD["time_per_s"] * (end - t_first)
            + rl_ppo.REWARD["energy_per_wh"] * sum(
                r["wh_move"] + r["wh_tx"] for r in ro.energy
                if t_first < r["t"] <= end)
            + rl_ppo.REWARD["comms_per_send"] * sum(
                1 for e in ro.net.ledger
                if e.get("ev") == "send" and e.get("kind") != "HELLO"
                and t_first < e["t_sent"] <= end)), t_goal is not None


def test_sequential_equivalence_env_is_the_sim(replay):
    """the anti-wrapper pin (requirement 6): identical scripted
    sequence, identical digest; consult times match one-for-one;
    step rewards sum EXACTLY to the committed decomposition."""
    assert replay["log"][0]["digest"] == replay["ro"].digest()
    assert replay["ts"] == [o["t"] for o, _ in replay["spy"].rows]
    assert abs(sum(replay["rs"]) - replay["alt"]) < 1e-6
    # the nasty shape the law must survive is IN this episode:
    assert replay["ts"][0] == replay["ts"][1]     # two t=12.0 consults


def test_env_consults_observe_lawful_fields_only(replay):
    keys = {"t", "agent", "site", "task_cap", "goal_in_hand",
            "beliefs_unconfirmed", "dispatched", "ineligible",
            "candidates"}
    ck = {"rover", "grade", "fix_age_s", "dist_m", "site_dist_m",
          "cap_declared", "banned", "already_tasked"}
    rows = replay["spy"].rows
    assert rows and all(set(o) == keys
                        and all(set(c) == ck for c in o["candidates"])
                        for o, _ in rows)


def test_hold_loop_cannot_farm_return():
    """driving wait at every consult on stage b reaches the -10 FAIL
    terminal at the mission clock (terminated; truncated NEVER) and
    scores strictly below the tasking replay's episode."""
    log = []
    env = rl_ppo.CoordEnv(stages=["rl_coord_b"], episode_log=log)
    env.reset()
    rs = []
    while True:
        _o, r, term, trunc, _i = env.step(0)
        rs.append(r)
        assert trunc is False
        if term:
            break
    ep = log[0]
    ro, spy = _sync_capture("rl_coord_b")
    alt, _ = _ledger_return(ro, spy.rows[0][0]["t"])
    assert ep["success"] is False and ep["end_t"] == 300.0
    assert ep["holds"] == ep["decisions"] > 0
    assert sum(rs) < alt


def test_dead_slot_refused_and_mask_parity():
    """an out-of-mask step RAISES on a REAL dead-slot consult (the
    post-ban shrunken mask on b), and action_masks() equals the
    shipped legal names at every consult of a real stage-c episode."""
    env = rl_ppo.CoordEnv(stages=["rl_coord_b"])
    env.reset()
    refused = False
    while True:
        cur = env._cur
        if cur is None:
            break
        dead = [i for i in range(env.cand_slots + 1)
                if not env.action_masks()[i]]
        if dead:
            with pytest.raises(ValueError):
                env.step(dead[0])
            refused = True
            break
        mask = env.action_masks()
        names = [pmod.ppo_index_name(cur["obs"], i)
                 for i in range(env.cand_slots + 1) if mask[i]]
        hands = [n for n in names if n != "wait"]
        env.step(names.index(hands[0]) if hands else 0)
    assert refused
    env2 = rl_ppo.CoordEnv(stages=["rl_coord_c"])
    env2.reset()
    while True:
        cur = env2._cur
        if cur is None:
            break
        mask = env2.action_masks()
        names = sorted(pmod.ppo_index_name(cur["obs"], i)
                       for i in range(env2.cand_slots + 1) if mask[i])
        assert names == list(cur["legal"])
        hands = [n for n in names if n != "wait"]
        _o, _r, term, _tr, _i = env2.step(
            names.index(hands[0]) if hands else 0)
        if term:
            break


@pytest.fixture(scope="module")
def tiny_twin(tmp_path_factory):
    d = tmp_path_factory.mktemp("ppo_tiny")
    a = rl_ppo.train_one(7, "ppo", total=32, out_dir=str(d / "a"))
    b = rl_ppo.train_one(7, "ppo", total=32, out_dir=str(d / "b"))
    return dict(a=a, b=b, dir=str(d / "a"))


def test_training_determinism_same_seed_same_behavior(tiny_twin):
    da = [e["digest"] for e in tiny_twin["a"]["episodes"]]
    db = [e["digest"] for e in tiny_twin["b"]["episodes"]]
    assert da and da == db


def test_checkpoint_loads_through_shipped_loader_replays_identically(
        tiny_twin):
    spec = {"name": "ppo",
            "checkpoint": tiny_twin["a"]["zip"],
            "stats": tiny_twin["a"]["zip"][:-4] + ".stats.json"}
    digs = []
    for _ in range(2):
        rr = run_mission.Rollout(run_mission.load_scenario(
            run_mission.scenario_path("rl_coord_b")))
        rr.agents["uav"].task_policy = pmod.load_policy(spec)
        rr.run()
        digs.append(rr.digest())
    assert digs[0] == digs[1]


def test_sidecar_identity_and_shared_reward_law(tiny_twin):
    st = json.load(open(tiny_twin["a"]["zip"][:-4] + ".stats.json"))
    assert st["training"]["reward_terms"] == dict(rl_train.REWARD)
    assert st["training"]["train_stages"] == list(rl_train.TRAIN_STAGES)
    assert not set(st["training"]["train_stages"]) & set(
        rl_train.HELDOUT_STAGES)
    assert st["training"]["selection_rule"].startswith("NONE")
    assert st["origin"].startswith("RL_TRAIN: PPO")
    assert st["training"]["changed_vs_entries_31_32"]


def test_masked_predict_never_reaches_dead_slot(tiny_twin):
    import numpy as np
    spec = {"name": "ppo",
            "checkpoint": tiny_twin["a"]["zip"],
            "stats": tiny_twin["a"]["zip"][:-4] + ".stats.json"}
    pol = pmod.load_policy(spec)
    obs = np.zeros(pmod.ppo_obs_dim(), dtype=np.float32)
    act, _ = pol.model.predict(obs, deterministic=True,
                               action_masks=np.array([True, False,
                                                      False]))
    assert int(act) == 0


def test_ablation_families_move_one_knob():
    g = dict(rl_ppo.ALGOS["ppo_g99"])
    l = dict(rl_ppo.ALGOS["ppo_l100"])
    base = dict(rl_ppo.ALGOS["ppo"])
    assert g == {**base, "gamma": 0.99}
    assert l == {**base, "gae_lambda": 1.00}


def test_ppo_init_control_never_learns(tmp_path):
    """the MLP class's NO-LEARNING control: zero episodes, identity
    norm stats, learn() never ran, origin says NO-LEARNING — the
    checkpoint IS a random init."""
    r = rl_ppo.train_one(0, "ppo_init", total=0, out_dir=str(tmp_path))
    assert r["episodes"] == []
    st = json.load(open(str(tmp_path / "ppo_init_v1_s0.stats.json")))
    assert st["origin"].startswith("NO-LEARNING CONTROL")
    assert st["mean"] == [0.0] * pmod.ppo_obs_dim()
    assert st["var"] == [1.0] * pmod.ppo_obs_dim()
    # and it LOADS through the seam as an arm (a behavior baseline):
    pol = pmod.load_policy({
        "name": "ppo",
        "checkpoint": str(tmp_path / "ppo_init_v1_s0.zip"),
        "stats": str(tmp_path / "ppo_init_v1_s0.stats.json")})
    assert pol.policy_id == "rlcoord.ppo_init_v1_s0"


# ------------------------------------------------------------- entry 35
# (DESIGN §12.9.13): the resource-aware PAIR — ONE variable each,
# structurally. The gate (PPO_TRAIN_CHECK 8-9) EXECUTES the pair's
# behavior; these pins hold the CONFIG law even if the gate's shape
# drifts.

def test_ra_moves_only_the_objective():
    assert set(rl_ppo.REWARD_RA) == set(rl_train.REWARD)
    moved = {k for k in rl_ppo.REWARD_RA
             if rl_ppo.REWARD_RA[k] != rl_train.REWARD[k]}
    assert moved == {"energy_per_wh"}
    assert rl_ppo.REWARD_RA["energy_per_wh"] == -0.05
    assert rl_ppo.fam_reward("ppo_ra") == rl_ppo.REWARD_RA
    assert rl_ppo.fam_reward("ppo") is rl_train.REWARD
    assert rl_ppo.fam_stages("ppo_ra") == rl_ppo.TRAIN_STAGES
    assert rl_ppo.fam_cand_extra("ppo_ra") == ()   # obs UNMOVED


def test_ev_moves_only_the_observation():
    assert rl_ppo.fam_reward("ppo_ev") is rl_train.REWARD
    assert rl_ppo.fam_stages("ppo_ev") == rl_train.RA_TRAIN_STAGES
    assert rl_ppo.fam_heldout("ppo_ev") == rl_train.RA_HELDOUT_STAGES
    assert not set(rl_train.RA_TRAIN_STAGES) & set(rl_train.RA_HELDOUT_STAGES)
    assert rl_ppo.fam_cand_extra("ppo_ev") == ("battery_wh",)
    # dim grows by exactly one per candidate slot:
    assert pmod.ppo_obs_dim(pmod.PPO_CAND_SLOTS, ("battery_wh",)) \
        == pmod.ppo_obs_dim(pmod.PPO_CAND_SLOTS) + pmod.PPO_CAND_SLOTS
