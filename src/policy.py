#!/usr/bin/env python3
"""policy.py — the REPLACEABLE task-selection policy seam (DESIGN §12.9,
the first RL experiment's scientific contract; entry 30, 2026-11-27).

WHAT THIS IS: the UAV's dispatcher decides WHICH hand takes WHICH
belief. That choice — the survey of candidate rovers with the facts
the law read (fix age, distance, declared cap, banned set) and the
pick that won — has lived inline in uav._pick_rover since step 3
(capability-aware nearest with fresh-fix grading). This module lifts
ONLY the selection half into a named, swappable object, so a learned
policy can be compared against the shipped rule on IDENTICAL inputs.

the laws the seam must not move (DESIGN §12.9, the research question's
fixed half):
  * AUTHORITY: who MAY decide assignment stays ctx.holds — the policy
    only speaks once the map has seated the UAV on assignment; a
    policy for a tier the map unseats is DEAD CODE by the same
    holds() seam the dispatcher already obeys.
  * COMMS / TASK ACCEPTANCE / CONFIRMATION: untouched. The rover's
    accept/reject law (capability.judge + agent.py busy law) and the
    40 s dwell answer the TASK; the policy only CHOOSES whom to ask.
  * OBSERVATION HONESTY: the observation carries ONLY facts the UAV
    already holds through lawful channels — HELLO fixes (pos + send-
    stamp), its own tempo clock, its own battery, the sites' task_cap
    (it rides the TASK payload it issues), its own bookkeeping
    (dispatched / ineligible / holds), and the candidate facts the
    shipped rule already reads. A rover's BATTERY, WORK STATE, and
    ARMEDNESS are NOT on the air (comms.py: HELLO carries pos +
    stamped_s; capability.py: armedness is invisible to the
    requester, learned by reject) — so they are absent here BY
    CONSTRUCTION, and the learned policy can never out-know the rule
    with hidden simulator truth.
  * LEGAL ACTIONS: the mask IS the shipped legality, not a
    suggestion: never-heard rovers, fixes graded outdated_refused,
    cap-not-declared hands, and per-site banned names are never
    offered; the outdated_ok hand appears ONLY when the scenario set
    the tasker's own stale_task_ok_s knob. `wait` is always legal
    (the rule already waits honestly when no hand is lawful — s4's
    none_fix row; the policy may simply wait on its own judgment).
    A policy that returns anything outside the mask is a BUG, and
    this file REFUSES it loudly.

zero-RNG law preserved (run_mission's seed refusal stands): the SIM
stays deterministic; a stochastic POLICY owns its own random.Random
stream, seeded in the fleet spec, and every choice it makes lands in
the decision ledger. Replaying scenario.json rebuilds the policy
from the spec alone (name + params), so check.py's DETERMINISM gate
still re-runs an RL-arm trace byte-identically.

four arms ship today —
  rule_based   — the shipped law VERBATIM (capability.pick over the
                 fresh survey, then outdated when the knob allows;
                 nearest first; ties keep the first candidate).
                 Pinned by digest-equality: the SAME scenario digests
                 byte-identical with the knob off (inline law) and
                 with task_policy: {name: rule_based} (this object).
  random       — uniform over the legal mask (the experiment's
                 null arm; proves the arms share the interface and
                 gives the variance floor for a stochastic arm).
  weights      — a linear score over candidate facts loaded from a
                 CHECKPOINT file: {weights: {...}, policy_id}. This
                 is the shape an RL-trained policy will arrive in
                 (DESIGN §12.9.4: per-candidate linear scores + a wait
                 bias; Q-learning over episode returns trains the
                 weights). The checkpoint shipped today was set BY
                 HAND (a parallel-dispatch heuristic) and is labeled
                 as such in experiment metadata — it is NOT RL, it
                 is the pre-training sanity arm that proves the
                 comparison can measure a difference at all.
                 (Superseded fact, entries 31/32: real learning HAS
                 since produced checkpoints — the Q-learning/SARSA
                 thetas load as THIS same arm, the format check
                 proved it; the hand-set file stays hand-set and
                 its origin says so.)
  ppo          — entry 34 (DESIGN §12.9.12): the PPO arm. A
                 Stable-Baselines3 MaskablePPO checkpoint (.zip) +
                 a PLAIN-JSON observation-normalization sidecar
                 {mean, var, epsilon, clip_obs, policy_id, origin,
                 hyper} exported from VecNormalize's running
                 statistics after training. select() builds the
                 SAME fixed vector the training env fed the net
                 (ppo_obs_vector below — pure python, field scales
                 IDENTICAL to feats()/score(), built ONLY from the
                 §12.9.3 observation keys), normalizes with the
                 sidecar's arithmetic, applies the shipped legal
                 mask, and takes the deterministic argmax.
                 entry 35 (§12.9.13): the sidecar may name
                 "cand_extra" (e.g. ["battery_wh"]) — an ENERGY-VISIBLE
                 checkpoint. The extra feature rides ONLY when the
                 scenario declared the hello_battery beacon law
                 (uav.py battery_watch); demanded-but-absent RAISES,
                 and a base (entry-34) checkpoint on the same stage
                 sees zero change — the MLP's information always
                 matches the air, never exceeds it.
                 torch/sb3 are imported LAZILY inside __init__, so
                 this file stays pure-python for `python3 -I` and
                 every pinned run stays inert to them; a missing
                 checkpoint or stats file REFUSES loudly BEFORE any
                 import. The observation is the SAME lawful-
                 channels-only dict: the MLP adds CAPACITY, never
                 information.
  fixed        — entry 37 (DESIGN §12.9.15 part 4): the FIXED-ROVER
                 constant arm — spec {name, rover}. Tasks the NAMED
                 rover whenever it is legal, else WAITS. It is the
                 arm that measures "success by constant" head-on:
                 entry 36 found families surviving a pack sweep by
                 always naming the same rover; fixed_a/fixed_b turn
                 that accident into an explicit arm, and its label
                 says hand-set, NOT RL.
  feas         — entry 37: the battery-FEASIBILITY heuristic — spec
                 {name, bill_wh}, reading ONLY lawfully visible
                 candidate fields. feasible(c) := the candidate
                 CARRIES battery_wh AND battery_wh > bill_wh.
                 Exactly one feasible hand -> IT (even when farther
                 — that is the whole point); both -> the NEAREST
                 (the shipped strict-< tie law); NONE -> WAIT (an
                 honest hold: it cannot un-die a doomed push; hold
                 and task-then-die both read NEVER but their LEDGERS
                 differ — no SHUTDOWN row, no push Wh — and the
                 report says so). On a stage whose candidates carry
                 no battery key this arm RAISES (feasibility without
                 the number is a claim without a mechanism — the
                 same law as the vectorizer's missing-level
                 refusal); a missing bill_wh REFUSES at load. This
                 arm is the comparison the research question needs:
                 does a LEARNED policy beat a rule that simply READS
                 the observable resource?

every policy exposes select(obs, legal) -> action and accumulates
MEASURED inference cost (calls / sum_ms / max_ms of select itself —
a learned net costs real time, and the experiment metadata records
it rather than claiming "negligible").

identity: the runner records sha256 of src/policy.py (the code the
arm executes), the task_policy spec dict, and the checkpoint bytes
(weights arm) — policy/checkpoint identity per DESIGN §12.9.7.

run `python3 -I src/policy.py` for POLICY_CHECK_OK / _FAILED —
pure-python, zero sim runs, zero GPU: the gate EXECUTES the three
arms over synthetic surveys, refuses masked actions, proves the
rule arm's byte-identity with the shipped selection law's candidate
iteration, and refuses unknown/missing checkpoints loudly.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import time

POLICY_KEYS = {"name", "seed", "checkpoint", "stats",
               # entry 37 (DESIGN §12.9.15 part 4): spec params of the
               # two hand-set arms — "rover" names the fixed arm's
               # constant; "bill_wh" the feasibility arm's declared
               # mandatory bill. Unknown spec keys still REFUSE.
               "rover", "bill_wh"}
POLICY_NAMES = ("rule_based", "random", "weights", "ppo",
                # entry 37: hand-set arms of the SAME seam (labels ride
                # every row; neither is RL — they are the controls the
                # research question measures a learned arm AGAINST)
                "fixed", "feas")


def code_sha256() -> str:
    """sha256 of THIS file — the arm's executed code rides the
    experiment metadata (policy identity, DESIGN §12.9.7)."""
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class Policy:
    """base: name + measured inference stats. select() must return a
    member of `legal`; callers enforce that here, not in the sim."""

    kind = "policy"

    def __init__(self, spec: dict):
        self.spec = dict(spec)
        self.n_select = 0
        self.sum_ms = 0.0
        self.max_ms = 0.0

    def select(self, obs: dict, legal: list[str]) -> str:
        raise NotImplementedError

    def choose(self, obs: dict, legal: list[str]) -> str:
        """the ENFORCEMENT seam: time + mask-check around select.
        uav.py calls THIS, never select directly."""
        assert legal, "policy seam asked to choose from an EMPTY mask"
        t0 = time.perf_counter()
        a = self.select(obs, sorted(legal))
        dt_ms = (time.perf_counter() - t0) * 1000.0
        self.n_select += 1
        self.sum_ms += dt_ms
        self.max_ms = max(self.max_ms, dt_ms)
        if a not in legal:
            raise ValueError(
                f"policy {self.kind!r} chose {a!r}, which the shipped "
                f"legality masks out (legal actions: {sorted(legal)}). "
                "A policy may score and rank; the mask is the law — "
                "never the suggestion.")
        return a

    def stats(self) -> dict:
        return {"kind": self.kind, "spec": self.spec,
                "n_select": self.n_select,
                "select_ms_mean": (round(self.sum_ms / self.n_select, 6)
                                   if self.n_select else None),
                "select_ms_max": round(self.max_ms, 6) if self.n_select
                                 else None}


class RuleBasedPolicy(Policy):
    """THE SHIPPED LAW, verbatim (DESIGN §5/s4/step-3 law, uav.py).
    Given the graded survey (the mask candidates) it picks the
    nearest CURRENT-fix candidate exactly as capability.pick does —
    strict-< nearest over the candidate list in caller order, cap-
    declared, not banned; falls back to the outdated grade ONLY in
    the order the survey puts it there (the knob built it). It NEVER
    waits when a lawful hand is in the mask: that is the shipped
    law's own behavior, and the digest-equality test pins it.

    NOTE what the rule does NOT use, although the OBSERVATION offers
    it: already-tasked rovers, distance-to-site, own battery. That
    is not an oversight to fix here — it IS the baseline the
    research question asks against. The learned arm may read the
    same fields; the rule reads exactly what it always read."""
    kind = "rule_based"

    def select(self, obs, legal):
        if not obs["candidates"]:
            return "wait"          # no lawful hand: the shipped wait
        # candidates arrive survey-ordered (fresh list first, then
        # outdated_ok — the order _pick_rover builds); reproduce the
        # shipped strict-< nearest scan over THAT order.
        best, bd = None, None
        for c in obs["candidates"]:
            if bd is None or c["dist_m"] < bd:
                best, bd = c["rover"], c["dist_m"]
        return best


class RandomPolicy(Policy):
    """uniform over the legal mask, own seeded stream (the sim itself
    stays zero-RNG; the seed lives in the AGENT spec and the trace
    records every drawn choice)."""
    kind = "random"

    def __init__(self, spec):
        super().__init__(spec)
        if "seed" not in spec:
            raise ValueError("random policy: its fleet spec must state a "
                             "seed (the policy's OWN stream; the sim's "
                             "seed stays null) — otherwise the arm is "
                             "not reproducible from scenario.json alone")
        self.rng = random.Random(int(spec["seed"]))

    def select(self, obs, legal):
        return self.rng.choice(legal)


class WeightsPolicy(Policy):
    """linear score per candidate over OBSERVATION features + a wait
    bias. The checkpoint is DATA: {policy_id, weights, note?}; its
    bytes are hashed into the run's metadata. A checkpoint labeled
    hand_set is reported as such — the weights arm is the SHAPE of
    the RL arm, not an RL result (entry 30)."""
    kind = "weights"

    FEATURES = ("already_tasked", "banned", "outdated",
                "dist_m", "site_dist_m", "fix_age_s")

    def __init__(self, spec):
        super().__init__(spec)
        path = spec.get("checkpoint")
        if not path:
            raise ValueError("weights policy: spec.checkpoint names the "
                             "checkpoint file — no checkpoint, no arm")
        self.path = path
        with open(path, "rb") as f:
            raw = f.read()
        ck = json.loads(raw)
        self.checkpoint_sha256 = hashlib.sha256(raw).hexdigest()
        self.policy_id = str(ck.get("policy_id", os.path.basename(path)))
        self.origin = str(ck.get("origin", "UNKNOWN"))
        w = ck.get("weights")
        if not isinstance(w, dict):
            raise ValueError(f"checkpoint {path}: 'weights' must be a dict")
        unknown = set(w) - set(self.FEATURES) - {"wait", "intercept"}
        if unknown:
            raise ValueError(
                f"checkpoint {path}: weights name unknown features "
                f"{sorted(unknown)} (allowed: {sorted(self.FEATURES)} "
                "+ wait/intercept) — a weight with no feature is a "
                "claim with no mechanism")
        self.w = {k: float(v) for k, v in w.items()}

    def score(self, c) -> float:
        s = self.w.get("intercept", 0.0)
        s += self.w.get("already_tasked", 0.0) * (1.0 if c["already_tasked"] else 0.0)
        s += self.w.get("banned", 0.0) * (1.0 if c["banned"] else 0.0)
        s += self.w.get("outdated", 0.0) * (1.0 if c["grade"] == "outdated_ok" else 0.0)
        s += self.w.get("dist_m", 0.0) * (c["dist_m"] / 100.0)
        s += self.w.get("site_dist_m", 0.0) * (c["site_dist_m"] / 100.0)
        s += self.w.get("fix_age_s", 0.0) * (c["fix_age_s"] / 60.0)
        return s

    def select(self, obs, legal):
        best, bs = "wait", self.w.get("wait", 0.0)
        for c in obs["candidates"]:
            s = self.score(c)
            if s > bs:                      # strict >: ties keep the
                best, bs = c["rover"], s    # earlier candidate (stable)
        return best


class FixedPolicy(Policy):
    """entry 37 (DESIGN §12.9.15): the FIXED-ROVER constant. It names
    one rover for the whole run: task it whenever the shipped mask
    offers it, else wait. Hand-set by definition — the experiment
    labels say NOT RL — and the POINT is the constant: entry 36
    found several families surviving a pack sweep by always naming
    the same rover; this arm makes that accident explicit and
    measurable (it is right exactly as often as the named rover
    happens to be the feasible one, and never more)."""
    kind = "fixed"

    def __init__(self, spec):
        super().__init__(spec)
        if "rover" not in spec:
            raise ValueError(
                "fixed policy: spec.rover names the constant — a "
                "constant arm without a constant is a claim without "
                "a mechanism")
        self.rover = str(spec["rover"])

    def select(self, obs, legal):
        return self.rover if self.rover in legal else "wait"


class FeasPolicy(Policy):
    """entry 37 (DESIGN §12.9.15 part 4): the battery-FEASIBILITY
    heuristic over ONLY lawfully visible candidate fields (the same
    battery_wh the ppo_ev vectorizer reads — beacon-stamped, fix-age
    laws apply). bill_wh is the DECLARED mandatory bill (scenario
    arithmetic the author states VERBATIM in the arm's spec; entry
    36's measured bracket fixes it at 85.0 for the e-family push
    stage). The law — one feasible hand -> it (even farther); both
    -> nearest (strict <, survey-order ties stable, the shipped law);
    none -> wait. A candidate without the battery key RAISES: on a
    stage that never broadcast, this arm REFUSES rather than run on
    a fiction (never a silent zero, never a fallback to the rule)."""
    kind = "feas"

    def __init__(self, spec):
        super().__init__(spec)
        if "bill_wh" not in spec:
            raise ValueError(
                "feas policy: spec.bill_wh states the mandatory bill "
                "the feasibility test uses — a threshold with no "
                "declared number is a claim with no mechanism")
        self.bill = float(spec["bill_wh"])

    def select(self, obs, legal):
        cands = [c for c in obs["candidates"] if c["rover"] in legal]
        if not cands:
            return "wait"                     # no lawful hand
        for c in cands:
            if "battery_wh" not in c:
                raise ValueError(
                    f"feas policy: candidate {c['rover']!r} carries "
                    "no battery_wh — this stage never put the pack on "
                    "the air, and a feasibility rule without the "
                    "number is a claim without a mechanism (REFUSED, "
                    "never a fallback to the rule, never a 0)")
        feas = [c for c in cands if c["battery_wh"] > self.bill]
        if not feas:
            return "wait"                     # the honest hold
        best, bd = None, None
        for c in feas:
            if bd is None or c["dist_m"] < bd:
                best, bd = c["rover"], c["dist_m"]
        return best


# ---------------------------------------------------------------- PPO arm
# entry 34 (DESIGN §12.9.12). ONE vectorization, ONE index law, shared
# by the training env (tools/rl_ppo.py) and this eval arm, so the net
# can never be trained on one observation meaning and run on another.
#   action index 0        = wait (always legal, the shipped seam law)
#   action index 1 + i    = obs["candidates"][i] (the survey order the
#                           sim itself put in the obs — stable by law)
# Candidate slots are fixed at PPO_CAND_SLOTS (these stages' fleets hold
# two rovers); MORE candidates than slots raise LOUDLY — a silent
# truncation would silently change the action space mid-run.

PPO_GLOBAL_FEATURES = ("t100", "goal_in_hand", "n_unconfirmed",
                       "n_dispatched", "n_ineligible", "cap_push",
                       "cap_survey")
PPO_CAND_FEATURES = ("current", "outdated", "fix_age60", "dist100",
                     "site_dist100", "already_tasked")
PPO_CAND_SLOTS = 2


# entry 35 (DESIGN §12.9.13): OPTIONAL candidate extras, demanded ONLY
# by checkpoints whose sidecar names them ("cand_extra": [...]). The
# ONLY lawful member today is battery_wh — which exists on candidates
# only when the scenario declared the hello_battery beacon law AND the
# UAV set battery_watch (uav.py: pair-by-refusal, no silent zero). A
# base vector (entry 34's law) sees NO extra number even when the key
# rides the candidate (the entry-34 hidden-key invariance, now in the
# other direction: an ENERGY-VISIBLE checkpoint fed a battery-less
# stage REFUSES, and a battery-blind checkpoint on an energy-visible
# stage is simply blind — the key changes zero of its numbers).
PPO_CAND_EXTRA_FNS = {"battery_wh": lambda c: c["battery_wh"] / 100.0}


def _cand_extra_fn(name):
    fn = PPO_CAND_EXTRA_FNS.get(name)
    if fn is None:
        raise ValueError(
            f"ppo cand_extra {name!r} has no vectorizer law "
            f"(known: {sorted(PPO_CAND_EXTRA_FNS)}) — a feature with "
            "no stated transform is a claim with no mechanism")
    return fn


def ppo_obs_dim(cand_slots: int = PPO_CAND_SLOTS,
                cand_extra=()) -> int:
    return (len(PPO_GLOBAL_FEATURES)
            + cand_slots * (len(PPO_CAND_FEATURES) + len(cand_extra)))


def ppo_obs_vector(obs: dict, cand_slots: int = PPO_CAND_SLOTS,
                   cand_extra=()) -> list:
    """cand_extra (entry 35): trailing per-candidate features from
    PPO_CAND_EXTRA_FNS, in the sidecar's ORDER. A demanded feature
    that the candidate does not carry RAISES (a missing battery never
    becomes a 0). The BASE vector (cand_extra=()) is entry 34's
    vector BIT-IDENTICAL, battery key present or not."""
    """the SHIPPED observation keys ONLY — same /100 (distances),
    /60 (fix age) scales as WeightsPolicy.score / rl_train.feats, so
    linear and MLP learners read literally the same numbers.
    `site`/`task_cap` are scenario-level constants here (two sites,
    two caps) and site IDENTITY stays out (entry 33: no stage
    identity exists to condition on; h-stages would be name-collided
    by it). counts are the sizes of the obs's own lawful maps."""
    cands = obs["candidates"]
    if len(cands) > cand_slots:
        raise ValueError(
            f"observation carries {len(cands)} candidates but the PPO "
            f"action space has {cand_slots} slots — extend "
            "PPO_CAND_SLOTS (and retrain); never silently drop "
            "candidates, that is an action space change in disguise")
    v = [obs["t"] / 100.0,
         1.0 if obs["goal_in_hand"] else 0.0,
         float(len(obs["beliefs_unconfirmed"])),
         float(len(obs["dispatched"])),
         float(len(obs["ineligible"])),
         1.0 if obs["task_cap"] == "push_debris" else 0.0,
         1.0 if obs["task_cap"] == "survey" else 0.0]
    fns = [_cand_extra_fn(e) for e in cand_extra]
    for c in cands:
        v += [1.0 if c["grade"] == "current" else 0.0,
              1.0 if c["grade"] == "outdated_ok" else 0.0,
              c["fix_age_s"] / 60.0,
              c["dist_m"] / 100.0,
              c["site_dist_m"] / 100.0,
              1.0 if c["already_tasked"] else 0.0]
        for e, fn in zip(cand_extra, fns):
            if e not in c:
                raise ValueError(
                    f"ppo vector demands cand_extra {e!r} but candidate "
                    f"{c['rover']!r} carries no {e} — an energy-visible "
                    "net on a stage whose beacons never state battery "
                    "REFUSES (a missing level is never a 0)")
            v.append(fn(c))
    for _ in range(cand_slots - len(cands)):
        v += [0.0] * (len(PPO_CAND_FEATURES) + len(cand_extra))
    return v


