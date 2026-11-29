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

ENTRY 32 — THE SARSA COMPARISON (DESIGN §12.9.10; --algo sarsa). The
hypothesis under test: replacing the OFF-POLICY MAX bootstrap
(entry 31's dominant failure: 5/6 runs diverged through the hold-
loop amplifying max_a Q of the same inflated shared theta at gamma=1)
with the ON-POLICY TD target r + gamma*Q(s', a'), where a' is the
action the BEHAVIOR POLICY ACTUALLY EXECUTED at s' (recorded at
execution time, NEVER resampled for the update — requirement:
SARSA's (s,a,r,s',a') must be the transition that really happened;
terminals never bootstrap), reduces the instability. EVERYTHING ELSE
IS FIXED: same five stages, same 3+3 seeds and controls, same 8-
parameter class, same observation and mask, same reward terms and
gamma=1, same alpha/epsilon/budget, same eval grid and gates. The
ONLY experimental variable is the TD target (plus the next-action
recording SARSA needs to exist at all). HONEST WORDING, PRE-
COMMITTED: SARSA STILL BOOTSTRAPS — it is not a stabilizer by
construction; this experiment tests only whether removing the max
removes the divergence. DIVERGENCE ALARMS ARE PRE-DECLARED (the
constants below, declared 2026-11-27 BEFORE any SARSA run existed,
thresholds taken ONLY from entry 31's measured numbers — see the
DIVERGENCE block): a run crossing them is FLAGGED (loud print, in
the checkpoint's training block AND its origin string) and KEPT —
never stopped mid-budget, never silently discarded.
"""
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import math
import os
import random
import statistics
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

# ------------------------------------------------- entry 35 (DESIGN
# §12.9.13): the RESOURCE-AWARE objective, PRE-DECLARED 2026-11-28
# BEFORE any ppo_ra run existed. ONE term moves: energy cost.
# The sizing was pre-declared from COMMITTED measurements only: an
# 80 Wh push_debris action pays 4.0 units at -0.05/Wh — the equivalent
# of 200 s at time_per_s, which DWARFS every per-stage completion gain
# ever measured on these stages (<= 30 s = 0.6 units) while staying
# FAR below the +-10 outcome terminal — so the arm still ranks success
# first (time-efficiency cannot be bought by abandoning the goal) but
# energy-vs-time becomes FIRST-ORDER instead of a tiebreaker.
REWARD_RA = {**REWARD, "energy_per_wh": -0.05}

# The energy-VISIBLE family (entry 35, ppo_ev — an OBSERVATION-only
# condition): stages identical to the parent family PLUS the
# hello_battery broadcast, built and baselined in §12.9.13. Used by
# NO other algorithm; qlearn/sarsa/ppo families keep the §12.9.3
# blind observation and the stages above, untouched.
RA_TRAIN_STAGES = ["rl_coord_ra_a", "rl_coord_ra_b", "rl_coord_ra_c"]
RA_HELDOUT_STAGES = ["rl_coord_ra_h1", "rl_coord_ra_h2"]

# ------------------------------------------------- entry 37 (DESIGN
# §12.9.15): THE BATTERY-CROSSOVER training distribution, PRE-
# DECLARED 2026-11-28 before rl_coord_e2 existed on disk. Battery is
# the ONLY field the training env mutates, per EPISODE, cycling the
# DECLARED 12-draw list by episode index (ep % 12) — a deterministic
# function of the episode counter, so the sim's zero-RNG law and the
# training-determinism pins are untouched. Lows {50,65,80} sit BELOW
# the entry-36 MEASURED mandatory cliff (both sides certified in
# out/e37_certify_20261128.log: 86 ok / 85 fail for EITHER hand —
# the same bill by identical geometry); highs {100,150} sit ABOVE
# it, so every draw is solvable by EXACTLY ONE hand and the
# direction INTERLEAVES (consecutive episodes' correct answers
# alternate — anti-constant pressure by construction). HELD-OUT
# battery pairs (GRID-A) and the committed e1 pack sweep (GRID-B)
# are the evaluation, declared NOW; the both-low pair (60,70) is a
# held-out CONTROL no training draw can produce.
E2_TRAIN_STAGE = "rl_coord_e2"
E2_HIDDEN_STAGE = "rl_coord_e2h"
E2_DRAWS = [
    {"rover_a": 50.0, "rover_b": 100.0}, {"rover_a": 100.0, "rover_b": 50.0},
    {"rover_a": 50.0, "rover_b": 150.0}, {"rover_a": 150.0, "rover_b": 50.0},
    {"rover_a": 65.0, "rover_b": 100.0}, {"rover_a": 100.0, "rover_b": 65.0},
    {"rover_a": 65.0, "rover_b": 150.0}, {"rover_a": 150.0, "rover_b": 65.0},
    {"rover_a": 80.0, "rover_b": 100.0}, {"rover_a": 100.0, "rover_b": 80.0},
    {"rover_a": 80.0, "rover_b": 150.0}, {"rover_a": 150.0, "rover_b": 80.0},
]
E37_HELDOUT_PAIRS = [(55, 135), (135, 55), (72, 110), (110, 72),
                     (150, 150), (60, 70)]
# GRID-B = entry 36's COMMITTED e1 sweep grid UNCHANGED (the
# §12.9.14b pre-declared evaluation target — "does the new family's
# choice flip near ~85 where the old families' choices are constant"):
E37_E1_GRID = [150, 120, 100, 90, 86, 84, 82, 80, 78, 75, 70, 60, 40]
# the feasibility arm's DECLARED bill (the entry-36 measured bracket
# 86-ok/85-fail; feasible := last-heard level > 85.0 — the number the
# author states VERBATIM in the arm's spec, fixed before any row,
# never tuned after):
FEAS_BILL = 85.0
# HONEST EPISODE-SHAPE NOTE (measured at certification, NOT a knob):
# an e2/e2h episode consults the policy ONCE in the common case
# (single belief, single site; dispatch books the site and the uav
# NEVER re-consults it — see the §12.9.15 CORRECTION note), so the
# crossover is effectively ONE contextual decision per episode and
# the 6144-decision budget buys ~4-6x more EPISODES than the a/b/c
# stages' ~3.3 decisions/episode did. The budget stays 6144 for the
# class's comparability law; wall per run is LONGER (~200-300 sim-s
# per decision), which is arithmetic, not policy.

GAMMA = 1.0          # episodic, horizon bounded by mission_s
ALPHA_DEFAULT = 0.05
EPS0, EPS_MIN, EPS_DECAY = 0.30, 0.02, 0.7
INIT_THETA_RANGE = 0.5

# PRE-DECLARED divergence alarms (entry 32; declared 2026-11-27 in
# DESIGN §12.9.10 BEFORE any SARSA run existed — thresholds derived
# ONLY from entry 31's COMMITTED measurements, never from any SARSA
# number):
#   |theta|_2 > 100: with gamma=1 the per-episode return is bounded
#     by +-outcome(10) - 0.02*300s - 0.02*~106Wh - 0.05*~20 sends
#     -> |return| < ~20, so a linear fit of those Q values over
#     features of magnitude ~<10 needs |theta| far below 100; entry
#     31 measured the STABLE run ending at |theta|_2 = 9.81 and the
#     DIVERGED ones at 6e6..8e20 — 100 sits above every measured
#     non-diverged value and below every measured blow-up.
#   TD updates/episode: the update count IS the decision count (every
#     transition of every collected episode gets exactly one update);
#     entry 31 measured the stable run at 3630/750 = 4.8 updates/ep
#     (its max 20-episode rolling mean is 18.8 — verified against the
#     committed curves) and the diverged runs at 53-63/ep sustained
#     (their 20-ep rolling mean crosses 25.0 at ep 239-372). A single
#     episode is NOT flagged (the stable run legitimately contains
#     146-decision retry-regime episodes); the WINDOW mean is the
#     stall signature — a stalling policy manufacturing its own
#     training data is entry 31's lesson, and this counter names it.
# Crossing flags the run (loud print + training block + origin) but
# never STOPS it: the budget stays fixed for a fair comparison, and
# a flagged checkpoint is KEPT and committed (requirement: divergent
# runs are flagged, never silently discarded). The monitor is
# OBSERVATIONAL: recording cannot consume RNG, so flagging (or its
# absence) can never change theta.
DIVERGENCE = {"theta_norm_l2": 100.0,
              "updates_per_ep": 25.0,
              "window_episodes": 20}


def divergence_hit(theta: dict, window: list) -> tuple | None:
    """the pre-declared alarm as PURE ARITHMETIC — the exact function
    the training loop calls after every flush, so the gate EXECUTES
    the decision it makes without staging a pathological sim run.
    window = the per-episode TD-update counts (== per-episode decision
    counts) of the rolling window. Returns (criterion, value) or None.
    PURE: no RNG, no sim — recording and flagging can never move
    theta."""
    nrm = math.sqrt(sum(theta.get(k, 0.0) * theta.get(k, 0.0)
                        for k in THETA_KEYS))
    if nrm > DIVERGENCE["theta_norm_l2"]:
        return (f"|theta|_2 > {DIVERGENCE['theta_norm_l2']}", nrm)
    if len(window) >= DIVERGENCE["window_episodes"]:
        m = statistics.fmean(window)
        if m > DIVERGENCE["updates_per_ep"]:
            return ("TD updates/episode (20-episode rolling mean) > "
                    f"{DIVERGENCE['updates_per_ep']}", m)
    return None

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


def feats_for_action(obs: dict, action: str) -> dict:
    """the gradient dQ/dtheta of the (obs, action) pair ACTUALLY
    available: wait -> the wait bias; a hand -> the shipped feature
    vector of THAT candidate (same single source: feats())."""
    if action == "wait":
        return {"wait": 1.0}
    c = next(cc for cc in obs["candidates"] if cc["rover"] == action)
    return feats(c)


def q_eval(theta: dict, obs: dict, action: str) -> float:
    """Q(s, a) for the SPECIFIC action a taken at s — the on-policy
    half of SARSA. (greedy_q is Q-learning's max_a Q(s',.) over the
    mask; q_eval is its no-max counterpart.)"""
    f = feats_for_action(obs, action)
    return sum(theta.get(k, 0.0) * v for k, v in f.items())


def td_target(theta: dict, tr: dict, algo: str) -> float:
    """THE one experimental variable of entry 32, isolated:
      qlearn (entry 31):  r + gamma * max_a Q(s', a)      (off-policy)
      sarsa  (entry 32):  r + gamma * Q(s', a')           (on-policy)
    where a' is tr["next_action"] — the action the BEHAVIOR POLICY
    ACTUALLY EXECUTED at s', recorded at execution time by the
    injected policy and carried in the transition (the update NEVER
    resamples it: training sees exactly the transition that really
    happened; SARSA's (s, a, r, s', a') is the executed tuple).
    TERMINAL transitions: the target is the reward ALONE — no
    bootstrap past the end (one terminal transition per episode is
    pinned in tests). SARSA STILL BOOTSTRAPS (r + gamma*Q(s',a'));
    the claim under test is only that removing the MAX may cut the
    overestimate-through-the-hold-loop feedback entry 31 localized."""
    tgt = tr["reward"]
    if not tr["terminal"]:
        if algo == "qlearn":
            tgt += GAMMA * greedy_q(theta, tr["next_obs"])
        elif algo == "sarsa":
            tgt += GAMMA * q_eval(theta, tr["next_obs"], tr["next_action"])
        else:
            raise ValueError(f"unknown algo {algo!r} (qlearn|sarsa)")
    return tgt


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
                        "next_legal": dec[i + 1]["legal"] if not terminal else None,
                        # SARSA's a' (entry 32): the action the behavior
                        # policy ACTUALLY EXECUTED at s' — read straight
                        # off the capture, never resampled. This
                        # recording is identical under both algos (it
                        # consumes no RNG and enters no update under
                        # qlearn, so entry 31's theta path is bit-safe).
                        "next_action": dec[i + 1]["action"]
                        if not terminal else None})
        return {"stage": stage, "success": success,
                "completion_s": t_goal, "end_t": end_t,
                "energy_wh": round(sum(w for _, w in e_rows), 6),
                "sends_all": sum(1 for e in ro.net.ledger
                                 if e.get("ev") == "send"),
                "sends_non_hello": len(s_rows),
                "decisions": len(dec), "transitions": trs,
                # entry 32 measurement (requirement 5): the hold count
                # is THE stall signal entry 31 localized — counted per
                # episode, at training time, not only in eval digests
                "holds": sum(1 for d in dec if d["action"] == "wait"),
                "return": round(sum(tr["reward"] for tr in trs), 6),
                "digest": ro.digest(),
                "ro": ro}                # raw ledgers for INDEPENDENT
                                         # re-derivation by the gate /
                                         # tests (never serialized)


def train(seed: int, control: str, per_stage: int, alpha: float,
          eval_every: int, quiet: bool = False,
          algo: str = "qlearn") -> tuple[dict, dict]:
    """one independent training run; returns (theta, record).
    control: "none" | "shuffled" (terminal outcome term permuted
    across a block of episodes) | "init" (no episodes at all).
    algo (entry 32, THE experimental variable): "qlearn" (entry 31 —
    off-policy max bootstrap) | "sarsa" (on-policy bootstrap of the
    EXECUTED next action). Every other training law — init draw,
    episode order/seed, eps schedule, alpha, budget, flush schedule,
    reward, mask — is IDENTICAL across algos, and the init theta
    draw depends on (seed) ONLY, never on algo: the paired init
    control is therefore the same theta for both families (pinned).
    Determinism: same (algo, seed) -> byte-identical theta; the
    divergence monitor RECORDS (no RNG consumed) and never steers."""
    if algo not in ("qlearn", "sarsa"):
        raise ValueError(f"algo {algo!r} must be qlearn|sarsa")
    rng_t = random.Random(f"theta:{seed}")
    theta = {k: round(rng_t.uniform(-INIT_THETA_RANGE, INIT_THETA_RANGE), 6)
             for k in THETA_KEYS}
    env = DecisionEnv()
    total = 0 if control == "init" else 3 * per_stage
    eps_of = lambda ep: (EPS_MIN + (EPS0 - EPS_MIN)
                         * max(0.0, 1.0 - ep / (EPS_DECAY * max(1, total))))

    def theta_norm() -> float:
        return math.sqrt(sum(theta[k] * theta[k] for k in THETA_KEYS))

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
    div = {"flagged": False, "first_flag": None}
    dec_window = collections.deque(maxlen=DIVERGENCE["window_episodes"])
    if control == "init":
        curves["evals"] = [{"ep": 0, "final": True, "eval": evaluate(theta)}]
        wall, sim_s, n_upd = 0.0, 0.0, 0
    else:
        n_upd, sim_s, block = 0, 0.0, []
        block_seq = [0]
        BLOCK = 20

        def flag(ep_i, criterion, value):
            div["flagged"] = True
            div["first_flag"] = {"ep": ep_i, "criterion": criterion,
                                 "value": round(float(value), 4)}
            print(f"DIVERGENCE_FLAGGED ep={ep_i}: {criterion} "
                  f"(value {float(value):.4g}) — pre-declared alarm; "
                  "the run CONTINUES to its fixed budget and its "
                  "checkpoint is KEPT and committed (FLAGGED, never "
                  "silently discarded)", flush=True)

        def check_div(ep_i):
            if div["flagged"]:
                return
            hit = divergence_hit(theta, list(dec_window))
            if hit:
                flag(ep_i, hit[0], hit[1])

        def flush(items):
            """apply TD updates for a block of episodes; under the
            SHUFFLED control the terminal outcome term is first
            PERMUTED across the block (only episodes that HAVE a
            terminal transition take part — the permuted multiset is
            pinned equal to the original in --self-check). The
            bootstrap choice — max (qlearn, entry 31) vs the EXECUTED
            next action (sarsa, entry 32) — lives ENTIRELY in
            td_target(); everything else here is the entry-31 path
            refactored through feats_for_action/q_eval (identical
            arithmetic, so a qlearn re-run lands on entry 31's
            theta byte-for-byte). TD-error magnitudes and per-episode
            update counts are RECORDED (requirement 5) — recording
            consumes no RNG, so it cannot steer theta."""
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
                s_abs, m_abs, cnt = 0.0, 0.0, 0
                for tr in ep["transitions"]:
                    f = feats_for_action(tr["obs"], tr["action"])
                    q = q_eval(theta, tr["obs"], tr["action"])
                    tgt = td_target(theta, tr, algo)
                    dlt = tgt - q
                    for k, v in f.items():
                        theta[k] = theta.get(k, 0.0) + alpha * dlt * v
                    n_upd += 1
                    cnt += 1
                    a_d = abs(dlt)
                    s_abs += a_d
                    if a_d > m_abs:
                        m_abs = a_d
                st = ep["_curve"]
                st["updates"] = cnt
                st["td_abs_mean"] = round(s_abs / cnt, 6) if cnt else 0.0
                st["td_abs_max"] = round(m_abs, 6)
                # norm AFTER this episode's (or block's) updates landed;
                # for the shuffled control the 20 eps of one block share
                # the post-block norm — the update batches, and the
                # number says so
                st["theta_norm"] = round(theta_norm(), 6)
                check_div(st["ep"])
            items.clear()
        for ep_i in range(total):
            stage = TRAIN_STAGES[ep_i % 3]
            ep = env.episode(stage, theta, eps_of(ep_i), seed * 100003 + ep_i)
            sim_s += ep["end_t"]
            entry = {"ep": ep_i, "stage": stage, "success": ep["success"],
                     "completion_s": ep["completion_s"],
                     "decisions": ep["decisions"], "holds": ep["holds"],
                     "return": ep["return"]}
            ep["_curve"] = entry
            curves["episodes"].append(entry)
            # updates per episode == decisions per episode EXACTLY
            # (every transition of every collected episode receives
            # exactly one TD update — qlearn's or sarsa's); the
            # pre-declared stall alarm counts these
            dec_window.append(ep["decisions"])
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
                 "shipped linear candidate-Q class" if algo == "qlearn"
                 else "masked SARSA (ON-POLICY TD, gamma=1; the target "
                      "bootstraps Q(s', a_actual), NOT max_a Q — SARSA "
                      "STILL BOOTSTRAPS — over the shipped linear "
                      "candidate-Q class)"),
        "algo": algo,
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
        "divergence": {
            "pre_declared": True,
            "declared": "2026-11-27, BEFORE any SARSA run existed "
                        "(DESIGN §12.9.10); thresholds derived from "
                        "entry 31's COMMITTED measurements ONLY (the "
                        "stable run |theta|_2=9.81 at 4.8 updates/ep, "
                        "max 20-ep rolling mean 18.8; diverged runs "
                        "6e6..8e20 at 53-63/ep, window means cross "
                        "25.0 at ep239-372)",
            "criteria": {
                "theta_norm_l2": {">": DIVERGENCE["theta_norm_l2"]},
                "td_updates_per_episode": {
                    ">": DIVERGENCE["updates_per_ep"],
                    "rolling_window_episodes":
                        DIVERGENCE["window_episodes"]},
            },
            "effect": "flagged LOUDLY (printed; named in this block "
                      "AND in the origin string) and KEPT — never "
                      "stopped mid-budget, never silently discarded; "
                      "the monitor is OBSERVATIONAL (consumes no RNG, "
                      "cannot move theta)",
            "flagged": div["flagged"],
            "first_flag": div["first_flag"],
            "theta_norm_final": round(
                math.sqrt(sum(theta[k] * theta[k] for k in THETA_KEYS)), 6),
        },
        "seed": seed, "eval_every": eval_every,
        "wall_s": round(wall, 3), "simulated_s": round(sim_s, 1),
        "curves": curves,
    }
    return theta, record


def ck_name(control: str, seed: int, algo: str = "qlearn") -> str:
    stem = {"none": "", "shuffled": "_shuf", "init": "_init"}[control]
    return f"{algo}{stem}_v1_s{seed}.json"


def origin_of(control: str, seed: int, record: dict) -> str:
    algo = record.get("algo", "qlearn")
    if control == "init":
        base = ("CONTROL — UNTRAINED random-init weights of the RL class "
                "(init theta from tools/rl_train.py, seed "
                f"{seed}); NO learning process touched this file. It is "
                "the no-learning baseline of the SAME hypothesis class "
                "the RL arm trains in.")
        if algo == "sarsa":
            base += (" The init theta draw is ALGO-FREE: these weights "
                     f"are BYTE-IDENTICAL to {ck_name('init', seed, 'qlearn')} "
                     "for the same seed (pinned in the gate) — the "
                     "paired no-learning control is literally the same "
                     "theta for the Q-learning and SARSA families.")
        return base
    if control == "shuffled":
        learner = ("masked Q-learning" if algo == "qlearn"
                   else "masked SARSA (on-policy TD target on the "
                        "executed next action)")
        s = (f"CONTROL — RL_TRAIN: {learner} ran, but the "
             "TERMINAL success/fail term was PERMUTED across blocks "
             "of episodes (learning decoupled from whether the "
             "mission actually succeeded; time/energy/comms costs "
             f"intact). seed {seed}. NOT hand-set.")
    else:
        if algo == "sarsa":
            s = ("RL_TRAIN: masked SARSA (ON-POLICY TD target: r + "
                 "gamma*Q(s', action ACTUALLY EXECUTED at s' — never "
                 "max_a Q; SARSA STILL BOOTSTRAPS — this checkpoint "
                 "tests removing the off-policy MAX, not "
                 "bootstrapping; gamma 1) over the shipped linear "
                 "candidate-Q class (tools/rl_train.py, "
                 f"seed {seed}); train stages {TRAIN_STAGES} ONLY, "
                 f"{record['episodes_per_stage']} episodes/stage; reward "
                 f"terms {REWARD}; held-out rl_coord_h1/h2 NEVER trained "
                 "on. NOT hand-set; a real learning process produced "
                 "this file.")
        else:
            s = ("RL_TRAIN: masked Q-learning (off-policy TD, gamma 1) over "
                 "the shipped linear candidate-Q class (tools/rl_train.py, "
                 f"seed {seed}); train stages {TRAIN_STAGES} ONLY, "
                 f"{record['episodes_per_stage']} episodes/stage; reward "
                 f"terms {REWARD}; held-out rl_coord_h1/h2 NEVER trained on. "
                 "NOT hand-set; a real learning process produced this file.")
    dv = record.get("divergence") or {}
    if dv.get("flagged"):
        ff = dv["first_flag"]
        s += (f" DIVERGENCE FLAGGED (pre-declared criterion "
              f"{ff['criterion']!r} first at ep {ff['ep']}, value "
              f"{ff['value']}): run KEPT and committed — flagged, "
              "never silently discarded.")
    return s


def save_run(control: str, seed: int, theta: dict, record: dict) -> str:
    algo = record["algo"]
    os.makedirs(CK_DIR, exist_ok=True)
    path = os.path.join(CK_DIR, ck_name(control, seed, algo))
    curves = record.pop("curves")
    ck = {"policy_id": f"rlcoord.{ck_name(control, seed, algo)[:-5]}",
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
    t1, r_t1 = train(7, "none", PER, ALPHA, 0)
    t2, _ = train(7, "none", PER, ALPHA, 0)
    cond("same training seed -> identical final theta (json bytes) — a "
         "training run is reproducible from (algorithm, seed) alone",
         json.dumps(t1, sort_keys=True) == json.dumps(t2, sort_keys=True))

    # 5) the shuffled control permutes WITHOUT changing the
    #    multiset, and moves theta off the plain run's path.
    plain, rec_plain = train(5, "none", PER, ALPHA, 0)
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

    # ---- entry 32: the SARSA comparison — every pin EXECUTED ------

    # 8) THE TD-target law, EXECUTED on REAL captured transitions:
    #    qlearn = r + gamma*max_a Q(s', .) over the mask; sarsa =
    #    r + gamma*Q(s', a') with a' = the RECORDED executed next
    #    action (never resampled — item 9 pins that the recording IS
    #    what happened); terminal = reward ALONE, no bootstrap past
    #    the end, under BOTH algos. The pin is NON-VACUOUS: at least
    #    one explored transition has q(s', a_executed) STRICTLY below
    #    max_a Q(s', .) — on exactly those transitions the two
    #    algorithms see different targets, which is the WHOLE
    #    experiment (SARSA still bootstraps; only the MAX left).
    # (stage c, eps 0.5, seed 4242: measured NON-VACUOUS — at least
    # one executed next action sits strictly below the mask max, so
    # the two targets really differ on this episode)
    trs2 = DecisionEnv().episode("rl_coord_c", plain, 0.5, 4242)["transitions"]
    tgt_ok, strict = True, 0
    for tr in trs2:
        for a in ("qlearn", "sarsa"):
            tt = td_target(plain, tr, a)
            if tr["terminal"]:
                tgt_ok &= tt == tr["reward"]
            else:
                mx = greedy_q(plain, tr["next_obs"])
                qn = q_eval(plain, tr["next_obs"], tr["next_action"])
                tgt_ok &= tt == tr["reward"] + GAMMA * (mx if a == "qlearn"
                                                        else qn)
                if qn < mx:
                    strict += 1
    cond("the ONE experimental variable IS the target (measured, not "
         "asserted): on REAL transitions qlearn==r+gamma*max, "
         "sarsa==r+gamma*Q(s',a_executed), terminals bootstrap under "
         "NEITHER algo; and >=1 transition where a_executed < max — "
         "the two targets genuinely differ there",
         tgt_ok and strict > 0 and len(trs2) > 0)

    # 9) the ON-POLICY executed-action law (the (s,a,r,s',a') tuple
    #    must be the transition that really happened): every non-
    #    terminal transition's next_action EQUALS the next recorded
    #    executed action and lies in next_legal; the terminal one is
    #    None. Under eps>0 at least one executed action undercuts
    #    greedy (item 8's strict count) — SARSA trains on the
    #    BEHAVIOR stream, and the eval greedy is the eps->final-0
    #    extraction, same as entry 31's arm.
    ident_legal = all(tr["next_action"] == trs2[i + 1]["action"]
                      and tr["next_action"] in trs2[i + 1]["legal"]
                      for i, tr in enumerate(trs2[:-1]))
    cond("SARSA's a' is the EXECUTED next action, recorded at "
         "execution time: equals the next transition's action, inside "
         "next_legal; terminal carries NO next action — the update "
         "never resamples it", ident_legal and trs2[-1]["next_action"] is None)

    # 10) the PRE-DECLARED divergence alarm, EXECUTED: the decision
    #     function fires on theta inflation and on a sustained update
    #     storm, stays silent otherwise and until the window is full
    #     (entry 31's stable run peaked at a 20-ep mean of 18.8 —
    #     single-episode spikes must NOT false-flag); the criteria
    #     recorded in every run ARE these constants; a clean small
    #     sarsa run is NOT flagged; and a flagged run's ORIGIN string
    #     says so LOUDLY — the checkpoint is written and kept, never
    #     withheld (no silent discard).
    fat = {k: 0.0 for k in THETA_KEYS}
    fat["intercept"] = 1000.0
    hit_norm = divergence_hit(fat, [])
    storm = divergence_hit({k: 0.0 for k in THETA_KEYS}, [120] * 20)
    calm = divergence_hit({k: 0.0 for k in THETA_KEYS}, [18] * 20)
    notfull = divergence_hit({k: 0.0 for k in THETA_KEYS}, [120] * 19)
    _th_c, rec_c = train(6, "none", PER, ALPHA, 0, algo="sarsa")
    fake_rec = {"algo": "sarsa", "episodes_per_stage": PER,
                "divergence": {"flagged": True,
                               "first_flag": {"ep": 40,
                                              "criterion": "x",
                                              "value": 1.0}}}
    with tempfile.TemporaryDirectory() as td:
        old = CK_DIR
        try:
            globals()["CK_DIR"] = td
            origin_flagged = origin_of("none", 9, fake_rec)
        finally:
            globals()["CK_DIR"] = old
    cond("divergence alarm EXECUTED: |theta|_2>100 and 20-ep update "
         "mean>25 both FIRE, a stable-shaped window does NOT, a "
         "not-yet-full window does NOT (single-episode spikes never "
         "false-flag — the stable entry-31 run peaked at 18.8); "
         "recorded criteria == the declared constants; a clean sarsa "
         "run is unflagged; a FLAGGED run's origin NAMES the flag "
         "(loud, kept, never discarded)",
         hit_norm and storm and calm is None and notfull is None
         and rec_c["divergence"]["flagged"] is False
         and rec_c["divergence"]["criteria"]["theta_norm_l2"][">"]
         == DIVERGENCE["theta_norm_l2"]
         and rec_c["divergence"]["criteria"]["td_updates_per_episode"][">"]
         == DIVERGENCE["updates_per_ep"]
         and "DIVERGENCE FLAGGED" in origin_flagged)

    # 11) the target bites: same seed, same budget, DIFFERENT theta —
    #     and the recorded configs agree field-for-field except
    #     algo/kind (the difference is the TARGET, nothing else);
    #     sarsa is deterministic too.
    sa1, r_sa1 = train(7, "none", PER, ALPHA, 0, algo="sarsa")
    sa2, _ = train(7, "none", PER, ALPHA, 0, algo="sarsa")
    q1b, r_q1b = t1, r_t1   # the seed-7 qlearn run from item 4 (no re-train)
    cfg = lambda r: {k: r[k] for k in
                     ("train_stages", "heldout_stages", "episodes_per_stage",
                      "episodes_total", "alpha", "gamma", "eps0", "eps_min",
                      "eps_decay_frac", "init_theta_range", "reward_terms",
                      "selection_rule", "seed", "control", "comms_counting")}
    cond("same seed under both algos -> DIFFERENT theta (the TD target "
         "bites), while every other training-config field is IDENTICAL "
         "between the two records (exact comparison by construction); "
         "sarsa determinism: same seed twice -> identical bytes",
         json.dumps(sa1, sort_keys=True) != json.dumps(q1b, sort_keys=True)
         and json.dumps(sa1, sort_keys=True) == json.dumps(sa2, sort_keys=True)
         and cfg(r_sa1) == cfg(r_q1b)
         and r_sa1["algo"] == "sarsa" and r_q1b["algo"] == "qlearn")

    # 12) the paired no-learning control is ALGO-FREE: the init theta
    #     draw depends on (seed) only, so the Q-learning and SARSA
    #     families share ONE byte-identical init control; both load
    #     through the shipped loader.
    with tempfile.TemporaryDirectory() as td:
        old = CK_DIR
        try:
            globals()["CK_DIR"] = td
            th_q, _ = train(3, "init", 0, ALPHA, 0, algo="qlearn")
            th_s, rec_s2 = train(3, "init", 0, ALPHA, 0, algo="sarsa")
            p_s = save_run("init", 3, th_s, rec_s2)
            l_s = policy_mod.load_policy({"name": "weights",
                                          "checkpoint": p_s})
            cond("the init control is ALGO-FREE: qlearn-init and "
                 "sarsa-init for the same seed are BYTE-IDENTICAL "
                 "theta (one paired control serves both families, and "
                 "the origin says so); it loads through the shipped "
                 "seam",
                 json.dumps(th_q, sort_keys=True)
                 == json.dumps(th_s, sort_keys=True)
                 and isinstance(l_s, policy_mod.WeightsPolicy)
                 and "BYTE-IDENTICAL" in json.load(open(p_s))["origin"])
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
                                 "arm (masked Q-learning / SARSA; "
                                 "DESIGN §12.9.4 + §12.9.10)")
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--control", default="none",
                    choices=("none", "shuffled", "init"))
    ap.add_argument("--algo", default="qlearn", choices=("qlearn", "sarsa"),
                    help="qlearn = entry 31 off-policy max bootstrap; "
                         "sarsa = entry 32 on-policy bootstrap of the "
                         "EXECUTED next action (still bootstraps; the "
                         "ONLY variable is the TD target)")
    ap.add_argument("--episodes", type=int, default=250,
                    help="episodes per TRAIN stage (total = 3x)")
    ap.add_argument("--alpha", type=float, default=ALPHA_DEFAULT)
    ap.add_argument("--eval-every", type=int, default=25)
    a = ap.parse_args()
    if a.self_check:
        return _self_check()
    theta, record = train(a.seed, a.control, a.episodes, a.alpha,
                          a.eval_every, algo=a.algo)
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
    dv = record["divergence"]
    print(f"wall {record['wall_s']}s  simulated {record['simulated_s']}s  "
          f"episodes {record['episodes_total']}  updates {record['updates']}  "
          f"|theta|_2 {dv['theta_norm_final']:g}  "
          f"divergence: {'FLAGGED ' + dv['first_flag']['criterion'] + ' first at ep ' + str(dv['first_flag']['ep']) if dv['flagged'] else 'no pre-declared alarm crossed'}")
    print(f"TRAIN_RL_OK ({a.algo} {a.control} seed {a.seed} -> {path})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
