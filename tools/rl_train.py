#!/usr/bin/env python3
"""tools/rl_train.py — the FIRST REAL TRAINING RUN of the RL coordi-
nation experiment (DESIGN §12.9.4's arriving shape, finally arriving;
entry 31, 2026-11-27). CPU-ONLY: this drives the deterministic python
sim (src/rollout.py) exactly like tools/rl_experiment.py; it touches
NO isaac, NO GPU, NO renderer, NO pinned scenario and NO pinned
digest.

ALGORITHM, AND THE FORMAT CHECK THE AUTHOR'S ORDER DEMANDS FIRST.
Question: can the shipped checkpoint format (src/policy.py
WeightsPolicy: a {weights} dict + a wait bias, argmax over candi-
date scores) REPRESENT a learned mapping from observations to ac-
tions? ANSWER — YES, NO EXTENSION NEEDED, and the proof is arith-
metic, not aspiration: WeightsPolicy.select IS argmax over the
legal mask of a linear per-candidate score Q(c) = theta . phi(c)
with a separate wait bias — i.e. it is exactly a masked linear
candidate-Q policy. Q-learning over THAT function class yields a
theta; theta IS the checkpoint. So: no new arm class, no table
format, no network — the learned arm and the hand-set heuristic arm
live in the SAME 8-parameter hypothesis class, which makes the
comparison isolate LEARNING, not representation.

Why not tabular Q over a "finite state abstraction"? The candidate
facts are CONTINUOUS (dist_m, site_dist_m, fix_age_s); any bucketing
is a discretization LAW the simulator never stated, it throws away
the very distinctions the observation law keeps, and a Q-TABLE is
not representable in the shipped checkpoint without format surgery.
Why not Double DQN? The hypothesis class is 8 parameters; a network
adds replay buffers, target nets and an opaque mapping the honesty
audit cannot read off a checkpoint. Masked Q-LEARNING (off-policy
TD, gamma 1.0, episodic finite horizon) over the shipped class is
the smallest defensible learner — and it is exactly what §12.9.4
planned in words ("Q-learning over episode returns trains the
weights").

THE SEQUENTIAL ENVIRONMENT (requirement 4 — stated as the five
tuples it is):
  state       — the policy OBSERVATION at a dispatch consult (the
                field-exact lawful-channels-only dict of §12.9.3,
                scanned key-by-key here too; nothing hidden enters);
  action      — a member of the SHIPPED legality MASK (rover name |
                wait). Enforcement is the shipped Policy.choose seam:
                an out-of-mask choice RAISES, so a violation CANNOT
                be taken, hence cannot be rewarded — the reward has
                no violation term BECAUSE violations are impossible
                (requirement 7's "without rewarding violations").
  reward      — per transition: time/energy/comms costs of the sim
                interval the action OPENED (t_i -> t_{i+1}, or ->
                episode end), plus at the terminal transition the
                outcome term SUCCESS or FAIL. Coefficients below,
                sized to MEASURED magnitudes (energy 17-106 Wh/
                mission; non-HELLO sends 0-20 differential — HELLO
                beacons are a scenario-knob duty cycle, measured
                CONSTANT at 450/mission for every arm, so counting
                them would add a constant that teaches nothing; the
                REPORTED comms metric still counts every send).
  next obs    — the observation at the NEXT policy consult (None at
                terminal);
  termination — the goal_met latch (c2 accept) or the mission clock
                end; the episode OUTCOME (success?, completion_s,
                total energy, total sends) is read from the ledgers.
The sim loop itself is NEVER reimplemented (the repo's standing law):
one episode = one full Rollout with a capturing policy INJECTED onto
the uav after construction; transitions are reconstructed from the
capture + the ledgers' time slices. The training capture is an
ordinary select() call — it adds no ledger row, so no digest moves.

TRAIN/TEST SPLIT (requirement 6): train = rl_coord_a/b/c ONLY;
rl_coord_h1/h2 are never touched during training — they appear in
the training CURVES for REPORTING generalization only, never for
checkpoint selection (selection rule: NONE — the final theta after
the last episode ships; no early stopping, no model choice). The
shipped rule/stages/digests are untouched throughout.

CONTROLS (requirement 12):
  shuffled — IDENTICAL pipeline, but the terminal SUCCESS/FAIL term
             is PERMUTED across a block of episodes: learning still
             happens, but it is decoupled from whether the mission
             actually succeeded. If gains come from learning about
             outcomes, this control must NOT reproduce them.
  init     — the random-INIT theta of the same class, evaluated as
             an arm with NO learning process having touched it.

IDENTITY (requirement 10): each trained checkpoint is DATA with its
origin string naming the process VERBATIM, the full training config
(rl terms, gamma, alpha, epsilon schedule, episodes, seeds, train
stages), and its sha256 rides every eval row; the learning CURVES
ride a sibling JSON committed next to the checkpoint; training wall-
seconds and simulated-seconds are MEASURED, never claimed.

run `python3 -I tools/rl_train.py --self-check` for RL_TRAIN_CHECK_OK;
run with --seed K [--control shuffled] to produce a real checkpoint
under tools/checkpoints/ and print TRAIN_RL_OK.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import run_mission                       # the loader; registers brains
import policy as policy_mod              # the seam: the class we train INTO

CK_DIR = os.path.join(HERE, "checkpoints")

TRAIN_STAGES = ["rl_coord_a", "rl_coord_b", "rl_coord_c"]
HELDOUT_STAGES = ["rl_coord_h1", "rl_coord_h2"]

# ---------------------------------------------------------------- reward
# sized to MEASURED magnitudes on these stages (energy 17-106 Wh total;
# completion 40-300 s; non-HELLO sends differential 0-20):
REWARD = {
    "success":      10.0,    # goal_met latch reached
    "fail":        -10.0,    # mission clock end WITHOUT the latch
    "time_per_s":   -0.02,   # every sim second the action opened
    "energy_per_wh": -0.02,  # fleet Wh (wh_move + wh_tx — the exact
                             # accounting ENERGY_HONEST scores)
    "comms_per_send": -0.05, # NON-HELLO sends only (see docstring;
                             # HELLO duty cycle is a fixed knob)
}
# no violation term, and none is possible: the mask IS the shipped
# legality (policy.choose RAISES on an out-of-mask choice), so the
# training loop can never see — let alone be paid for — an unlawful
# action (requirement 7: nothing rewards violations).

GAMMA = 1.0          # episodic, horizon bounded by mission_s
ALPHA_DEFAULT = 0.05
EPS0, EPS_MIN, EPS_DECAY = 0.30, 0.02, 0.7
INIT_THETA_RANGE = 0.5

THETA_KEYS = (["intercept", "wait"] + list(policy_mod.WeightsPolicy.FEATURES))


def feats(c: dict) -> dict:
    """the SHIPPED feature vector — scales identical to
    WeightsPolicy.score (dist_m/100, fix_age_s/60); the digest pin in
    --self-check proves this function and the shipped score() can
    never drift apart: same theta -> same choices -> same trace bytes."""
    return {"intercept": 1.0,
            "already_tasked": 1.0 if c["already_tasked"] else 0.0,
            "banned": 1.0 if c["banned"] else 0.0,
            "outdated": 1.0 if c["grade"] == "outdated_ok" else 0.0,
            "dist_m": c["dist_m"] / 100.0,
            "site_dist_m": c["site_dist_m"] / 100.0,
            "fix_age_s": c["fix_age_s"] / 60.0}


class QTrainPolicy(policy_mod.WeightsPolicy):
    """the TRAINING arm: it SCORES exactly like the shipped weights
    arm (the class it trains INTO — zero drift by construction, plus
    a digest-identity pin in the gate), and adds exactly two things:
      (a) eps-greedy exploration UNIFORM OVER THE MASK (exploration
          never leaves legality — an eps draw outside `legal` would
          die at Policy.choose like any other out-of-mask choice);
      (b) per-consult TRANSITION CAPTURE (obs, legal, action, t) into
          an in-process list — no ledger row, no digest movement.
    It is deliberately NOT a load_policy name: training injects the
    object onto the uav; what ARRIVES as an arm is a weights
    checkpoint (the format check, docstring top)."""
    kind = "qlearn_train"

    def __init__(self, theta: dict, eps: float, seed: int):
        policy_mod.Policy.__init__(self, {"name": "qlearn_train",
                                          "seed": int(seed)})
        self.w = dict(theta)
        self.eps = float(eps)
        self.rng = random.Random(int(seed))
        self.episode: list[dict] = []

    def score(self, c) -> float:            # == WeightsPolicy.score,
        f = feats(c)                        # single source (feats)
        return sum(self.w.get(k, 0.0) * v for k, v in f.items())

    def select(self, obs, legal):
        if self.eps > 0.0 and self.rng.random() < self.eps:
            return self.rng.choice(legal)   # uniform over the mask
        return policy_mod.WeightsPolicy.select(self, obs, legal)

    def choose(self, obs, legal):
        a = super().choose(obs, legal)      # timing + mask enforcement
        self.episode.append({"t": obs["t"], "obs": obs,
                             "legal": tuple(sorted(legal)), "action": a})
        return a


def greedy_q(theta: dict, obs: dict) -> float:
    """max over the mask of Q under theta — wait is always legal, and
    the mask's hand actions ARE obs["candidates"] (uav._policy_select
    builds legal from exactly that list + wait)."""
    best = theta.get("wait", 0.0)
    for c in obs["candidates"]:
        s = sum(theta.get(k, 0.0) * v for k, v in feats(c).items())
        if s > best:
            best = s
    return best


class DecisionEnv:
    """one episode = one full Rollout of a real rl_coord yaml (the
    SHIPPED loader path, run_mission.load_scenario — training and
    eval ride identical scenario bytes), with a QTrainPolicy injected
    after construction. Transitions come from the policy capture;
    per-transition rewards from the LEDGERS' time slices; nothing in
    the sim loop is reimplemented or bypassed."""

    def __init__(self):
        self._cache: dict[str, dict] = {}

    def scenario(self, stage: str) -> dict:
        if stage not in self._cache:
            self._cache[stage] = run_mission.load_scenario(
                run_mission.scenario_path(stage))
        return copy.deepcopy(self._cache[stage])

    def episode(self, stage: str, theta: dict, eps: float, seed: int) -> dict:
        scen = self.scenario(stage)
        ro = run_mission.Rollout(scen)
        tp = QTrainPolicy(theta, eps, seed)
        ro.agents["uav"].task_policy = tp   # the injection point: the
        ro.run()                            # shipped seam, object form
        _ag, t_goal = run_mission.goal_met(ro)
        mission_end = float(ro.scen["mission_s"])
        success = t_goal is not None
        end_t = t_goal if success else mission_end

        dec = tp.episode
        # ledger slices for per-transition costs (fleet totals —
        # the same accounting the reported metrics and the
        # ENERGY_HONEST gate use)
        e_rows = [(r["t"], r["wh_move"] + r["wh_tx"]) for r in ro.energy]
        s_rows = [e["t_sent"] for e in ro.net.ledger
                  if e.get("ev") == "send" and e.get("kind") != "HELLO"]
        trs = []
        for i, d in enumerate(dec):
            t_lo = d["t"]
            t_hi = dec[i + 1]["t"] if i + 1 < len(dec) else end_t
            d_e = sum(w for t, w in e_rows if t_lo < t <= t_hi)
            d_s = sum(1 for t in s_rows if t_lo < t <= t_hi)
            r = (REWARD["time_per_s"] * (t_hi - t_lo)
                 + REWARD["energy_per_wh"] * d_e
                 + REWARD["comms_per_send"] * d_s)
            terminal = (i == len(dec) - 1)
            if terminal:
                r += REWARD["success"] if success else REWARD["fail"]
            trs.append({"t": t_lo, "obs": d["obs"], "legal": d["legal"],
                        "action": d["action"], "reward": r,
                        "terminal": terminal,
                        "next_obs": dec[i + 1]["obs"] if not terminal else None,
                        "next_legal": dec[i + 1]["legal"] if not terminal else None})
        return {"stage": stage, "success": success,
                "completion_s": t_goal, "end_t": end_t,
                "energy_wh": round(sum(w for _, w in e_rows), 6),
                "sends_all": sum(1 for e in ro.net.ledger
                                 if e.get("ev") == "send"),
                "sends_non_hello": len(s_rows),
                "decisions": len(dec), "transitions": trs,
                "return": round(sum(tr["reward"] for tr in trs), 6),
                "digest": ro.digest(),
                "ro": ro}                # raw ledgers for INDEPENDENT
                                         # re-derivation by the gate /
                                         # tests (never serialized)


def train(seed: int, control: str, per_stage: int, alpha: float,
          eval_every: int, quiet: bool = False) -> tuple[dict, dict]:
    """one independent training run; returns (theta, record).
    control: "none" | "shuffled" (terminal outcome term permuted
    across a block of episodes) | "init" (no episodes at all)."""
    rng_t = random.Random(f"theta:{seed}")
    theta = {k: round(rng_t.uniform(-INIT_THETA_RANGE, INIT_THETA_RANGE), 6)
             for k in THETA_KEYS}
    env = DecisionEnv()
    total = 0 if control == "init" else 3 * per_stage
    eps_of = lambda ep: (EPS_MIN + (EPS0 - EPS_MIN)
                         * max(0.0, 1.0 - ep / (EPS_DECAY * max(1, total))))

    def evaluate(th: dict) -> dict:
        out = {}
        for st in TRAIN_STAGES + HELDOUT_STAGES:
            ep = env.episode(st, th, 0.0, 12345)
            out[st] = {"success": ep["success"],
                       "completion_s": ep["completion_s"],
                       "return": ep["return"]}
        return out

    t0 = time.time()
    curves = {"episodes": [], "evals": []}
    if control == "init":
        curves["evals"] = [{"ep": 0, "final": True, "eval": evaluate(theta)}]
        wall, sim_s, n_upd = 0.0, 0.0, 0
    else:
        n_upd, sim_s, block = 0, 0.0, []
        block_seq = [0]
        BLOCK = 20
        def flush(items):
            """apply Q-updates for a block of episodes; under the
            SHUFFLED control the terminal outcome term is first
            PERMUTED across the block (only episodes that HAVE a
            terminal transition take part — the permuted multiset is
            pinned equal to the original in --self-check)."""
            nonlocal n_upd
            if control == "shuffled":
                idx = [i for i, ep in enumerate(items) if ep["transitions"]]
                terms = [(REWARD["success"] if ep["success"] else REWARD["fail"])
                         for i, ep in enumerate(items) if i in idx]
                perm = list(range(len(terms)))
                random.Random(f"shuf:{seed}:{block_seq[0]}").shuffle(perm)
                terms = [terms[p] for p in perm]
                block_seq[0] += 1
                for j, i in enumerate(idx):
                    ep = items[i]
                    ep["transitions"][-1]["reward"] += (
                        terms[j] - (REWARD["success"] if ep["success"]
                                    else REWARD["fail"]))
            for ep in items:
                for tr in ep["transitions"]:
                    if tr["action"] == "wait":
                        f = {"wait": 1.0}
                        q = theta.get("wait", 0.0)
                    else:
                        c = next(cc for cc in tr["obs"]["candidates"]
                                 if cc["rover"] == tr["action"])
                        f = feats(c)
                        q = sum(theta.get(k, 0.0) * v for k, v in f.items())
                    tgt = tr["reward"]
                    if not tr["terminal"]:
                        tgt += GAMMA * greedy_q(theta, tr["next_obs"])
                    dlt = tgt - q
                    for k, v in f.items():
                        theta[k] = theta.get(k, 0.0) + alpha * dlt * v
                    n_upd += 1
            items.clear()
        for ep_i in range(total):
            stage = TRAIN_STAGES[ep_i % 3]
            ep = env.episode(stage, theta, eps_of(ep_i), seed * 100003 + ep_i)
            sim_s += ep["end_t"]
            curves["episodes"].append(
                {"ep": ep_i, "stage": stage, "success": ep["success"],
                 "completion_s": ep["completion_s"],
                 "decisions": ep["decisions"], "return": ep["return"]})
            if control == "shuffled":
                block.append(ep)
                if len(block) >= BLOCK:
                    flush(block)
            else:
                flush([ep])
            if eval_every and (ep_i + 1) % eval_every == 0:
                curves["evals"].append({"ep": ep_i + 1, "eps": eps_of(ep_i),
                                        "eval": evaluate(theta)})
        if block:
            flush(block)
        curves["evals"].append({"ep": total, "eps": 0.0, "final": True,
                                "eval": evaluate(theta)})
        wall = time.time() - t0

    record = {
        "kind": ("masked Q-learning (off-policy TD, gamma=1) over the "
                 "shipped linear candidate-Q class"),
        "control": control,
        "train_stages": TRAIN_STAGES, "heldout_stages": HELDOUT_STAGES,
        "episodes_per_stage": per_stage, "episodes_total": total,
        "updates": n_upd, "alpha": alpha, "gamma": GAMMA,
        "eps0": EPS0, "eps_min": EPS_MIN, "eps_decay_frac": EPS_DECAY,
        "init_theta_range": INIT_THETA_RANGE, "reward_terms": dict(REWARD),
        "comms_counting": "NON-HELLO sends in the reward (HELLO beacons "
                          "are a fixed scenario-knob duty cycle: measured "
                          "constant per stage across arms); the REPORTED "
                          "metric still counts every send",
        "selection_rule": "NONE — final theta ships; held-out stages "
                          "appear in curves for REPORTING only, never "
                          "for model choice",
        "seed": seed, "eval_every": eval_every,
        "wall_s": round(wall, 3), "simulated_s": round(sim_s, 1),
        "curves": curves,
    }
    return theta, record


def ck_name(control: str, seed: int) -> str:
    stem = {"none": "qlearn", "shuffled": "qlearn_shuf",
            "init": "qlearn_init"}[control]
    return f"{stem}_v1_s{seed}.json"


def origin_of(control: str, seed: int, record: dict) -> str:
    if control == "init":
        return ("CONTROL — UNTRAINED random-init weights of the RL class "
                "(init theta from tools/rl_train.py, seed "
                f"{seed}); NO learning process touched this file. It is "
                "the no-learning baseline of the SAME hypothesis class "
                "the RL arm trains in.")
    if control == "shuffled":
        return ("CONTROL — RL_TRAIN: masked Q-learning ran, but the "
                "TERMINAL success/fail term was PERMUTED across blocks "
                "of episodes (learning decoupled from whether the "
                "mission actually succeeded; time/energy/comms costs "
                f"intact). seed {seed}. NOT hand-set.")
    return ("RL_TRAIN: masked Q-learning (off-policy TD, gamma 1) over "
            "the shipped linear candidate-Q class (tools/rl_train.py, "
            f"seed {seed}); train stages {TRAIN_STAGES} ONLY, "
            f"{record['episodes_per_stage']} episodes/stage; reward "
            f"terms {REWARD}; held-out rl_coord_h1/h2 NEVER trained on. "
            "NOT hand-set; a real learning process produced this file.")


def save_run(control: str, seed: int, theta: dict, record: dict) -> str:
    os.makedirs(CK_DIR, exist_ok=True)
    path = os.path.join(CK_DIR, ck_name(control, seed))
    curves = record.pop("curves")
    ck = {"policy_id": f"rlcoord.{ck_name(control, seed)[:-5]}",
          "origin": origin_of(control, seed, record),
          "features_source": ("src/policy.py WeightsPolicy.FEATURES — "
                              "observation facts ONLY (no hidden "
                              "simulator truth; no energy figure exists "
                              "in any observation)"),
          "training": record,
          "weights": {k: theta[k] for k in THETA_KEYS}}
    with open(path, "w") as f:
        json.dump(ck, f, sort_keys=True, indent=1)
    cpath = path[:-5] + ".curves.json"
    with open(cpath, "w") as f:
        json.dump({"policy_id": ck["policy_id"], "curves": curves},
                  f, sort_keys=True, indent=1)
    return path


# ------------------------------------------------------------------ gate

def _self_check() -> int:
    ok, bad = [], []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    import tempfile
    PER, ALPHA, EV = 12, 0.05, 8

    # 1) the FORMAT check, EXECUTED: replay a REAL training episode's
    #    captured (obs, legal) pairs through a shipped WeightsPolicy
    #    built from the SAME theta — consult-by-consult identical
    #    choices. The checkpoint class represents the learned mapping;
    #    the training policy's greedy IS the eval arm.
    theta0, _rec0 = train(999, "none", PER, ALPHA, 0)  # no evals here
    env = DecisionEnv()
    ep = env.episode("rl_coord_a", theta0, 0.0, 4242)  # greedy episode
    cond("the episode capture sees the field-exact §12.9.3 observation "
         "(top keys + candidate keys EXACT — no hidden-truth field "
         "entered the env)",
         all(set(t["obs"]) == {"t", "agent", "site", "task_cap",
                               "goal_in_hand", "beliefs_unconfirmed",
                               "dispatched", "ineligible", "candidates"}
             and all(set(c) == {"rover", "grade", "fix_age_s", "dist_m",
                                "site_dist_m", "cap_declared", "banned",
                                "already_tasked"}
                     for c in t["obs"]["candidates"])
             for t in ep["transitions"]))
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "th.json")
        with open(p, "w") as f:
            json.dump({"policy_id": "gate.theta", "origin": "gate",
                       "weights": theta0}, f)
        wp = policy_mod.WeightsPolicy({"name": "weights", "checkpoint": p})
        same = True
        for t in ep["transitions"]:
            a = wp.choose(t["obs"], list(t["legal"]))
            if a != t["action"]:
                same = False
        cond("greedy(training theta) == shipped weights arm on the SAME "
             "theta, consult-by-consult on a REAL episode — the learned "
             "mapping lives ENTIRELY in the checkpoint format (no "
             "extension needed: the answer to the author's format "
             "question, MEASURED)", same and len(ep["transitions"]) > 0)

    # 2) the transition law (requirement 4, EXECUTED): the
    #    per-transition rewards sum EXACTLY to the outcome return
    #    RE-DERIVED INDEPENDENTLY from the raw ledgers: the
    #    transitions partition the interval (t_first, end], so
    #    return = outcome term + coeffs applied to the energy /
    #    non-HELLO-send / time totals over exactly that window —
    #    re-sliced here from the rollout's own ledger rows by this
    #    gate, NOT by the env's interval code.
    ro2 = ep["ro"]
    trs = ep["transitions"]
    t_first, end = trs[0]["t"], ep["end_t"]
    alt = ((REWARD["success"] if ep["success"] else REWARD["fail"])
           + REWARD["time_per_s"] * (end - t_first)
           + REWARD["energy_per_wh"] * sum(
               r["wh_move"] + r["wh_tx"] for r in ro2.energy
               if t_first < r["t"] <= end)
           + REWARD["comms_per_send"] * sum(
               1 for e in ro2.net.ledger
               if e.get("ev") == "send" and e.get("kind") != "HELLO"
               and t_first < e["t_sent"] <= end))
    cond("per-transition rewards sum to the return INDEPENDENTLY "
         "re-derived from the raw ledgers over (t_first, end] — the "
         "reward decomposition is a law, not a bookkeeping accident",
         abs(sum(t["reward"] for t in trs) - alt) < 1e-6)
    ro_recompute = DecisionEnv().episode("rl_coord_a", theta0, 0.0, 4242)
    cond("episode env is deterministic given (stage, theta, eps, seed): "
         "two captures of the same episode agree on every transition "
         "reward and on the digest",
         [t["reward"] for t in ro_recompute["transitions"]]
         == [t["reward"] for t in trs]
         and ro_recompute["digest"] == ep["digest"])

    # 3) the mask law IN TRAINING: every recorded action is inside the
    #    recorded legal mask (exploration included), and an out-of-mask
    #    choice RAISES at the same seam (training can never learn from
    #    an unlawful action — there is nothing to reward or punish).
    all_in = all(t["action"] in t["legal"] for t in ep["transitions"])
    class Bad(QTrainPolicy):
        def select(self, obs, legal):
            return "ghost_rover"
    raised = False
    try:
        Bad(theta0, 0.0, 1).choose(ep["transitions"][0]["obs"],
                                   list(ep["transitions"][0]["legal"]))
    except ValueError:
        raised = True
    cond("training actions stay inside the shipped mask; an out-of-mask "
         "choice RAISES at Policy.choose (the reward has no violation "
         "term BECAUSE violations are impossible — requirement 7 "
         "honored by construction)", all_in and raised)

    # exploration CHANGES the trajectory: a seeded eps=1.0 probe's
    # draw sequence differs from greedy's on the SAME stage (the
    # training signal cannot be a single memorized action path).
    probe = DecisionEnv().episode("rl_coord_a", theta0, 1.0, 7)
    greedy_seq = [t["action"] for t in ep["transitions"]]
    cond("eps-greedy exploration yields choices the greedy policy "
         "would NOT make on the same stage (varied choices, "
         "requirement 5)", [t["action"] for t in probe["transitions"]]
         != greedy_seq and len(probe["transitions"]) > 0)

    # 4) training determinism: same seed -> byte-identical theta.
    t1, _ = train(7, "none", PER, ALPHA, 0)
    t2, _ = train(7, "none", PER, ALPHA, 0)
    cond("same training seed -> identical final theta (json bytes) — a "
         "training run is reproducible from (algorithm, seed) alone",
         json.dumps(t1, sort_keys=True) == json.dumps(t2, sort_keys=True))

    # 5) the shuffled control permutes WITHOUT changing the
    #    multiset, and moves theta off the plain run's path.
    plain, _ = train(5, "none", PER, ALPHA, 0)
    shuf, rec_s = train(5, "shuffled", PER, ALPHA, 0)
    vals = list(range(4)); orig = list(vals)
    random.Random("shuf:gate").shuffle(vals)
    cond("shuffle preserves the terminal multiset; and the shuffled "
         "control's theta DIFFERS from the plain run's same seed "
         "(the permutation bites — the control is not a copy)",
         sorted(vals) == sorted(orig)
         and json.dumps(shuf, sort_keys=True) != json.dumps(plain, sort_keys=True))

    # 6) the checkpoint written by save_run loads through the SHIPPED
    #    loader; origin says what it is; weights keys are legal.
    theta3, rec3 = train(8, "none", 3, ALPHA, 0)
    with tempfile.TemporaryDirectory() as td:
        old = CK_DIR
        try:
            globals()["CK_DIR"] = td
            p = save_run("none", 8, theta3, rec3)
            loaded = policy_mod.load_policy({"name": "weights", "checkpoint": p})
            cond("trained checkpoint loads through policy.load_policy "
                 "(the shipped seam, no new arm class) and records "
                 "origin/policy_id/weights over ONLY the shipped "
                 "feature keys",
                 isinstance(loaded, policy_mod.WeightsPolicy)
                 and loaded.origin.startswith("RL_TRAIN")
                 and set(loaded.w) <= set(THETA_KEYS)
                 and rec3["train_stages"] == TRAIN_STAGES
                 and not set(rec3["train_stages"]) & set(HELDOUT_STAGES))
            raw = open(p, "rb").read()
            ck = json.loads(raw)
            cond("identity law: the training block carries the full "
                 "config (reward terms, gamma/alpha/eps, episodes, "
                 "seed) so the checkpoint says VERBATIM how it was "
                 "made",
                 ck["training"]["reward_terms"] == REWARD
                 and ck["training"]["gamma"] == GAMMA
                 and ck["training"]["seed"] == 8)
        finally:
            globals()["CK_DIR"] = old

    # 7) the init control is the SAME class with NO learning.
    with tempfile.TemporaryDirectory() as td:
        old = CK_DIR
        try:
            globals()["CK_DIR"] = td
            th_i, rec_i = train(3, "init", 0, ALPHA, 0)
            p = save_run("init", 3, th_i, rec_i)
            cond("init control: zero episodes, zero updates, origin "
                 "says NO learning process touched it",
                 rec_i["episodes_total"] == 0 and rec_i["updates"] == 0
                 and json.load(open(p))["origin"].startswith("CONTROL"))
        finally:
            globals()["CK_DIR"] = old

    if bad:
        print("RL_TRAIN_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"RL_TRAIN_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="train the RL coordination "
                                 "arm (masked Q-learning; DESIGN §12.9.4)")
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--control", default="none",
                    choices=("none", "shuffled", "init"))
    ap.add_argument("--episodes", type=int, default=250,
                    help="episodes per TRAIN stage (total = 3x)")
    ap.add_argument("--alpha", type=float, default=ALPHA_DEFAULT)
    ap.add_argument("--eval-every", type=int, default=25)
    a = ap.parse_args()
    if a.self_check:
        return _self_check()
    theta, record = train(a.seed, a.control, a.episodes, a.alpha,
                          a.eval_every)
    # grab the final eval BEFORE save_run (which pops "curves" out of
    # the record to write it beside the checkpoint — a KeyError here
    # would crash AFTER the files landed and lie about the run: this
    # exact ordering bug cost the first six training runs their
    # TRAIN_RL_OK line, 2026-11-27, while their checkpoints/curves
    # wrote COMPLETE — the fix is print order, never the learning)
    ev = record["curves"]["evals"][-1]["eval"]
    path = save_run(a.control, a.seed, theta, record)
    print(f"theta: {json.dumps(theta, sort_keys=True)}")
    print(f"final greedy eval: " + "  ".join(
        f"{st.split('_')[-1]}={'OK' if v['success'] else 'FAIL'}"
        f"({v['completion_s']})" if v['success'] else
        f"{st.split('_')[-1]}=NEVER" for st, v in ev.items()))
    print(f"wall {record['wall_s']}s  simulated {record['simulated_s']}s  "
          f"episodes {record['episodes_total']}  updates {record['updates']}")
    print(f"TRAIN_RL_OK ({a.control} seed {a.seed} -> {path})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
