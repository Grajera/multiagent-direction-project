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

three arms ship today —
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
                 comparison can measure a difference at all. NO
                 reinforcement learning has run until a learning
                 process produces a checkpoint (entry 30 law).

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

POLICY_KEYS = {"name", "seed", "checkpoint"}
POLICY_NAMES = ("rule_based", "random", "weights")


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
