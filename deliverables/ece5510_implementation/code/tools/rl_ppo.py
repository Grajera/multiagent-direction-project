#!/usr/bin/env python3
"""tools/rl_ppo.py — the PPO COORDINATION EXPERIMENT (entry 34,
DESIGN §12.9.12; the RL class project + first research-paper
foundation). CPU-ONLY: this drives the deterministic python sim
(src/rollout.py) exactly like tools/rl_train.py; it touches NO isaac,
NO GPU, NO renderer, NO pinned scenario and NO pinned digest.
Requires the repo's .venv-rl (gymnasium + stable-baselines3 +
sb3-contrib; see RUN.md's STAGE-C block).

THE QUESTION ENTRY 33 LICENSES. Entry 33 localized b's 190 s cliff to
ONE decision — the post-ban fork, legal [rover_b, wait], rover_b
already_tasked, the right act HOLD — and proved (i) the pre-order
armedness choice is invisible BY LAW (the shipped retry absorbs it
for a 2 s round trip), and (ii) the fork's information is ALREADY in
the observation and IS representable in the linear class, but only
1 of 6 trained thetas acted on it: a CREDIT-ASSIGNMENT gap, not a
representation gap. Its stated next experiment: "a LEARNING
experiment on the existing features (same class), not more features
and not more capacity" — entry 34's PPO runs that learning
experiment with the honest exception declared up front: an MLP is a
BIGGER function class than the 8-parameter linear checkpoint, so
this entry changes LEARNING and REPRESENTATION together (entries
31/32 isolated learning inside one class; entry 34 measures the
learner+class PAIR against the same fixed everything-else: stages,
seeds, observation, mask, reward, budget scale, gates). Whether PPO
WINS is an empirical question, never assumed.

WHY MASKABLEPPO (the author's requirement: justify the choice): the
shipped legality mask is DYNAMIC and CANDIDATE-INDEXED — slot i
means "the i-th candidate in THIS consult's survey order", and which
slots are alive changes per decision (hand banned, cap absent, a
site with a single lawful rover...). A plain PPO over a fixed
Discrete(3) would SAMPLE dead slots; MaskablePPO restricts the
sampling distribution to the shipped mask BEFORE the draw, and the
shipped Policy.choose seam RAISES at execution if anything outside
it is ever returned — the mask is enforced at BOTH ends
(requirement 7: no invalid actions, and the loop is never even
shown one).

THE GYMNASIUM ENV — genuinely sequential (requirement 6, the anti-
superficial-wrapper law): ONE episode = ONE full Rollout of a real
rl_coord yaml, run on a WORKER THREAD that PAUSES AT EVERY POLICY
CONSULT: the injected training policy blocks in a queue rendezvous,
env.step(action) hands the sim the action and returns only when the
NEXT consult (or the episode end) is reached. The sim is never
pre-run; no action list is known in advance; each step() advances
the REAL simulation to the next REAL decision. reset() cycles the
stages a,b,c per episode (entry 31's round-robin, preserved).

  state     — the policy OBSERVATION at a consult, vectorized by the
              SHARED policy_mod.ppo_obs_vector (the §12.9.3 keys
              only, the same /100 /60 scales as feats()/score(); the
              extra global fields — t, goal_in_hand, the
              unconfirmed/dispatched/ineligible COUNTS, the cap
              one-hot — are the same obs dict's own lawful fields:
              the MLP adds CAPACITY, never information; entry 33's
              field-by-field honesty scan is EXECUTED in --self-check
              through this env's own path);
  action    — index 0 = wait; index 1+i = obs["candidates"][i] in
              the sim's own survey order (the index law lives in
              policy_mod, shared by training AND the eval arm, so
              the net can never be trained on one meaning and run
              on another);
  reward    — THE entry-31/32 reward law, constants IMPORTED from
              rl_train.REWARD (single source across all three
              algorithms): per-interval time/energy/comms cost of
              the interval the action OPENED, plus the terminal
              +10 success / -10 fail. One documented BOUNDARY SHIFT
              (pinned non-vacuously in --self-check): at a consult
              pause the recorder rows FOR THAT TICK do not exist yet
              (rollout.run appends them AFTER acts), so env
              intervals charge [t_i, t_{i+1}) instead of
              (t_i, t_{i+1}] — each action is charged its OWN tick
              (including the sends it triggered, which the entry-31
              slicing charged to the PREVIOUS action). The
              partition is EXACT: per-episode SUMS are identical to
              the committed decomposition (pin against a
              raw-ledger re-derivation); the per-transition
              boundary rows land one decision later — inherent to
              pausing mid-tick, DOCUMENTED, not hidden;
  terminals — the goal_met latch -> success terminal (+10); the
              mission clock -> fail terminal (-10); EXACTLY ONE
              terminal transition per episode (entry 31's pin,
              re-executed on this env). truncated is NEVER used:
              the horizon is INTRINSIC (mission_s), not an external
              cutoff, so per the Gymnasium contract every ending
              here is a termination. This also denies the hold loop
              any free step budget: stalling converts the +10 into
              the -10 and pays -0.02/s on the way — pinned by the
              HOLD-PRESSURE pin: an all-wait replay's total return
              is STRICTLY below a tasking replay's on the same
              stage.

NORMS (requirement: Monitor + VecNormalize, where appropriate):
Monitor wraps each episode (episode-return/length -> the
diagnostics CSV: rollout/ep_rew_mean, ep_len_mean — the class's
"episode reward vs timesteps" curve). VecNormalize normalizes
OBSERVATIONS (running mean/var, clip 10) with norm_reward=FALSE —
the undiscounted episode return stays bit-identical to the
mission-metric objective (the same honesty law that made γ=1
comparable in entry 31). The trained VecNormalize statistics are
exported as a PLAIN-JSON sidecar (mean/var/epsilon/clip + policy_id
+ origin + full hyper block) that src/policy.py's ppo arm applies
as arithmetic at eval — so check.py's DETERMINISM gate, replaying
scenario.json alone, rebuilds the ppo-arm trace byte-identically
(torch is imported ONLY by the ppo arm, lazily).

DIAGNOSTICS (the class list): DiagnosticsCSV snapshots the SB3
logger after every rollout — episode reward/length vs timesteps,
approx_kl, clip_fraction, entropy_loss, policy_gradient_loss,
value_loss, explained_variance, n_updates, fps; episodes.csv
records EVERY collected episode (stage, success, completion_s,
decisions, holds, return components, energy, sends, digest) read
from the sim's own ledgers. viz/ppo_charts.py draws the class
figures from these committed files — no plot exists that the logs
do not support.

HYPERPARAMETERS (pre-declared 2026-11-27 BEFORE any PPO run; SB3
defaults unless listed): MLP [64,64] tanh; n_steps 256; batch 64;
epochs 4; clip_range 0.2; ent_coef 0.0; learning_rate 3e-4
constant; gamma 1.0 (== the mission metric; comparability with
qlearn/sarsa); gae_lambda 0.95; budget pre-declared 12288
decisions, REDUCED to 6144 BEFORE any primary run existed (the
budget smoke test on THIS contended box measured ~5.6 decisions/s
— 12288 would be ~37 min/run, outside the class's 5-20 min
window; the cut is wall-clock arithmetic only, NEVER policy
outcomes, and PRIMARY + ABLATION families all run the SAME 6144);
6144 decisions ~ 1400 episodes ~ 2x entry 31's ~750, 24 PPO
updates; VecNormalize obs ON / reward OFF / clip_obs 10;
torch.set_num_threads(1) so a run is reproducible under machine
contention (the entry-31 accident's lesson); selection rule NONE —
the final model ships, held-out stages NEVER trained on, NEVER
consulted for any choice.

ABLATION (the delayed-credit requirement, pre-declared): b's fork
consequence lands ~40-150 sim-seconds (several-to-100 decisions)
AFTER the fork. TWO knobs move ONLY how credit is discounted /
smoothed, EVERYTHING else fixed: gamma 1.0 vs 0.99 (per-decision
discount — can the learner SEE the late consequence?) and
gae_lambda 0.95 vs 1.00 (Monte-Carlo mixing — does it?), seeds
0/1 each, families ppo_g99 / ppo_l100. The eval grid additionally
reports per-arm hold/divert behavior (the fork diagnostic) without
any re-fit.

ENTRY 35 (DESIGN §12.9.13) — TWO new PPO families ride THIS file,
each moving exactly ONE thing against the committed ppo_v1 family:
  * ppo_ra  — OBJECTIVE-only: same stages a/b/c, same §12.9.3 blind
              observation, same mask/net/budget; the reward swaps to
              rl_train.REWARD_RA (energy -0.02 -> -0.05 per Wh, the
              constant PRE-DECLARED in §12.9.13 before any run —
              sized from COMMITTED numbers only, never tuned on any
              held-out result);
  * ppo_ev  — OBSERVATION-only: the SAME base reward as ppo_v1, but
              trained on the energy-visible ra_a/ra_b/ra_c stages,
              whose scenario knob (hello_battery) makes every HELLO
              beacon carry the rover's remaining Wh, and whose
              candidate dicts carry the lawful "battery_wh" field;
              the net consumes it via policy_mod.ppo_obs_vector's
              cand_extra channel (sidecar "cand_extra" records it,
              and policy.PPOPolicy REFUSES a battery-demanding net on
              a battery-less stage and vice versa — half-knobs raise).
              ppo_ev is NOT "ppo_ra with extra features": its stages
              differ by the broadcast (which pays real beacon bytes —
              ra digests differ from the parents' by design), so the
              honest pairings are ppo_ev vs ppo on ra stages
              (does SEEING battery change behavior?) and ppo_ra vs
              ppo on the original stages (does PRICING energy
              change behavior?).

ENTRY 37 (DESIGN §12.9.15) — THE BATTERY-CROSSOVER TRAINING
DISTRIBUTION, the move entry 36's §12.9.14b pre-declared and the
author's brief expanded. Entry 36's fact: at e1's mandatory
crossover, every policy survives or dies by a CONSTANT — no family
conditioned on the pack it could SEE. These two families train
where the preferred legal action genuinely CHANGES with the pack:
  * ppo_bc — "battery-crossover": trains on rl_coord_e2 with the
             per-episode 12-draw pack list from rl_train.E2_DRAWS
             (battery the ONLY mutated field, cycled by EPISODE
             INDEX — a deterministic function of the episode
             counter: the sim stays zero-RNG, every determinism pin
             still holds; the draw rides each episodes.csv row) and
             consumes the lawful battery_wh channel (cand_extra —
             the entry-35 vectorizer law). The OBJECTIVE stays the
             entry-31 REWARD VERBATIM: the ±10 terminal already
             prices a doomed pick, so the treatment under test is
             DISTRIBUTION + CHANNEL, not pricing (that was entry
             35's variable, and entry 35's answer).
  * ppo_bh — "battery-hidden": the SAME draw list on the mirror
             stage rl_coord_e2h (hello_battery OFF — the pack is
             genuinely NOT on the air, and the vector carries no
             battery channel). The access twin: if the crossover
             is learnable WITH the channel and NOT without it, the
             fork is USE of the resource, not a coincidence of the
             distribution.
PAIRING LAW (structural, mirrors entry 35): bc vs bh differ by the
channel+broadcast mirror pair (isolates OBSERVATION, including the
beacon-byte cost the e2-vs-e2h grid measures); bc-on-e2 vs
bh-on-e2 (same stage, same pairs — digests comparable) isolates
learning WITH vs WITHOUT ever having had the channel; bc vs the
hand-written feas arm answers whether LEARNING beats a rule that
simply READS the same number. Held-out = the battery PAIRS of
§12.9.15 part 2 (never drawn in training), not new stage names.

run `.venv-rl/bin/python3 tools/rl_ppo.py --self-check` (the venv
python BARE, like the isaac batch venv: -I disables the venv's
system-site resolution and would hide torch) for PPO_TRAIN_CHECK_OK;
add --seed K [--algo ppo|ppo_g99|ppo_l100|ppo_ra|ppo_ev|ppo_bc|
ppo_bh|ppo_init] to produce a real checkpoint under
tools/checkpoints/ (model .zip + .stats.json sidecar +
.diagnostics.csv + .episodes.csv) and print TRAIN_PPO_OK. ppo_init
is the MLP class's NO-LEARNING control (learn() never runs;
identity norm stats).
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import queue
import sys
import threading
import time

# THE CPU-ONLY LAW, enforced at the process level BEFORE torch loads:
# this machine's GPU belongs to Strata (the repo's law: never contend
# for it), and torch 2.14's optimizer probes the accelerator even for
# CPU-resident tensors — hiding the device makes the law physical,
# not aspirational. (The ppo eval arm does the same in
# policy.PPOPolicy.__init__, narrowly, only when that arm is built.)
os.environ["CUDA_VISIBLE_DEVICES"] = ""

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import gymnasium                            # noqa: E402 (venv tool)
import numpy as np                          # noqa: E402
import torch                                # noqa: E402
import stable_baselines3                    # noqa: E402
from sb3_contrib import MaskablePPO         # noqa: E402
from stable_baselines3.common.callbacks import BaseCallback  # noqa: E402
from stable_baselines3.common.monitor import Monitor         # noqa: E402
from stable_baselines3.common.vec_env import (DummyVecEnv,   # noqa: E402
                                              VecNormalize)   # noqa: E402

import run_mission                          # noqa: E402
import policy as policy_mod                 # noqa: E402
import rl_train                             # noqa: E402 (REWARD source)

CK_DIR = os.path.join(HERE, "checkpoints")

TRAIN_STAGES = list(rl_train.TRAIN_STAGES)      # a/b/c — the SAME three
HELDOUT_STAGES = list(rl_train.HELDOUT_STAGES)  # h1/h2 — never trained on
REWARD = rl_train.REWARD                        # THE one reward law

GAMMA = 1.0
GAE_LAMBDA = 0.95
N_STEPS = 256
BATCH = 64
EPOCHS = 4
CLIP = 0.2
ENT_COEF = 0.0
LR = 3e-4
NET_ARCH = [64, 64]
TOTAL_TIMESTEPS = 6144                  # decisions (24 rollouts of
                                        # 256); MEASURED ~1400
                                        # episodes ~15 min/run at 1
                                        # torch thread — inside the
                                        # class's 5-20 min window,
                                        # ~2x entry 31's ~750
                                        # episodes (PPO is on-policy
                                        # and wants more samples;
                                        # the update count is the
                                        # comparable one: 24 vs the
                                        # 750-episode off-policy
                                        # budget)
CLIP_OBS = 10.0
EPS_OWN = 1e-8                          # VecNormalize epsilon

# ablation families: the ONLY thing that differs is the named knob
ALGOS = {
    "ppo":       {"gamma": GAMMA,   "gae_lambda": GAE_LAMBDA},
    "ppo_g99":   {"gamma": 0.99,    "gae_lambda": GAE_LAMBDA},
    "ppo_l100":  {"gamma": GAMMA,   "gae_lambda": 1.00},
    # NO-LEARNING CONTROL of the MLP class: same construction,
    # learn() NEVER called, sidecar stats IDENTITY (no observation
    # was ever collected, so no statistics can exist)
    "ppo_init":  {"gamma": GAMMA,   "gae_lambda": GAE_LAMBDA},
    # ---- entry 35 families (§12.9.13, pre-declared 2026-11-28):
    # each moves ONE variable against ppo_v1, gamma/lambda/arch/
    # budget identical to the primary family everywhere.
    "ppo_ra":    {"gamma": GAMMA,   "gae_lambda": GAE_LAMBDA},
    "ppo_ev":    {"gamma": GAMMA,   "gae_lambda": GAE_LAMBDA},
    # ---- entry 37 families (§12.9.15, pre-declared 2026-11-28):
    # the crossover distribution; gamma/lambda/arch/budget IDENTICAL
    # to the primary family — the distribution + channel are the
    # whole treatment (see the family maps below and the module
    # docstring's ENTRY 37 block).
    "ppo_bc":    {"gamma": GAMMA,   "gae_lambda": GAE_LAMBDA},
    "ppo_bh":    {"gamma": GAMMA,   "gae_lambda": GAE_LAMBDA},
}
INIT_ALGO = "ppo_init"

REWARD_RA = rl_train.REWARD_RA          # the entry-35 objective law

# Family profiles: anything NOT listed here is the ppo_v1 default
# (base REWARD, TRAIN_STAGES, §12.9.3 blind observation). ONE map per
# moved variable — the code makes the isolation STRUCTURAL: a family
# can differ from ppo only in what these dicts name.
FAM_REWARD = {"ppo_ra": REWARD_RA}
FAM_STAGES = {"ppo_ev": list(rl_train.RA_TRAIN_STAGES),
              # entry 37: the crossover stage (battery-VISIBLE) and
              # its hidden mirror — single-stage train sets, the ONE
              # factor being the per-episode pack draw (below).
              "ppo_bc": [rl_train.E2_TRAIN_STAGE],
              "ppo_bh": [rl_train.E2_HIDDEN_STAGE]}
FAM_HELDOUT = {"ppo_ev": list(rl_train.RA_HELDOUT_STAGES),
               # entry 37: no held-out STAGE names — the held-out
               # factor is the battery PAIRS of §12.9.15 part 2,
               # evaluated on the same stage (§12.9.15b records the
               # sidecar "heldout_note" so an identity reader is
               # never told a lie about h-stages).
               "ppo_bc": [], "ppo_bh": []}
FAM_CAND_EXTRA = {"ppo_ev": ("battery_wh",),
                  "ppo_bc": ("battery_wh",)}
FAM_DRAW = {"ppo_bc": rl_train.E2_DRAWS, "ppo_bh": rl_train.E2_DRAWS}


def fam_reward(algo):
    return FAM_REWARD.get(algo, REWARD)


def fam_stages(algo):
    return FAM_STAGES.get(algo, TRAIN_STAGES)


def fam_heldout(algo):
    return FAM_HELDOUT.get(algo, HELDOUT_STAGES)


def fam_cand_extra(algo):
    return FAM_CAND_EXTRA.get(algo, ())


def fam_draw(algo):
    """the entry-37 per-episode battery draw list (None = packs ride
    the yaml, the pre-entry-37 law). Battery fields are the ONLY
    fields the env mutates, selected by EPISODE INDEX (deterministic;
    the sim stays zero-RNG) — see rl_train.E2_DRAWS."""
    return FAM_DRAW.get(algo)


class ConsultPolicy(policy_mod.Policy):
    """the injected TRAINING policy: it rides the SHIPPED seam
    (Policy.choose times + mask-enforces select), and select() IS
    the pause point — it pushes the consult (obs, legal) to the main
    thread and blocks until env.step hands it the chosen action
    name. It captures the executed sequence for reporting and
    consumes NO randomness of its own (all exploration lives in the
    PPO sampler), so the env trajectory is a pure function of the
    action stream."""
    kind = "ppo_train"

    def __init__(self, env):
        policy_mod.Policy.__init__(self, {"name": "ppo_train"})
        self.env = env
        self.capture: list[dict] = []

    def select(self, obs, legal):
        self.env._out.put({"obs": obs, "legal": tuple(sorted(legal))})
        name = self.env._in.get()
        self.capture.append({"t": obs["t"], "action": name,
                             "legal": tuple(sorted(legal))})
        return name


class FixedSeqPolicy(policy_mod.Policy):
    """--self-check only: replays a PRE-CAPTURED action-name
    sequence consult-by-consult in ONE synchronous run() (no
    threads) — the reference path the interleaved env is compared
    against for the sequential-equivalence pin."""
    kind = "ppo_fixed"

    def __init__(self, seq):
        policy_mod.Policy.__init__(self, {"name": "ppo_fixed"})
        self.seq = list(seq)
        self.i = 0

    def select(self, obs, legal):
        a = self.seq[self.i] if self.i < len(self.seq) else "wait"
        self.i += 1
        assert a in legal, f"scripted action {a} not legal {legal}"
        return a


class CoordEnv(gymnasium.Env):
    """ONE Rollout at a time on a worker thread, paused at every
    consult. Reading ledgers at a pause is SAFE: the worker is
    blocked inside act() while the main thread computes, and at
    episode end the worker has JOINED before the ledgers are read.
    Stages cycle a,b,c per episode (entry 31's round-robin)."""

    metadata = {"render_modes": [], "render_fps": 1}

    def __init__(self, stages=None, cand_slots=policy_mod.PPO_CAND_SLOTS,
                 episode_log=None, cand_extra=(), reward=None,
                 battery_draw=None):
        self.stages = list(stages or TRAIN_STAGES)
        # entry 37 (DESIGN §12.9.15): optional per-episode battery
        # draw — a list of {agent: wh} dicts, applied IN MEMORY to
        # the scenario copy before each Rollout (battery fields are
        # the ONLY fields mutated — the entry-35/36 sweep law moved
        # into training), selected by EPISODE INDEX (ep % len), a
        # deterministic function of the episode counter: the sim
        # stays zero-RNG and the training-determinism pins hold
        # verbatim. The draw rides every episodes.csv row.
        self.battery_draw = list(battery_draw) if battery_draw else None
        self._cur_draw = None
        self.cand_slots = cand_slots
        self.cand_extra = tuple(cand_extra)
        self.reward = dict(reward if reward is not None else REWARD)
        self.dim = policy_mod.ppo_obs_dim(cand_slots, self.cand_extra)
        self.action_space = gymnasium.spaces.Discrete(cand_slots + 1)
        self.observation_space = gymnasium.spaces.Box(
            low=-np.inf, high=np.inf, shape=(self.dim,),
            dtype=np.float32)
        self._cache: dict[str, dict] = {}
        self._ep_i = 0
        self._out: queue.Queue | None = None
        self._in: queue.Queue | None = None
        self._cur = None                    # pending consult state
        self._ro = None
        self._pol = None
        self._worker = None
        self._stage = None
        self.episode_log = episode_log      # list, appended per ep
        self.episodes_done = 0

    # ------------------------------------------------------------ stages

    def scenario(self, stage: str) -> dict:
        if stage not in self._cache:
            self._cache[stage] = run_mission.load_scenario(
                run_mission.scenario_path(stage))
        return copy.deepcopy(self._cache[stage])

    def reset(self, *, seed=None, options=None):
        if self._worker is not None and self._worker.is_alive():
            # abandoned unfinished episode: unblock the worker, join
            self._in.put("wait")
            self._worker.join(timeout=30.0)
        self._cur = None
        stage = self.stages[self._ep_i % len(self.stages)]
        ep_index = self._ep_i
        self._ep_i += 1
        self._stage = stage
        scen = self.scenario(stage)
        self._cur_draw = None
        if self.battery_draw:
            # entry-37 draw law: the SAME list, selected by episode
            # index; battery the ONLY mutated fields; everything
            # else (positions, work laws, radios, the slab) is the
            # yaml VERBATIM — a mutation outside battery_wh would
            # silently add a second factor, so the self-check pins
            # the non-battery fields against the yaml every episode.
            draw = self.battery_draw[ep_index % len(self.battery_draw)]
            self._cur_draw = dict(draw)
            for ag, wh in draw.items():
                scen["fleet"][ag]["battery_wh"] = float(wh)
        self._ro = run_mission.Rollout(scen)
        self._pol = ConsultPolicy(self)
        self._ro.agents["uav"].task_policy = self._pol
        self._out, self._in = queue.Queue(), queue.Queue()
        self._worker = threading.Thread(target=self._run_worker,
                                        daemon=True)
        self._worker.start()
        item = self._out.get()
        if "ERR" in item:
            raise RuntimeError(f"sim worker raised: {item['ERR']}")
        self._t_first = None
        self._pending_end = None
        if "END" in item:                   # zero-consult episode edge
            self._pending_end = item["END"]
            return self._zero_obs(), {"stage": stage, "consults": 0}
        self._cur = item
        self._t_lo = item["obs"]["t"]
        self._t_first = item["obs"]["t"]
        return self._vec(item["obs"]), {"stage": stage}

    def _run_worker(self):
        try:
            self._ro.run()
            _ag, t_goal = run_mission.goal_met(self._ro)
            end_t = (t_goal if t_goal is not None
                     else float(self._ro.scen["mission_s"]))
            self._out.put({"END": {"success": t_goal is not None,
                                   "completion_s": t_goal,
                                   "end_t": end_t}})
        except BaseException as e:          # noqa: BLE001: surface LOUD
            self._out.put({"ERR": repr(e)})

    def _zero_obs(self):
        return np.zeros(self.dim, dtype=np.float32)

    def step(self, action):
        if self._cur is None:
            if getattr(self, "_pending_end", None) is not None:
                # zero-consult episode edge (no dispatch consult
                # ever happened — measured NEVER on these five
                # stages by the §12.9.8 surface audit, handled
                # honestly anyway): no action opened any interval,
                # the only transition is the terminal outcome.
                end = self._pending_end
                self._pending_end = None
                self._log_episode(end)
                r = (self.reward["success"] if end["success"]
                     else self.reward["fail"])
                return (self._zero_obs(), r, True, False,
                        {"stage": self._stage})
            raise RuntimeError("CoordEnv.step after termination — the "
                               "episode is over; call reset() (the "
                               "sim does not take actions past its "
                               "terminal)")
        a = int(action)
        cands = self._cur["obs"]["candidates"]
        if a < 0 or a > self.cand_slots or (a > 0 and a > len(cands)):
            # an EMPTY candidate slot (more slots than this consult
            # has candidates) or an out-of-space index: a mask
            # violation, refused as loudly as a banned rover's slot
            raise ValueError(
                f"CoordEnv.step chose index {a} — slot {a} is not a "
                f"live candidate at this consult "
                f"({len(cands)} candidates; legal "
                f"{list(self._cur['legal'])}) — the mask is the law")
        name = policy_mod.ppo_index_name(self._cur["obs"], a)
        if name not in self._cur["legal"]:
            raise ValueError(
                f"CoordEnv.step chose {name!r} outside the shipped "
                f"mask {list(self._cur['legal'])} — the mask is the "
                "law (MaskablePPO should never sample this; the "
                "shipped seam would refuse it at execution anyway)")
        self._in.put(name)
        item = self._out.get()
        t_lo = self._t_lo
        if "ERR" in item:
            raise RuntimeError(f"sim worker raised: {item['ERR']}")
        if "END" in item:
            self._worker.join()
            end = item["END"]
            r = self._interval(t_lo, end["end_t"], terminal=True) + (
                self.reward["success"] if end["success"]
                else self.reward["fail"])
            self._log_episode(end)
            self._cur = None
            return (self._zero_obs(), r, True, False,
                    {"stage": self._stage})
        self._cur = item
        t_hi = item["obs"]["t"]
        r = self._interval(t_lo, t_hi)
        self._t_lo = t_hi
        return (self._vec(item["obs"]), r, False, False,
                {"stage": self._stage})

    def _vec(self, obs):
        return np.asarray(policy_mod.ppo_obs_vector(
            obs, self.cand_slots, self.cand_extra), dtype=np.float32)

    # ------------------------------------------------------------- reward
    # THE entry-31/32 law with the documented boundary shift. The
    # CONSTANT DICT comes from the family profile (self.reward):
    # ppo/ablations/ppo_ev carry the entry-31 REWARD verbatim; only
    # ppo_ra swaps in rl_train.REWARD_RA (ONE term moved, pinned
    # non-vacuously in --self-check). THE
    # exact partition of the row window (t_first, end] — where
    # t_first is the EPISODE's first consult tick — is owned
    # interval-by-interval:
    #   * rows AT or BELOW t_first: excluded from EVERY interval
    #     (rl_train's window opens STRICTLY after t_first; multiple
    #     consults can share one tick, so this is a time predicate,
    #     not an interval-index predicate — indexing it "first
    #     interval only" would double-charge rows(t_first) when two
    #     consults share t_first, exactly the shape measured at
    #     t=12 on stage b);
    #   * every row with t > t_first is charged to the interval
    #     [t_i, t_{i+1}) whose t_i <= t, i.e. to the action whose
    #     consult opened it — each action owns its own consult tick
    #     (including the sends that consult triggered, which the
    #     entry-31 slicing charged to the PREVIOUS action — the
    #     documented one-decision attribution shift, totals equal);
    #   * the TERMINAL interval owns the mission-end tick;
    #   * rows at the NEXT consult's tick cannot exist at this pause
    #     (rollout.run writes them AFTER acts) — they land in the
    #     NEXT interval. The union over the episode is EXACTLY
    #     (t_first, end]: sums match rl_train bit-for-bit.
    # dt-grid float noise is bounded by 1e-9 (row times round(t,4)).
    def _interval(self, t_lo, t_hi, terminal=False):
        lo_open = t_lo <= self._t_first + 1e-9
        ro = self._ro

        def in_int(t):
            lo_ok = t > t_lo + 1e-9 if lo_open else t >= t_lo - 1e-9
            hi_ok = t <= t_hi + 1e-9 if terminal else t < t_hi - 1e-9
            return lo_ok and hi_ok

        d_e = sum(r["wh_move"] + r["wh_tx"] for r in ro.energy
                  if in_int(r["t"]))
        d_s = sum(1 for e in ro.net.ledger
                  if e.get("ev") == "send" and e.get("kind") != "HELLO"
                  and in_int(e["t_sent"]))
        return (self.reward["time_per_s"] * (t_hi - t_lo)
                + self.reward["energy_per_wh"] * d_e
                + self.reward["comms_per_send"] * d_s)

    # ------------------------------------------------------------- masks

    def action_masks(self):
        """the shipped mask at the CURRENT pending consult —
        MaskablePPO's sampling law; the eval arm uses the same
        policy_mod.ppo_action_mask (one law, two ends)."""
        if self._cur is None:
            return np.ones(self.cand_slots + 1, dtype=bool)
        return np.asarray(policy_mod.ppo_action_mask(
            self._cur["obs"], self._cur["legal"], self.cand_slots))

    # ---------------------------------------------------------- episodes

    def _log_episode(self, end):
        if self.episode_log is None:
            return
        ro = self._ro
        cap = self._pol.capture
        self.episode_log.append({
            "ep": self.episodes_done, "stage": self._stage,
            "success": bool(end["success"]),
            "completion_s": end["completion_s"], "end_t": end["end_t"],
            "decisions": len(cap),
            "holds": sum(1 for c in cap if c["action"] == "wait"),
            "digest": ro.digest(),
            "energy_wh": round(sum(r["wh_move"] + r["wh_tx"]
                                   for r in ro.energy), 6),
            "sends_all": sum(1 for e in ro.net.ledger
                             if e.get("ev") == "send"),
            "sends_non_hello": sum(
                1 for e in ro.net.ledger
                if e.get("ev") == "send" and e.get("kind") != "HELLO"),
            # entry 37: the episode's DECLARED battery draw (None
            # when the family runs the yamls' packs — pre-37 families
            # carry None, never a missing column):
            "battery_wh_a": (self._cur_draw.get("rover_a")
                             if self._cur_draw else None),
            "battery_wh_b": (self._cur_draw.get("rover_b")
                             if self._cur_draw else None)})
        self.episodes_done += 1


class DiagnosticsCSV(BaseCallback):
    """snapshots the SB3 logger after every rollout (the class's
    required curves come from THIS file): Monitor-derived
    rollout/ep_rew_mean + ep_len_mean vs time/fps timesteps, and
    train/approx_kl, clip_fraction, entropy_loss,
    policy_gradient_loss, value_loss, explained_variance, n_updates,
    clip_range, learning_rate. HONEST LAG (stated, not hidden):
    train/* columns carry the values the logger KEPT from the
    PREVIOUS rollout's train phase (SB3 records them during train(),
    this callback runs at rollout end); the train/n_updates column
    names which update each value belongs to; the first row's
    train/* columns are EMPTY (no update has happened yet)."""

    FIELDS = ["time/fps", "time/time", "time/episodes",
              "rollout/ep_rew_mean", "rollout/ep_len_mean",
              "train/policy_gradient_loss", "train/value_loss",
              "train/approx_kl", "train/clip_fraction",
              "train/entropy_loss", "train/explained_variance",
              "train/n_updates", "train/clip_range",
              "train/learning_rate"]

    def __init__(self, path, episode_log=None):
        super().__init__()
        self.path = path
        self.episode_log = episode_log
        self._f = open(path, "w", newline="")
        self._w = csv.writer(self._f)
        self._w.writerow(["timesteps"] + self.FIELDS)

    def _on_step(self):               # required abstract: per-step
        return True                   # work happens at rollout end

    def _on_rollout_end(self):
        # SB3's logger dumps (and CLEARS) name_to_value in the main
        # loop AFTER this callback runs, so a pure logger snapshot
        # never sees the rollout/* values of its own iteration — the
        # Monitor data is read from its SOURCE instead: the
        # algorithm's ep_info_buffer (exactly what SB3's own
        # rollout/ep_rew_mean logs over) and the env's own episode
        # counter. train/* values are the logger's (previous-update
        # lag, stated in the class doc header below).
        n2v = self.model.logger.name_to_value
        buf = list(getattr(self.model, "ep_info_buffer", []) or [])
        vals = {}
        if buf:
            vals["rollout/ep_rew_mean"] = sum(e["r"] for e in buf) \
                / len(buf)
            vals["rollout/ep_len_mean"] = sum(e["l"] for e in buf) \
                / len(buf)
        if self.episode_log is not None:
            # the env's OWN per-episode ledger (sim-derived, the
            # ground truth this entry's episode curves come from)
            vals["time/episodes"] = len(self.episode_log)
        st = getattr(self.model, "start_time", 0.0)
        if st:
            # same arithmetic SB3 itself logs for time/fps
            dt = max((time.time_ns() - st) / 1e9, 1e-9)
            vals["time/time"] = round(dt, 3)
            vals["time/fps"] = round(
                (self.model.num_timesteps
                 - self.model._num_timesteps_at_start) / dt, 1)
        vals.update({k: v for k, v in n2v.items() if k in self.FIELDS})
        self._w.writerow([self.model.num_timesteps]
                         + [vals.get(k) for k in self.FIELDS])
        self._f.flush()

    def close_file(self):
        self._f.close()


def _mk_env(stages, episode_log, cand_extra=(), reward=None,
            battery_draw=None):
    """Monitor on each episode (episode reward/length for the class
    curves) + SB3's DummyVecEnv + VecNormalize (obs ON / reward OFF).
    DummyVecEnv, not Gymnasium's SyncVectorEnv: SB3's VecEnvWrapper
    protocol (get_attr with indices, mask passthrough) is what
    VecNormalize and MaskablePPO actually speak — SB3 2.9 ships
    DummyVecEnv as its own wrapper."""
    def make():
        return Monitor(CoordEnv(stages=stages, episode_log=episode_log,
                                cand_extra=cand_extra, reward=reward,
                                battery_draw=battery_draw))
    venv = DummyVecEnv([make])
    venv = VecNormalize(venv, norm_obs=True, norm_reward=False,
                        clip_obs=CLIP_OBS, training=True)
    # NO vec-env seeding: the sim is zero-RNG by law and CoordEnv
    # consumes no randomness; the ONLY stochastic actor is the PPO
    # sampler, seeded via MaskablePPO(seed=...)
    return venv


def train_one(seed: int, algo: str = "ppo", total: int = TOTAL_TIMESTEPS,
              out_dir: str = None) -> dict:
    """ONE independent PPO training run. Writes <algo>_v1_s<seed>.zip
    (MaskablePPO.save), .stats.json (norm stats + policy_id + origin
    + FULL training record — the identity law, §12.9.7),
    .diagnostics.csv and .episodes.csv under CK_DIR (or out_dir).
    Determinism law: torch.set_num_threads(1) + fixed seeds; the
    tiny-budget --self-check pin proves same (algo, seed) ->
    identical episode digests."""
    if algo not in ALGOS:
        raise ValueError(f"algo {algo!r} must be one of {sorted(ALGOS)}")
    torch.set_num_threads(1)
    hyper = dict(ALGOS[algo])
    reward = fam_reward(algo)
    stages = fam_stages(algo)
    heldout = fam_heldout(algo)
    cand_extra = fam_cand_extra(algo)
    battery_draw = fam_draw(algo)
    log: list[dict] = []
    t0 = time.time()
    venv = _mk_env(stages, log, cand_extra=cand_extra, reward=reward,
                   battery_draw=battery_draw)
    model = MaskablePPO("MlpPolicy", venv, device="cpu",
                        policy_kwargs={"net_arch": list(NET_ARCH)},
                        n_steps=N_STEPS, batch_size=BATCH,
                        n_epochs=EPOCHS, clip_range=CLIP,
                        ent_coef=ENT_COEF, learning_rate=LR,
                        gamma=hyper["gamma"],
                        gae_lambda=hyper["gae_lambda"],
                        seed=seed, verbose=0)
    od = out_dir or CK_DIR
    os.makedirs(od, exist_ok=True)
    diag = DiagnosticsCSV(os.path.join(od, f"{algo}_v1_s{seed}.diagnostics.csv"),
                          episode_log=log)
    if algo == INIT_ALGO:
        total = 0        # the no-learning control: learn() NEVER
                         # runs — the saved model IS the random
                         # initialization of the PPO class
    else:
        model.learn(total_timesteps=total, callback=diag, log_interval=1,
                    progress_bar=False)
    diag.close_file()
    wall = time.time() - t0
    mean = [float(x) for x in venv.obs_rms.mean]
    var = [float(x) for x in venv.obs_rms.var]
    record = {
        "kind": ("PPO (clipped on-policy policy gradient, GAE) via "
                 "SB3 MaskablePPO — MLP [64,64] tanh over the SHARED "
                 "policy_mod.ppo_obs_vector (the §12.9.3 observation "
                 "fields ONLY; the MLP adds CAPACITY, never "
                 "information), masked action sampling PLUS the "
                 "shipped Policy.choose mask law at execution"),
        "changed_vs_entries_31_32": ("the learner AND the function "
                                     "class (linear 8-param -> MLP), "
                                     "together — stated, not hidden; "
                                     "observation/mask/stages/reward/"
                                     "budget scale/gates are the SAME"),
        "train_stages": stages,
        "heldout_stages": heldout,
        "heldout_note": (
            "entry 37 (DESIGN §12.9.15): the held-out FACTOR is the "
            "battery PAIRS — rl_train.E37_HELDOUT_PAIRS (the four "
            "crossover pairs with unseen low/high values, the "
            "both-sufficient (150,150) control, and the both-"
            "insufficient (60,70) control) — declared BEFORE "
            "training and NEVER drawn in a training episode; the "
            "GRID-B evaluation is entry 36's COMMITTED e1 pack grid "
            "UNCHANGED. No new held-out stage names exist."
            if algo in ("ppo_bc", "ppo_bh") else
            "held-out stage names as listed; never trained on, "
            "never consulted for any choice"),
        "battery_draws": (list(battery_draw) if battery_draw else None),
        "cand_extra": list(cand_extra),
        "selection_rule": "NONE — the final model ships; held-out "
                          "stages/pairs NEVER trained on, NEVER "
                          "consulted for any choice",
        "hyper": {"net_arch": list(NET_ARCH), "n_steps": N_STEPS,
                  "batch_size": BATCH, "n_epochs": EPOCHS,
                  "clip_range": CLIP, "ent_coef": ENT_COEF,
                  "learning_rate": LR, **hyper},
        "normalization": (
            "VecNormalize: obs ON (running mean/var, clip_obs "
            f"{CLIP_OBS}, epsilon {EPS_OWN}), reward OFF — "
            "norm_reward=False keeps the undiscounted episode "
            "return bit-identical to the mission-metric objective "
            "(the entry-31 γ=1 honesty law); the exported mean/var "
            "ride the sidecar so the eval arm applies the SAME "
            "arithmetic — the DETERMINISM replay rebuilds the "
            "trace from scenario.json alone"),
        "mean": mean, "var": var, "epsilon": EPS_OWN,
        "clip_obs": CLIP_OBS, "cand_slots": policy_mod.PPO_CAND_SLOTS,
        "action_law": ("index 0 = wait; index 1+i = "
                       "obs['candidates'][i] in the sim's survey "
                       "order; MaskablePPO restricts SAMPLING to "
                       "the shipped action_masks(); Policy.choose "
                       "RAISES at execution outside it — mask "
                       "enforced at both ends, requirement 7"),
        "hold_loop_law": ("no step-limit hack: stalling pays "
                          "time/energy per interval at γ=1 AND "
                          "trades the +10 success terminal for the "
                          "-10 fail terminal at mission_s — pinned "
                          "non-vacuously in --self-check"),
        "reward_terms": dict(reward),
        "reward_single_source": (
            "reward_terms IMPORTED from tools/rl_train."
            + ("REWARD_RA (energy_per_wh raised -0.02 -> -0.05; the "
               "SOLE difference from REWARD, PRE-DECLARED in DESIGN "
               "§12.9.13 before any ppo_ra run existed — the ONE "
               "thing this family moves)"
               if algo == "ppo_ra" else
               "REWARD — qlearn, sarsa and PPO share ONE objective")
            + ("; ppo_ev carries the entry-31 law VERBATIM — its "
               "change is the OBSERVATION, never the objective"
               if algo == "ppo_ev" else "")),
        "boundary_shift": ("env intervals charge [t_i, t_{i+1}) "
                           "(own tick charged to own action) vs "
                           "rl_train's (t_i, t_{i+1}]; per-episode "
                           "TOTALS equal (pinned vs the raw-ledger "
                           "re-derivation); per-transition boundary "
                           "rows land one decision later — inherent "
                           "to pausing before the tick's recorder "
                           "rows are written; DOCUMENTED, not hidden"),
        "terminal_law": ("goal latch -> terminated success; mission "
                         "clock -> terminated FAIL; one terminal per "
                         "episode; truncated NEVER (intrinsic "
                         "horizon, entry 31's pin re-executed)"),
        "episodes_collected": len(log),
        "successes_in_training": sum(1 for r in log if r["success"]),
        "decisions_total": total,
        "seed": seed,
        "wall_s": round(wall, 3),
        "simulated_s": round(sum(r["end_t"] for r in log), 1),
        "torch_threads": 1,
        "torch": torch.__version__,
        "sb3": stable_baselines3.__version__,
        "gymnasium": gymnasium.__version__,
    }
    if algo == INIT_ALGO:
        origin = (f"NO-LEARNING CONTROL — untrained random-init MLP "
                  "checkpoint of the PPO class: tools/rl_ppo.py "
                  f"seed {seed}, learn() NEVER CALLED, zero episodes "
                  "collected; the normalization sidecar is IDENTITY "
                  "(mean 0, var 1 — no observation was ever seen, so "
                  "no statistics CAN exist). It is the no-learning "
                  "baseline of the SAME MLP class the PPO arm trains "
                  "in (entry 31/32's init-control law, carried to "
                  "the net). NOT hand-set behavior — an initializer, "
                  "and it says so.")
    else:
        origin = (f"RL_TRAIN: PPO (SB3 MaskablePPO, clipped on-policy PG, "
              f"gamma {hyper['gamma']}, gae_lambda "
              f"{hyper['gae_lambda']}) MLP[64,64] over the shipped "
              "observation fields (policy_mod.ppo_obs_vector — "
              "lawful channels only"
              + (", PLUS the lawful battery_wh candidate field — the "
                 "ra_* scenarios broadcast each rover's remaining Wh "
                 "in its HELLO beacon, and cand_extra reads it "
                 "(sidecar cand_extra records the channel)"
                 if cand_extra else "")
              + "), masked sampling + the shipped "
              f"choose() mask law; tools/rl_ppo.py seed {seed}; "
              f"train stages {stages} ONLY, {total} decisions; "
              f"reward terms {dict(reward)}"
              + (" — the SAME constants qlearn/sarsa trained on"
                 if reward is REWARD else
                 " — REWARD_RA: the entry-31/32 law with "
                 "energy_per_wh RAISED, the only objective change "
                 "(pre-declared DESIGN §12.9.13)")
              + f"; held-out {heldout} NEVER trained on. NOT "
              "hand-set; a real learning process produced this file.")
    if algo in ("ppo_g99", "ppo_l100"):
        origin = (f"ABLATION ({algo}): IDENTICAL to the ppo_v1 "
                  "family in EVERYTHING except the named "
                  "delayed-credit knob "
                  f"{json.dumps(dict(ALGOS[algo]), sort_keys=True)}; "
                  + origin)
    if algo == "ppo_ra":
        origin = ("RESOURCE-AWARE OBJECTIVE (ppo_ra, entry 35): "
                  "identical to the committed ppo_v1 family in "
                  "EVERYTHING except the reward constants "
                  f"{dict(REWARD_RA)} — energy priced 2.5x, "
                  "PRE-DECLARED in DESIGN §12.9.13 before any run; "
                  + origin)
    elif algo == "ppo_ev":
        origin = ("ENERGY-VISIBLE OBSERVATION (ppo_ev, entry 35): "
                  "the ONLY changes vs ppo_v1 are (i) the ra_* train "
                  "stages, which carry the hello_battery broadcast "
                  "the parents lack (beacon bytes pay REAL airtime — "
                  "ra digests differ from the parents' BY DESIGN), "
                  "and (ii) the cand_extra battery_wh channel; the "
                  "objective stays the entry-31 law VERBATIM — this "
                  "family tests SEEING, never PRICING; " + origin)
    elif algo == "ppo_bc":
        origin = ("BATTERY-CROSSOVER DISTRIBUTION (ppo_bc, entry 37 "
                  "§12.9.15): trains on rl_coord_e2 (the certified "
                  "mandatory-push stage where EITHER hand can be the "
                  "pack-risky one), with the packs drawn PER EPISODE "
                  f"from the declared 12-draw list {battery_draw} "
                  "(battery the ONLY mutated field, cycled by episode "
                  "index — sim stays zero-RNG), and reads the lawful "
                  "battery_wh candidate channel; objective, net, "
                  "mask, budget and seam IDENTICAL to ppo_v1 — the "
                  "distribution + the channel are the entire "
                  "treatment; held-out battery PAIRS (E37_HELDOUT_"
                  "PAIRS) and the committed e1 pack grid NEVER "
                  "trained on; " + origin)
    elif algo == "ppo_bh":
        origin = ("BATTERY-HIDDEN CONTROL (ppo_bh, entry 37 "
                  "§12.9.15): the ppo_bc twin with the resource "
                  "GENUINELY absent — trains on rl_coord_e2h "
                  "(hello_battery OFF: no pack on the air, no "
                  "battery field in the vector) under the SAME "
                  "per-episode draw list — the packs vary, but "
                  "invisibly; everything else IDENTICAL to the "
                  "ppo_bc family. "
                  "This family cannot READ the fork; whatever it "
                  "learns is what a constant or a cue can do, "
                  "measured — the access half of the "
                  "access-vs-use question; " + origin)
    stats = {"policy_id": f"rlcoord.{algo}_v1_s{seed}",
             "origin": origin, "hyper": record["hyper"],
             "mean": mean, "var": var, "epsilon": EPS_OWN,
             "clip_obs": CLIP_OBS, "cand_slots": policy_mod.PPO_CAND_SLOTS,
             "cand_extra": list(cand_extra)}
    zpath = os.path.join(od, f"{algo}_v1_s{seed}.zip")
    model.save(zpath)
    with open(os.path.join(od, f"{algo}_v1_s{seed}.stats.json"), "w") as f:
        json.dump({**stats, "training": record}, f, sort_keys=True,
                  indent=1)
    with open(os.path.join(od, f"{algo}_v1_s{seed}.episodes.csv"), "w",
              newline="") as f:
        if log:
            w = csv.DictWriter(f, fieldnames=list(log[0].keys()))
            w.writeheader()
            w.writerows(log)
    return {"zip": zpath, "stats": stats, "record": record,
            "episodes": log}


# ------------------------------------------------------------------ gate

def _greedy_drive(env, prefer_first_hand=True, force_action=None):
    """scripted deterministic driver for the gate (no net): pick the
    first legal HAND when any, else wait; or force a fixed name."""
    while True:
        cur = env._cur
        if cur is None:
            break
        mask = env.action_masks()
        names = [policy_mod.ppo_index_name(cur["obs"], i)
                 for i in range(len(mask)) if mask[i]]
        hands = [n for n in names if n != "wait"]
        want = force_action if force_action is not None else (
            hands[0] if hands else "wait")
        idx = names.index(want) if want in names else 0
        _o, _r, term, _tr, _i = env.step(idx)
        if term:
            break


def _replay_seq(stage, seq):
    """one synchronous full run with FixedSeqPolicy; returns (ro,
    digests/goal meta)."""
    ro = run_mission.Rollout(run_mission.load_scenario(
        run_mission.scenario_path(stage)))
    pol = FixedSeqPolicy(seq)
    ro.agents["uav"].task_policy = pol
    ro.run()
    return ro


def _ledger_return(ro, t_first):
    """the entry-31/32 decomposition re-derived INDEPENDENTLY here
    from the raw ledgers over (t_first, end] — same style as
    rl_train's own gate."""
    _ag, t_goal = run_mission.goal_met(ro)
    end = t_goal if t_goal is not None else float(ro.scen["mission_s"])
    return ((REWARD["success"] if t_goal is not None
             else REWARD["fail"])
            + REWARD["time_per_s"] * (end - t_first)
            + REWARD["energy_per_wh"] * sum(
                r["wh_move"] + r["wh_tx"] for r in ro.energy
                if t_first < r["t"] <= end)
            + REWARD["comms_per_send"] * sum(
                1 for e in ro.net.ledger
                if e.get("ev") == "send" and e.get("kind") != "HELLO"
                and t_first < e["t_sent"] <= end)), t_goal is not None


def _self_check() -> int:
    ok, bad = [], []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    torch.set_num_threads(1)
    import tempfile

    # -- 1) SEQUENTIAL EQUIVALENCE (requirement 6, the anti-wrapper
    #        pin). Capture a tasking sequence from stage b through a
    #        spy on the SHIPPED loader (synchronous), then replay the
    #        SAME sequence through the interleaved env step-by-step.
    #        Both paths must give the same digest (same sim, paused
    #        not re-run), the same consult times, and the env's
    #        per-step rewards must sum to the raw-ledger
    #        decomposition.
    scen = run_mission.load_scenario(run_mission.scenario_path(
        "rl_coord_b"))
    ro0 = run_mission.Rollout(scen)

    class Spy(policy_mod.Policy):
        kind = "spy"

        def __init__(self):
            policy_mod.Policy.__init__(self, {"name": "spy"})
            self.rows = []

        def select(self, obs, legal):
            self.rows.append((copy.deepcopy(obs), tuple(sorted(legal))))
            hands = [c["rover"] for c in obs["candidates"]]
            return hands[0] if hands else "wait"

    spy = Spy()
    ro0.agents["uav"].task_policy = spy
    ro0.run()
    seq = [(hands[0] if (hands := [c["rover"] for c in o["candidates"]])
            else "wait") for o, _ in spy.rows]
    t_first = spy.rows[0][0]["t"]

    log = []
    env = CoordEnv(stages=["rl_coord_b"], episode_log=log)
    env.reset()
    rs, consult_ts = [], []
    while True:
        cur = env._cur
        k = len(rs)
        want = seq[k] if k < len(seq) else "wait"
        mask = env.action_masks()
        names = [policy_mod.ppo_index_name(cur["obs"], i)
                 for i in range(env.cand_slots + 1) if mask[i]]
        idx = names.index(want)
        consult_ts.append(cur["obs"]["t"])
        _o, r, term, trunc, _i = env.step(idx)
        rs.append(r)
        if term:
            break
    assert trunc is False
    alt, _succ = _ledger_return(ro0, t_first)
    cond("SEQUENCE-REPLAY EQUIVALENCE: identical scripted sequence "
         "through the interleaved env and the synchronous run gives "
         "BYTE-IDENTICAL digests, consult times match one-for-one, "
         "and the env's step rewards sum EXACTLY to the entry-31/32 "
         "decomposition re-derived from the RAW LEDGERS — the env "
         "IS the sim (one Rollout, paused per decision), the reward "
         "is ONE law shared by qlearn/sarsa/PPO, and the interval "
         "partition is exact even over a nasty shape: this episode's "
         "replay INCLUDES the two t=12.0 consults and the post-ban "
         "shrunken mask (the same-tick pair is exactly what would "
         "double-charge a naive interval-index law)",
         log[0]["digest"] == ro0.digest()
         and consult_ts == [o["t"] for o, _ in spy.rows]
         and abs(sum(rs) - alt) < 1e-6
         and len(rs) >= 3 and log[0]["decisions"] >= 3
         and consult_ts[0] == consult_ts[1])

    # -- 2) OBSERVATION HONESTY through the ENV's own consults: the
    #        field-exact §12.9.3 key sets at EVERY consult (scan the
    #        spy rows captured on the shipped path — identical
    #        objects flow through the env — plus the env's own
    #        pending obs each step).
    keys_ok = all(
        set(o) == {"t", "agent", "site", "task_cap", "goal_in_hand",
                   "beliefs_unconfirmed", "dispatched", "ineligible",
                   "candidates"}
        and all(set(c) == {"rover", "grade", "fix_age_s", "dist_m",
                           "site_dist_m", "cap_declared", "banned",
                           "already_tasked"}
                for c in o["candidates"])
        for o, _ in spy.rows)
    cond("the env's consults see the field-exact §12.9.3 "
         "observation at EVERY consult (top keys + candidate keys "
         "EXACT; battery/Wh/work-state/lane/armedness/link/energy "
         "appear NOWHERE — entry 33's scan, now run through the "
         "PPO path)", keys_ok and len(spy.rows) > 0)

    # -- 3) HOLD-LOOP PRESSURE (requirement 7, non-vacuous): the
    #        all-wait replay FAILS at the mission clock (terminated,
    #        truncated never — verified through the interleaved env)
    #        and its episode return is STRICTLY below the tasking
    #        replay's: stalling manufactures no return.
    logw = []
    envw = CoordEnv(stages=["rl_coord_b"], episode_log=logw)
    envw.reset()
    rs_w = []
    while True:
        _o, r, term, trunc, _i = envw.step(0)   # wait always legal
        rs_w.append(r)
        if term:
            break
    epw = logw[0]
    cond("hold-loop pressure EXECUTED: driving wait at EVERY "
         "consult reaches the -10 FAIL terminal (success False, "
         "truncated never, one terminal) and its total return is "
         "STRICTLY below the tasking replay's — the hold loop "
         "cannot farm return: every interval pays its own "
         "time/energy/comms at γ=1 and stalling trades +10 for -10",
         epw["success"] is False and epw["end_t"] == 300.0
         and sum(rs_w) < sum(rs)
         and epw["holds"] == epw["decisions"] > 0 and trunc is False)

    # -- 4) MASK LAW at the env end: an out-of-mask step RAISES
    #        (never clamped); action_masks() equals the shipped
    #        legal names at EVERY consult of a real stage-c episode;
    #        and a MASKED predict on a wait-only mask returns wait —
    #        the mask, not the raw logits, decides what the sampler
    #        can reach.
    e4 = CoordEnv(stages=["rl_coord_b"])
    e4.reset()
    raised = False
    dead_seen = 0
    while True:
        cur = e4._cur
        if cur is None:
            break
        dead = [i for i in range(e4.cand_slots + 1)
                if not e4.action_masks()[i]]
        if dead:
            # a REAL dead slot at a REAL consult (after the ban the
            # mask shrinks on b): stepping it must RAISE at the env,
            # and the env must stay paused (no action was handed).
            try:
                e4.step(dead[0])
            except ValueError:
                raised = True
                dead_seen += 1
            break
        mask = e4.action_masks()
        names = [policy_mod.ppo_index_name(cur["obs"], i)
                 for i in range(e4.cand_slots + 1) if mask[i]]
        hands = [n for n in names if n != "wait"]
        e4.step(names.index(hands[0]) if hands else 0)
    # finish the abandoned episode cleanly so the worker thread exits
    try:
        e4.reset()
    except Exception:
        pass
    cond("an out-of-mask step RAISES at the env on a consult with a "
         "REAL dead slot (the shrunken post-ban mask on b): refused "
         "at the env, never clamped — and MaskablePPO's sampler "
         "could not have drawn that index either, so requirement 7 "
         "holds at BOTH ends", raised and dead_seen == 1)

    e7 = CoordEnv(stages=["rl_coord_c"])
    e7.reset()
    ok7 = True
    while True:
        cur = e7._cur
        if cur is None:
            break
        mask = e7.action_masks()
        names = sorted(policy_mod.ppo_index_name(cur["obs"], i)
                       for i in range(e7.cand_slots + 1) if mask[i])
        ok7 &= names == list(cur["legal"])
        hands = [n for n in names if n != "wait"]
        idx = names.index(hands[0]) if hands else 0
        _o, _r, term, _tr, _i = e7.step(idx)
        if term:
            break
    cond("action_masks() == the SHIPPED legal names at EVERY "
         "consult of a real stage-c episode (mask parity: sampling "
         "end and execution end read the SAME law)", ok7)

    # -- 5) TRAINING DETERMINISM (tiny budget, real learn): two runs
    #        same (algo, seed) -> identical episode digest streams +
    #        identical zip-bytes? (zip bytes embed no timestamps for
    #        torch.save? zip CAN differ in ordering — the HONEST pin
    #        is the episode digest stream (the action sequence), and
    #        the loaded model's predict equality.)
    with tempfile.TemporaryDirectory() as td:
        ra = train_one(7, "ppo", total=32, out_dir=td)
        rb = train_one(7, "ppo", total=32, out_dir=os.path.join(td, "x"))
        da = [e["digest"] for e in ra["episodes"]]
        db = [e["digest"] for e in rb["episodes"]]
        cond("PPO training determinism at tiny budget: same seed "
             "twice -> IDENTICAL episode digest streams (the "
             "behavior the checkpoint produces, not merely the "
             "weights — torch pinned to 1 thread; the entry-31 "
             "contention accident's lesson applied to a net)",
             da == db and len(da) >= 1)

        # -- 6) LOAD-THROUGH-SEAM: the checkpoint loads through
        #        policy.load_policy (the shipped seam, spec-only) and
        #        replays rl_coord_b byte-identically TWICE — the
        #        exact path check.py's DETERMINISM gate will walk in
        #        eval. The sidecar carries the full config, the
        #        reward constants IDENTICAL to rl_train.REWARD, and
        #        an origin naming the process VERBATIM.
        spec = {"name": "ppo",
                "checkpoint": os.path.join(td, "ppo_v1_s7.zip"),
                "stats": os.path.join(td, "ppo_v1_s7.stats.json")}
        digs = []
        for _ in range(2):
            rr = run_mission.Rollout(run_mission.load_scenario(
                run_mission.scenario_path("rl_coord_b")))
            rr.agents["uav"].task_policy = policy_mod.load_policy(spec)
            rr.run()
            digs.append(rr.digest())
        st = json.load(open(spec["stats"]))
        cond("trained checkpoint loads through policy.load_policy and "
             "replays rl_coord_b BYTE-IDENTICALLY twice — the ppo "
             "arm is reproducible from the spec ALONE (norm stats as "
             "arithmetic + deterministic argmax), which is what "
             "check.py's DETERMINISM gate demands of every eval row",
             digs[0] == digs[1])
        cond("identity law: the sidecar carries hyper (gamma/lambda/"
             "net/clipping/lr), the reward terms EQUAL "
             "rl_train.REWARD (one objective for all three "
             "algorithms), train stages a/b/c ONLY (held-out never), "
             "selection rule NONE, and an origin that says VERBATIM "
             "how the file was made",
             st["training"]["reward_terms"] == dict(rl_train.REWARD)
             and st["training"]["train_stages"] == TRAIN_STAGES
             and not set(st["training"]["train_stages"])
             & set(HELDOUT_STAGES)
             and st["training"]["selection_rule"].startswith("NONE")
             and st["origin"].startswith("RL_TRAIN: PPO"))
        # masked-predict law on a REAL wait-only consult: a raw
        # model's argmax under mask [T,F,F] MUST be wait — even a
        # deliberately silly mask vector cannot make a masked
        # predict reach a dead slot.
        import numpy as _np
        mdl = policy_mod.load_policy(spec).model
        o7, _ = CoordEnv(stages=["rl_coord_c"]).reset()
        act, _s = mdl.predict(o7, deterministic=True,
                              action_masks=_np.array([True, False,
                                                      False]))
        cond("masked predict never reaches a dead slot: on a "
             "wait-only mask the model returns index 0 (wait) even "
             "if its raw logits favored a hand — the mask is the "
             "law at sampling time (requirement 7)", act == 0)

    # -- 7) the ablation families exist and bite: config differs ONLY
    #        in the named knob; a tiny ppo_g99 run is deterministic
    #        too and its sidecar says ABLATION.
    with tempfile.TemporaryDirectory() as td:
        rg = train_one(7, "ppo_g99", total=32, out_dir=td)
        cfg = rg["record"]["hyper"]
        stg = rg["stats"]
        cond("ablation families are the ONE-knob law: ppo_g99 "
             "carries gamma 0.99 lambda 0.95 and everything else "
             "equals the ppo_v1 family constants; its origin says "
             "ABLATION; it trains and checkpoints under its own "
             "family name",
             cfg["gamma"] == 0.99 and cfg["gae_lambda"] == GAE_LAMBDA
             and stg["origin"].startswith("ABLATION"))
        rl1 = train_one(7, "ppo_l100", total=8, out_dir=os.path.join(td, "y"))
        cond("ppo_l100 carries lambda 1.00 gamma 1.0 (the other "
             "delayed-credit knob) and trains",
             rl1["record"]["hyper"]["gae_lambda"] == 1.0
             and rl1["record"]["hyper"]["gamma"] == GAMMA)

    # -- 8) ENTRY 35 ppo_ra — the OBJECTIVE-only law, EXECUTED. The
    #        reward pair differs in EXACTLY ONE key; the same scripted
    #        sequence through both envs gives the SAME digests and a
    #        DIFFERENT return (energy strictly positive — the moved
    #        constant bites, non-vacuously); and the family trains,
    #        checkpoints, and self-describes.
    cond("REWARD_RA vs REWARD: EXACTLY one key differs "
         "(energy_per_wh -0.02 -> -0.05); everything else equal",
         set(REWARD_RA) == set(REWARD)
         and all(REWARD_RA[k] == REWARD[k] for k in REWARD
                 if k != "energy_per_wh")
         and REWARD_RA["energy_per_wh"] == -0.05)
    log8, log8b = [], []
    e8a = CoordEnv(stages=["rl_coord_b"], episode_log=log8)
    e8b = CoordEnv(stages=["rl_coord_b"], episode_log=log8b,
                   reward=REWARD_RA)
    e8a.reset()
    e8b.reset()
    s8a, s8b = [], []
    while True:
        cur = e8a._cur
        if cur is None:
            break
        mask = e8a.action_masks()
        names = [policy_mod.ppo_index_name(cur["obs"], i)
                 for i in range(e8a.cand_slots + 1) if mask[i]]
        hands = [n for n in names if n != "wait"]
        idx = names.index(hands[0]) if hands else 0
        _o, r8a, term8, _tr, _i = e8a.step(idx)
        _o, r8b, term8b, _tr, _i = e8b.step(idx)
        assert term8 == term8b, "two reward dicts must not change " \
            "the SIM — only the scalars"
        s8a.append(r8a)
        s8b.append(r8b)
        if term8:
            break
    cond("the ppo_ra objective BITES: the IDENTICAL scripted action "
         "sequence on rl_coord_b through the base-reward env and the "
         "REWARD_RA env yields BYTE-IDENTICAL episode digests (the "
         "sim does not see the reward — objective never steers the "
         "world) yet a STRICTLY different episode return (energy is "
         "strictly positive on this episode) — the family's one "
         "moved constant actually changes the objective, executed "
         "non-vacuously",
         len(s8a) == len(s8b) >= 3 and log8[0]["digest"]
         == log8b[0]["digest"] and abs(sum(s8a) - sum(s8b)) > 1e-6)

    # -- 9) ENTRY 35 families end to end: ppo_ra carries REWARD_RA
    #        and NOTHING else changes (same stages a/b/c, blind obs:
    #        cand_extra empty); ppo_ev carries cand_extra
    #        ["battery_wh"], the ra stages as train/held-out sets,
    #        and the entry-31 reward VERBATIM; and its checkpoint
    #        loads through the shipped seam, replays rl_coord_ra_b
    #        byte-identically TWICE (the DETERMINISM path on the
    #        energy-visible stage), and RAISES when the SAME net is
    #        loaded on the battery-less rl_coord_b — the half-knob
    #        refusal re-executed from the OTHER side (a
    #        battery-demanding net refuses a stage that never
    #        broadcast; policy.py's POLICY gate pins the vectorizer
    #        law itself).
    with tempfile.TemporaryDirectory() as td:
        rra = train_one(11, "ppo_ra", total=32, out_dir=td)
        stp, rrp = rra["stats"], rra["record"]
        cond("ppo_ra self-describes honestly: reward_terms EQUAL "
             "REWARD_RA, train stages a/b/c (blind stages — an ra "
             "stage is not needed to price energy), gamma/lambda the "
             "primary family's, cand_extra EMPTY (observation "
             "unchanged), origin says RESOURCE-AWARE VERBATIM",
             rrp["reward_terms"] == dict(REWARD_RA)
             and rrp["train_stages"] == TRAIN_STAGES
             and rrp["hyper"]["gamma"] == GAMMA
             and rrp["hyper"]["gae_lambda"] == GAE_LAMBDA
             and stp["cand_extra"] == []
             and stp["origin"].startswith("RESOURCE-AWARE"))
        rev = train_one(11, "ppo_ev", total=32, out_dir=td)
        ste, rep = rev["stats"], rev["record"]
        dim_ev = policy_mod.ppo_obs_dim(policy_mod.PPO_CAND_SLOTS,
                                        ("battery_wh",))
        cond("ppo_ev self-describes honestly: train stages == the "
             "energy-visible ra_a/ra_b/ra_c, held-out ra_h1/ra_h2 "
             "DISJOINT from them, cand_extra ['battery_wh'], norm "
             "vectors sized to the ENERGY-VISIBLE obs dim, "
             "reward_terms EQUAL to the entry-31 REWARD verbatim "
             "(the OBSERVATION moved, never the objective), origin "
             "says ENERGY-VISIBLE",
             rep["train_stages"] == rl_train.RA_TRAIN_STAGES
             and not set(rep["train_stages"])
             & set(rl_train.RA_HELDOUT_STAGES)
             and ste["cand_extra"] == ["battery_wh"]
             and len(ste["mean"]) == dim_ev == len(ste["var"])
             and rep["reward_terms"] == dict(rl_train.REWARD)
             and ste["origin"].startswith("ENERGY-VISIBLE"))
        spev = {"name": "ppo",
                "checkpoint": os.path.join(td, "ppo_ev_v1_s11.zip"),
                "stats": os.path.join(td, "ppo_ev_v1_s11.stats.json")}
        digs = []
        for _ in range(2):
            rr = run_mission.Rollout(run_mission.load_scenario(
                run_mission.scenario_path("rl_coord_ra_b")))
            rr.agents["uav"].task_policy = policy_mod.load_policy(spev)
            rr.run()
            digs.append(rr.digest())
        raised_ev = False
        try:
            rr = run_mission.Rollout(run_mission.load_scenario(
                run_mission.scenario_path("rl_coord_b")))
            rr.agents["uav"].task_policy = policy_mod.load_policy(spev)
            rr.run()
        except ValueError:
            raised_ev = True
        cond("the energy-visible checkpoint loads through the shipped "
             "seam and replays rl_coord_ra_b BYTE-IDENTICALLY twice "
             "(norm stats + the battery channel ride the sidecar — "
             "check.py's DETERMINISM path walks this on every eval "
             "row), and the SAME checkpoint on the battery-less "
             "rl_coord_b RAISES: a battery-demanding net refuses a "
             "stage that never broadcast — the half-knob law pinned "
             "from BOTH sides", digs[0] == digs[1] and raised_ev)

    # -- 10) ENTRY 37 ppo_bc/ppo_bh — the DRAW LAW, EXECUTED. 13
    #        e2 resets (the 12-draw list + one wrap): the ROLLOUT's
    #        own scenario dict must show the declared pack pair by
    #        episode index; EVERY non-battery scenario field must
    #        equal the yaml VERBATIM (a mutation outside battery_wh
    #        would silently add a second factor); the first consult
    #        must STATE the drawn level on each candidate (beacon
    #        picture, never above capacity); the e2h mirror must
    #        carry NO battery field at all (the channel is the
    #        STAGE's, never the env's). Then the one-variable law on
    #        both family configs, and training with the draw stays
    #        DETERMINISTIC with the draw recorded per episode.
    with tempfile.TemporaryDirectory() as td:
        env_bc = CoordEnv(stages=[rl_train.E2_TRAIN_STAGE],
                          battery_draw=rl_train.E2_DRAWS)
        yaml_scen = run_mission.load_scenario(
            run_mission.scenario_path(rl_train.E2_TRAIN_STAGE))
        seen_draws, other_ok, vis_ok = [], True, True
        for i in range(13):
            env_bc.reset()
            fa = env_bc._ro.scen["fleet"]["rover_a"]["battery_wh"]
            fb = env_bc._ro.scen["fleet"]["rover_b"]["battery_wh"]
            seen_draws.append((fa, fb))
            for ag in ("rover_a", "rover_b"):
                for k, v in yaml_scen["fleet"][ag].items():
                    if k == "battery_wh":
                        continue
                    if env_bc._ro.scen["fleet"][ag][k] != v:
                        other_ok = False
            cands = env_bc._cur["obs"]["candidates"]
            vis_ok &= (all("battery_wh" in c for c in cands)
                       and all(c["battery_wh"] <= (fa if c["rover"]
                                                   == "rover_a"
                                                   else fb) + 1e-9
                               for c in cands))
        env_bc._in.put("wait")           # unblock the last episode
        env_bc._worker.join(timeout=30.0)
        env_bh = CoordEnv(stages=[rl_train.E2_HIDDEN_STAGE],
                          battery_draw=rl_train.E2_DRAWS)
        env_bh.reset()
        hidden_ok = all("battery_wh" not in c
                        for c in env_bh._cur["obs"]["candidates"])
        env_bh._in.put("wait")
        env_bh._worker.join(timeout=30.0)
        exp_draws = [((rl_train.E2_DRAWS[i % 12]["rover_a"]),
                      (rl_train.E2_DRAWS[i % 12]["rover_b"]))
                     for i in range(13)]
        cond("the DRAW LAW is REAL and the ONLY factor: 13 e2 resets "
             "show the ROLLOUT's OWN scenario packs == "
             "rl_train.E2_DRAWS[ep % 12] (wrap included), every NON-"
             "battery scenario field byte-equal to the yaml (no "
             "second factor), the consult's candidates STATE the "
             "drawn level (beacon picture, never above capacity), "
             "and e2h candidates carry NO battery_wh at all — the "
             "channel belongs to the stage, never to the env",
             seen_draws == exp_draws and other_ok and vis_ok
             and hidden_ok)
        rbc = train_one(13, "ppo_bc", total=32, out_dir=td)
        sbc, rrec = rbc["stats"], rbc["record"]
        dim_bc = policy_mod.ppo_obs_dim(policy_mod.PPO_CAND_SLOTS,
                                        ("battery_wh",))
        cond("ppo_bc self-describes honestly (the ONE-variable law): "
             "train stage rl_coord_e2 ONLY, cand_extra ['battery_wh'] "
             "with the norm vectors sized to the energy-visible dim, "
             "reward_terms == the entry-31 REWARD VERBATIM (entry 35's "
             "PRICING NOT moved — the +-10 terminal already prices "
             "the doomed pick; the treatment is the DISTRIBUTION + "
             "the CHANNEL), gamma/lambda the primary family's, "
             "battery_draws == E2_DRAWS, heldout_stages EMPTY with a "
             "heldout_note naming the battery PAIRS, origin says "
             "BATTERY-CROSSOVER VERBATIM",
             rrec["train_stages"] == [rl_train.E2_TRAIN_STAGE]
             and sbc["cand_extra"] == ["battery_wh"]
             and len(sbc["mean"]) == dim_bc == len(sbc["var"])
             and rrec["reward_terms"] == dict(rl_train.REWARD)
             and rrec["hyper"]["gamma"] == GAMMA
             and rrec["hyper"]["gae_lambda"] == GAE_LAMBDA
             and rrec["battery_draws"] == rl_train.E2_DRAWS
             and rrec["heldout_stages"] == []
             and "battery PAIRS" in rrec["heldout_note"]
             and sbc["origin"].startswith("BATTERY-CROSSOVER"))
        rbh = train_one(13, "ppo_bh", total=32,
                        out_dir=os.path.join(td, "y"))
        sbh, rrec2 = rbh["stats"], rbh["record"]
        cond("ppo_bh is the HIDDEN twin, not a rebrand: stage "
             "rl_coord_e2h ONLY (pack NOT on the air), cand_extra "
             "EMPTY with the BASE vector dim (bit-identical vector "
             "law to ppo_v1 — the net is not merely ignoring a "
             "channel, the channel does not EXIST there), the SAME "
             "E2_DRAWS (the packs vary, but invisibly), the SAME "
             "REWARD, origin says BATTERY-HIDDEN VERBATIM",
             rrec2["train_stages"] == [rl_train.E2_HIDDEN_STAGE]
             and sbh["cand_extra"] == []
             and len(sbh["mean"]) == policy_mod.ppo_obs_dim()
             and rrec2["battery_draws"] == rl_train.E2_DRAWS
             and rrec2["reward_terms"] == dict(rl_train.REWARD)
             and sbh["origin"].startswith("BATTERY-HIDDEN"))
        rb1 = train_one(13, "ppo_bc", total=32,
                        out_dir=os.path.join(td, "z"))
        rb2 = train_one(13, "ppo_bc", total=32,
                        out_dir=os.path.join(td, "w"))
        d1 = [e["digest"] for e in rb1["episodes"]]
        draws1 = [(e["battery_wh_a"], e["battery_wh_b"])
                  for e in rb1["episodes"]]
        draws_exp = [(rl_train.E2_DRAWS[i % 12]["rover_a"],
                      rl_train.E2_DRAWS[i % 12]["rover_b"])
                     for i in range(len(draws1))]
        cond("training WITH the draw stays DETERMINISTIC and the "
             "draw is a COUNTER function, not RNG: same seed twice "
             "-> identical episode digest streams, and episodes.csv "
             "carries the declared pair EXACTLY by episode index "
             "(ep % 12) — the per-episode record of which packs "
             "ever priced which fork, and the reason the sim's "
             "zero-RNG law survived the crossover design",
             d1 == [e["digest"] for e in rb2["episodes"]]
             and len(draws1) >= 2 and draws1 == draws_exp)

    if bad:
        print("PPO_TRAIN_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"PPO_TRAIN_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description="train the PPO coordination arm (DESIGN §12.9.12)")
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--algo", default="ppo", choices=sorted(ALGOS),
                    help="ppo = gamma 1.0 / lambda 0.95 (the primary "
                         "family); ppo_g99 / ppo_l100 = the "
                         "delayed-credit ablations (ONE knob each); "
                         "ppo_ra = entry-35 OBJECTIVE-only (REWARD_RA)"
                         "; ppo_ev = entry-35 OBSERVATION-only "
                         "(energy-visible ra_* stages + battery_wh "
                         "channel); ppo_bc = entry-37 BATTERY-"
                         "CROSSOVER (e2 + per-episode E2_DRAWS + "
                         "battery_wh channel); ppo_bh = entry-37 "
                         "BATTERY-HIDDEN twin (e2h, same draw, no "
                         "channel); ppo_init = no-learning control")
    ap.add_argument("--timesteps", type=int, default=TOTAL_TIMESTEPS,
                    help="total decisions (PPO timesteps)")
    ap.add_argument("--out", default=None,
                    help="checkpoint dir (default tools/checkpoints)")
    a = ap.parse_args()
    if a.self_check:
        return _self_check()
    res = train_one(a.seed, a.algo, a.timesteps, a.out)
    rec = res["record"]
    print(f"episodes {rec['episodes_collected']}  "
          f"training successes {rec['successes_in_training']}  "
          f"wall {rec['wall_s']}s  simulated {rec['simulated_s']}s")
    print(f"TRAIN_PPO_OK ({a.algo} seed {a.seed} -> {res['zip']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
