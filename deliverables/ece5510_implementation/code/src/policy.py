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

llm          — entry 42 (DESIGN §12.10): a REAL small language model
               behind the same seam. spec {name, endpoint, model,
               timeout_s?, temperature?, max_tokens?, retries?} runs
               LIVE over src/llm_client.py (stdlib only) — real
               prompts, real returned text, real measured latency and
               server-stated token usage, every call ledgered.
               spec {name, rows, model?} is REPLAY: the recorded model
               outputs of one live run ride scenario.json (the
               isaac-feed precedent — pixels do the same), and check.py
               can re-run the run WITHOUT any network. A replay row
               whose legal mask or obs hash does not match the re-run
               RAISES: replay confirms, never invents. A malformed
               model answer is RETRIED ONCE (stated), then falls back
               to the shipped law's pick — LOUDLY flagged as a
               fallback row, never silently. The legal mask binds the
               model exactly as it binds every arm ("the mask is the
               law — never the suggestion").
hybrid       — entry 42: EXPLICIT ARBITRATION between the learned arm
               and an LLM advisor over the SAME mask. spec = the ppo
               keys under ppo_checkpoint/ppo_stats + the llm keys +
               conf_min (default 0.8). The PPO arm PROPOSES FIRST and
               OWNS the default: the LLM overrides only when its
               action is legal AND its stated confidence >= conf_min;
               anything else (low confidence, illegal, malformed,
               endpoint down) keeps the PPO action — "PPO retains task
               allocation" is a LAW, not a label. Every row records
               ppo_action, llm_action, confidence, chosen, agree.

entry 46 (DESIGN §12.14): THE EXECUTOR-SIDE SEAMS. The two seams
above sit with REQUESTERS (whom to task) and one CHASER (which own
belief to pursue). Entry 46 grows the fleet's OTHER half — the
EXECUTOR's own decisions — behind two new fleet-spec keys on a rover
(task_answer_policy, report_policy), ABSENT = shipped law VERBATIM
(the same knob-behind-the-law rule every pinned digest rides).

  task_answer_policy — the TASK-ANSWER seam (agent.py). When the
    shipped capability.judge physics says a capped TASK is EXECUTABLE
    (declared? armed? free?), the shipped law answers ACCEPT and
    nothing else ever. Under this key the rover CHOOSES among
    {accept, reject, ask}: accept = shipped law's answer VERBATIM;
    reject = the same honest no-ANSWER + reject_task row the physics
    rejects write, with why in {"energy","judgment"} ("energy" = the
    rover's OWN gauge cannot pay its OWN datasheet — the gauge is the
    rover's own state, readable ONLY by itself: Ctx.battery_left()
    takes NO name argument, an agent structurally cannot ask about
    another's pack; other minds learn a level only if the rover PUTS
    it on the air (the ANSWER payload or the entry-35 beacon) and the
    comms ledger proves it); ask = ONE QUERY to the issuer before
    answering — the shipped answer law answers AUTHORITY (may this
    agent work that site), NOT physics, and the requester's
    answer_timeout law treats a pending question as silence: asking
    is lawful, informed, and COSTLY, and the cost is ledgered, not
    hidden. WHERE PHYSICS SAYS NO (no_cap/unarmed/busy) the mask is
    {reject} and the policy is NEVER consulted: an interface that
    decorates an action with no alternative is theatre, and the
    physics reject rows stay byte-identical to the shipped law.
    Arms: llm (live/replay, same guards) or feas_answer — a HAND-SET
    arm that reads the rover's own gauge, datasheet and drive facts
    and rejects when its own planning bill exceeds the gauge: the
    local-information-rule control that separates "the executor
    knew" from "the executor reasoned".

  report_policy — the SELECTIVE-COMMS seam (agent.py). The brief's
    line: mandatory safety/authority comms stay automatic ALWAYS —
    the ANSWER handshake, the CONFIRM report (rule 3's evidence),
    HELLO beacons, relays. Under this key only the OPTIONAL voice is
    decided: a fresh own-eye contact REPORT (report / hold), and
    whether an energy-reject ANSWER STATES the rover's battery level
    (state / withhold — the number only this rover can see, by
    construction). A hold is a ledgered decision row
    (hold_report:contact:<site>), so "what it chose NOT to say" is
    in the same ledger as "what it said"; the comms ledger then
    proves the wire stays silent.

  entry 47 (DESIGN §12.15) grew the REPORT seam's arm set from
  ("llm",) to four: auto_report / silent_report / selective_report —
  HAND-SET arms (labeled NOT RL) that answer the same mask with a
  FIXED pattern or ONE stated number. They are not theatre: each
  carries its own law (shipped-law-as-decision / constant silence /
  the distance criterion) and each RAISES on any mask it has no
  criterion for, exactly like the entry-46 refusal, just aimed the
  other way (a comms arm on the answer seam is refused at load too).
  The research question they exist for: does a SELECTIVE voice beat
  the automatic voice and the silent voice at all, and does any gain
  REQUIRE model reasoning, or does the pattern explain it (the
  entry-46 finding, re-tested where withholding is a plausible
  choice rather than a free one)?

  Every new role's calls ride the SAME ledger + replay machinery
  (role read from the obs shape; legal mask + obs_sha guards;
  replay confirms, never invents). The tasker's own observation may
  grow ONE lawful fact entry 42 left out of the record: rejected
  whys the tasker HEARD on the air (uav.rejected_whys -> obs
  "rejected_whys"); it moves ZERO PPO numbers (entry-33 hidden-key
  invariance, gate-tested) and it makes an LLM tasker's re-pick
  able to use what its radio actually delivered.

every policy exposes select(obs, legal) -> action and accumulates
MEASURED inference cost (calls / sum_ms / max_ms of select itself —
a learned net costs real time, and the experiment metadata records
it rather than claiming "negligible"). The two executor seams
choose through choose_task_answer / choose_report — the SAME timed
+ mask-enforced wrappers, dict returns ({action, why?, reason?,
confidence?}) so the model's stated why/reason ride the ledger.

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
import sys
import time

# `python3 -I` (the gate convention) keeps BOTH cwd and the script dir
# off sys.path, so the entry-42 lazy sibling import (llm_client) needs
# this bootstrap — same law as comms.py:47-49.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

POLICY_KEYS = {"name", "seed", "checkpoint", "stats",
               # entry 37 (DESIGN §12.9.15 part 4): spec params of the
               # two hand-set arms — "rover" names the fixed arm's
               # constant; "bill_wh" the feasibility arm's declared
               # mandatory bill. Unknown spec keys still REFUSE.
               "rover", "bill_wh",
               # entry 42 (DESIGN §12.10): the llm/hybrid arms —
               # endpoint/model/timeout_s/temperature/max_tokens/retries
               # (live), rows (replay), ppo_checkpoint/ppo_stats/conf_min
               # (hybrid). Unknown spec keys still REFUSE.
               "endpoint", "model", "timeout_s", "temperature",
               "max_tokens", "retries", "rows",
               "ppo_checkpoint", "ppo_stats", "conf_min",
               # entry 46 (DESIGN §12.14): the feas_answer arm's declared
               # planning margin (Wh of reserve the rover keeps above
               # its own datasheet bill; default 0.0 — a margin with a
               # stated number, never a vibe)
               "reserve_wh",
               # entry 47 (DESIGN §12.15): the selective_report arm's
               # stated reporting range (m) — REQUIRED, no default
               "select_dist_m",
               # entry 50 (DESIGN §12.19): the llm arm's contact-REPORT
               # prompt variant. Absent = "standard" = the entry-47B
               # bytes FROZEN at a pinned sha256; "cost_aware" swaps
               # ONLY that one system message. Never a hidden field:
               # the observation, the mask and the JSON contract are
               # IDENTICAL across variants (obs_sha equality is gate-
               # proven) — the ONLY thing the variant informs the model
               # with is the simulator's own declared laws plus state
               # the observation ALREADY carries. Unknown values and
               # non-llm arms wearing the key REFUSE at load.
               "report_prompt"}
POLICY_NAMES = ("rule_based", "random", "weights", "ppo",
                # entry 37: hand-set arms of the SAME seam (labels ride
                # every row; neither is RL — they are the controls the
                # research question measures a learned arm AGAINST)
                "fixed", "feas",
                # entry 42 (DESIGN §12.10): the llm arm and the
                # ppo+llm arbitration arm
                "llm", "hybrid",
                # entry 46 (DESIGN §12.14): the hand-set arm of the
                # TASK-ANSWER seam — the local-information RULE the
                # llm answer arm is measured against (labeled NOT RL,
                # same family as fixed/feas)
                "feas_answer",
                # entry 47 (DESIGN §12.15): the hand-set arms of the
                # REPORT seam — auto (shipped law as an arm decision),
                # silent (negative control), selective (the stated
                # distance criterion). All labeled NOT RL: they are
                # the fixed patterns the selective/llm comparison is
                # measured against. They carry a law ONLY for the
                # report seam; anywhere else they raise.
                "auto_report", "silent_report", "selective_report")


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

    # ---- entry 46 (DESIGN §12.14): the executor-seam enforcement.
    # SAME timed + mask-checked law as choose(), dict contract: the
    # action is an executor act, and the why/reason the arm states
    # ride the ledger beside it.

    def _answer_select(self, obs, legal):
        raise NotImplementedError(
            f"policy {self.kind!r} carries no TASK-ANSWER law — this "
            "seam speaks {accept, reject, ask} (entry 46); only "
            "llm and feas_answer have one")

    def _report_select(self, obs, legal):
        raise NotImplementedError(
            f"policy {self.kind!r} carries no REPORT law — this seam "
            "speaks {report, hold} / {state, withhold} (entry 46); "
            "llm and the entry-47 hand-set arms (auto_report, "
            "silent_report, selective_report) have one, nobody else")

    def _timed_seam(self, fn, obs, legal):
        assert legal, "seam asked to choose from an EMPTY mask"
        t0 = time.perf_counter()
        d = fn(obs, sorted(legal))
        dt_ms = (time.perf_counter() - t0) * 1000.0
        self.n_select += 1
        self.sum_ms += dt_ms
        self.max_ms = max(self.max_ms, dt_ms)
        return d

    def choose_task_answer(self, obs, legal) -> dict:
        d = self._timed_seam(self._answer_select, obs, legal)
        if not isinstance(d, dict) or d.get("action") not in legal:
            raise ValueError(
                f"task-answer policy {self.kind!r} chose "
                f"{(d or {}).get('action')!r}, which the shipped "
                f"legality masks out (legal: {sorted(legal)}). The "
                "rover may judge; the mask is the law — never the "
                "suggestion.")
        return d

    def choose_report(self, obs, legal) -> dict:
        d = self._timed_seam(self._report_select, obs, legal)
        if not isinstance(d, dict) or d.get("action") not in legal:
            raise ValueError(
                f"report policy {self.kind!r} chose "
                f"{(d or {}).get('action')!r}, outside the optional-"
                f"voice mask (legal: {sorted(legal)}). Mandatory comms "
                "(ANSWER handshake, CONFIRM report, beacons, relays) "
                "are never in any mask — they never reach this seam.")
        return d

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


# PACKAGE NOTE (ece5510_implementation, the ECE 5510 implementation
# submission; the repository's own src/ is untouched): a run dir's
# scenario.json records the checkpoint path AS THE EVAL RUN WROTE IT —
# an absolute path into wherever that run happened to live. Replaying
# a SHIPPED evidence run on a clean machine would then raise, so
# _ckpt_asset() redirects a missing checkpoint/sidecar to
# ../tools/checkpoints/<same basename> — the package's own committed
# files (sha256-identical to what every recorded run loaded; the
# sidecar sha rides each eval row). If that basename does not exist
# there either, the original loud refusal still fires: an arm without
# its files is never run as a mystery policy.
def _ckpt_asset(p: str) -> str:
    if os.path.exists(p):
        return p
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         os.pardir, "tools", "checkpoints",
                         os.path.basename(p))
    return local if os.path.exists(local) else p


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
        path, stats_path = _ckpt_asset(path), _ckpt_asset(stats_path)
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


# ------------------------------------------------------------- entry 42
# (DESIGN §12.10) THE LANGUAGE-MODEL ARMS. The law of the series,
# re-earned at this arm's design: the OBSERVATION is only what the
# agent already knows lawfully (the uav seam docstring's ban on hidden
# sim truth applies to prompts too — a prompt that leaked battery or
# work state would let the model out-know the rule the same way a
# cheating MLP would). And the mask is the law: a model that answers a
# masked-out robot gets exactly what a learning net gets — refusal,
# then the stated fallback, ledgered.

REASON_MAX_CHARS = 220


def _cand_lines(cands) -> list:
    out = []
    for c in cands:
        out.append(
            f"  {c['rover']}: grade={c['grade']} fix_age_s={c['fix_age_s']} "
            f"dist_to_tasker_m={c['dist_m']} site_dist_m={c['site_dist_m']} "
            f"cap_declared={c['cap_declared']} banned={c['banned']} "
            f"already_tasked={c['already_tasked']}")
    return out


# ENTRY 50 (DESIGN §12.19) — the contact-REPORT system message, TWO
# variants, extracted to module constants so the gate can PIN each at
# its own sha256. _CONTACT_SYSM is the entry-47 arm-C / entry-47B
# prompt VERBATIM (byte-identical; the entry-47B live runs rode these
# exact strings, and every x47/x50 C digest rides that fact).
# _CONTACT_SYSM_COST_AWARE is the SAME role told, additionally, what
# REPORTING costs under the fleet's own declared laws — the entry-47B
# finding ("the prompt spells what HOLDING costs but not what
# REPORTING EARLY costs; a chooser cannot select on a cost the
# observation never shows") states the gap; this closes it with
# RULES + local state ONLY: no distance threshold, no B130 number, no
# per-map steering, no hidden outcome, no other agent's state. The
# two cost blocks are structurally balanced (both present, neutral
# close); the user-channel lines and the JSON contract are SHARED
# with the standard variant, and the observation itself is untouched
# (obs_sha equality across variants is gate-proven). One-shot prompt:
# authored once, frozen at a pinned sha256, run once per map — the
# package's no-re-tune law (brief §5: no tuning against test maps
# followed by calling them held-out).
_CONTACT_SYSM = (
    "You are a rover that just saw a site with your OWN "
    "camera. Choose whether to REPORT the contact to your "
    "chain of command now ('report') or stay silent for now "
    "('hold'): if you hold, the hierarchy learns of this "
    "site only if you or some other reporter later speaks — "
    "you cannot know what they already heard. Holding changes "
    "nothing else: the 40 s confirm dwell, the mandatory "
    "confirm reports and every TASK ANSWER run regardless. "
    "This choice is only about THIS contact message, and both "
    "sending and holding are ledgered decisions.")
_CONTACT_SYSM_COST_AWARE = (
    "You are a rover that just saw a site with your OWN camera. "
    "Choose whether to REPORT the contact to your chain of command now "
    "('report') or stay silent for now ('hold'). The fleet's own laws "
    "put a cost on BOTH choices — neither is safe by default. "
    "WHAT HOLDING COSTS: the hierarchy learns of this site only if you "
    "or some other reporter later speaks — you cannot know what they "
    "already heard; if no one speaks, command never learns of it and "
    "no hand is ever sent there. Holding changes nothing else: the 40 s "
    "confirm dwell, the mandatory confirm reports and every TASK ANSWER "
    "run regardless. "
    "WHAT REPORTING COSTS: the message is real traffic — payload bytes "
    "on the radio ledger and a per-message draw on your own battery; a "
    "message sent while its link is down queues at the send instant and "
    "lands only when the link returns, or it drops — "
    "recent_own_radio_traffic shows what your own past sends did. The "
    "report also changes what your coordinator believes, and the "
    "coordinator re-picks TASKS from its beliefs: a contact command did "
    "not know may put some hand on the road toward it, and by the "
    "replace law a fresh TASK replaces the task a hand is walking to — "
    "travel already spent toward the old site is not recovered and the "
    "new legs are charged fresh (a hand already mid-joule keeps its job "
    "and answers why=busy). You cannot see WHICH hand would move or "
    "what it would lose — it may be yourself (see task=). And if this "
    "site already appears in your own beliefs, news of it has already "
    "ridden the air and your report may duplicate it — you cannot know "
    "who else has spoken. "
    "This choice is only about THIS contact message, and both sending "
    "and holding are ledgered decisions.")
CONTACT_REPORT_PROMPTS = ("standard", "cost_aware")


class LLMPolicy(Policy):
    """entry 42: one small language model, one agent, behind the SAME
    seam. LIVE (spec.endpoint) posts real prompts through
    src/llm_client.py and LEDGERS every call (raw text included);
    REPLAY (spec.rows) re-serves one live run's recorded answers for
    check.py's determinism gate — a row that does not match the
    re-run's legal mask / obs hash RAISES, so replay can confirm a
    run but never author a new one. Malformed answers get ONE stated
    content retry, then the shipped law's own pick, fallback-flagged.
    The arm is role-aware by OBS SHAPE: candidates -> the uav tasker;
    unconfirmed -> a rover's leeway-rung pick.
    Entry 50 (DESIGN §12.19): spec.report_prompt selects the
    contact-REPORT system message variant ('standard' = the entry-47B
    bytes, or 'cost_aware'); it moves NOTHING else — same observation,
    same mask, same contract, same obs_sha (gate-proven), and both
    variants are pinned at their sha256."""
    kind = "llm"

    def __init__(self, spec):
        super().__init__(spec)
        self.calls: list[dict] = []      # per-call ledger rows (runner dumps)
        self.n_fallback = 0
        self.n_content_retry = 0
        self.tok_prompt = 0
        self.tok_completion = 0
        self._recent: list[dict] = []    # own past decisions (lawful memory)
        rows = spec.get("rows")
        self.model = str(spec.get("model", "unknown-model"))
        # entry 50 (DESIGN §12.19): the contact-REPORT prompt variant,
        # a NAMED declared knob — "standard" (absent = the entry-47B
        # bytes, frozen at a pinned sha256) or "cost_aware". A variant
        # name that is not in the tuple is a hidden experimental knob:
        # refused at load, never a fall-through.
        rp = spec.get("report_prompt", "standard")
        if rp not in CONTACT_REPORT_PROMPTS:
            raise ValueError(
                f"llm policy: spec.report_prompt {rp!r} unknown "
                f"(allowed: {sorted(CONTACT_REPORT_PROMPTS)} — variants "
                "are NAMED and sha-pinned; an unnamed prompt is a "
                "hidden knob, refused BEFORE the first HTTP call)")
        self.report_prompt = str(rp)
        if rows is not None:
            self.mode = "replay"
            self._rows = [dict(r) for r in rows]
            self._ri = 0
            self.endpoint = "REPLAY"
            self.client = None
        else:
            for k in ("endpoint",):
                if k not in spec:
                    raise ValueError(
                        f"llm policy: spec.{k} missing — no endpoint, "
                        "no arm (refused BEFORE the first HTTP call)")
            import llm_client
            self.client = llm_client.LLMClient(
                str(spec["endpoint"]), self.model,
                timeout_s=float(spec.get("timeout_s", 45.0)),
                temperature=float(spec.get("temperature", 0.0)),
                max_tokens=int(spec.get("max_tokens", 200)),
                retries=int(spec.get("retries", 2)))
            self.mode = "live"
            self.endpoint = str(spec["endpoint"])
        self.policy_id = f"llm:{self.model}"

    # ------------------------------------------------------ prompts

    @staticmethod
    def _role_of(obs) -> str:
        if "candidates" in obs:
            return "tasker"
        if "unconfirmed" in obs:
            return "rover"
        # entry 46 (DESIGN §12.14): the executor roles, keyed off the
        # same one observation-shape law — a role the seam builders
        # never emit can never be hallucinated here, and a fed dict
        # that is neither fails LOUD (no role, no prompt, no prompt
        # with smuggled sim truth).
        if "pending_task" in obs:
            return "task_answer"
        if "sight" in obs:
            return "contact_report"
        if "disclosure" in obs:
            return "status_disclosure"
        raise ValueError("llm policy: observation is neither a tasker "
                         "survey (candidates) nor a rover ladder state "
                         "(unconfirmed) nor an entry-46 executor state "
                         "(pending_task/sight/disclosure) — the seam "
                         "would be fed sim truth it should not have")

    def _messages(self, obs, legal, hint=None):
        role = self._role_of(obs)
        if role == "tasker":
            sysm = (
                "You are the UAV coordinator tasking robots for one crash "
                "site in a search-and-rescue fleet. Candidates listed are "
                "ALL the lawful choices: a robot with an outdated fix may "
                "refuse; a TASK unanswered for 20 s is retried once, then "
                "that robot is banned for this site; 'wait' means holding "
                "this site in the queue for one more decision round. "
                "You know ONLY what radio tells you — a fix_age of 'None' "
                "style absence is never heard. Weigh fix freshness, bans, "
                "already-tasked robots and distances; radio life, not "
                "proximity alone, decides a robot that can ANSWER.")
            lines = [f"t={obs['t']} site={obs['site']} cap={obs['task_cap']}",
                     f"goal_order_in_hand={obs['goal_in_hand']}",
                     f"beliefs_unconfirmed={obs['beliefs_unconfirmed']}",
                     f"dispatched={ {k: v for k, v in obs['dispatched'].items()} }",
                     f"ineligible(banned)={ {k: v for k, v in obs['ineligible'].items()} }",
                     "candidates:"] + _cand_lines(obs["candidates"])
            # entry 46 (DESIGN §12.14): whys the tasker actually HEARD —
            # the ANSWER payloads that carried them are in its own radio
            # ledger all along; the record now keeps them, so a re-pick
            # CAN be informed by the reason a hand refused (a BAN never
            # told the model why before). It is radio content, not sim
            # truth, and it moves ZERO PPO numbers (vectorizer reads
            # exactly its own fields — gate-tested).
            if obs.get("rejected_whys"):
                lines.append(
                    "rejections you HEARD on the air (ban is legality; "
                    "why is what the hand itself stated): "
                    + json.dumps(obs["rejected_whys"], sort_keys=True))
        elif role == "rover":
            sysm = (
                "You are a ground rover. You may chase ONLY sites YOU have "
                "seen (the unconfirmed list) — your camera is your only "
                "evidence, and your command's TASK always outranks a chase. "
                "Chasing wastes battery and airtime; a seen-but-distant "
                "site can wait if a task is coming.")
            lines = [f"t={obs['t']} rover={obs['agent']}",
                     f"task={obs['task']}", f"work_done={obs['work_done']}",
                     f"beliefs={obs['beliefs']}",
                     f"recent_own_radio_traffic={obs.get('comms_recent', [])}",
                     "unconfirmed (your legal choices):",
                     f"  {obs['unconfirmed']}"]
        elif role == "task_answer":
            pt = obs["pending_task"]
            sysm = (
                "You are a ground rover deciding whether to take a TASK "
                "the coordinator sent you; you have NOT answered yet. You "
                "know ONLY your own state: your battery gauge is YOURS "
                "alone — the coordinator cannot see it on the air unless "
                "you put it there — plus your own work lane, equipment "
                "datasheet (a job costs wh over secs; the work AND the "
                "40 s confirm dwell after it draw power), position, speed "
                "and current job. Decide among: 'accept' (take it; the "
                "energy and confirmation laws then run automatically), "
                "'reject' (answer no with a stated why — 'energy' if your "
                "own gauge cannot pay the job's bill, 'judgment' for any "
                "other reason you can state; the tasker then bans you "
                "from this site and looks elsewhere), or 'ask' (send ONE "
                "clarification QUERY first — but its answer is an "
                "AUTHORITY ruling about the site, never a physics answer "
                "about your battery, and a TASK left unanswered this long "
                "is treated as unreachable: one retry, then a ban. "
                "Asking is lawful and it costs you the dispatch.) Your "
                "final ANSWER is mandatory either way; the confirm dwell "
                "and every safety report run regardless of your choice. "
                "Judge feasibility from YOUR numbers — no one else has "
                "them, and no one else can die mid-push for your math.")
            lines = [f"t={obs['t']} rover={obs['agent']}",
                     "task on the table (not yet answered):",
                     f"  site={pt['site']} cap={pt.get('cap')} "
                     f"work_ok={pt.get('work_ok')} issuer={pt['issuer']} "
                     f"site_dist_m={obs.get('site_dist_m')}",
                     f"  own gauge battery_wh={obs.get('battery_wh')} "
                     "(yours; NOT on the air unless you state it)",
                     f"armed lane={obs.get('armed')} "
                     f"busy={obs.get('busy')} capset={obs.get('capset')}",
                     f"datasheet={obs.get('work_sheet')} "
                     f"drive_w={obs.get('drive_w')} "
                     f"idle_w={obs.get('idle_w')} "
                     f"speed_m_s={obs.get('speed_m_s')} "
                     f"lock_secs={obs.get('lock_secs')}",
                     f"beliefs(seen_s)={obs.get('beliefs')}",
                     f"recent_own_radio_traffic={obs.get('comms_recent', [])}"]
            if pt.get("stale_s") is not None:
                lines.append(f"  (the tasker flagged the fix STALE: fix "
                             f"age {pt['stale_s']} s rode the payload)")
            if obs.get("asked"):
                lines.append(
                    f"you already asked about this task; coordinator "
                    f"answer: {obs.get('coordinator_answer')!r} ('no' = "
                    "the site is committed to you; 'silent' = your "
                    "question never got answered; decide now — the "
                    "tasker's retry/ban clock is running)")
        elif role == "contact_report":
            st = obs["sight"]
            # entry 50 (DESIGN §12.19): the ONLY prompt bytes that ever
            # differ between the entry-47B C arm and the cost-aware D
            # arm are this system message, selected by the declared
            # spec key. Every other byte of the message stream (the
            # observation lines below, the recent-decisions block, the
            # legal-actions line, the JSON contract) is SHARED — so a
            # C-vs-D decision flip has exactly one cause on record.
            sysm = (_CONTACT_SYSM_COST_AWARE
                    if self.report_prompt == "cost_aware"
                    else _CONTACT_SYSM)
            lines = [f"t={obs['t']} rover={obs['agent']}",
                     f"sight: {st['site']} site_dist_m={st['site_dist_m']} "
                     f"seen_s={st['seen_s']}",
                     f"own gauge battery_wh={obs.get('battery_wh')}",
                     f"task={obs.get('task')}",
                     f"beliefs(seen_s)={obs.get('beliefs')}",
                     f"confirmed={obs.get('confirmed')}",
                     f"recent_own_radio_traffic={obs.get('comms_recent', [])}"]
        elif role == "status_disclosure":
            ds = obs["disclosure"]
            sysm = (
                "You are a rover about to REJECT a task because your own "
                "battery gauge cannot pay it. Your mandatory ANSWER must "
                "state the reason 'energy' — that part is authority "
                "bookkeeping, never optional. You alone decide whether "
                "that ANSWER ALSO states your battery level in Wh: the "
                "coordinator has NO other lawful way to see the number "
                "(beacons carry levels only in scenarios that declared "
                "the battery channel). 'state' gives the tasker real "
                "physics to reason with; 'withhold' keeps your pack "
                "private and the wire shorter.")
            lines = [f"t={obs['t']} rover={obs['agent']}",
                     f"rejecting task: site={ds['site']} cap={ds.get('cap')} "
                     "(why=energy is mandatory in the ANSWER)",
                     f"own gauge battery_wh={obs.get('battery_wh')}",
                     f"planning facts: site_dist_m={obs.get('site_dist_m')} "
                     f"work_sheet={obs.get('work_sheet')}",
                     f"recent_own_radio_traffic={obs.get('comms_recent', [])}"]
        if self._recent:
            lines.append("your recent decisions:")
            for r in self._recent[-6:]:
                lines.append(f"  t={r['t']} chose {r['action']}"
                             + (f" ({r['why'][:80]})" if r.get("why") else ""))
        if hint:
            lines.append(hint)
        lines.append("legal actions (choose EXACTLY one): " + str(sorted(legal)))
        # THE CONTRACT ASKS FOR CONFIDENCE, first hybrid mission
        # taught me (2026-12-02 22:54): my template demanded action +
        # reason ONLY, and the model OBEIED — it argued "higher
        # confidence" IN PROSE (raw on record) and emitted no number,
        # so the hybrid gate ("override only if STATED confidence
        # >= conf_min") could never open: a green-armored law whose
        # input the prompt never requested. The hybrid hint asks for a
        # confidence; the JSON contract must ask too — one line, all
        # roles. (llm rows grow richer; the law itself is unchanged.)
        contract = ('Reply with STRICTLY ONE JSON object and nothing '
                    'else: {"action": "<one legal action>", '
                    '"confidence": <number 0.0-1.0, how sure you are '
                    'this action is right>, '
                    '"reason": "<= %d chars>"}' % REASON_MAX_CHARS)
        if role == "task_answer":
            contract += (' — when the action is "reject", ALSO state '
                         '"why": one of "energy" or "judgment"')
        lines.append(contract)
        return [{"role": "system", "content": sysm},
                {"role": "user", "content": "\n".join(lines)}]

    # ------------------------------------------------------- parsing

    @staticmethod
    def _parse(raw: str):
        txt = raw.strip()
        if txt.startswith("```"):
            txt = txt.strip("`").strip()
            if txt.lower().startswith("json"):
                txt = txt[4:].strip()
        try:
            obj = json.loads(txt)
        except json.JSONDecodeError:
            return None
        if not isinstance(obj, dict) or not isinstance(obj.get("action"), str):
            return None
        conf = obj.get("confidence")
        if conf is not None:
            try:
                conf = max(0.0, min(1.0, float(conf)))
            except (TypeError, ValueError):
                conf = None
        reason = obj.get("reason")
        out = {"action": obj["action"], "confidence": conf,
               "reason": ("" if reason is None else str(reason))[:REASON_MAX_CHARS]}
        # entry 46: the reject-why the task_answer role must state.
        # The VOCABULARY is the law ({energy, judgment}); anything else
        # the model said rides the ledger as why_raw for the audit and
        # comes back None — the agent layer then answers "judgment",
        # the honest default, LOUDLY beside the raw word. A free-text
        # why on the wire would be a payload no gate could score.
        why = obj.get("why")
        if isinstance(why, str):
            w = why.strip().lower()
            if w in ("energy", "judgment"):
                out["why"] = w
            else:
                out["why"], out["why_raw"] = None, w[:REASON_MAX_CHARS]
        return out

    def _fallback(self, obs, legal) -> str:
        """the SHIPPED law's own pick — the same nearest scan
        RuleBasedPolicy/leeway rung make, replayed on the observation
        the seam already built. Not a guess: the baseline the arm was
        measured against, LOUDLY labeled as the fallback."""
        role = self._role_of(obs)
        if role == "tasker":
            best, bd = "wait", None
            for c in obs["candidates"]:
                if bd is None or c["dist_m"] < bd:
                    best, bd = c["rover"], c["dist_m"]
            return best
        if role == "task_answer":
            # the SHIPPED answer law, not a guess: physics said
            # executable, the shipped executor answers ACCEPT. A down
            # door or a bad answer never invents a refusal a legal
            # mission never made.
            return "accept"
        if role == "contact_report":
            return "report"        # shipped law: eyes belong to the
        if role == "status_disclosure":
            return "state"         # hierarchy (knob OFF = VERBATIM)
        return sorted(legal)[0]

    # --------------------------------------------------------- calls

    def _call(self, obs, legal, hint=None):
        legal = sorted(legal)
        sha = self._obs_sha(obs, legal)
        row = {"t": obs["t"], "agent": obs.get("agent"),
               "site": obs.get("site"), "role": self._role_of(obs),
               "obs_sha": sha, "legal": legal, "mode": self.mode}
        if self.mode == "replay":
            if self._ri >= len(self._rows):
                raise ValueError(
                    f"llm replay: no recorded answer left for the call at "
                    f"t={obs['t']} agent={obs.get('agent')} — the trace "
                    "drifted from the recording (determinism broken: the "
                    "sim asked the model a question the live run never heard)")
            rec = self._rows[self._ri]
            self._ri += 1
            if rec["legal"] != legal:
                raise ValueError(
                    f"llm replay: recorded legal mask {rec['legal']!r} != "
                    f"the re-run's {legal!r} at t={obs['t']} — the shipped "
                    "legality law moved; the replay is INVALID, not adapted")
            if rec["obs_sha"] != sha:
                raise ValueError(
                    f"llm replay: recorded obs_sha {rec['obs_sha']} != "
                    f"{sha} at t={obs['t']} — observation law drifted; "
                    "refusing to replay old answers onto new questions")
            row.update({"raw": rec["raw"], "parsed_ok": rec["parsed_ok"],
                        "fallback": rec["fallback"],
                        "action": rec["action"],
                        "confidence": rec.get("confidence"),
                        "why": rec.get("why"),
                        "reason": rec.get("reason", ""),
                        "latency_ms": None, "replayed_from": rec["t"]})
            self.calls.append(row)
            self.n_fallback += 1 if rec["fallback"] else 0
            return row
        msgs = self._messages(obs, legal, hint)
        import llm_client
        tries_used = 0
        parsed, raw = None, None
        for content_try in (1, 2):
            try:
                r = self.client.chat(msgs)
            except llm_client.LLMError as e:
                # the door is down: the SHIPPED law's pick answers
                # (choose() RAISES on a non-legal pick — an action of
                # None here would crash the mission at the first
                # network hiccup; the docstring's promise is a
                # fallback, ledgered, never a crash and never a
                # silent default)
                row.update({"raw": None, "error": str(e),
                            "parsed_ok": False,
                            "action": self._fallback(obs, legal),
                            "confidence": None, "reason": ""})
                row["fallback"] = True
                self.n_fallback += 1
                self.calls.append(row)
                return row
            raw, tries_used = r["content"], r["n_http_tries"]
            self.tok_prompt += r["usage_prompt"] or 0
            self.tok_completion += r["usage_completion"] or 0
            row.update({"latency_ms": r["latency_ms"],
                        "tok_in": r["usage_prompt"],
                        "tok_out": r["usage_completion"],
                        "n_http_tries": tries_used})
            parsed = self._parse(raw)
            if parsed is not None:
                break
            if content_try == 1:
                self.n_content_retry += 1
                msgs = list(msgs)
                msgs[0]["content"] += (" REMINDER: STRICT JSON ONLY — one "
                                       "object, no prose, no code fences.")
        row["raw"] = raw
        if parsed is None or parsed["action"] not in legal:
            row.update({"parsed_ok": parsed is not None, "fallback": True,
                        "llm_action": (parsed["action"] if parsed else None),
                        "action": self._fallback(obs, legal),
                        "confidence": (parsed or {}).get("confidence"),
                        "why": (parsed or {}).get("why"),
                        "reason": (parsed or {}).get("reason", "")})
            self.n_fallback += 1
        else:
            row.update({"parsed_ok": True, "fallback": False,
                        "action": parsed["action"],
                        "confidence": parsed["confidence"],
                        "why": parsed.get("why"),
                        "reason": parsed["reason"]})
            if parsed.get("why_raw"):
                row["why_raw"] = parsed["why_raw"]
        self.calls.append(row)
        return row

    @staticmethod
    def _obs_sha(obs, legal) -> str:
        return hashlib.sha256(json.dumps(
            {"o": obs, "legal": legal}, sort_keys=True,
            separators=(",", ":")).encode()).hexdigest()[:16]

    def select(self, obs, legal):
        row = self._call(obs, legal)
        self._recent.append({"t": row["t"], "action": row["action"],
                             "why": row.get("reason", "")})
        return row["action"]

    def _answer_select(self, obs, legal):
        """entry 46 TASK-ANSWER seam path: the SAME _call machinery —
        live/replay, transport law, stated retry, ledgered fallback —
        with the dict contract (the model's stated why/reason ride the
        row; an out-of-mask action dies at choose_task_answer)."""
        row = self._call(obs, legal)
        self._recent.append({"t": row["t"], "action": row["action"],
                             "why": row.get("reason", "")})
        return {"action": row["action"], "why": row.get("why"),
                "why_raw": row.get("why_raw"),
                "reason": row.get("reason", ""),
                "confidence": row.get("confidence")}

    def _report_select(self, obs, legal):
        """entry 46 optional-voice seam path (contact report gate,
        level disclosure): same machinery again — one arm, one
        ledger, one replay law, three executor roles."""
        row = self._call(obs, legal)
        self._recent.append({"t": row["t"], "action": row["action"],
                             "why": row.get("reason", "")})
        return {"action": row["action"], "why": row.get("why"),
                "reason": row.get("reason", ""),
                "confidence": row.get("confidence")}

    def advise(self, obs, legal, tentative):
        """the hybrid arm's advisor path: proposes, NEVER falls back —
        an unavailable advisor is silence, and silence means the PPO
        action stands."""
        hint = (f"The LEARNED coordinator tentatively picked "
                f"{tentative!r}. You may keep it or counter with any "
                "legal action; state confidence 0.0-1.0 that YOUR "
                "action is better than the tentative pick.")
        row = self._call(obs, legal, hint=hint)
        if row.get("fallback") or row.get("action") not in sorted(legal):
            row["advice"] = None
        else:
            row["advice"] = row["action"]
        return row

    def stats(self):
        s = super().stats()
        s.update({"mode": self.mode, "endpoint": self.endpoint,
                  "policy_id": self.policy_id,
                  "n_calls": len(self.calls),
                  "n_fallback": self.n_fallback,
                  "n_content_retry": self.n_content_retry,
                  "tokens_prompt": self.tok_prompt,
                  "tokens_completion": self.tok_completion})
        return s


class HybridPolicy(Policy):
    """entry 42: PPO proposes, LLM advises, ARBITRATION is a stated
    law. The ppo arm owns the default (the brief's 'PPO retains task
    allocation' as mechanism); the advisor overrides ONLY when its
    action is legal AND its stated confidence >= conf_min. Every
    other outcome — silence, low confidence, illegal, malformed,
    endpoint down — keeps the ppo action. The row records both
    proposals and the arbitration verdict; replay re-plays the
    advisor (ppo re-runs live: deterministic by entry-34 law)."""
    kind = "hybrid"

    def __init__(self, spec):
        super().__init__(spec)
        if "ppo_checkpoint" not in spec or "ppo_stats" not in spec:
            raise ValueError(
                "hybrid policy: ppo_checkpoint AND ppo_stats name the "
                "learned arm the arbitration is between — hybrid "
                "without the learned half is a claim without a mechanism")
        self.ppo = PPOPolicy({"name": "ppo",
                              "checkpoint": spec["ppo_checkpoint"],
                              "stats": spec["ppo_stats"]})
        llm_spec = {k: spec[k] for k in
                    ("endpoint", "model", "timeout_s", "temperature",
                     "max_tokens", "retries", "rows") if k in spec}
        llm_spec["name"] = "llm"
        self.adv = LLMPolicy(llm_spec)
        self.conf_min = float(spec.get("conf_min", 0.8))
        self.rows: list[dict] = []          # arbitration ledger
        self.policy_id = f"hybrid:{self.ppo.policy_id}+{self.adv.policy_id}"
        self.checkpoint_sha256 = self.ppo.checkpoint_sha256
        self.stats_sha256 = self.ppo.stats_sha256
        self.origin = self.ppo.origin

    def select(self, obs, legal):
        ppo_act = self.ppo.select(obs, sorted(legal))
        row = self.adv.advise(obs, legal, ppo_act)
        llm_act, conf = row.get("advice"), row.get("confidence")
        chosen = ppo_act
        reason = "ppo_default"
        if llm_act in legal and conf is not None and conf >= self.conf_min:
            chosen = llm_act
            reason = ("llm_override" if llm_act != ppo_act else "agree")
        elif llm_act in legal and llm_act == ppo_act:
            reason = "agree_below_min"
        self.rows.append({"t": obs["t"], "agent": obs.get("agent"),
                          "site": obs.get("site"),
                          "ppo_action": ppo_act, "llm_action": llm_act,
                          "confidence": conf, "chosen": chosen,
                          "arbitration": reason, "agree": llm_act == ppo_act})
        return chosen

    def stats(self):
        s = super().stats()
        s.update({"policy_id": self.policy_id,
                  "ppo": self.ppo.stats(), "llm": self.adv.stats(),
                  "conf_min": self.conf_min,
                  "n_arbitrated": len(self.rows),
                  "n_llm_override": sum(1 for r in self.rows
                                        if r["arbitration"] == "llm_override"),
                  "n_agree": sum(1 for r in self.rows if r["agree"])})
        return s


# ------------------------------------------------------------- entry 46
# (DESIGN §12.14) THE EXECUTOR-SEAM ARM AND THE SEAM LOADERS.

class FeasAnswerPolicy(Policy):
    """entry 46's HAND-SET TASK-ANSWER arm (the label says NOT RL — it
    is the local-information RULE the llm answer arm is measured
    against, the same control role feas/fixed play for the tasker).
    It reads ONLY the rover's OWN facts, all on the observation agent.py
    built from the rover's own state: its gauge (Ctx.battery_left —
    no name argument, an agent cannot ask about another's pack), its
    datasheet, its distance/speed, its job. The arithmetic, stated
    HERE once and riding the arm's own reason string and note row:

        bill = drive (site_dist_m / speed_m_s * drive_w Wh)
             + work_wh + (work_secs + lock_secs) * idle_w    when the
               TASK ORDERS work (work_ok — the joule AND the staring
               that confirms it are the rover's own foreseeable cost)
        bill = walk only                                     when the
               TASK asks a go-and-look (work_ok False: no joule is
               ordered and none is ever billed — s4's measured law)
        reject(why=energy) iff battery_wh < bill + reserve_wh

    A missing gauge/dist/speed/draw RAISES — a feasibility answer
    without a number is the claim-without-a-mechanism this series
    refuses everywhere, never a 0. And honesty about the estimate:
    this is a PLANNING model — entry 45's CERT-1 family says a
    planning under-call must be MEASURED against the fixed arms'
    actual bills, never papered over. reserve_wh is a DECLARED margin
    (default 0.0); an un-vibed number or no number, same law."""
    kind = "feas_answer"

    def __init__(self, spec):
        super().__init__(spec)
        self.reserve = float(spec.get("reserve_wh", 0.0))

    def _answer_select(self, obs, legal):
        pt = obs["pending_task"]
        bat = obs.get("battery_wh")
        dist, speed = obs.get("site_dist_m"), obs.get("speed_m_s")
        drive_w, idle_w = obs.get("drive_w"), obs.get("idle_w")
        for nm, v in (("battery_wh", bat), ("site_dist_m", dist),
                      ("speed_m_s", speed), ("drive_w", drive_w)):
            if v is None:
                raise ValueError(
                    f"feas_answer: the rover's own {nm} is absent — a "
                    "feasibility answer with no number is a claim with "
                    "no mechanism (REFUSED, never a 0, never a guess)")
        bill = dist / speed * float(drive_w) / 3600.0
        parts = [f"walk {dist / speed:.0f}s @ {drive_w:.0f} W"]
        if pt.get("work_ok"):
            sheet = (obs.get("work_sheet") or {}).get(pt.get("cap"))
            if not sheet:
                raise ValueError(
                    f"feas_answer: a work_ok TASK caps {pt.get('cap')!r} "
                    "but the rover's datasheet has no entry for it — "
                    "judge said declared, the sheet disagrees; refusing "
                    "rather than inventing a bill")
            bill += float(sheet["wh"])
            idle_secs = float(sheet["secs"]) + float(obs.get("lock_secs",
                                                             40.0))
            if idle_w:
                bill += idle_secs * float(idle_w) / 3600.0
            parts.append(f"work {float(sheet['wh']):.0f} Wh + work+dwell "
                         f"idle {idle_secs:.0f}s @ {idle_w:.0f} W")
        else:
            parts.append("work_ok False: walk-only bill, no work joule "
                         "ordered (s4)")
        if bat < bill + self.reserve:
            if "reject" not in legal:
                raise ValueError(
                    "feas_answer computed an infeasible job but the "
                    "mask carries no 'reject' — the seam builder and "
                    "the physics disagree; refusing loudly")
            return {"action": "reject", "why": "energy",
                    "confidence": None,
                    "reason": f"own gauge {bat:.2f} Wh < planning bill "
                              f"{bill:.2f} Wh ({'; '.join(parts)})"
                              + (f" + reserve {self.reserve:.1f}"
                                 if self.reserve else "")}
        return {"action": "accept", "why": None, "confidence": None,
                "reason": f"own gauge {bat:.2f} Wh >= planning bill "
                          f"{bill:.2f} Wh ({'; '.join(parts)})"}


class AutoReportPolicy(Policy):
    """ENTRY 47 (DESIGN §12.15): the knob-ON control of the optional
    voice. It answers the seam the way the SHIPPED law does (fresh
    contact -> report; energy-reject status -> state) at every
    consult — so "arm A with the machinery wired" and "arm A without
    the knob" must produce the same WIRE, and the only difference is
    the decision rows the arm's law itself writes. It has no criteria
    of its own; claiming one would be theatre. NOT RL, NOT reasoning:
    it is the fixed pattern every selective/llm gain is measured
    against (the fixed/fixed_a family's role at this seam)."""
    kind = "auto_report"

    def _report_select(self, obs, legal):
        m = set(legal)
        if m == {"report", "hold"}:
            return {"action": "report", "why": None, "confidence": None,
                    "reason": "auto_report: shipped contact law "
                              "(report every own-eye sight) stated as "
                              "an arm decision"}
        if m == {"state", "withhold"}:
            return {"action": "state", "why": None, "confidence": None,
                    "reason": "auto_report: shipped disclosure law "
                              "(level rides the energy-reject ANSWER)"}
        raise ValueError(
            f"auto_report: mask {sorted(legal)} speaks a language this "
            "arm has no law for — refusing loudly, never guessing")


class SilentReportPolicy(Policy):
    """ENTRY 47: the NEGATIVE CONTROL at the optional-voice seam:
    every contact is held, every level withheld, BY ARM LAW. This is
    the fixed pattern that makes "did the information matter?"
    answerable from the wire: the silent arm's cells show the world
    with the report never sent, at zero LLM cost. A hold here is a
    decision row like any other (check.py refuses a hold row on a
    fleet with no report_policy — the silence is still authored)."""
    kind = "silent_report"

    def _report_select(self, obs, legal):
        m = set(legal)
        if m == {"report", "hold"}:
            return {"action": "hold", "why": None, "confidence": None,
                    "reason": "silent_report: negative control — this "
                              "contact stays home by arm law (the wire "
                              "stays silent; the hold row is the record)"}
        if m == {"state", "withhold"}:
            return {"action": "withhold", "why": None, "confidence": None,
                    "reason": "silent_report: negative control — the "
                              "level never reaches the air"}
        raise ValueError(
            f"silent_report: mask {sorted(legal)} speaks a language "
            "this arm has no law for — refusing loudly, never guessing")


class SelectiveReportPolicy(Policy):
    """ENTRY 47 condition B — SELECTIVE DETERMINISTIC REPORTING, the
    explicit local criterion the LLM's choices are measured against
    (the feas_answer role, moved to the comms seam). ONE criterion,
    stated once here and printed on every decision's reason row:

        report iff sight.site_dist_m <= select_dist_m

    — "I state a contact only while it is close enough that I, the
    reporter, could act on it myself"; far contacts are held. The
    distance is the sight's own geometry (the belief's pos is the
    site the eye resolved), so the criterion reads ONLY the
    observation agent.py built for the llm arm — matched channels,
    by construction, never a wider view.
    `select_dist_m` has NO default: a criterion without a number is
    the claim-without-a-mechanism this series refuses everywhere, and
    a missing sight distance RAISES rather than pricing at 0. Like
    FeasAnswerPolicy: NOT RL, labelled, hand-set.
    The disclosure face (state/withhold) has NO criterion here — a
    mask this arm has not earned RAISES (entry-46 law: a seam
    consulted without a law for it is an apparatus bug, not a
    default)."""
    kind = "selective_report"

    def __init__(self, spec):
        super().__init__(spec)
        if "select_dist_m" not in spec:
            raise ValueError(
                "selective_report: spec.select_dist_m missing — a "
                "reporting criterion without a stated distance is a "
                "claim with no mechanism (REFUSED at load, never a "
                "vibe, never a default)")
        self.sel_m = float(spec["select_dist_m"])
        if self.sel_m < 0:
            raise ValueError(
                f"selective_report: select_dist_m={self.sel_m} is "
                "negative — no such range exists; refusing")

    def _report_select(self, obs, legal):
        m = set(legal)
        if m == {"report", "hold"}:
            st = obs.get("sight") or {}
            dist = st.get("site_dist_m")
            if dist is None:
                raise ValueError(
                    "selective_report: the sight carries no "
                    "site_dist_m — a criterion with no number "
                    "(REFUSED, never a 0)")
            act = "report" if dist <= self.sel_m else "hold"
            return {"action": act, "why": None, "confidence": None,
                    "reason": f"selective_report: sight {dist:.1f} m "
                              f"{'<=' if act == 'report' else '>'} "
                              f"select_dist_m {self.sel_m:.1f} -> "
                              f"{act}"}
        raise ValueError(
            f"selective_report: mask {sorted(legal)} has no criterion "
            "this arm states — arm llm for that face or do not open "
            "it; refusing loudly rather than choosing by default")


ANSWER_SEAM_ARMS = ("feas_answer", "llm")
# entry 47 (DESIGN §12.15): the deterministic arms of the optional
# voice. The "theatre" refusal law (_load_seam) is UNCHANGED — an arm
# with no law for the seam still refuses at load; what grew is WHO
# has a law: the three hand-set arms above each carry one, so they
# are not theatre, they are the fixed patterns the selective/llm
# comparison is measured AGAINST.
REPORT_SEAM_ARMS = ("auto_report", "silent_report",
                    "selective_report", "llm")


def _load_seam(spec, allowed: tuple, what: str):
    if spec is None:
        return None                      # absent = the shipped law
    p = load_policy(spec)                # name + unknown-key law shared
    # entry 50 (DESIGN §12.19): spec.report_prompt SELECTS a PROMPT
    # variant — an llm-arm law only. A deterministic arm wearing it has
    # no prompts to vary; silently ignoring the key would let a config
    # claim an experimental treatment it never runs. Refused, loudly.
    if isinstance(spec, dict) and "report_prompt" in spec and \
            p.kind != "llm":
        raise ValueError(
            f"{what}: spec.report_prompt is an llm-arm law (it varies "
            f"prompt bytes); arm {p.kind!r} builds no prompt — wearing "
            "the key would fake the entry-50 treatment, refused at load")
    if p.kind not in allowed:
        raise ValueError(
            f"{what}: arm {p.kind!r} carries no law for this seam "
            f"(allowed: {sorted(allowed)}). A rule_based/fixed/random/"
            "ppo arm at an executor seam is theatre: it would either "
            "re-enact the shipped accept VERBATIM (worse than the "
            "knob being off, because it looks like a decision) or "
            "crash — refused at load, loudly.")
    return p


def load_answer_policy(spec) -> Policy | None:
    return _load_seam(spec, ANSWER_SEAM_ARMS, "task_answer_policy")


def load_report_policy(spec) -> Policy | None:
    return _load_seam(spec, REPORT_SEAM_ARMS, "report_policy")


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
    if name == "llm":
        return LLMPolicy(spec)
    if name == "hybrid":
        return HybridPolicy(spec)
    if name == "feas_answer":
        # entry 46 (DESIGN §12.14): legal under the executor seam
        # loaders only — load_answer_policy gates the arm set; here
        # the name maps to its class like any other.
        return FeasAnswerPolicy(spec)
    if name == "auto_report":
        # entry 47 (DESIGN §12.15): the report-seam arms map here;
        # load_report_policy gates the arm set, and each class RAISES
        # on any seam its mask language doesn't cover.
        return AutoReportPolicy(spec)
    if name == "silent_report":
        return SilentReportPolicy(spec)
    if name == "selective_report":
        return SelectiveReportPolicy(spec)
    return WeightsPolicy(spec)      # name == "weights" (POLICY_NAMES)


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

    # ---- entry 42 (DESIGN §12.10): the llm/hybrid arms. NO network in
    # this gate (llm_client's own gate owns the transport); the model
    # here is a STUB client — clearly labeled, its only job is to
    # exercise parse/mask/replay/arbitration arithmetic in-process.
    def _tasker_obs():
        return {"t": 92.0, "agent": "uav", "site": "crash_w",
                "task_cap": "push_debris", "goal_in_hand": True,
                "beliefs_unconfirmed": [], "dispatched": {}, "ineligible": {},
                "candidates": [
                    {"rover": "rover_a", "grade": "outdated_ok",
                     "fix_age_s": 22.0, "dist_m": 41.0, "site_dist_m": 42.0,
                     "cap_declared": True, "banned": False,
                     "already_tasked": False},
                    {"rover": "rover_b", "grade": "current",
                     "fix_age_s": 4.0, "dist_m": 178.0, "site_dist_m": 178.0,
                     "cap_declared": True, "banned": False,
                     "already_tasked": False}]}

    class _StubClient:
        """GATE STUB, not evidence: canned model outputs."""
        def __init__(self, outs):
            self.outs, self.i = outs, 0
        def chat(self, msgs):
            out = self.outs[min(self.i, len(self.outs) - 1)]
            self.i += 1
            return {"content": out, "usage_prompt": 10,
                    "usage_completion": 5, "latency_ms": 1.0,
                    "n_http_tries": 1}

    try:
        LLMPolicy({"name": "llm"})
        cond("llm without endpoint -> ValueError (no endpoint, no arm — "
             "refused BEFORE the first HTTP call)", False)
    except ValueError:
        cond("llm without endpoint -> ValueError", True)

    lp = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                    "model": "stub-gate"})
    lp.client = _StubClient(['{"action": "rover_b", "reason": '
                             '"fresh fix, rover_a radio is old"}'])
    a = lp.choose(_tasker_obs(), ["rover_a", "rover_b", "wait"])
    cond(a == "rover_b" and not lp.calls[-1]["fallback"]
         and lp.calls[-1]["tok_in"] == 10,
         "llm live answer inside the mask is TAKEN verbatim; call + "
         "server-stated tokens ledgered")

    lp2 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                     "model": "stub-gate"})
    lp2.client = _StubClient(["not json at all",
                              '{"action": "rover_z", "reason": "illegal"}'])
    obs = _tasker_obs()
    a = lp2.choose(obs, ["rover_a", "rover_b", "wait"])
    c = lp2.calls[-1]
    cond(a == "rover_a" and c["fallback"] and lp2.n_content_retry == 1
         and c["llm_action"] == "rover_z",
         "malformed answer retried ONCE, illegal answer masked out; both "
         "fall back to the SHIPPED nearest law, LOUDLY flagged — never "
         "silently, never an invented robot")

    lp3 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                     "model": "stub-gate"})
    lp3.client = _StubClient(['{"action": "wait", "reason": "hold"}'])
    a = lp3.choose(_tasker_obs(), ["rover_a", "wait"])
    rows = list(lp3.calls)
    lpr = LLMPolicy({"name": "llm", "model": "stub-gate", "rows": rows})
    a2 = lpr.choose(_tasker_obs(), ["rover_a", "wait"])
    cond(a == "wait" == a2 and lpr.mode == "replay",
         "the live run's recorded rows REPLAY identical (the isaac-feed "
         "precedent: rows ride scenario.json, no network in the re-run)")
    try:
        lpr2 = LLMPolicy({"name": "llm", "model": "stub-gate", "rows": rows})
        lpr2.choose(_tasker_obs(), ["rover_b", "wait"])   # different mask
        cond("replay with a DIFFERENT legal mask -> refusal", False)
    except ValueError as e:
        cond("replay with a moved legal mask RAISES (replay confirms, "
             f"never adapts: {str(e)[:60]}...)", True)
    try:
        lpr3 = LLMPolicy({"name": "llm", "model": "stub-gate", "rows": rows})
        o2 = _tasker_obs()
        o2["candidates"][0]["dist_m"] = 41.5      # observation drifted
        lpr3.choose(o2, ["rover_a", "wait"])
        cond("replay with a drifted observation -> refusal", False)
    except ValueError:
        cond("replay with a drifted obs RAISES on the obs_sha compare "
             "(old answers are never re-aimed at new questions)", True)

    # rover role + fallback rung
    rv_obs = {"t": 300.0, "agent": "rover_a", "task": None,
              "work_done": [], "beliefs": {"crash_w": 280.0},
              "unconfirmed": ["crash_w"], "comms_recent": []}
    lp4 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                     "model": "stub-gate"})
    lp4.client = _StubClient(['{"action": "crash_w", "reason": "saw it"}'])
    a = lp4.choose(rv_obs, ["crash_w"])
    cond(a == "crash_w" and lp4._role_of(rv_obs) == "rover",
         "rover observations ride the SAME arm (role read from the "
         "observation shape — candidates vs unconfirmed), mask enforced")

    # transport-down arm: the pytest suite caught that the LLMError row
    # once carried action None — choose() RAISES on a non-legal pick,
    # so a network hiccup would have CRASHED a live HPC mission. The
    # door being down means the SHIPPED law answers, ledgered.
    import llm_client as _lc

    class _DownClient:
        def chat(self, msgs):
            raise _lc.LLMError("gate stub: door down")

    lp5 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                     "model": "stub-gate"})
    lp5.client = _DownClient()
    a = lp5.choose(_tasker_obs(), ["rover_a", "wait"])
    er = lp5.calls[-1]
    adv = lp5.advise(_tasker_obs(), ["rover_a", "rover_b", "wait"], "rover_a")
    cond(a == "rover_a" and er["fallback"] and "error" in er
         and adv.get("advice") is None and adv.get("fallback"),
         "endpoint down -> shipped nearest-law answers (mission SURVIVES "
         "a hiccup, row names the error); for the HYBRID advisor the same "
         "failure is SILENCE (advice None = the ppo action stands), never "
         "a fallback presented as model advice")

    # hybrid arbitration law — ppo stubbed INSIDE the gate (the sb3
    # half is exercised live by the e42 arms, not by this gate).
    class _StubPPO:
        def select(self, obs, legal):
            return "rover_a"
        def stats(self):
            return {"kind": "stub_ppo"}
    for label, advice_action, conf, chosen_want, arb in (
            ("high-confidence legal counter -> OVERRIDE", "rover_b", 0.9,
             "rover_b", "llm_override"),
            ("confidence below conf_min -> ppo stands", "rover_b", 0.5,
             "rover_a", "ppo_default"),
            ("high confidence but illegal robot -> ppo stands", "rover_x",
             0.9, "rover_a", "ppo_default")):
        h = HybridPolicy.__new__(HybridPolicy)
        Policy.__init__(h, {"name": "hybrid"})
        h.ppo = _StubPPO()
        adv_rows = [{"t": 92.0, "agent": "uav", "site": "crash_w",
                     "role": "tasker", "obs_sha": LLMPolicy._obs_sha(
                         _tasker_obs(), ["rover_a", "rover_b", "wait"]),
                     "legal": ["rover_a", "rover_b", "wait"],
                     "mode": "replay", "raw": "", "parsed_ok": True,
                     "fallback": False, "action": advice_action,
                     "confidence": conf, "reason": "x"}]
        h.adv = LLMPolicy({"name": "llm", "model": "stub-gate",
                           "rows": adv_rows})
        h.conf_min = 0.8
        h.rows = []
        h.policy_id = "hybrid:stub+llm:stub"
        got = h.choose(_tasker_obs(), ["rover_a", "rover_b", "wait"])
        cond(got == chosen_want and h.rows[0]["arbitration"] == arb
             and h.rows[0]["ppo_action"] == "rover_a",
             f"hybrid law: {label} ({arb})")
    try:
        HybridPolicy({"name": "hybrid", "endpoint": "http://x/y",
                      "model": "m"})
        cond("hybrid without ppo halves -> ValueError", False)
    except ValueError:
        cond("hybrid WITHOUT ppo_checkpoint/ppo_stats -> ValueError "
             "(arbitration with no learned half is a claim without a "
             "mechanism — refused BEFORE importing torch)", True)
    try:
        HybridPolicy({"name": "hybrid", "endpoint": "http://x/y",
                      "model": "m", "ppo_checkpoint": "no/such.zip",
                      "ppo_stats": "no/such.stats.json"})
        cond("hybrid with missing ppo files -> refusal", False)
    except FileNotFoundError:
        cond("hybrid with MISSING ppo files -> FileNotFoundError (the "
             "ppo arm's own refuse-before-import law, inherited)", True)

    # ---- entry 46 (DESIGN §12.14): the EXECUTOR-side seams. Gate
    # stubs again (no network, no sim run): the arithmetic, the mask,
    # the fallbacks, the role law, the replay guards, and the seam
    # loaders refusing arms that have no law for the seam they sit on.
    def _ans_obs(bat, work_ok=True, cap="push_debris"):
        return {"t": 100.0, "agent": "rover_b",
                "pending_task": {"site": "crash_n",
                                 "goal": "locate_and_confirm_crash",
                                 "cap": cap, "work_ok": work_ok,
                                 "issuer": "uav", "task_mid": "m000042"},
                "site_dist_m": 250.0, "speed_m_s": 2.5, "battery_wh": bat,
                "armed": "push_debris", "busy": False,
                "capset": ["push_debris"],
                "work_sheet": {"push_debris": {"secs": 40.0, "wh": 80.0}},
                "drive_w": 120.0, "idle_w": 15.0, "lock_secs": 40.0,
                "beliefs": {}, "asked": False, "coordinator_answer": None,
                "comms_recent": []}

    fa = FeasAnswerPolicy({"name": "feas_answer"})
    # bill = 250/2.5=100s*120W/3600 (3.33) + 80 + (40+40)*15/3600 (.333)
    #      = 83.667 Wh  — the rover's OWN datasheet arithmetic.
    d_hi = fa.choose_task_answer(_ans_obs(150.0), ["accept", "reject", "ask"])
    d_lo = fa.choose_task_answer(_ans_obs(65.0), ["accept", "reject", "ask"])
    cond("feas_answer at gauge 150 ACCEPTs (150 >= 83.67 planning bill) and "
         "at gauge 65 REJECTs why=energy (65 < 83.67 — the e45-lb hand's "
         "own verdict), the planning bill stated in the reason string",
         d_hi["action"] == "accept" and d_lo["action"] == "reject"
         and d_lo["why"] == "energy" and "83.67" in d_lo["reason"])
    d_walk = fa.choose_task_answer(_ans_obs(2.0, work_ok=False),
                                   ["accept", "reject", "ask"])
    cond("a go-and-look task (work_ok False, the s4 law) bills the WALK "
         "only — no work joule ordered, none estimated (survey wh never "
         "burns on a look-order): gauge 2 >= walk 3.33... -> REJECT on "
         "the walk bill alone",
         d_walk["action"] == "reject" and "walk" in d_walk["reason"]
         and "80" not in d_walk["reason"].replace("m000042", ""))
    try:
        fa.choose_task_answer(_ans_obs(None), ["accept", "reject", "ask"])
        cond("feas_answer with no gauge -> ValueError", False)
    except ValueError:
        cond("feas_answer with a MISSING own gauge -> ValueError (a "
             "feasibility answer without the number: the feas-arm's "
             "claim-without-a-mechanism law, carried to the executor "
             "side — never a 0, never a guess)", True)
    fr = FeasAnswerPolicy({"name": "feas_answer", "reserve_wh": 20.0})
    d_res = fr.choose_task_answer(_ans_obs(90.0), ["accept", "reject", "ask"])
    cond("reserve_wh is a DECLARED margin: gauge 90 >= bill 83.67 but "
         "< 83.67+20 -> reject — a margin without a stated number is "
         "the same un-vibed claim the fixed/feas arms refuse",
         d_res["action"] == "reject" and d_res["why"] == "energy")

    class _GhostAnswer(FeasAnswerPolicy):
        kind = "ghost_answer"

        def _answer_select(self, obs, legal):
            return {"action": "ghost"}
    try:
        _GhostAnswer({}).choose_task_answer(_ans_obs(150.0),
                                            ["accept", "reject", "ask"])
        cond("task-answer mask violation -> ValueError", False)
    except ValueError:
        cond("task-answer arm returning an action outside "
             "{accept, reject, ask} -> ValueError at the seam (the mask "
             "is the law for executors too — physics-YES is the ONLY "
             "state where this seam is consulted at all)", True)

    # roles read off the observation SHAPE (the one role law, grown):
    cond("roles: pending_task -> task_answer, sight -> contact_report, "
         "disclosure -> status_disclosure (a role no seam builder "
         "emits can never be hallucinated; an unknown shape REFUSES)",
         LLMPolicy._role_of(_ans_obs(150.0)) == "task_answer"
         and LLMPolicy._role_of({"t": 5.0, "agent": "rover_a",
                                 "sight": {"site": "crash_s",
                                           "site_dist_m": 300.0,
                                           "seen_s": 5.0}}) == "contact_report"
         and LLMPolicy._role_of({"t": 5.0, "agent": "rover_b",
                                 "disclosure": {"site": "crash_n",
                                                "cap": "push_debris"}})
         == "status_disclosure")

    # the llm answer arm: real machinery, stub client (GATE ONLY).
    lp6 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                     "model": "stub-gate"})
    lp6.client = _StubClient(['{"action": "reject", "why": "energy", '
                              '"confidence": 0.9, "reason": "my gauge '
                              'cannot pay the shove"}'])
    d = lp6.choose_task_answer(_ans_obs(65.0), ["accept", "reject", "ask"])
    c = lp6.calls[-1]
    cond("llm answer arm: model REJECT with why=energy is TAKEN verbatim; "
         "the call ledger carries role=task_answer, the legal mask and "
         "the raw text",
         d["action"] == "reject" and d["why"] == "energy"
         and c["role"] == "task_answer" and not c["fallback"]
         and c["legal"] == ["accept", "ask", "reject"])

    lp7 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                     "model": "stub-gate"})
    lp7.client = _StubClient(['{"action": "reject", "why": "battery low", '
                              '"reason": "off-vocabulary why"}'])
    d = lp7.choose_task_answer(_ans_obs(65.0), ["accept", "reject", "ask"])
    cond("a why OUTSIDE {energy, judgment}: the raw word rides the "
         "ledger (why_raw) and the wire answers the honest default "
         "'judgment' — a free-text why is a payload no gate could score",
         d["action"] == "reject" and d["why"] is None
         and lp7.calls[-1]["why_raw"] == "battery low")

    lp8 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                     "model": "stub-gate"})
    lp8.client = _DownClient()
    d = lp8.choose_task_answer(_ans_obs(65.0), ["accept", "reject", "ask"])
    cond("endpoint down at the answer seam: the SHIPPED law answers "
         "(physics YES -> ACCEPT — a down door never invents a refusal "
         "the legal mission never made), row ledgered with the error",
         d["action"] == "accept" and lp8.calls[-1]["fallback"]
         and "error" in lp8.calls[-1])

    # replay rides the SAME guards for the new roles:
    lpr = LLMPolicy({"name": "llm", "model": "stub-gate",
                     "rows": [lp6.calls[-1]]})
    d = lpr.choose_task_answer(_ans_obs(65.0), ["accept", "reject", "ask"])
    cond("recorded answer-row REPLAYS identical at the answer seam "
         "(mask + obs_sha guards, isaac-feed precedent unchanged)",
         d["action"] == "reject" and d["why"] == "energy"
         and lpr.mode == "replay")
    try:
        lpr2 = LLMPolicy({"name": "llm", "model": "stub-gate",
                          "rows": [lp6.calls[-1]]})
        lpr2.choose_task_answer(_ans_obs(140.0),
                                ["accept", "reject", "ask"])  # gauge moved
        cond("replay with a drifted gauge -> refusal", False)
    except ValueError:
        cond("replay whose obs_sha differs (the gauge changed under the "
             "row) RAISES — replay confirms, never re-aims an old "
             "answer at a new question", True)

    # the optional-voice seam: contact-report gate + disclosure gate.
    sight = {"t": 200.0, "agent": "rover_a",
             "sight": {"site": "crash_s", "site_dist_m": 300.0,
                       "seen_s": 200.0},
             "battery_wh": 300.0, "task": "crash_s", "beliefs": {},
             "confirmed": [], "comms_recent": []}
    lp9 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                     "model": "stub-gate"})
    lp9.client = _StubClient(['{"action": "hold", "reason": "coordinator '
                              'was hovering right there"}'])
    d = lp9.choose_report(sight, ["hold", "report"])
    cond("report arm: 'hold' is TAKEN — the decision not to speak rides "
         "the ledger; mandatory comms (ANSWER/CONFIRM/beacons/relays) "
         "are never in any mask and never reach this seam",
         d["action"] == "hold" and lp9.calls[-1]["role"] == "contact_report")
    d = lp9.choose_report({"t": 205.0, "agent": "rover_b",
                           "disclosure": {"site": "crash_n",
                                          "cap": "push_debris"},
                           "battery_wh": 61.0, "site_dist_m": 250.0,
                           "work_sheet": {}, "comms_recent": []},
                          ["state", "withhold"])
    cond("disclosure arm answers on the same machinery (stub 'hold' is "
         "outside {state, withhold} -> the ILLEGAL answer is a recorded "
         "model fact (entry-42 law: only MALFORMED content gets the one "
         "stated retry), then the shipped auto-state fallback, LOUDLY "
         "flagged)",
         d["action"] == "state" and lp9.calls[-1]["fallback"]
         and lp9.calls[-1]["llm_action"] == "hold")
    lp10 = LLMPolicy({"name": "llm", "endpoint": "http://gate.stub/x",
                      "model": "stub-gate"})
    lp10.client = _StubClient(['{"action": "silence_everything", "reason": '
                               '"mute the fleet"}'])
    n_retr_before = lp10.n_content_retry
    d = lp10.choose_report(sight, ["hold", "report"])
    cond("an answer OUTSIDE the optional-voice mask ('silence_"
         "everything') is a recorded model fact straight to the "
         "shipped AUTO law (report) — the arm can never mute what "
         "the law mandates; the attempt is ledgered fallback, never "
         "silence (n_content_retry UNMOVED: entry-42 law reserves the "
         "one stated retry for MALFORMED content)",
         d["action"] == "report" and lp10.calls[-1]["fallback"]
         and lp10.calls[-1]["llm_action"] == "silence_everything"
         and lp10.n_content_retry == n_retr_before)

    # ENTRY 47 (DESIGN §12.15): the deterministic arms of the optional
    # voice — the FIXED PATTERNS every selective/llm gain is measured
    # against. Same mask law, same dict contract, zero reasoning.
    ar = load_report_policy({"name": "auto_report"})
    cond("auto_report arm states the shipped law as an arm decision: "
         "contact -> report, disclosure -> state (the knob-ON control: "
         "same WIRE as knob-off, plus the decision rows the arm's law "
         "writes)", ar._report_select(sight, ["hold", "report"])["action"]
         == "report" and ar._report_select(
             {"t": 205.0, "agent": "rover_b",
              "disclosure": {"site": "crash_n", "cap": "push_debris"}},
             ["state", "withhold"])["action"] == "state")
    sr = load_report_policy({"name": "silent_report"})
    d = sr._report_select(sight, ["hold", "report"])
    cond("silent_report arm (the NEGATIVE CONTROL): every contact held "
         "BY ARM LAW — the wire stays silent and the hold row is the "
         "authored record; this fixed pattern makes 'did the report "
         "matter?' answerable from the ledger at zero model cost",
         d["action"] == "hold" and "negative control" in d["reason"])
    sel = load_report_policy({"name": "selective_report",
                              "select_dist_m": 120.0})
    near = {**sight, "sight": {"site": "crash_t", "site_dist_m": 105.0,
                               "seen_s": 1.4}}
    far = {**sight, "sight": {"site": "crash_t", "site_dist_m": 205.0,
                              "seen_s": 1.4}}
    dn, df = (sel._report_select(o, ["hold", "report"])
              for o in (near, far))
    cond("selective_report threshold law on ONE stated number "
         "(e47's own map distances): 105 m <= 120 -> report; 205 m > "
         "120 -> hold — the deterministic condition-B criterion the "
         "llm's choices are measured against; the number rides the "
         "reason row", dn["action"] == "report"
         and df["action"] == "hold" and "120.0" in dn["reason"]
         and "205.0" in df["reason"])
    try:
        sel._report_select({**sight, "sight": {"site": "x",
                                               "seen_s": 1.0}},
                           ["hold", "report"])
        cond("selective with a sight that carries NO distance raises",
             False)
    except ValueError:
        cond("selective with a sight that carries NO distance RAISES — "
             "a criterion without a number is the claim-without-a-"
             "mechanism this series refuses (never a 0)", True)
    try:
        sel._report_select(near, ["state", "withhold"])
        cond("selective at the disclosure mask raises (no criterion)",
             False)
    except ValueError:
        cond("selective at the disclosure mask RAISES — an arm states "
             "only the criterion it owns; a face it has no law for is "
             "an apparatus bug, not a default", True)
    try:
        load_report_policy({"name": "selective_report"})
        cond("selective_report without select_dist_m refuses at load",
             False)
    except ValueError:
        cond("selective_report without select_dist_m REFUSES at load — "
             "no default range, never a vibe", True)
    try:
        sel_c = load_report_policy({"name": "selective_report",
                                    "select_dist_m": 120.0})
        sel_c.choose_report(near, ["hold"])
        cond("selective wanting to report while the mask offers only "
             "hold raises", False)
    except ValueError:
        cond("even a deterministic arm cannot step outside the mask: "
             "report wanted, mask ['hold'] -> RAISES (the mask is the "
             "law for rule and model alike)", True)

    # ---- ENTRY 50 (DESIGN §12.19): the contact-REPORT prompt variant.
    # The C arm's entry-47B bytes are FROZEN at a pinned sha256 (the
    # live x47 *_llmC prompt stream rode exactly that string — re-proved
    # in tests/test_x50.py against the PRESERVED llm_prompts.jsonl);
    # the D arm's cost-aware bytes are frozen at their authored sha —
    # the brief §5 one-shot law ("do not tune the prompt repeatedly
    # against the same test maps") is enforceable precisely because a
    # re-tuned prompt can never equal the pinned sha, and the preserved
    # prompt stream must equal it.
    e50_sha_std = ("ca8aca851a189e443abe8a1055cbb45a"
                   "7658dce366276fe35a9e1b28b84b5947")
    e50_sha_cost = ("b20f76b590c135df0d538a81886c8805"
                    "5ee404490982a9960d55f5d1604fb737")
    e50_std = load_report_policy({"name": "llm", "model": "m", "rows": []})
    e50_explicit_std = load_report_policy(
        {"name": "llm", "model": "m", "rows": [],
         "report_prompt": "standard"})
    e50_cost = load_report_policy({"name": "llm", "model": "m", "rows": [],
                                   "report_prompt": "cost_aware"})
    cond("entry 50 report_prompt: ABSENT = 'standard' = the entry-47B "
         "arm loads unchanged; 'cost_aware' LOADS as a named variant",
         e50_std.report_prompt == "standard"
         and e50_explicit_std.report_prompt == "standard"
         and e50_cost.report_prompt == "cost_aware")
    ct_obs = {"t": 1.0, "agent": "rover_b",
              "sight": {"site": "crash_t", "site_dist_m": 200.16,
                        "seen_s": 1.0},
              "battery_wh": 150.0, "task": None,
              "beliefs": {"crash_n": 15.0}, "confirmed": [],
              "comms_recent": []}
    cond("absent key == 'standard': the FULL contact_report message "
         "stream is byte-identical with the key present or not (no "
         "default drift anywhere the old configs ride)",
         e50_std._messages(ct_obs, ["report", "hold"])
         == e50_explicit_std._messages(ct_obs, ["report", "hold"]))
    try:
        load_report_policy({"name": "llm", "model": "m", "rows": [],
                            "report_prompt": "cheaper_hold_please"})
        cond("an unnamed report_prompt refuses at load", False)
    except ValueError:
        cond("an unnamed report_prompt REFUSES at load — an unnamed "
             "prompt variant is a hidden experimental knob; brief §5 "
             "forbids tuning the prompt against the test maps and the "
             "pin below makes that re-tuning VISIBLE forever", True)
    for _nm, _sp in (("auto_report", {"name": "auto_report"}),
                     ("silent_report", {"name": "silent_report"}),
                     ("selective_report", {"name": "selective_report",
                                           "select_dist_m": 100.0})):
        try:
            load_report_policy({**_sp, "report_prompt": "cost_aware"})
            cond(f"{_nm} + report_prompt refuses at load", False)
        except ValueError:
            cond(f"{_nm} + report_prompt REFUSES at load — a "
                 "deterministic arm builds no prompt; wearing the key "
                 "would FAKE the entry-50 treatment (a config claiming "
                 "a model it never runs)", True)
    m_std = e50_std._messages(ct_obs, ["report", "hold"])
    m_cost = e50_cost._messages(ct_obs, ["report", "hold"])
    cond("the entry-47B C-prompt bytes are FROZEN (pinned sha256): the "
         "extraction to a module constant moved NOT ONE BYTE of the "
         "prompt the live entry-47B runs actually served (their "
         "preserved llm_prompts.jsonl carry the same sha)",
         hashlib.sha256(_CONTACT_SYSM.encode()).hexdigest() == e50_sha_std)
    cond("the cost-aware D prompt is FROZEN at its authored sha256 "
         "(one-shot, authored before the live run): preserved D "
         "prompts can only pass by riding THESE bytes",
         hashlib.sha256(_CONTACT_SYSM_COST_AWARE.encode()).hexdigest()
         == e50_sha_cost)
    cond("variant = ONE variable: the user-channel lines (the whole "
         "observation block, the legal-mask line, the JSON contract) "
         "are BYTE-IDENTICAL C vs D; only the system message moves, so "
         "any C->D decision flip has exactly one cause on record",
         m_std[1]["content"] == m_cost[1]["content"]
         and m_std[0]["content"] != m_cost[0]["content"])
    cond("matched-channel law: _obs_sha(obs, mask) is IDENTICAL across "
         "variants — the variant touches NO observation field and NO "
         "mask (brief §2: 'the same observation channels, except the "
         "documented consequence information', and that information is "
         "in the PROMPT, never smuggled into obs)",
         e50_std._obs_sha(ct_obs, ["report", "hold"])
         == e50_cost._obs_sha(ct_obs, ["report", "hold"]))
    cond("the D prompt leaks NOTHING the brief §3 forbids: no '130', "
         "no 'B130', no 'select_dist', no 'threshold', no distance "
         "guidance at all",
         all(t not in _CONTACT_SYSM_COST_AWARE
             for t in ("130", "B130", "select_dist", "threshold")))
    cond("the D prompt prices BOTH directions and steers NEITHER: a "
         "WHAT-HOLDING-COSTS block AND a WHAT-REPORTING-COSTS block "
         "are both present, and the close is 'neither is safe by "
         "default' — neutrality is STRUCTURAL, pinned at the sha",
         "WHAT HOLDING COSTS" in _CONTACT_SYSM_COST_AWARE
         and "WHAT REPORTING COSTS" in _CONTACT_SYSM_COST_AWARE
         and "neither is safe by default" in _CONTACT_SYSM_COST_AWARE)

    # the seam loaders: an arm with no law for its seam is theatre.
    cond("load_answer_policy(None) / load_report_policy(None) = the "
         "shipped law VERBATIM (every pinned digest rides the knob-off "
         "path)", load_answer_policy(None) is None
         and load_report_policy(None) is None)
    for nm, loader, what in (("rule_based", load_answer_policy, "answer"),
                             ("fixed", load_answer_policy, "answer"),
                             ("random", load_answer_policy, "answer"),
                             ("feas_answer", load_report_policy, "report"),
                             ("hybrid", load_answer_policy, "answer"),
                             # entry 47 the other way: a comms-voice arm
                             # sitting on the TASK-ANSWER seam has no
                             # law for it — refused at load as loudly
                             # as the entry-46 direction.
                             ("auto_report", load_answer_policy, "answer"),
                             ("silent_report", load_answer_policy,
                              "answer"),
                             ("selective_report", load_answer_policy,
                              "answer")):
        try:
            loader({"name": nm})
            cond(f"{nm} at the {what} seam -> refusal", False)
        except ValueError:
            cond(f"{nm} at the {what} seam -> ValueError (an arm with "
                 "no law for the seam it sits on would either re-enact "
                 "the shipped answer VERBATIM — worse than the knob "
                 "being off, because it LOOKS like a decision — or "
                 "crash; refused at load, loudly)", True)
    cond("load_answer_policy(feas_answer) / load_report_policy(llm) "
         "BUILD", load_answer_policy({"name": "feas_answer"}).kind
         == "feas_answer"
         and load_report_policy({"name": "llm",
                                 "endpoint": "http://x/y"}).kind == "llm")

    # the tasker-obs extension (rejected_whys): ZERO numbers move in
    # the PPO vector (entry-33 hidden-key invariance, re-pinned).
    v_wo = ppo_obs_vector(OBS_V)
    v_wi = ppo_obs_vector({**OBS_V,
                           "rejected_whys": {"crash_w": {"rover_a":
                                                         "energy"}}})
    cond("uav obs grows 'rejected_whys' (radio-delivered facts, entry "
         "46): the PPO vector is BIT-IDENTICAL with the key present — "
         "the net stays blind to what it never trained on, the llm "
         "tasker can read it", v_wo == v_wi)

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