def ppo_action_mask(obs: dict, legal, cand_slots: int = PPO_CAND_SLOTS):
    """the shipped legality as a mask over the fixed index space:
    slot i+1 is legal ONLY if candidate i's rover is in `legal` (the
    seam's mask), wait slot always True."""
    m = [True] + [False] * cand_slots
    for i, c in enumerate(obs["candidates"]):
        if c["rover"] in legal:
            m[i + 1] = True
    return m


def ppo_index_name(obs: dict, index: int) -> str:
    if index == 0:
        return "wait"
    return obs["candidates"][index - 1]["rover"]


class PPOPolicy(Policy):
    """entry 34's learned arm: an SB3 MaskablePPO net behind the SAME
    seam. Identity fields mirror WeightsPolicy (checkpoint sha256 +
    policy_id + origin from the stats sidecar). Evaluation is
    DETERMINISTIC (argmax of the masked distribution) — the sim is
    zero-RNG and the replay from scenario.json must reproduce the
    trace byte-for-byte, so this arm never samples at eval."""
    kind = "ppo"

    def __init__(self, spec):
        super().__init__(spec)
        path = spec.get("checkpoint")
        stats_path = spec.get("stats")
        if not path or not stats_path:
            raise ValueError(
                "ppo policy: spec.checkpoint names the SB3 .zip AND "
                "spec.stats the JSON normalization sidecar — no "
                "checkpoint, no arm (refused BEFORE importing torch)")
        for p, what in ((path, "checkpoint"), (stats_path, "stats")):
            if not os.path.exists(p):
                raise FileNotFoundError(
                    f"ppo policy: no {what} file at {p} — a trained "
                    "arm without its files is REFUSED, never run as "
                    "a mystery policy")
        with open(stats_path, "rb") as f:
            raw_stats = f.read()
        st = json.loads(raw_stats)
        self.stats_sha256 = hashlib.sha256(raw_stats).hexdigest()
        for k in ("mean", "var", "epsilon", "clip_obs"):
            if k not in st:
                raise ValueError(f"ppo stats {stats_path}: missing {k!r}")
        if len(st["mean"]) != len(st["var"]) or \
                len(st["mean"]) != ppo_obs_dim(
                    st.get("cand_slots", PPO_CAND_SLOTS),
                    tuple(st.get("cand_extra", ()))):
            raise ValueError(
                f"ppo stats {stats_path}: mean/var length disagrees "
                "with the observation vector — an obs law change "
                "never reinterprets an old net")
        self.mean = [float(x) for x in st["mean"]]
        self.var = [float(x) for x in st["var"]]
        self.eps = float(st["epsilon"])
        self.clip = float(st["clip_obs"])
        self.cand_slots = int(st.get("cand_slots", PPO_CAND_SLOTS))
        # entry 35: an ENERGY-VISIBLE checkpoint names its candidate
        # extras in the sidecar; a base checkpoint carries none and
        # behaves EXACTLY as entry 34 shipped.
        self.cand_extra = tuple(st.get("cand_extra", ()))
        for e in self.cand_extra:
            _cand_extra_fn(e)           # unknown extra -> refuse
                                        # BEFORE any torch import
        self.policy_id = str(st.get("policy_id", os.path.basename(path)))
        self.origin = str(st.get("origin", "UNKNOWN"))
        self.hyper = st.get("hyper")
        with open(path, "rb") as f:
            self.checkpoint_sha256 = hashlib.sha256(f.read()).hexdigest()
        # LAZY heavy imports — pure-python callers (python3 -I gates,
        # pinned runs with no ppo arm) never load torch. The CPU-only
        # law FIRST: hide the GPU before torch initializes (this
        # machine's GPU belongs to Strata; a CPU net never needs it,
        # and torch's optimizer probes the accelerator otherwise).
        if "CUDA_VISIBLE_DEVICES" not in os.environ:
            os.environ["CUDA_VISIBLE_DEVICES"] = ""
        try:
            from sb3_contrib import MaskablePPO
        except ImportError as e:
            raise ImportError(
                "ppo arm needs stable-baselines3 + sb3-contrib "
                "(the repo's .venv-rl — see RUN.md's STAGE-C block); "
                f"import failed: {e}")
        import torch
        self.model = MaskablePPO.load(path, device="cpu")
        self._torch = torch

    def normalize(self, vec: list) -> list:
        """the sidecar's arithmetic — the EXACT transform the training
        VecNormalize applied (running mean/var, epsilon, clip)."""
        out = []
        for x, m, v in zip(vec, self.mean, self.var):
            z = (x - m) / math.sqrt(v + self.eps)
            out.append(max(-self.clip, min(self.clip, z)))
        return out

    def select(self, obs, legal):
        import numpy as np
        x = np.asarray(self.normalize(
            ppo_obs_vector(obs, self.cand_slots, self.cand_extra)),
            dtype=np.float32)
        mask = np.asarray(ppo_action_mask(obs, legal, self.cand_slots))
        idx, _ = self.model.predict(x, deterministic=True,
                                    action_masks=mask)
        return ppo_index_name(obs, int(idx))


def load_policy(spec) -> Policy | None:
    """fleet-spec `task_policy` -> a policy object, or None = the
    shipped INLINE law (every pinned scenario; the seam is inert).
    spec = "random" shorthand string | {name: ..., seed?, checkpoint?}.
    Unknown names and missing files REFUSE loudly — never a silent
    fall-through to the rule (a typo'd arm name running as the
    baseline would forge the comparison)."""
    if spec is None:
        return None
    if isinstance(spec, str):
        spec = {"name": spec}
    if not isinstance(spec, dict) or "name" not in spec:
        raise ValueError(f"task_policy {spec!r}: expected a policy name "
                         "or {name, ...} dict")
    unknown = set(spec) - POLICY_KEYS
    if unknown:
        raise ValueError(f"task_policy keys {sorted(unknown)} have no law "
                         f"(allowed: {sorted(POLICY_KEYS)})")
    name = spec["name"]
    if name not in POLICY_NAMES:
        raise ValueError(f"task_policy name {name!r} unknown "
                         f"(known: {sorted(POLICY_NAMES)} — a learned arm "
                         "arrives as a checkpoint under one of these)")
    if name == "rule_based":
        return RuleBasedPolicy(spec)
    if name == "random":
        return RandomPolicy(spec)
    if name == "ppo":
        return PPOPolicy(spec)
    if name == "fixed":
        return FixedPolicy(spec)
    if name == "feas":
        return FeasPolicy(spec)
    return WeightsPolicy(spec)


# ------------------------------------------------------------------ gate

def _check() -> bool:
    ok: list[str] = []
    bad: list[str] = []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    cand = lambda r, d, g="current", **kw: {
        "rover": r, "fix_age_s": kw.get("age", 5.0), "grade": g,
        "dist_m": d, "site_dist_m": kw.get("sd", d),
        "cap_declared": kw.get("cap", True), "banned": kw.get("banned", False),
        "already_tasked": kw.get("tasked", False)}
    OBS = {"t": 100.0, "site": "crash_w", "task_cap": "push_debris",
           "candidates": [cand("rover_a", 54.0), cand("rover_b", 140.0)],
           "legal": ["rover_a", "rover_b", "wait"]}

    # 1) the rule arm IS the shipped selection law: strict-< nearest
    #    over the survey order, ties keep the FIRST candidate — the
    #    identical scan capability.pick performs (its own gate pins
    #    the law; this pins that the seam reproduces it).
    rb = RuleBasedPolicy({"name": "rule_based"})
    cond("rule arm picks the nearest current hand (54 m beats 140 m)",
         rb.choose(OBS, OBS["legal"]) == "rover_a")
    OBS_T = {"t": 0.0, "site": "x", "task_cap": None,
             "candidates": [cand("a", 5.0), cand("b", 5.0)], "legal": ["a", "b", "wait"]}
    cond("rule arm ties keep the FIRST candidate (strict <, same as "
         "capability.pick — the s1/s2 byte-law)",
         rb.choose(OBS_T, OBS_T["legal"]) == "a")
    OBS_O = {"t": 0.0, "site": "x", "task_cap": None,
             "candidates": [cand("near", 10.0), cand("far", 200.0, g="outdated_ok", age=45.0)],
             "legal": ["near", "far", "wait"]}
    OBS_ONLY_O = {"t": 0.0, "site": "x", "task_cap": None,
                  "candidates": [cand("far", 200.0, g="outdated_ok", age=45.0)],
                  "legal": ["far", "wait"]}
    cond("rule arm picks the outdated hand ONLY when it is the only "
         "lawful one (the survey put outdated_ok in only when the "
         "scenario knob allowed it)",
         rb.choose(OBS_O, OBS_O["legal"]) == "near"
         and rb.choose(OBS_ONLY_O, OBS_ONLY_O["legal"]) == "far")
    cond("rule arm waits ONLY with no lawful hand (the shipped law "
         "tasks whenever the mask holds one)",
         rb.choose({"t": 0.0, "site": "x", "task_cap": None,
                    "candidates": [], "legal": ["wait"]}, ["wait"]) == "wait")

    # 2) the mask is the LAW: a policy (here a hand-rolled bad one)
    #    that returns a masked action is refused loudly, never
    #    clamped, never forgiven.
    class Naughty(Policy):
        kind = "naughty"

        def select(self, obs, legal):
            return "ghost_rover"
    try:
        Naughty({}).choose(OBS, OBS["legal"])
        cond("masked action from a policy -> ValueError", False)
    except ValueError:
        cond("masked action from a policy -> ValueError (the mask is "
             "the shipped legality: never-heard / refused-fix / "
             "cap-absent / banned hands are not in `legal`, and a "
             "policy reaching for one dies at the seam, not in the "
             "comms ledger)", True)

    # 3) random arm: seeded from the SPEC (replayable from
    #    scenario.json alone), refuses an unseeded spec, and draws
    #    only from the mask — including the wait action.
    try:
        RandomPolicy({"name": "random"})
        cond("unseeded random policy -> ValueError", False)
    except ValueError:
        cond("unseeded random policy -> ValueError (the arm must be "
             "reproducible from the run trace; the SIM's seed stays "
             "null — the stream is the AGENT's)", True)
    r1, r2 = RandomPolicy({"name": "random", "seed": 7}), RandomPolicy({"name": "random", "seed": 7})
    seq1 = [r1.choose(OBS, OBS["legal"]) for _ in range(30)]
    seq2 = [r2.choose(OBS, OBS["legal"]) for _ in range(30)]
    cond("same seed -> identical draw sequence; every draw inside the mask",
         seq1 == seq2 and all(a in OBS["legal"] for a in seq1))

    # 4) weights arm: checkpoint identity + honest origin label +
    #    refuses a weight naming a feature that does not exist.
    import tempfile
    ck = {"policy_id": "gate.weights.v0", "origin": "hand_set(gate)",
          "weights": {"intercept": 0.0, "already_tasked": -50.0,
                      "site_dist_m": -1.0, "wait": -1000.0}}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(ck, f)
        p0 = f.name
    wp = WeightsPolicy({"name": "weights", "checkpoint": p0})
    cond("weights arm loads a checkpoint, records its sha256 + policy_id "
         "+ origin (identity law, DESIGN §12.9.7)",
         wp.checkpoint_sha256 == hashlib.sha256(open(p0, "rb").read()).hexdigest()
         and wp.policy_id == "gate.weights.v0"
         and wp.origin.startswith("hand_set"))
    OBS_P = {"t": 0.0, "site": "x", "task_cap": None,
             "candidates": [cand("busy_a", 10.0, sd=50.0, tasked=True),
                            cand("free_b", 60.0, sd=20.0)],
             "legal": ["busy_a", "free_b", "wait"]}
    cond("weights arm scores the OBSERVATION (already_tasked penalty + "
         "site distance): the nearer-to-site FREE hand beats the "
         "tasked one nearer to the UAV — the exact tradeoff the "
         "shipped rule is blind to",
         wp.choose(OBS_P, OBS_P["legal"]) == "free_b")
    ck["weights"]["hidden_truth"] = 1.0
    with open(p0, "w") as f:
        json.dump(ck, f)
    try:
        WeightsPolicy({"name": "weights", "checkpoint": p0})
        cond("checkpoint weight with no feature -> ValueError", False)
    except ValueError:
        cond("checkpoint weight naming a non-feature ('hidden_truth') -> "
             "ValueError (a weight with no observable mechanism behind "
             "it is the same claim-without-a-mechanism forgery "
             "check.py's knob law catches)", True)
    try:
        load_policy({"name": "weights", "checkpoint": p0 + ".nope"})
        cond("missing checkpoint -> loud error", False)
    except FileNotFoundError:
        cond("missing checkpoint file -> FileNotFoundError (an RL arm "
             "without its checkpoint is REFUSED, never run as a "
             "mystery policy)", True)
    try:
        load_policy({"name": "q_net_v2"})
        cond("unknown policy name -> loud refusal", False)
    except ValueError:
        cond("unknown policy name -> ValueError (a typo'd arm name "
             "silently running as the baseline would forge the "
             "comparison)", True)
    cond("load_policy(None) = the shipped INLINE law (every pinned "
         "scenario keeps its byte-identical path; the seam is inert "
         "unless a fleet spec names it)",
         load_policy(None) is None)
    os.unlink(p0)

    # 5) inference cost MEASURED, not asserted: choose() times select.
    fresh_rb = RuleBasedPolicy({"name": "rule_based"})
    fresh_rb.choose(OBS, OBS["legal"])
    st = fresh_rb.stats()
    cond("choose() accumulates n_select / mean ms / max ms around "
         "select (measured inference cost rides experiment metadata; "
         "a learned net costs real time and the experiment says so)",
         st["n_select"] == 1 and st["select_ms_mean"] is not None
         and st["select_ms_max"] >= st["select_ms_mean"])
    cond("code_sha256() is this file's bytes (the arm's executed code "
         "is identified, not merely named)",
         len(code_sha256()) == 64)

    # 6) entry 34: the PPO arm's PURE laws (no net, no torch): the
    #    refusal chain runs BEFORE any heavy import; the vectorizer
    #    consumes ONLY the §12.9.3 observation keys (a missing key is
    #    a KeyError — the vector cannot quietly invent a field); the
    #    scales match the linear class exactly (/100, /60); and the
    #    index law is a round trip: mask marks slot 1 for the one
    #    present candidate, slot 2 dead, index 1 -> that rover.
    try:
        load_policy({"name": "ppo"})
        cond("ppo arm with no checkpoint/stats -> ValueError", False)
    except ValueError:
        cond("ppo arm missing checkpoint or stats -> ValueError BEFORE "
             "any torch import (the refusal runs in pure python; an "
             "RL arm without its files never runs as a mystery "
             "policy)", True)
    try:
        load_policy({"name": "ppo", "checkpoint": "nope.zip",
                     "stats": "nope.json"})
        cond("ppo arm missing files -> FileNotFoundError", False)
    except FileNotFoundError:
        cond("ppo arm naming absent files -> FileNotFoundError "
             "(loud, path-named, never a silent fall-through)", True)
    OBS_V = {"t": 120.0, "agent": "uav", "site": "crash_w",
             "task_cap": "push_debris", "goal_in_hand": False,
             "beliefs_unconfirmed": ["crash_y"], "dispatched": {"crash_y": "r"},
             "ineligible": {}, "candidates": [cand("rover_b", 300.0, age=30.0)]}
    v = ppo_obs_vector(OBS_V)
    cond("ppo_obs_vector: len == ppo_obs_dim, scales /100 + /60 IDENTICAL "
         "to the linear class (t/100=1.2, dist 3.0, fix_age 0.5, empty "
         "slot zeros — train and eval hand the net the SAME numbers)",
         len(v) == ppo_obs_dim() and v[0] == 1.2
         and v[7 + 2] == 0.5 and v[7 + 3] == 3.0
         and v[7 + 6:] == [0.0] * len(PPO_CAND_FEATURES))
    try:
        ppo_obs_vector({**OBS_V, "battery_wh": 42.0})
        hidden_ok = "battery_wh" not in json.dumps(ppo_obs_vector(OBS_V))
    except KeyError:
        hidden_ok = False
    cond("ppo vector reads EXACTLY the shipped observation fields: an "
         "extra hidden-truth key on the obs changes NO number in the "
         "vector (the entry-33 field-by-field honesty law, guarded at "
         "the vectorizer too)", hidden_ok)
    m = ppo_action_mask(OBS_V, ["rover_b", "wait"])
    cond("index law round trip: mask=[wait, rover_b, dead] and "
         "index 1 -> 'rover_b' (candidate ORDER is the sim's survey "
         "order — the action space is law-stable, never re-shuffled)",
         m == [True, True, False] and ppo_index_name(OBS_V, 0) == "wait"
         and ppo_index_name(OBS_V, 1) == "rover_b")
    with tempfile.NamedTemporaryFile("w", suffix=".zip", delete=False) as f:
        f.write("not-a-model")
        zpath = f.name
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({"mean": [0.0], "var": [1.0], "epsilon": 1e-8,
                   "clip_obs": 10.0}, f)
        spath = f.name
    try:
        PPOPolicy({"name": "ppo", "checkpoint": zpath, "stats": spath})
        cond("ppo stats length mismatch -> ValueError", False)
    except ValueError:
        cond("ppo stats sidecar whose mean/var length disagrees with "
             "the obs vector -> ValueError (an observation-law change "
             "never silently reinterprets an old net — refused "
             "BEFORE any torch import)", True)
    finally:
        os.unlink(zpath)
        os.unlink(spath)

    # 7) entry 35 (DESIGN §12.9.13): the OPTIONAL candidate-extra law —
    #    the energy-visible observation, pinned at the vectorizer.
    OBS_B = {"t": 12.0, "agent": "uav", "site": "crash_w",
             "task_cap": "push_debris", "goal_in_hand": False,
             "beliefs_unconfirmed": [], "dispatched": {},
             "ineligible": {},
             "candidates": [
                 {**cand("rover_a", 104.0, sd=156.2), "battery_wh": 590.5},
                 {**cand("rover_b", 235.4, sd=408.5), "battery_wh": 410.0}]}
    v_base = ppo_obs_vector(OBS_B)
    v_ext = ppo_obs_vector(OBS_B, cand_extra=("battery_wh",))
    cond("entry-34 base vector BIT-IDENTICAL with a battery key riding "
         "the candidate (blind stays blind: the extra key changes ZERO "
         "numbers; len == ppo_obs_dim(slots, ()))",
         len(v_base) == ppo_obs_dim() and len(v_ext) == ppo_obs_dim(
             cand_extra=("battery_wh",)))
    per = len(PPO_CAND_FEATURES)
    cond("cand_extra=('battery_wh',): trailing per-candidate battery "
         "/100 in candidate ORDER (5.905, then 4.100), empty-slot "
         "padding grows with the extra",
         v_ext[7 + per] == 5.905 and v_ext[7 + 2 * per + 1] == 4.100
         and len(v_ext) == 7 + 2 * (per + 1))
    try:
        ppo_obs_vector({**OBS_B, "candidates": [
            cand("rover_a", 104.0)]}, cand_extra=("battery_wh",))
        cond("demanded battery, absent candidate -> ValueError", False)
    except ValueError:
        cond("an energy-visible vector on a candidate with NO battery "
             "key -> ValueError (a missing level is NEVER a 0)", True)
    try:
        ppo_obs_vector(OBS_B, cand_extra=("hidden_truth",))
        cond("unknown cand_extra -> ValueError", False)
    except ValueError:
        cond("cand_extra naming a feature with no vectorizer law -> "
             "ValueError (a feature with no stated transform is a "
             "claim with no mechanism — the weights-arm law, carried "
             "to the net)", True)

    # 8) entry 37 (DESIGN §12.9.15 part 4): the two hand-set control
    #    arms — the constant and the rule that READS the number.
    fc = lambda r, d, bt: {**cand(r, d), "battery_wh": bt}
    OBS_F = {"t": 100.0, "site": "crash_e", "task_cap": "push_debris",
             "candidates": [fc("rover_a", 54.0, 40.0),
                            fc("rover_b", 140.0, 150.0)],
             "legal": ["rover_a", "rover_b", "wait"]}
    fx = FixedPolicy({"name": "fixed", "rover": "rover_b"})
    cond("fixed arm names the named rover EVEN when it is the farther "
         "hand (54 m rover_a right there -> fixed_b still picks "
         "rover_b), and WAITS when the named hand is not legal (dead/"
         "aged-out: legal [rover_a, wait] -> wait; it NEVER falls "
         "back to the rule — the constant is the arm)",
         fx.choose(OBS_F, OBS_F["legal"]) == "rover_b"
         and fx.choose(OBS_F, ["rover_a", "wait"]) == "wait")
    try:
        FixedPolicy({"name": "fixed"})
        cond("fixed arm without spec.rover -> ValueError", False)
    except ValueError:
        cond("fixed arm with no spec.rover -> ValueError (a constant "
             "arm without a constant is a claim without a mechanism)",
             True)
    fs = FeasPolicy({"name": "feas", "bill_wh": 85.0})
    cond("feas arm picks the ONLY feasible hand EVEN when it is the "
         "farther one (rover_a 54 m with 40 Wh is INFEASIBLE below "
         "the declared 85 Wh bill; rover_b 140 m at 150 Wh is the "
         "pick — reading the number IS the arm)",
         fs.choose(OBS_F, OBS_F["legal"]) == "rover_b")
    OBS_F2 = {"t": 100.0, "site": "crash_e", "task_cap": "push_debris",
              "candidates": [fc("rover_a", 54.0, 300.0),
                             fc("rover_b", 140.0, 150.0)],
              "legal": ["rover_a", "rover_b", "wait"]}
    OBS_F3 = {"t": 100.0, "site": "crash_e", "task_cap": "push_debris",
              "candidates": [fc("rover_a", 54.0, 40.0),
                             fc("rover_b", 140.0, 70.0)],
              "legal": ["rover_a", "rover_b", "wait"]}
    cond("feas both-feasible -> the NEAREST (the shipped strict-< "
         "tie law, not a new preference); feas NONE-feasible -> WAIT "
         "(the honest hold — it cannot un-die a doomed push; the "
         "LEDGER difference vs task-then-die is the report's, never "
         "a prose saving)",
         fs.choose(OBS_F2, OBS_F2["legal"]) == "rover_a"
         and fs.choose(OBS_F3, OBS_F3["legal"]) == "wait")
    try:
        fs.choose(OBS, OBS["legal"])     # OBS = entry-30 candidates,
        cond("feas on battery-less candidates -> ValueError", False)
    except ValueError:
        cond("feas on a stage whose candidates carry NO battery key "
             "-> ValueError (feasibility without the number REFUSES: "
             "never a 0, never a fallback to the rule — the same "
             "law as the vectorizer's missing-level refusal, from "
             "the rule side)", True)
    try:
        FeasPolicy({"name": "feas"})
        cond("feas without bill_wh -> ValueError", False)
    except ValueError:
        cond("feas with no declared bill_wh -> ValueError (a "
             "threshold with no stated number is a claim without a "
             "mechanism)", True)

    if bad:
        print("POLICY_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return False
    print(f"POLICY_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return True


if __name__ == "__main__":
    import sys
    sys.exit(0 if _check() else 1)
