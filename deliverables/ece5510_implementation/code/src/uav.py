#!/usr/bin/env python3
"""uav.py — the middle man (DESIGN.md §1): relay, dispatcher, fleet eye.

the UAV is the answer to "the higher level intelligence and the middle
man": C2 never sees the world (it is off-map, radio-only); the UAV is
the only node that hears BOTH sides. three jobs, one class:

1. RELAY LAW (standing orders): a REPORT or QUERY from below gets
   re-sent up, citing the msg it forwards. comms.py store-and-forward
   only bridges a temporary pair-link loss — a rover point msg aimed at
   C2 would queue forever when no rover-C2 link exists — so multihop
   is AGENT work, and this is where it happens.

2. DISPATCHER (assignment authority, DESIGN §5): mission intent arrives
   as an ORDER (basis order); believed sites get TASKed to the nearest
   rover — but ONLY rovers with a fresh fix. `net.fix_age(uav, r, t)`
   is None for a robot never heard via HELLO: you cannot lawfully task
   a robot you have not found. That is the user's range-R discovery
   question ("how does it find that rover in real life?") made law.
   max_fix_age_s sizes the freshness window.

   POLICY-CONDITIONAL (DESIGN §12.5 step 2, 2026-11-20): this
   dispatcher fires ONLY while the scenario's authority map still
   grants the UAV the ASSIGNMENT leg. policy: centralized moves that
   leg (and work_action) up to C2 — then the UAV sends NO TASK,
   answers no QUERY itself, and instead FORWARDS the ask upward with
   the multihop law it already uses for REPORTs, carrying C2's ANSWER
   back down to the asker. the msg kinds never change: TASK, QUERY,
   ANSWER are the same three letters the fleet has always spoken.
   Under the control map holds() is True at every one of these sites,
   so the shipped s1/s2 digests ride through byte-identical.

   CAPABILITY-AWARE TASKING (DESIGN §12.5 step 3, 2026-11-20): a site
   may state `task_cap` — the capability the work needs (s2's wreck
   sites are exactly this shape: debris to push, hands required). The
   dispatcher then asks capability.pick for the nearest rover that
   DECLARES the cap (fresh-fix law unchanged), and rides the cap in
   the TASK payload. The executor JUDGES and ANSWERs back (q_mid =
   the TASK's mid): a REJECT pops the dispatch and adds that rover to
   the site's ineligible set — the retry law lives HERE, in the
   requester, and the next pass picks the next-declared rover. An
   ACCEPT is ledgered (task_accepted:<rover>:<site>) so completion is
   trackable from the traces. When NO rover declares the cap the task
   WAITS: one none_capable:<site> row and no order to an incapable
   hand — and no fallback invented. cap None (every shipped site)
   selects exactly the shipped nearest-fix rover: digests untouched.

   s2 gives the ORDER two knobs, and the UAV relays NEITHER as its own:
   an ORDER naming `target_site` SEEDS the belief (c2's mission-level
   knowledge — the middle man can be sent to work a site its own lens
   can NEVER resolve under wreckage: §7's law in the flesh), and the
   TASK for that site carries `work_ok` so the tier-1 work
   authorisation reaches the shovel. the site and the permission are
   the ORDER's; the UAV only cites them (goal_mid on every task row).

3. ITS OWN EYE: the best camera in the fleet (~440 m at res_x 1920).
   It believes what it sees (local_distinction, basis own), reports
   upward, and once the mission goal is in hand it HOVERS over the
   believed site — a hover point directly above keeps the camera
   legally "on" it (keeps_eye_on allows the overflight) — and can
   itself complete the 40 s dwell (Dwell from agent.py, same law as
   the rovers). In s2 the wreckage is what makes aerial dwell fail;
   the law itself is tier-agnostic.

v1 honesty: land-to-recharge is NOT modelled (s1 yaml sizes the
battery instead); a TASK queue rides store-and-forward, so the UAV
can task a rover it can reach *eventually* — the fix law only
requires the robot was ever heard and recently, not linked now.

s4 (2026-11-20) — DISCOVERY MEETS A MISSION: the dispatcher now grades
fixes (CURRENT age <= max_fix_age_s / OUTDATED <= stale_task_ok_s, only
when the scenario sets that knob / INSUFFICIENT = never heard or older
than the knob) and tasking against an OUTDATED fix is a ledgered choice
(task:<rover>:<site>:stale + the age on the air as stale_s). A pick
that finds no hand rows the HONEST reason once — none_heard (no fix on
anyone), none_fix (heard, but every fix outgrades the knob),
none_eligible (step 3's cap stall) — and the task WAITS; no doomed
order is invented. A dispatched TASK is tracked for an ANSWER either
way now (cap or not): a rover mid-joule refuses cap-free too
(agent.py busy law) and the reject ban+retry law is one code path.
The cut story is physics, not new code: a queued message waits, the
UAV's own authority never changes (comms law), and the site is believed
at the first act AFTER the cut ends. time_to_first_command(ro) reads
contact->order->stall straight out of the ledgers (requirement 7).

entry 26 (2026-11-25) — THE UAV GROWS ISAAC EYES, and RELAYS carry
PROVENANCE:
  * `isaac_eye` + `isaac_feed` (default OFF, every shipped digest
    byte-identical — the same knob-behind-the-law rule the rover
    obeys since entry 24): with the knob ON the UAV's OWN eye is the
    last PIXEL VERDICT delivered from rendered isaac frames (the
    stage-A witness law built the rows isaac-side; the sim's
    resolve/LOS prediction never entered one). BOTH eye sites obey —
    the fleet-eye saw loop AND the 40 s dwell lock — world
    site_visible is NEVER asked, so a UAV with an empty feed is blind
    in the exact spot the geometry says clear: the isaac observation
    is LOAD-BEARING. saw rows keep basis own + enabled_by None
    (pixels are not messages) + a uav.isaac_pixel_sight note naming
    the exact frame (sha256 of those PNG bytes).
  * `relay_provenance` (default OFF): a REPORT relayed UP now also
    carries relayed_from = the ORIGINAL reporter, keeping the cite of
    the forwarded msg intact. The two-source verification law
    (confirm_required, c2.py) cannot count DISTINCT confirmers if a
    relayed confirm wears the relay's name — c2 sees only frm. The
    payload gains ONE key ONLY while the knob is set, so every
    shipped comms row (bytes law = len(json.dumps)) is untouched.

entry 30 (2026-11-27) — THE TASK-SELECTION POLICY BECOMES A NAMED,
REPLACEABLE OBJECT (src/policy.py; DESIGN §12.9, the first RL
experiment): fleet spec `task_policy` (default ABSENT = every pinned
scenario runs the inline `_pick_rover` law VERBATIM, digests
untouched; present = the selection half of the dispatcher runs
through the policy seam). What does NOT move: the survey (fix
grading, cap filter, ban memory — one shared scan, `_survey`), the
legality mask (never-heard / outdated_refused / cap-absent / banned
hands are never offered; outdated_ok only inside the scenario's own
stale_task_ok_s band), the authority seam (the dispatcher leg still
requires holds() to seat the UAV on assignment), the rows
(task:<rover>:<site>[:stale], s4's stall reasons), the retry/
timeout law, and the rover's accept/reject answer. What MAY move:
WHICH lawful hand is asked, and whether the UAV HOLDS a site this
act (`hold:<site>` row) — a choice among already-lawful actions.
The policy's OBSERVATION is only what the UAV already knows through
lawful channels; rover battery, work state and armedness are not on
the air, so no policy — learned or not — can out-know the rule with
hidden simulator truth. The rule_based arm of the seam is pinned
digest-identical to the inline law on the step-3/s4 gate stages.

entry 35 (2026-11-28) — THE MINIMUM LAWFUL RESOURCE CHANNEL (DESIGN
§12.9.13, entry 35's resource-aware experiment). The §12.9.3
observation carries NO energy number anywhere — that is the shipped
law and every shipped digest rides it. For ONE named experimental
condition the author may DECLARE a lawful channel instead of hiding
truth: the scenario knob `hello_battery: true` makes rover beacons
state remaining Wh AT THE BEACON INSTANT (comms.py), and the UAV's
`battery_watch` then lets candidates state the LAST-HEARD level —
stamped at SEND time like every fix fact, REFUSED if the watch is
set but a fix never carried a level. OFF (every shipped scenario):
the payload, the bytes and the candidate key sets are EXACTLY what
entry 33's field-by-field scan certified. ON: battery becomes a
fact the receiver holds the same way it holds a position fix — out
of the air, never out of the simulator's private state.

registers AGENT_KINDS["uav"] at import.
gate: python3 -I src/uav.py -> UAV_CHECK_OK / _FAILED
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hashlib
import json

from rollout import AGENT_KINDS, Rollout
from agent import Clocked, Dwell, site_visible, keeps_eye_on   # noqa: E402
import c2 as _c2mod        # gate scenarios need the tier above too
import agent as _agentmod  # and the gate partner "director"
import authority as _auth  # the CENTRALIZED map, for the gate twin
import capability
import policy              # entry 30: the replaceable task-selection seam


class UAV(Clocked):
    def __init__(self, name, pos, spec, world):
        self.name, self.pos, self.world = str(name), tuple(pos), world
        self.tempo_s = float(spec.get("tempo_s", 2.0))
        self.next_due = self.tempo_s
        self.speed = float(spec.get("speed_m_s", 0.0))
        self.move_mode = spec.get("move_mode", "hover")
        self.cam = spec.get("camera")
        self.up_to = spec.get("up_to", "c2")
        self.max_fix_age_s = float(spec.get("max_fix_age_s", 30.0))
        # s4: how old a fix may be when NO current hand exists. Unset =
        # the shipped wait law: stale fixes are never taskable.
        self.stale_task_ok_s = spec.get("stale_task_ok_s")
        if self.stale_task_ok_s is not None:
            self.stale_task_ok_s = float(self.stale_task_ok_s)
        # x1: the ANSWER TIMEOUT — how long a TASK may sit unanswered
        # before the tasker stops trusting the hand it pointed. Unset =
        # the shipped behavior: a pending dispatch stays pending
        # forever. s1/s2/s4 never lose an ANSWER, so the knob is unset
        # there and the law below is structurally unreachable.
        self.answer_timeout_s = spec.get("answer_timeout_s")
        if self.answer_timeout_s is not None:
            self.answer_timeout_s = float(self.answer_timeout_s)
        # entry 26 (STAGE B two-camera): the UAV's OWN isaac eye — the
        # SAME law the rover obeys (agent.py): rows built isaac-side
        # from rendered PNG bytes through the stage-A witness law,
        # arriving at the first act at or after t_arrive = t_capture +
        # the scenario-declared sensor latency (SIM seconds); the last
        # verdict HOLDS between captures, a new capture REPLACES it,
        # only verdict "detected" is positive. Default OFF: no shipped
        # scenario carries these keys, so every shipped digest rides
        # the ORIGINAL site_visible path byte-identical.
        self.isaac_eye = bool(spec.get("isaac_eye", False))
        self.isaac_feed = sorted((dict(r) for r in spec.get("isaac_feed", ())),
                                 key=lambda r: (float(r["t_arrive"]),
                                                str(r["site"])))
        self._isaac_i = 0                  # feed cursor: rows arrive once
        self._isaac_state: dict = {}       # site -> last verdict positive?
        self._isaac_last: dict = {}        # site -> last row (provenance)
        # entry 26: relay PROVENANCE (see the module docstring) — the
        # two-source verification law needs to know WHO confirmed, and
        # a relay otherwise wears the relay's name. Default OFF: the
        # shipped payload/bytes law is untouched.
        self.relay_provenance = bool(spec.get("relay_provenance", False))
        # entry 30 (DESIGN §12.9): the REPLACEABLE task-selection policy.
        # ABSENT (every pinned scenario) = the inline _pick_rover law
        # VERBATIM — the seam is inert by construction. Set = the
        # dispatcher's selection half runs through src/policy.py: one
        # shared survey, the shipped legality as the action MASK, the
        # shipped rows; only the CHOICE among lawful hands moves.
        # Authority is untouched: this whole leg still requires
        # ctx.holds(assignment), and the rover still answers the TASK
        # under its own judge/busy law.
        self.task_policy = policy.load_policy(spec.get("task_policy"))
        if (self.task_policy is not None
                and self.task_policy.kind == "feas_answer"):
            raise ValueError(
                "task_policy: feas_answer is an EXECUTOR-seam arm — it "
                "prices a rover's OWN task bill from its OWN gauge. "
                "Wiring it to the tasker seam is theatre refused at "
                "load: the tasker has no gauge to read and must not "
                "gain one (the hidden-pack law, entry 46 — the tasker "
                "learns a level only if the rover PUT it on the air).")
        self.lock_secs = float(spec.get("lock_secs", 40.0))
        self.lock_law = spec.get("lock_law", "continuous")
        # v1 tier discovery by name (the fleet is tiny); a scenario can
        # state the lower tier explicitly with "lower": [names].
        self.lower = spec.get("lower")
        self.alive = True
        self.action: dict = {"tgt": None}
        self.goal: str | None = None
        self.goal_mid: str | None = None
        self.target_site: str | None = None    # s2: ORDER-named work site
        self.beliefs: dict = {}          # site -> {pos, seen_s, own}
        self.confirmed: set = set()
        self._seen: set = set()          # sites seen by MY lens (saw rows)
        self.dispatched: dict = {}       # site -> rover tasked
        self.delegate: dict = {}         # TASK mid -> {site, rover}: awaiting an
                                         # accept/reject ANSWER (step 3)
        self.accepted: dict = {}         # site -> rover that ACCEPTED (the
                                         # completion trail's first leg)
        self.ineligible: dict = {}       # site -> rovers that REJECTED it
                                         # (the retry law's memory)
        # entry 46 (DESIGN §12.14): the WHY a hand STATED when it
        # rejected a capped TASK rides that ANSWER's payload — this
        # uav's own radio ledger carried it all along; the record now
        # KEEPS it, so a seam re-pick can be informed by the reason a
        # hand gave, not only by a bare ban (the mask said "illegal";
        # nobody ever said why). {site: {rover: why}}. Radio content,
        # never sim truth — and ZERO of it moves the inline rule or a
        # PPO vector (policy.py's gate: ppo_obs_vector bit-identical
        # with the key present), so every pinned pick rides untouched.
        self.rejected_whys: dict = {}
        self._wait_logged: set = set()   # (reason:site) stalls rown ONCE (s4)
        self._pick_facts: list = []      # entry 14: last pick's candidate
                                         # field (notes; never read by
                                         # any law)
        self.fix: dict = {}              # rover -> {pos, stamped_s}
        # entry 35 (DESIGN §12.9.13): the ENERGY-WATCH half of the
        # hello_battery scenario knob. When set (the scenario declared
        # the beacon law, so the beacons CARRY battery_wh), candidates
        # may lawfully state the rover's LAST-HEARD battery level —
        # still stamped at SEND time like every fix fact, and REFUSED
        # loudly if the watch is on but a fix never carried a level
        # (a watch with no source is a bug, not a zero). Default OFF:
        # no shipped scenario sets it; the §12.9.3 observation stays
        # field-exact with NO energy number anywhere.
        self.battery_watch = bool(spec.get("battery_watch", False))
        self.dwell = Dwell(self.tempo_s, self.lock_law)

    # ------------------------------------------------------------- parts

    def _site_of(self, ctx, name):
        return next((s for s in ctx.sites if s["name"] == name), None)

    # ------------------------------------------------------------- eyes

    def _sees(self, ctx, site) -> bool:
        # isaac eyes (entry 26, the rover's law mirrored): the eye is
        # then the last PIXEL VERDICT delivered on the capture grid —
        # site_visible is NEVER asked. With an empty feed the UAV is
        # blind where the geometry is clear: the isaac observation is
        # load-bearing, not decorative.
        if self.isaac_eye:
            return self._isaac_state.get(site["name"], False)
        return site_visible(ctx.world, self.cam, self.pos, site["pos"])

    def _isaac_advance(self, t):
        """land every feed row whose arrival (capture t + the declared
        sensor latency, SIM seconds) is at or before this act; a
        capture REPLACES the site's last verdict. Returns the rows
        landed NOW (live_seam's O->D trail)."""
        if not self.isaac_eye:
            return []
        landed = []
        while (self._isaac_i < len(self.isaac_feed)
               and float(self.isaac_feed[self._isaac_i]["t_arrive"])
               <= t + 1e-9):
            r = self.isaac_feed[self._isaac_i]
            self._isaac_i += 1
            self._isaac_state[r["site"]] = (r["verdict"] == "detected")
            self._isaac_last[r["site"]] = r
            landed.append(r)
        return landed

    def _rovers(self, ctx):
        if self.lower is not None:
            return [n for n in self.lower if n in ctx.net.r]
        return [n for n in ctx.net.names
                if n != self.name and n != self.up_to]

    def _survey(self, ctx, t, cap=None, banned=()):
        """THE SHARED SCAN (entry 30): both selection paths — the
        shipped inline rule and the policy seam — grade every hand
        through this ONE scan, so an arm can never disagree with the
        law about WHAT IS POSSIBLE, only about what to CHOOSE.
        Grades: never_heard (INSUFFICIENT — the HELLO law),
        outdated_refused (past my tier, past my knob or I keep no
        knob), current, outdated_ok (the knob's band). Also rebuilds
        _pick_facts (DESIGN §12.5 entry 14 instrumentation): every
        candidate LOOKED at, with the exact facts the rule read.
        Returns {"fresh": [(rover, dist_m)], "outdated": [...]} in
        self._rovers order — the SAME lists the shipped pick consumed.

        s4 graded the fix before pointing at it (max_fix_age_s tier /
        stale_task_ok_s band); that law lives here and NOWHERE else."""
        self._pick_facts = []
        fresh, outdated = [], []
        for r in self._rovers(ctx):
            age = ctx.net.fix_age(self.name, r, t)
            declared = cap is None or cap in ctx.capset(r)
            if age is None:
                self._pick_facts.append(
                    {"rover": r, "fix_age_s": None,
                     "grade": "never_heard", "cap_declared": declared,
                     "banned": r in banned})
                continue                       # never heard: INSUFFICIENT
            if age > self.max_fix_age_s and not (
                    self.stale_task_ok_s is not None
                    and age <= self.stale_task_ok_s):
                self._pick_facts.append(
                    {"rover": r, "fix_age_s": age,
                     "grade": "outdated_refused",   # past my tier, past
                     "cap_declared": declared,     # my knob (or no knob)
                     "banned": r in banned})
                continue                       # stale beyond what I'll act on
            d = ((self.pos[0] - self.fix[r]["pos"][0]) ** 2
                 + (self.pos[1] - self.fix[r]["pos"][1]) ** 2) ** 0.5
            self._pick_facts.append(
                {"rover": r, "fix_age_s": age, "dist_m": round(d, 2),
                 "grade": "current" if age <= self.max_fix_age_s
                          else "outdated_ok",
                 "cap_declared": declared, "banned": r in banned})
            (fresh if age <= self.max_fix_age_s else outdated).append((r, d))
        return {"fresh": fresh, "outdated": outdated}

    def _stall_why(self, ctx, t, cap, banned):
        """no hand at all — name WHY, honestly (requirement 7's input).
        CAP-AWARE like the pick itself: a hand that cannot do THIS
        job does not make "no fix I'd act on" true — it makes the
        step-3 stall true. So none_fix only when a hand that COULD
        do the job is heard with a fix I refuse to act on (older
        than the tier, and past my knob or I keep no knob).
        MOVED VERBATIM from _pick_rover's tail (entry 30) so the
        policy seam rows the SAME honest reason as the inline law."""
        if not self.fix:
            return "none_heard"                # no fix on anyone, ever
        if any(
                (cap is None or cap in ctx.capset(r))
                and r not in banned
                and (a := ctx.net.fix_age(self.name, r, t)) is not None
                and a > self.max_fix_age_s
                and (self.stale_task_ok_s is None
                     or a > self.stale_task_ok_s)
                for r in self._rovers(ctx)):
            return "none_fix"                  # heard, but every fix on
                                               # a CAN-do hand is older
                                               # than I will act on
        return "none_eligible"                 # step 3's cap/ban stall

    def _pick_rover(self, ctx, t, cap=None, banned=()):
        """nearest rover with a FIX: never heard = untaskable (that is
        the HELLO-discovery law). CAPABILITY-AWARE (step 3): with a
        task_cap on the site the candidate list goes through
        capability.pick — nearest rover that DECLARES the cap, minus
        the ones that already REJECTED this site (the retry memory is
        a PARAMETER here; the law is the dispatcher's). cap None
        reproduces the shipped strict-< nearest law VERBATIM, so
        s1/s2 select byte-identically.

        s4 GRADES the fix before it points a robot at it:
        returns (rover, age) on a pick — age None = a CURRENT fix
        (<= max_fix_age_s, the shipped tier), float = an OUTDATED one,
        offered ONLY when the scenario set stale_task_ok_s AND no
        current hand exists AND the age is inside the knob. Never
        heard, or older than the knob, is INSUFFICIENT: always out.
        On no pick, (None, why) with why in none_heard / none_fix /
        none_eligible — the dispatcher rows the honest reason once and
        the task WAITS; never a doomed order.

        (entry 30: the SCAN moved to _survey and the honest reason to
        _stall_why; the pick below is the shipped law UNCHANGED — the
        rule_based arm of the policy seam tests against exactly
        this.)"""
        sv = self._survey(ctx, t, cap, banned)

        def _pick(cands):
            if not cands:
                return None
            return capability.pick(cands, cap,
                                   {n: ctx.capset(n) for n, _ in cands},
                                   banned)

        r = _pick(sv["fresh"])
        if r is not None:
            return r, None                     # CURRENT fix
        r = _pick(sv["outdated"])
        if r is not None:
            return r, round(ctx.net.fix_age(self.name, r, t), 4)
        return None, self._stall_why(ctx, t, cap, banned)

    def _policy_select(self, ctx, t, cap, banned, site_name):
        """entry 30 (DESIGN §12.9): the task-selection POLICY seam.

        The survey and the legality are the shipped law: the action
        mask holds ONLY cap-declared, not-banned hands that pass the
        fix grading (outdated_ok only when the scenario's own knob
        built it), plus `wait` (the rule already waits when no hand
        is lawful; the policy may also WAIT on its own judgment —
        then the act rows `hold:<site>` and this site stays in the
        queue). A choice outside the mask dies at policy.choose
        (policy.py), never in the comms ledger.

        The OBSERVATION is what the UAV already knows through lawful
        channels ONLY: HELLO fixes (stamp + pos via the graded
        facts), its own clock, the site caps it itself rides in
        TASK payloads, its own bookkeeping (dispatched / ineligible /
        beliefs), and distances IT can compute from fix positions and
        site positions (the site pos rides its own TASK payload).
        NOTE what is absent BY CONSTRUCTION — rover battery, work
        state, and armedness are not broadcast (comms.py HELLO;
        capability.py: armedness invisible to the requester): the
        learned arm cannot out-know the rule with hidden simulator
        truth. NO energy number appears anywhere in the observation
        (rollout keeps Wh OUTSIDE the agents; it enters this
        experiment only as an outcome metric).

        Returns (rover, age) / ("HOLD", None) / (None, why) — the
        last when no hand is lawful, in which case the policy is
        NEVER consulted and the shipped stall rows run."""
        sv = self._survey(ctx, t, cap, banned)
        facts = {f["rover"]: f for f in self._pick_facts}
        site = self._site_of(ctx, site_name)
        tasked_elsewhere = {d["rover"] for d in self.delegate.values()
                            if d["site"] != site_name} | {
            rv for s2, rv in self.dispatched.items() if s2 != site_name}
        cands = []
        for grade_key, lst in (("current", sv["fresh"]),
                               ("outdated_ok", sv["outdated"])):
            for r, d in lst:
                f = facts[r]
                if not (cap is None or f["cap_declared"]) or f["banned"]:
                    continue        # the mask IS the shipped legality
                fp = self.fix[r]["pos"]
                cands.append({
                    "rover": r, "grade": grade_key,
                    "fix_age_s": f["fix_age_s"],
                    "dist_m": f["dist_m"],
                    "site_dist_m": round(
                        ((fp[0] - site["pos"][0]) ** 2
                         + (fp[1] - site["pos"][1]) ** 2) ** 0.5, 2),
                    "cap_declared": f["cap_declared"],
                    "banned": f["banned"],
                    "already_tasked": r in tasked_elsewhere})
                if self.battery_watch:
                    # entry 35: the candidate may state battery ONLY
                    # because the scenario put it on the air. Stamped
                    # at the beacon's SEND time (the same fix-age law:
                    # a level is a PICTURE, not a live tap); no level
                    # ever broadcast is a LOUD refusal, never a 0.
                    lvl = self.fix[r].get("battery_wh")
                    if lvl is None:
                        raise ValueError(
                            f"uav {self.name}: battery_watch is ON but "
                            f"the fix for {r} never carried a battery "
                            "level — a watch with no broadcast source "
                            "is a bug, not a zero")
                    cands[-1]["battery_wh"] = lvl
        if not cands:
            return None, self._stall_why(ctx, t, cap, banned)
        obs = {"t": round(t, 4), "agent": self.name, "site": site_name,
               "task_cap": cap,
               "goal_in_hand": self.goal_mid is not None,
               "beliefs_unconfirmed": sorted(
                   n for n in self.beliefs if n not in self.confirmed),
               "dispatched": {s2: self.dispatched[s2]
                              for s2 in sorted(self.dispatched)},
               "ineligible": {s2: sorted(self.ineligible[s2])
                              for s2 in sorted(self.ineligible)},
               "candidates": cands}
        # entry 46: the whys this uav HEARD on the air (its own ANSWER
        # payloads; see rejected_whys in __init__). TWO laws gate this
        # key, and BOTH bit me at authoring — recorded because the
        # guards earning them is the whole method:
        #   (1) The §12.9.3 FIELD-EXACT observation law is PINNED for
        # every trained/weights/rule arm: the RL training envs scan
        # top-level obs keys EXACTLY, and pytest (test_rl_b_probe /
        # test_rl_ppo / test_rl_train) caught my first version the
        # day I wrote it — training stages have busy-rejects, so the
        # key entered TRAINING observations. The key therefore rides
        # ONLY for the language arm (kind llm): the prompt is the
        # only consumer this entry has, and a frozen observation law
        # gets NO "but it's radio content" exceptions — content or
        # not, the field set is the law.
        #   (2) Even for the language arm the key rides only when
        # NON-empty: the LLMPolicy replay law re-verifies the
        # recorded obs_sha before replaying any recorded answer, and
        # the committed x42 traces have no rejections — an always-key
        # version "drifted" their observation law with nothing added
        # and REFUSED their replay (the guard was right, the observer
        # was wrong; a fact that adds no fact must not change a
        # hash).
        # getattr, not attribute: the shipped test corps includes
        # minimal hand-written policies that implement select() with
        # NO .kind metadata (this line was the first uav read of kind
        # and it broke one — full-suite caught it; a missing label
        # must mean NOT-llm, i.e. the key NEVER rides wider).
        if self.rejected_whys and \
                getattr(self.task_policy, "kind", "") == "llm":
            obs["rejected_whys"] = {s2: dict(sorted(w.items()))
                                    for s2, w in sorted(
                                        self.rejected_whys.items())}
        legal = [c["rover"] for c in cands] + ["wait"]
        action = self.task_policy.choose(obs, legal)
        ctx.note("assignment", "uav.task_policy.select", chosen=action,
                 site=site_name,
                 obs_sha256=hashlib.sha256(json.dumps(
                     obs, sort_keys=True,
                     separators=(",", ":")).encode()).hexdigest()[:16],
                 legal=sorted(legal), candidates=cands)
        if action == "wait":
            return "HOLD", None
        age = (round(ctx.net.fix_age(self.name, action, t), 4)
               if facts[action]["grade"] == "outdated_ok" else None)
        return action, age

    # -------------------------------------------------------------- act

    def act(self, t, ctx):
        for m in ctx.inbox:
            if m.kind == "HELLO":
                self.fix[m.frm] = {"pos": tuple(m.payload["pos"]),
                                   "stamped_s": m.payload["stamped_s"]}
                if "battery_wh" in m.payload:   # entry 35 beacon law
                    self.fix[m.frm]["battery_wh"] = m.payload["battery_wh"]
            elif m.kind == "ORDER" and m.to == self.name:
                self.goal, self.goal_mid = m.payload.get("goal"), m.mid
                self.target_site = m.payload.get("target_site")
                # s2: the ORDER's site is KNOWLEDGE (tier-1 mission intent),
                # not a sighting — the UAV can be lawfully sent to work a
                # site its own camera can never resolve under the wreck.
                ts = self._site_of(ctx, self.target_site) \
                    if self.target_site else None
                if ts is not None:
                    self.beliefs.setdefault(ts["name"], {
                        "pos": ts["pos"], "seen_s": round(t, 4),
                        "own": False})
                ctx.decide(klass="assignment",
                           chosen=f"accept_order:{self.goal}",
                           basis="order", enabled_by=[m.mid])
            elif m.kind == "REPORT" and m.frm != self.up_to:
                p = m.payload
                if p.get("note") == "contact" and p.get("site"):
                    s = self._site_of(ctx, p["site"])
                    if s is not None:
                        self.beliefs.setdefault(
                            p["site"], {"pos": s["pos"],
                                        "seen_s": p.get("stamped_s"),
                                        "own": False})
                # entry 26: under relay_provenance (default OFF —
                # shipped payloads/bytes byte-identical) the relay
                # also names WHO reported, so tier-1 verification can
                # count DISTINCT confirmers through one relay. The
                # cite of the forwarded msg stays the relays key.
                if self.relay_provenance:
                    ctx.send(self.up_to, "REPORT",
                             {"relays": m.mid, "relayed_from": m.frm,
                              **p}, t)
                else:
                    ctx.send(self.up_to, "REPORT", {"relays": m.mid, **p}, t)
                ctx.decide(klass="assignment", chosen=f"forward:REPORT:{m.frm}",
                           basis="standing", enabled_by=[m.mid])
            elif m.kind == "QUERY" and m.frm != self.up_to:
                site = m.payload.get("site")
                if ctx.holds(self.name, "assignment", t):
                    yes = (self.goal_mid is not None
                           and site not in self.dispatched)
                    ctx.send(m.frm, "ANSWER",
                             {"q_mid": m.mid, "yes": yes,
                              "answered_s": round(t, 4)}, t)
                    ctx.decide(klass="assignment",
                               chosen=f"answer_{'yes' if yes else 'no'}:{site}",
                               basis="own", enabled_by=[m.mid])
                    # the rule that judged the ask, with its two inputs.
                    ctx.note("assignment", "uav._answer_query",
                             chosen=f"answer_{'yes' if yes else 'no'}:{site}",
                             site=site, asker=m.frm,
                             goal_in_hand=self.goal_mid is not None,
                             already_dispatched=site in self.dispatched)
                elif ctx.holds(self.up_to, "assignment", t):
                    # the map moved this leg UP (policy: centralized):
                    # the ask rides the multihop law like every msg
                    # from below. q_mid keeps the ROVER's cite law
                    # intact — the ANSWER that comes back must match
                    # the rover's own QUERY, not my forward — and
                    # asker names who the tier above must answer.
                    ctx.send(self.up_to, "QUERY",
                             {"q_mid": m.mid, "site": site,
                              "asker": m.frm}, t)
                    ctx.decide(klass="assignment",
                               chosen=f"forward:QUERY:{m.frm}",
                               basis="standing", enabled_by=[m.mid])
            elif (m.kind == "ANSWER" and m.frm == self.up_to
                  and m.payload.get("asker") not in (None, self.name)):
                # an ANSWER C2 sent for a robot BELOW me: ride it down,
                # payload kept VERBATIM (q_mid/asker/yes) so the
                # asker's own ANSWER law sees exactly the shape it
                # sees under control — only the ANSWER'S author moved.
                p = m.payload
                ctx.send(p["asker"], "ANSWER",
                         {"relays": m.mid, "q_mid": p.get("q_mid"),
                          "yes": p.get("yes"),
                          "answered_s": p.get("answered_s"),
                          "asker": p["asker"]}, t)
                ctx.decide(klass="assignment",
                           chosen=f"forward:ANSWER:{p['asker']}",
                           basis="standing", enabled_by=[m.mid])
            elif m.kind == "ANSWER" and m.payload.get("q_mid") in self.delegate:
                # the executor's verdict on a capped TASK I sent (step 3).
                # q_mid pins WHICH dispatch this answers — the ANSWER
                # kind is shared with QUERY replies and C2 relays, the
                # mid is not. YES -> the accept is ledgered and tracked
                # (accepted[site] is the completion trail's first leg:
                # the confirm that ends the mission traces to THIS
                # rover). NO -> the site goes back to the queue with
                # this rover BANNED for it: the retry law is the
                # requester's, and it is this branch.
                d = self.delegate.pop(m.payload["q_mid"])
                if m.payload.get("yes"):
                    self.accepted[d["site"]] = d["rover"]
                    ctx.decide(klass="assignment",
                               chosen=f"task_accepted:{d['rover']}:{d['site']}",
                               basis="order", enabled_by=[m.mid])
                else:
                    self.dispatched.pop(d["site"], None)
                    self.ineligible.setdefault(d["site"], set()).add(d["rover"])
                    # entry 46 (DESIGN §12.14): keep the WHY the hand
                    # stated (physics whys no_cap/unarmed/busy rode
                    # this payload long before entry 46; the executor
                    # whys energy/judgment join them under the answer
                    # seam). The ban already told every future pick
                    # WHO may not be asked; this tells the seam
                    # tasker WHY — and only the seam tasker ever reads
                    # it (the inline rule never does; the PPO
                    # vectorizer never does; the llm tasker's prompt
                    # labels it as HEARD radio, not sim truth).
                    w = m.payload.get("why")
                    if w:
                        self.rejected_whys.setdefault(
                            d["site"], {})[d["rover"]] = str(w)
                    ctx.decide(klass="assignment",
                               chosen=f"task_rejected:{d['rover']}:{d['site']}",
                               basis="order", enabled_by=[m.mid])

        # ---- isaac eyes: land this act's pixel deliveries BEFORE the
        #      fleet eye (the rover's completion-before-pixels order
        #      mirrored: a frame and the act that consumes it ride the
        #      same act instant). Inert when the knob is off.
        self._isaac_advance(t)

        # ---- the fleet eye: the best camera on the network.
        # "believed via radio" and "seen with my own lens" are DIFFERENT
        # facts: a rover at the net edge can report first, but the saw
        # row is about MY pixels, so _seen gates it, not beliefs.
        # entry 26: with isaac eyes the pixels ARE the isaac frames'
        # verdicts (_sees NEVER asks site_visible then); belief-via-
        # radio from REPORTs stays the comms path it always was —
        # KNOWING and HEARING keep their separate provenance.
        for s in ctx.sites:
            if not self._sees(ctx, s):
                continue
            self.beliefs.setdefault(s["name"], {"pos": s["pos"],
                                                "seen_s": t, "own": True})
            if s["name"] in self._seen:
                continue
            self._seen.add(s["name"])
            ctx.decide(klass="local_distinction", chosen=f"saw:{s['name']}",
                       basis="own", enabled_by=None)
            if self.isaac_eye:
                # provenance beside the belief: WHICH isaac frame lit
                # it (the stage-A witness row the eye is holding).
                # Notes are the seventh, inert ledger (entry 14).
                r = self._isaac_last.get(s["name"]) or {}
                ctx.note("local_distinction", "uav.isaac_pixel_sight",
                         chosen=f"saw:{s['name']}",
                         t_capture=r.get("t_capture"),
                         t_arrive=r.get("t_arrive"),
                         verdict=r.get("verdict"),
                         blob_px=r.get("blob_px"),
                         min_px=r.get("min_px"),
                         source_frame=r.get("source_frame"),
                         frame_sha256=r.get("frame_sha256"),
                         source="isaac_pixels_derived")
            ctx.send(self.up_to, "REPORT",
                     {"note": "contact", "site": s["name"],
                      "pos": [round(v, 2) for v in self.pos],
                      "stamped_s": round(t, 4)}, t)

        # ---- dispatcher: intent -> tasking, fresh fixes only.
        # POLICY-CONDITIONAL (step 2): this whole leg runs only while
        # the map still grants the UAV the assignment class; under
        # policy: centralized C2 dispatches itself (c2.py rule 4) and
        # this loop never fires — beliefs, relay, the eye and the
        # hover all keep running, because none of THOSE is the
        # assignment leg.
        if (self.goal_mid is not None
                and ctx.holds(self.name, "assignment", t)):
            # x1: the ANSWER TIMEOUT law. A TASK the hand never
            # answered is NOT a live task. One retry — the SAME
            # payload re-issued (a TASK that queued behind a dead
            # radio is exactly this case) — then the hand is BANNED
            # for that site and the site re-enters the queue THIS
            # step. Same holds() seam as the dispatch loop: a retry
            # is a TASK send, an assignment act, and a timeout is the
            # decision to stop tasking — neither belongs to an
            # unseated tier. Deterministic: the sweep walks
            # sorted(delegate). The `:stale` suffix (s4) is COPIED
            # from the tracked dispatch so the suffix<->stale_s
            # pairing check.py scores stays honest across the retry.
            # Knob unset = this block cannot run (s1/s2/s4).
            if self.answer_timeout_s is not None:
                for mid in sorted(self.delegate):
                    d = self.delegate[mid]
                    if t - d["t_sent"] < self.answer_timeout_s:
                        continue
                    sfx = ":stale" if "stale_s" in d["p"] else ""
                    self.delegate.pop(mid)
                    if d["tries"] == 0:
                        d["tries"] += 1
                        d["t_sent"] = t
                        self.delegate[ctx.send(d["rover"], "TASK",
                                               d["p"], t)] = d
                        ctx.decide(klass="assignment",
                                   chosen=f"task_retry:{d['rover']}"
                                          f":{d['site']}{sfx}",
                                   basis="order",
                                   enabled_by=[self.goal_mid])
                    else:
                        self.dispatched.pop(d["site"], None)
                        self.ineligible.setdefault(
                            d["site"], set()).add(d["rover"])
                        ctx.decide(klass="assignment",
                                   chosen=f"task_timed_out:{d['rover']}"
                                          f":{d['site']}{sfx}",
                                   basis="order",
                                   enabled_by=[self.goal_mid])
            for name in sorted(self.beliefs):
                if name in self.dispatched or name in self.confirmed:
                    continue
                s = self._site_of(ctx, name)
                if s is None:
                    continue
                cap = s.get("task_cap")     # None on every shipped site
                # entry 30 (DESIGN §12.9): the selection seam. Knob off =
                # the inline law VERBATIM (every pinned scenario). Knob
                # on = the SAME survey and legality, but the CHOICE
                # goes through policy.py. A "HOLD" is the policy
                # deferring THIS site on its own judgment: the honest
                # `hold:<site>` row, and the loop CONTINUES to the next
                # belief (unlike the shipped no-hand `break` — waiting
                # by policy is not the same fact as having no lawful
                # hand; when no hand IS lawful, _policy_select rows the
                # shipped none_* reason WITHOUT consulting the policy
                # and this break stands — which is what keeps the
                # rule_based arm digest-identical).
                if self.task_policy is not None:
                    r, age = self._policy_select(ctx, t, cap,
                                                 self.ineligible.get(name, ()),
                                                 name)
                    if r == "HOLD":
                        ctx.decide(klass="assignment",
                                   chosen=f"hold:{name}", basis="order",
                                   enabled_by=[self.goal_mid])
                        continue
                else:
                    r, age = self._pick_rover(ctx, t, cap,
                                              self.ineligible.get(name, ()))
                if r is None:
                    why = age              # (None, why) — the picker's honest reason
                    key = f"{why}:{name}"
                    if ((cap is not None or self.stale_task_ok_s is not None)
                            and key not in self._wait_logged):
                        self._wait_logged.add(key)
                        ctx.decide(klass="assignment", chosen=key,
                                   basis="order", enabled_by=[self.goal_mid])
                        # the wait IS a rule outcome: note who I looked
                        # at and why none of them could be pointed (the
                        # grade/banned/cap facts rode the pick above).
                        ctx.note("assignment", "uav._pick_rover",
                                 chosen=key, site=name, cap=cap,
                                 considered=self._pick_facts,
                                 why=why)
                        # the task WAITS. comms are fine, authority is
                        # fine — no candidate in reach DECLARES the cap,
                        # or the ones that do have already REJECTED it
                        # (the banned set), or the fixes I hold are all
                        # too old to act on (none_fix), or I have never
                        # met anyone (none_heard). inventing a fallback
                        # hand would be fiction, not degradation.
                        # (s1/s2: cap None AND knob unset — the row is
                        # structurally unreachable, those waits stay
                        # silent exactly as shipped.)
                    break
                self.dispatched[name] = r
                p = {"site": name, "goal": self.goal,
                     "pos": [round(v, 2) for v in s["pos"]],
                     "work_ok": (name == self.target_site
                                 and ctx.holds(self.name,
                                               "work_action", t)),
                     "stamped_s": round(t, 4)}
                if cap is not None:
                    p["cap"] = cap         # rides the comms ledger —
                                           # cap-free scenarios never see it
                if age is not None:
                    p["stale_s"] = age     # s4: knowingly tasking an
                                           # OUTDATED fix — the age rides
                                           # the air; never on s1/s2
                mid = ctx.send(r, "TASK", p, t)
                self.delegate[mid] = {"site": name, "rover": r,
                                      "t_sent": t, "tries": 0, "p": p}
                # s4: tracked with OR without a cap. A cap-free rover
                # idle at arrival stays silent (the shipped comply
                # needs no handshake); one mid-joule answers "busy"
                # (agent.py) and THIS same ANSWER branch bans it and
                # retries — one tracking law, not a competing one.
                # A lingering entry costs memory, nothing else.
                chosen = f"task:{r}:{name}" + (":stale" if age is not None
                                               else "")
                ctx.decide(klass="assignment", chosen=chosen,
                           basis="order", enabled_by=[self.goal_mid])
                # entry 14: the pick that WON, beside every candidate
                # the rule saw — the full "why rover_b not rover_a"
                # answer rides this one row plus the comms ledger.
                ctx.note("assignment", "uav._pick_rover", chosen=chosen,
                         site=name, cap=cap,
                         grade=("outdated_ok" if age is not None
                                else "current"),
                         stale_s=age, chosen_dist_m=round(
                             ((self.pos[0] - self.fix[r]["pos"][0]) ** 2
                              + (self.pos[1] - self.fix[r]["pos"][1]) ** 2
                              ) ** 0.5, 2),
                         considered=self._pick_facts)

        # ---- with a goal in hand the UAV stares at the believed site
        chase = None
        if self.goal_mid is not None:
            for name in sorted(self.beliefs):
                if name not in self.confirmed:
                    chase = name
                    break
        if chase is not None:
            s = self._site_of(ctx, chase)
            self.action = {"tgt": (s["pos"][0], s["pos"][1], self.pos[2])
                           if s else None}
        else:
            self.action = {"tgt": None}

        # ---- the same 40 s law, from the air
        for s in ctx.sites:
            name = s["name"]
            if name in self.confirmed:
                continue
            # entry 26: the dwell lock reads the SAME eye as the saw
            # loop — with isaac eyes the 40 s law is credited on
            # delivered pixel verdicts, not on the sim's LOS algebra
            # (both call sites move together, or the eye would see
            # what its own dwell cannot prove).
            locked = keeps_eye_on(self.action, s["pos"]) and \
                self._sees(ctx, s)
            credited = self.dwell.credit(name, t, locked)
            if locked and credited >= self.lock_secs - 1e-9:
                self.confirmed.add(name)
                ctx.decide(klass="local_distinction",
                           chosen=f"confirmed:{name}", basis="own",
                           enabled_by=None)
                ctx.send(self.up_to, "REPORT",
                         {"note": "confirm", "site": name,
                          "pos": [round(v, 2) for v in self.pos],
                          "lock_secs": round(credited, 2),
                          "stamped_s": round(t, 4)}, t)


AGENT_KINDS["uav"] = UAV


def time_to_first_command(ro):
    """s4's metric (requirement 7), read OUT OF THE LEDGERS ONLY — a
    pure function over a finished rollout, so any arm/scoreboard can
    pull it without a live agent. Per site the UAV came to believe:

      contact_s  first time the site reached me: my own saw row, or a
                 rover REPORT(contact) DELIVERED to me, or the ORDER
                 that NAMED it (tier-1 knowledge is a discovery too —
                 s2's whole story).
      command_s  first task:<rover>:<site>[:stale] decision I issued.
      ttf_s      command - contact (None when no command exists).
      wait       the honest no-command outcomes rowed for that site
                 (none_heard / none_fix / none_eligible) — a site that
                 could never be commanded is REPORTED, not hidden.
      fix_age_s  the OUTDATED-fix age I knowingly tasked against, if any.
    """
    sites: dict = {}

    def touch(name, key, t):
        s = sites.setdefault(name, {})
        prev = s.get(key)
        if prev is None or t < prev:
            s[key] = t

    for d in ro.decisions:
        if d["agent"] != "uav":
            continue
        ch = d["chosen"]
        if d["klass"] == "local_distinction" and ch.startswith("saw:"):
            touch(ch[4:], "contact_s", d["t"])
        elif d["klass"] == "assignment" and ch.startswith("task:"):
            touch(ch.split(":")[2], "command_s", d["t"])
        elif (d["klass"] == "assignment"
                and ch.split(":")[0] in ("none_heard", "none_fix",
                                         "none_eligible")):
            why, name = ch.split(":", 1)
            touch(name, "wait_s", d["t"])
            sites[name].setdefault("wait", why)
    for e in ro.net.ledger:
        if e["ev"] == "deliver":
            p = e.get("payload") or {}
            if (e["kind"] == "REPORT" and e["to"] == "uav"
                    and p.get("note") == "contact" and p.get("site")):
                touch(p["site"], "contact_s", e["t_delivered"])
            elif (e["kind"] == "ORDER" and e["to"] == "uav"
                    and p.get("target_site")):
                touch(p["target_site"], "contact_s", e["t_delivered"])
        elif (e["ev"] == "send" and e["kind"] == "TASK" and e["frm"] == "uav"
                and (e.get("payload") or {}).get("stale_s") is not None):
            touch(e["payload"]["site"], "stale_s", e["payload"]["stale_s"])
    out = []
    for name in sorted(sites):
        s = sites[name]
        c, o = s.get("contact_s"), s.get("command_s")
        out.append({"site": name, "contact_s": c, "command_s": o,
                    "ttf_s": round(o - c, 4)
                            if (c is not None and o is not None) else None,
                    "stale": s.get("stale_s"), "wait": s.get("wait")})
    return out


# ------------------------------------------------------------------ gate

CAM_UAV = {"focal_mm": 8.0, "res_x": 1920, "apw_mm": 20.955,
           "min_px": 2.0, "marker_size_m": 1.2}
CAM_ROVER = {"focal_mm": 8.0, "res_x": 960, "apw_mm": 20.955,
             "min_px": 2.0, "marker_size_m": 1.2}


def _mini_s1(mission_s=120.0) -> dict:
    """c2 (radio-only) - uav (the middle man) - rover_a (found by HELLO,
    tasked, confirms) + rover_b (hello_s 0: NEVER heard -> untaskable).
    geometry: uav start (-200,150,80) is in c2's net from t=0 (213 m);
    rover_a at (10,-40) is out of the uav's 250 m radio until the uav
    flies toward the site — the first contact REPORT queues and rides
    the link up (store-and-forward does the bridging, the UAV does the
    multihop). rover_a resolves the site (10 m) at t=1 and, at rung 2,
    starts its own dwell BEFORE the TASK ever lands — leeway is real."""
    return {"mission_s": mission_s, "dt_s": 0.1, "world": {"empty": True},
            "sites": [{"name": "crash_x", "kind": "crash", "pos": [0.0, 0.0]}],
            "faults": [],
            "fleet": {
                "c2": {"kind": "c2", "start": [-400.0, 150.0], "z_m": 5.0,
                       "tempo_s": 10, "goal": "locate_and_confirm_crash",
                       "uplink": {"to": "uav"},
                       "radio": {"r_m": 1500, "bitrate_bps": 4800,
                                 "latency_s": 0.5, "hello_s": 0}},
                "uav": {"kind": "uav", "start": [-200.0, 150.0], "z_m": 80.0,
                        "tempo_s": 2, "speed_m_s": 15.0, "move_mode": "hover",
                        "camera": dict(CAM_UAV), "up_to": "c2",
                        "battery_wh": 500,
                        "draw_w": {"idle": 20, "hover": 140,
                                   "tx_wh_per_msg": 0.05},
                        "radio": {"r_m": 450, "hello_s": 10}},
                "rover_a": {"kind": "rover", "start": [10.0, -40.0], "z_m": 2.0,
                            "tempo_s": 1, "speed_m_s": 2.5, "roe": 2,
                            "camera": dict(CAM_ROVER), "up": "uav",
                            "battery_wh": 600,
                            "draw_w": {"idle": 15, "drive": 120,
                                       "tx_wh_per_msg": 0.02},
                            "radio": {"r_m": 250, "hello_s": 5}},
                "rover_b": {"kind": "rover", "start": [-180.0, 120.0],
                            "z_m": 2.0, "tempo_s": 1, "speed_m_s": 2.5,
                            "roe": 0, "camera": dict(CAM_ROVER), "up": "uav",
                            "battery_wh": 600,
                            "draw_w": {"idle": 15, "drive": 120,
                                       "tx_wh_per_msg": 0.02},
                            "radio": {"r_m": 250, "hello_s": 0}},
            }}


def _wreck(mission_s=220.0) -> dict:
    """mini-s2 for the middle man: a PLANTED wreck slab BURIES the
    marker (10 m footprint, z 0..3, marker center inside the solid) —
    every ray leaving the marker starts inside the slab, so no ground
    oblique slips under a floating lid and no aerial angle clears it.
    Neither the UAV nor rover_b ever has a pixel, yet the ORDER names
    crash_w (target_site) and the whole chain must ride the radio
    anyway. rover_b starts in the uav's HELLO ring, drives 152 m
    BLIND, parks ON the marker, pushes the slab out (lane 12 m),
    then sees, dwells, confirms; c2 accepts over the air."""
    slab = [[-10.0, -10.0, 0.0], [10.0, 10.0, 3.0]]
    return {"mission_s": mission_s, "dt_s": 0.1,
            "world": {"empty": True, "boxes": [slab]},
            "sites": [{"name": "crash_w", "kind": "crash", "pos": [0.0, 0.0]}],
            "faults": [],
            "fleet": {
                "c2": {"kind": "c2", "start": [-400.0, 150.0], "z_m": 5.0,
                       "tempo_s": 10, "goal": "locate_and_confirm_crash",
                       "target_site": "crash_w", "uplink": {"to": "uav"},
                       "radio": {"r_m": 1500, "bitrate_bps": 4800,
                                 "latency_s": 0.5, "hello_s": 0}},
                "uav": {"kind": "uav", "start": [-200.0, 150.0], "z_m": 80.0,
                        "tempo_s": 2, "speed_m_s": 15.0, "move_mode": "hover",
                        "camera": dict(CAM_UAV), "up_to": "c2",
                        "battery_wh": 500,
                        "draw_w": {"idle": 20, "hover": 140,
                                   "tx_wh_per_msg": 0.05},
                        "radio": {"r_m": 450, "hello_s": 10}},
                "rover_b": {"kind": "rover", "start": [-60.0, 140.0],
                            "z_m": 2.0, "tempo_s": 1, "speed_m_s": 2.5,
                            "roe": 2, "camera": dict(CAM_ROVER), "up": "uav",
                            "battery_wh": 600,
                            "draw_w": {"idle": 15, "drive": 120,
                                       "push_debris": 7200,
                                       "tx_wh_per_msg": 0.02},
                            "radio": {"r_m": 250, "hello_s": 5},
                            "work_action": {"kind": "push_debris",
                                            "secs": 40.0, "lane_r_m": 12.0}},
            }}


def _ask_twin(mission_s=120.0) -> dict:
    """the OTHER half of step 2: not who points the shovel, but who
    APPROVES an untasked rover's initiative. rover_a sits on roe 1
    (the ASK rung): it resolves crash_x from 41 m at t=1 and QUERYs
    up. under control the UAV answers locally (and dispatches); under
    policy: centralized the UAV holds no assignment leg — it FORWARDS
    the ask (multihop law, q_mid preserved for the rover's own ANSWER
    cite law, asker named for C2's fresh-fix law) and C2 answers from
    HELLO fixes it received itself. c2 tempo 1 so the ORDER — the
    goal every yes must cite — is in hand before the first ask is
    judged. rover_a's radio lifts to r_m 1500 for the SAME link-law
    dependency c2._wrecktwin documents: no rover->C2 HELLO path means
    no lawful fix, and the honest centralized answer is silence.
    NO target_site on this stage: nobody is ordered to work, so c2
    rule 4 stays home — this stage is about approval, not tasking."""
    return {"mission_s": mission_s, "dt_s": 0.1,
            "world": {"empty": True},
            "sites": [{"name": "crash_x", "kind": "crash",
                       "pos": [0.0, 0.0]}],
            "faults": [],
            "fleet": {
                "c2": {"kind": "c2", "start": [-400.0, 150.0], "z_m": 5.0,
                       "tempo_s": 1, "goal": "locate_and_confirm_crash",
                       "uplink": {"to": "uav"},
                       "radio": {"r_m": 1500, "bitrate_bps": 4800,
                                 "latency_s": 0.5, "hello_s": 0}},
                "uav": {"kind": "uav", "start": [-100.0, 80.0], "z_m": 80.0,
                        "tempo_s": 2, "speed_m_s": 15.0, "move_mode": "hover",
                        "camera": dict(CAM_UAV), "up_to": "c2",
                        "battery_wh": 500,
                        "draw_w": {"idle": 20, "hover": 140,
                                   "tx_wh_per_msg": 0.05},
                        "radio": {"r_m": 450, "hello_s": 10}},
                "rover_a": {"kind": "rover", "start": [10.0, -40.0],
                            "z_m": 2.0, "tempo_s": 1, "speed_m_s": 2.5,
                            "roe": 1, "camera": dict(CAM_ROVER), "up": "uav",
                            "battery_wh": 600,
                            "draw_w": {"idle": 15, "drive": 120,
                                       "tx_wh_per_msg": 0.02},
                            "radio": {"r_m": 1500, "hello_s": 1}},
            }}


def _deleg_wreck(mission_s=220.0, declare_a=False) -> dict:
    """_wreck PLUS a second rover and a capability-tagged site (step 3):
    crash_w now carries task_cap push_debris — the eye that spots (or
    is ORDERED to) a job it cannot do must ask a hand DECLARED for it.
    rover_a starts NEARER the hovering UAV (54 m vs 140 m): shipped
    nearest-first would task rover_a, cap-aware pick must skip it.
    declare_a=False: rover_a declares NOTHING (plain wheels) — skipped
    at SELECTION, rover_b tasked on the first try. declare_a=True:
    rover_a DECLARES push_debris in its raw work block but has no lane
    ARMED (no work_action) — selection filters DECLARED caps (armedness
    is the executor's availability fact, invisible to the requester),
    so rover_a gets the TASK and REJECTS it honestly ("unarmed"); the
    UAV's retry law (banned set) moves the TASK to rover_b.
    NOTE these gate stages hand the dict straight to Rollout, past
    run_mission's loader, so the raw work block feeds the registry
    without arm logic; rover_a never pushes and needs no push draw."""
    base = _wreck(mission_s)
    base["sites"][0]["task_cap"] = "push_debris"
    ra = {"kind": "rover", "start": [-150.0, 130.0], "z_m": 2.0,
          "tempo_s": 1, "speed_m_s": 2.5, "roe": 2,
          "camera": dict(CAM_ROVER), "up": "uav", "battery_wh": 600,
          "draw_w": {"idle": 15, "drive": 120, "tx_wh_per_msg": 0.02},
          "radio": {"r_m": 250, "hello_s": 5}}
    if declare_a:
        ra["work"] = {"push_debris": {"secs": 40.0, "wh": 80.0}}
    base["fleet"]["rover_a"] = ra
    return base


def _s4_twin(mission_s=300.0, hello_s=40.0, stale_task_ok_s=60.0,
             roe_a=0, cap="survey", survey_a=True, cut_c2_uav=110.0,
             cut_a=None) -> dict:
    """s4's gate stage (DESIGN §12.5 step 4). The _deleg_wreck BACKDROP
    UNTOUCHED (planted wreck slab, crash_w task_cap push_debris, the
    armed shovel rover_b, c2's ORDER naming target_site) PLUS crash_y:
    an OPEN discovery OUTSIDE the ordered area at (-190, 593) — 450.4 m
    from the UAV's HOME, OUTSIDE the air eye's measured 439.8 m resolve
    (the s2/s1 pinhole law): while the UAV holds its post-ORDER hover
    over crash_w crash_y is 622 m off the lens, so the discovery lands
    on the UAV FIRST as RADIO TRAFFIC from a rover that does resolve
    it. rover_a spawns at (-190, 380), 213.0 m from the marker — INSIDE
    the rover eye's 219.9 m resolve — and holds roe 0: its eye+REPORT
    law runs regardless (contact REPORT rides to the UAV at t~1.4) but
    it does NOT self-task. Requirement 3: the discovery must EARN a
    tasking decision, not initiative.

    WHO responds stays a capability question: crash_y carries cap
    "survey", so rover_b (nearer the UAV's fix positions, fresh 5 s
    beacons, capset {push_debris}) is FILTERED at selection — exactly
    one lawful hand, rover_a. WHEN is then pure fix-age. cut_c2_uav
    puts an uplink_cut [c2,uav] over [0, cut): requirement 6's story
    in one fault — the discovery reaches the UAV at t~1.4 but C2
    hears nothing until the cut ends, and the ORDER (the goal that
    licenses tasking) lands at the cut's END, so the UAV's first
    dispatch act is t~112, when rover_a's last beacon (hello_s 40 ->
    t=80) sits ~32 s stale. stale_task_ok_s then decides the law:
    set -> task:rover_a:crash_y:stale with stale_s riding the TASK
    payload (knowingly tasking an OUTDATED fix); unset -> ONE
    none_fix:crash_y row and the task WAITS for the next beacon —
    the two arms measure SCENARIOS.md's honest sub-question directly.
    hello_s=0 -> the only survey hand is NEVER met (rover_b IS met
    and heard, but declares no survey — step 3's stall): one wait row
    (none_eligible), zero crash_y TASKs, the mission completes on the
    backdrop alone (requirement 7's no-command case).
    The BUSY arm (requirement 5, redirect mid-work: cap None,
    survey_a=False, cut_c2_uav=None, cut_a=90) silences rover_a's
    RADIO instead (uplink_cut [uav,rover_a] [0, cut_a): HELLOs are
    ONE-SHOT beacons — every beacon before cut_a is DROPPED, not
    queued — and rover_a's queued contact REPORT only rides the first
    post-cut LINK). The goal lands ~t=10 and the UAV CHASES crash_w
    immediately, so when the discovery finally reaches it (~t=90) the
    pick is nearest-to-UAV: rover_b, 152 m from the hovering UAV —
    mid-joule on crash_w (~74-114). agent.py's busy law answers NO
    exactly once (cap None never handshake-JUDGES; the busy ANSWER is
    the redirect rule), the UAV's SAME ban-and-re-pick moves crash_y
    to rover_a on its first post-cut beacon. The shove rover_b was
    already doing is NOT cancelled — crash_w still lands its one edit.
    cap None + knob unset keeps every s4 wait row structurally
    unreachable on the busy arm (the shipped silent-wait law,
    unchanged) — and on s1/s2 unchanged forever."""
    base = _deleg_wreck(mission_s)
    # 3-D pos ON PURPOSE: the empty planted world's terrain grid is
    # centred on the wreck, so a 2-D pos would ride the ground_at
    # SENTINEL (z ~ 1e6, off-grid) and be unseeable by every eye.
    # 0.6 m is the same marker ride the rollout gives a real-map
    # marker (rollout line: ground + 0.6).
    site = {"name": "crash_y", "kind": "crash", "pos": [-190.0, 593.0, 0.6]}
    if cap is not None:
        site["task_cap"] = cap
    base["sites"].append(site)
    ra = base["fleet"]["rover_a"]
    ra["start"] = [-190.0, 380.0]
    ra["roe"] = roe_a
    ra["radio"] = {"r_m": 1500.0, "hello_s": float(hello_s)}  # ring LIFT,
    # the documented _ask_twin/_wrecktwin dependency: the UAV CHASES
    # beliefs, so right after its first ORDER it hovers over crash_w
    # ~433 m from this rover — under the shipped 250 m ring the
    # min-radius law never lets a link REFORM after that, and the arms
    # would measure radio REACH, not the decision law. What caps the
    # pairs after the lift is the UAV's OWN 450 m ring — and it stays
    # meaningful: rover_a spawning at 243 m (home) or 433 m (over the
    # wreck) is inside it, but once the tasked rover DRIVES north
    # toward crash_y it walks OUT of the ring (~y 401, measured
    # link_down ~t=103 arm D), and its confirm REPORT then rides the
    # first link the UAV's own chase re-forms (measured ~162 arm D) —
    # honest comms physics, not missing law.
    if survey_a:
        ra["work"] = {"survey": {"secs": 40.0, "wh": 40.0}}   # DECLARED,
        # never armed (no work_action): survey is a hand to SELECT, never
        # a job to execute — confirming crash_y needs driving + eyes only.
    if stale_task_ok_s is not None:
        base["fleet"]["uav"]["stale_task_ok_s"] = float(stale_task_ok_s)
    if cut_c2_uav is not None:
        base["faults"].append({"kind": "uplink_cut", "pair": ["c2", "uav"],
                               "at_s": 0.0, "until_s": float(cut_c2_uav)})
    if cut_a is not None:
        base["faults"].append({"kind": "uplink_cut",
                               "pair": ["uav", "rover_a"],
                               "at_s": 0.0, "until_s": float(cut_a)})
    return base


def _check() -> bool:
    from world import World
    ok = True

    def say(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  {'ok ' if cond else 'FAIL'} {what}")

    ro = Rollout(_mini_s1()).run()
    led = ro.net.ledger
    d_by = lambda a: [d for d in ro.decisions if d["agent"] == a]

    # 1) the authority chain is citable end to end, and lawful
    say(ro.audit_decisions() == [],
        "mini-s1: audit clean — every citation (order->task, report->relay, "
        "task->comply, relay->accept) had LANDED before it was cited")
    acc = [d for d in d_by("uav") if d["chosen"].startswith("accept_order")]
    tas = [d for d in d_by("uav") if d["chosen"].startswith("task:")]
    cmp = [d for d in d_by("rover_a") if d["chosen"].startswith("comply:")]
    say(acc and acc[0]["basis"] == "order" and acc[0]["enabled_by"],
        "UAV took the mission only by citing the ORDER (basis order)")
    say(tas and tas[0]["basis"] == "order"
        and tas[0]["enabled_by"] == acc[0]["enabled_by"],
        "the TASK cites the ORDER it implements — dispatch is the order's "
        "authority travelling down, not the UAV's own judgment")
    say(cmp and tas and cmp[0]["enabled_by"] and
        cmp[0]["enabled_by"][0] in {e["mid"] for e in led
                                    if e["ev"] == "deliver" and e["kind"] == "TASK"},
        "rover_a's comply cites the delivered TASK")

    # 2) the discovery law: task requires a HELLO-fix
    hel = [e for e in led if e["ev"] == "deliver" and e["kind"] == "HELLO"
           and e["to"] == "uav" and e["frm"] == "rover_a"]
    tasks_a = [e for e in led if e["ev"] == "send" and e["kind"] == "TASK"
               and e["frm"] == "uav" and e["to"] == "rover_a"]
    say(hel and tasks_a and tasks_a[0]["t_sent"] >= hel[0]["t_sent"],
        "no TASK to rover_a before its first HELLO reached the UAV "
        "(range-R discovery: found it, THEN task it)")
    say(not [e for e in led if e["ev"] == "send" and e["kind"] == "TASK"
             and e["to"] == "rover_b"],
        "rover_b (hello_s 0, never heard) was NEVER tasked — fix None means "
        "you cannot lawfully task this robot")
    say(tas and not [e for e in led if e["ev"] == "send" and e["kind"] == "TASK"
                     and e["t_sent"] < acc[0]["t"] - 1e-9],
        "no dispatch before the ORDER: intent precedes tasking (goal_mid gate)")

    # 3) the relay law: comms bridged the gap, the UAV did the multihop
    fwd = [d for d in d_by("uav") if d["chosen"].startswith("forward:")]
    rcv_reports = [e for e in led if e["ev"] == "deliver" and e["frm"] == "rover_a"
                   and e["kind"] == "REPORT"]
    say(rcv_reports and rcv_reports[0]["t_delivered"] > rcv_reports[0]["t_sent"] + 0.1,
        "rover_a's first REPORT queued (no link) and RODE the link up — "
        "store-and-forward, not teleportation")
    say(fwd and all(d["basis"] == "standing" and d["enabled_by"] for d in fwd),
        "every forward is a standing-orders relay citing the msg it carries")
    fwd_rows = [e for e in led if e["ev"] == "send" and e["frm"] == "uav"
                and e["kind"] == "REPORT" and "relays" in (e.get("payload") or {})]
    say(any(e["to"] == "c2" for e in fwd_rows),
        "the relayed REPORT reached C2 — multihop is AGENT work (comms "
        "store-and-forward alone could never rover->c2: no such link exists)")

    # 4) C2's knowledge came ONLY over the radio, stamped at SEND time
    c2ag = ro.agents["c2"]
    say(c2ag.belief.get("crash_x", {}).get("seen_s") == 1.0,
        "C2's belief is stamped at the rover's SEND time (t=1), not at "
        "delivery and not at arrival-hop — the C2 law, hop by hop")
    accepts = [d for d in d_by("c2") if d["klass"] == "confirm_accept"]
    say(len(accepts) == 1 and accepts[0]["basis"] == "own",
        "exactly one CONFIRM accepted by C2 (first to arrive wins; the "
        "UAV's later aerial confirm updates belief but cannot re-accept)")
    c2_confirms_in = [e for e in led if e["ev"] == "deliver" and e["to"] == "c2"
                      and e["kind"] == "REPORT"
                      and (e.get("payload") or {}).get("note") == "confirm"]
    say(c2_confirms_in,
        "the confirm C2 acted on ARRIVED as radio traffic — C2 has no eyes")

    # 5) the aerial dwell: same law, from 80 m up
    ucon = [d for d in d_by("uav") if d["chosen"].startswith("confirmed:")]
    say(ucon and ucon[0]["klass"] == "local_distinction"
        and ucon[0]["basis"] == "own",
        "the UAV CONFIRMED on its own pixels (its eye, tier-agnostic law)")
    usaw = [d for d in d_by("uav") if d["chosen"].startswith("saw:")]
    say(usaw and usaw[0]["t"] == 2.0,
        "the fleet eye saw it at t=2 (res_x 1920 resolves ~440 m — the "
        "rovers' 960 px could not from out there)")
    w = World.empty()
    posn = {round(r["t"], 4): (r["x"], r["y"], r["z"])
            for r in ro.positions if r["name"] == "uav"}
    tc = ucon[0]["t"]
    say(all(site_visible(w, CAM_UAV, p, (0.0, 0.0, 0.6))
            for tt, p in posn.items() if tc - 40.0 <= tt <= tc + 1e-9),
        "the AERIAL CONFIRM is backed by 40 s of geometric lock too "
        "(hover point over the marker keeps the camera legally on it)")

    # 6) and the religion holds with the whole hierarchy alive
    say(Rollout(_mini_s1()).run().digest() == ro.digest(),
        "mini-s1 double-run byte-identical (DETERMINISM)")

    # 7) the s2 middle man: the ORDER names a site NO camera in this
    #    fleet can ever resolve (planted wreck slab over the marker).
    #    dispatch, work authority and the confirm must all ride the
    #    radio — the hierarchy works on knowledge it cannot see.
    r7 = Rollout(_wreck())
    bpre, vpre = r7.world.aerial_blind((0.0, 0.0, 0.6), CAM_UAV, grid_m=20.0)
    say(bpre,
        "the planted PRE-edit world is aerial-blind by the very law the "
        "loader uses to pick real s2 sites (world.aerial_blind; clear "
        f"angle if any: {vpre})")
    w2 = r7.run()
    wl = w2.net.ledger
    d7 = lambda a: [d for d in w2.decisions if d["agent"] == a]
    t_ed = w2.world_edits[0]["t"] if w2.world_edits else None
    say(t_ed is not None
        and not [d for d in w2.decisions
                 if d["chosen"].startswith(("saw:", "confirmed:"))
                 and d["t"] < t_ed - 1e-9],
        "the wreck law is ABSOLUTE pre-push: neither the fleet eye nor the "
        "shovel has a single pixel (saw or confirm) before the world edit")
    o7 = [e for e in wl if e["ev"] == "deliver" and e["kind"] == "ORDER"
          and e["to"] == "uav"]
    tas7 = [d for d in d7("uav") if d["chosen"].startswith("task:")]
    say(o7 and tas7 and tas7[0]["enabled_by"] == [o7[0]["mid"]],
        "dispatch happened with ZERO sights: the belief was SEEDED by the "
        "ORDER (tier-1 knowledge), and the task row cites the ORDER's mid")
    tw = [e for e in wl if e["ev"] == "deliver" and e["kind"] == "TASK"
          and e["to"] == "rover_b"]
    say(tw and (tw[0].get("payload") or {}).get("work_ok") is True,
        "the delivered TASK carries work_ok True ONLY because the ORDER "
        "named target_site=crash_w — the middle man relays tier-1 work "
        "permission, it never invents it")
    say([d for d in d7("rover_b") if d["chosen"].startswith("work_start:")]
        and len(w2.world_edits) == 1
        and w2.world_edits[0]["kind"] == "push_debris"
        and len(w2.world.lo) == 0,
        "rover_b drove blind, parked, and pushed the slab out: ONE "
        "ledgered world edit, live world now clear of the planted box")
    saws = [d for d in w2.decisions if d["chosen"].startswith("saw:")]
    say(saws and all(d["t"] == t_ed for d in saws)
        and {d["agent"] for d in saws} == {"rover_b", "uav"},
        "the shove opened BOTH eyes at exactly t_edit: rover AND hovering "
        "UAV resolve crash_w at the same instant — belief lands when the "
        "GEOMETRY changes, not when somebody announces it")
    cons = [d for d in w2.decisions if d["chosen"].startswith("confirmed:")]
    say(len(cons) == 2 and all(d["t"] == t_ed + 40.0 for d in cons)
        and {d["agent"] for d in cons} == {"rover_b", "uav"},
        "exactly 40 s after the edit BOTH tiers confirm — the dwell law is "
        "tier-agnostic in both directions: the wreck killed the aerial eye, "
        "the cleared wreck hands it back")
    acc7 = [d for d in d7("c2") if d["klass"] == "confirm_accept"]
    conf_c2 = [e for e in wl if e["ev"] == "deliver" and e["to"] == "c2"
               and (e.get("payload") or {}).get("note") == "confirm"]
    say(len(conf_c2) == 2 and len(acc7) == 1 and acc7[0]["enabled_by"]
        and acc7[0]["enabled_by"][0] == conf_c2[0]["mid"]
        and conf_c2[0]["t_delivered"]
        <= min(e["t_delivered"] for e in conf_c2) + 1e-9,
        "TWO confirms race to c2 over the air (the relayed rover report "
        "loses its extra hop); c2 accepts the FIRST to land and latches — "
        "the later one never re-opens the decision")
    say(w2.agents["c2"].goal_met and w2.audit_decisions() == [],
        "mini-s2: goal_met on radio evidence alone — two 40 s locks opened "
        "by ONE ledgered push — audit clean end to end")
    say(Rollout(_wreck()).run().digest() == w2.digest(),
        "mini-s2 double-run byte-identical (planted world rebuilt from the "
        "scenario JSON alone)")

    # 8) authority over INITIATIVE (DESIGN §12.5 step 2, 2026-11-20):
    # one builder, two arms — the map is the only difference, and the
    # decision AUTHORS move with it.
    at = _ask_twin()
    zc = {"authority_policy": "centralized", "authority": dict(_auth.CENTRALIZED)}
    zen7 = Rollout(at | zc).run()
    ctl7 = Rollout(at).run()
    say(not [e for e in zen7.net.ledger if e["ev"] == "send"
             and e["kind"] == "TASK"]
        and not [d for d in zen7.decisions if d["agent"] == "uav"
                 and d["chosen"].startswith("task:")]
        and [d for d in zen7.decisions if d["agent"] == "uav"
             and d["chosen"].startswith("forward:QUERY")]
        and [d for d in zen7.decisions if d["agent"] == "uav"
             and d["chosen"].startswith("forward:ANSWER")],
        "policy: centralized turns the middleman OFF as ANSWERER: the "
        "UAV forwards the rover's QUERY and C2's ANSWER down (both legs "
        "ledgered decisions of its own) and issues no TASK here")
    qd7 = next((e for e in zen7.net.ledger if e["ev"] == "deliver"
                and e["kind"] == "QUERY" and e["to"] == "c2"), None)
    za7 = [d for d in zen7.decisions if d["agent"] == "c2"
           and d["chosen"].startswith("answer_yes")]
    say(za7 and qd7 is not None and za7[0]["klass"] == "assignment"
        and za7[0]["enabled_by"] == [qd7["mid"]]
        and (qd7.get("payload") or {}).get("asker") == "rover_a",
        "C2's YES cites the QUERY DELIVERED TO C2, and that row carries "
        "asker rover_a: the top tier answered the ROVER's question routed "
        "through the middleman — not its own question, not its own eyes")
    gr7 = [d for d in zen7.decisions if d["agent"] == "rover_a"
           and d["chosen"].endswith(":granted")]
    ad7 = [e for e in zen7.net.ledger if e["ev"] == "deliver"
           and e["kind"] == "ANSWER" and e["to"] == "rover_a"]
    c2a = [e for e in zen7.net.ledger if e["ev"] == "send"
           and e["kind"] == "ANSWER" and e["frm"] == "c2"]
    rq7 = next((e for e in zen7.net.ledger if e["ev"] == "send"
                and e["kind"] == "QUERY" and e["frm"] == "rover_a"), None)
    say(gr7 and ad7 and c2a and rq7 is not None
        and gr7[0]["enabled_by"] == [ad7[0]["mid"]]
        and ad7[0]["frm"] == "uav"
        and (ad7[0].get("payload") or {}).get("relays") == c2a[0]["mid"]
        and (ad7[0].get("payload") or {}).get("q_mid") == rq7["mid"],
        "the rover is granted on an ANSWER DELIVERED BY THE UAV whose "
        "relays cite C2's ANSWER and whose q_mid still matches the "
        "rover's original QUERY — the ANSWER's AUTHOR moved, the rover's "
        "cite law did not")
    ct7 = [e for e in ctl7.net.ledger if e["ev"] == "send"
           and e["kind"] == "TASK"]
    say(ct7 and all(e["frm"] == "uav" for e in ct7)
        and not [d for d in ctl7.decisions if d["agent"] == "c2"
                 and d["klass"] == "assignment"]
        and not [d for d in ctl7.decisions if d["agent"] == "uav"
                 and d["chosen"].startswith(("forward:QUERY",
                                             "forward:ANSWER"))]
        and not [d for d in ctl7.decisions if d["agent"] == "rover_a"
                 and d["chosen"].endswith(":granted")]
        and [d for d in ctl7.decisions if d["agent"] == "rover_a"
             and d["chosen"].startswith("comply:")]
        and zen7.agents["c2"].goal_met and ctl7.agents["c2"].goal_met
        and zen7.digest() != ctl7.digest()
        and Rollout(at | zc).run().digest() == zen7.digest(),
        "the control twin is UNCHANGED: the UAV answers and dispatches "
        "locally (the rover OBEYS a TASK where centralized it was "
        "GRANTED), C2 holds zero assignment rows — yet BOTH arms finish "
        "the mission; the arms' digests DIFFER and the arm is "
        "byte-reproducible")

    # 9) CAPABILITY-AWARE TASKING (DESIGN §12.5 step 3, 2026-11-20):
    # one extra rover + one task_cap on the site; the ONLY difference
    # between the two arms below is what the NEARER rover declares.
    da = Rollout(_deleg_wreck()).run()          # rover_a: no declarations
    dl = Rollout(_deleg_wreck(declare_a=True)).run()  # declares, unarmed
    tsend = lambda r: [e for e in r.net.ledger if e["ev"] == "send"
                       and e["kind"] == "TASK" and e["frm"] == "uav"]
    d9 = lambda r, a: [d for d in r.decisions if d["agent"] == a]
    say([e for e in da.net.ledger if e["ev"] == "deliver"
         and e["kind"] == "HELLO" and e["frm"] == "rover_a"]
        and tsend(da) and tsend(da)[0]["to"] == "rover_b"
        and (tsend(da)[0].get("payload") or {}).get("cap") == "push_debris"
        and not [e for e in tsend(da) if e["to"] == "rover_a"],
        "cap-aware selection: rover_a HELLOed (a lawful fix — nearer the "
        "hovering UAV, 54 m vs 140 m, so shipped nearest-first WOULD have "
        "tasked it) but declares no hands, so the first TASK with "
        "cap push_debris goes to rover_b and rover_a is never tasked — "
        "selection is capability-aware, not just nearest (requirement 5)")
    ab9 = [d for d in d9(da, "rover_b")
           if d["chosen"].startswith("accept_task:")]
    tw9 = [e for e in da.net.ledger if e["ev"] == "deliver"
           and e["kind"] == "TASK" and e["to"] == "rover_b"]
    ans9 = [e for e in da.net.ledger if e["ev"] == "send"
            and e["kind"] == "ANSWER" and e["frm"] == "rover_b"]
    ta9 = [d for d in d9(da, "uav") if d["chosen"].startswith("task_accepted:")]
    say(ab9 and tw9 and ab9[0]["enabled_by"] == [tw9[0]["mid"]]
        and ab9[0]["chosen"] == "accept_task:push_debris:crash_w"
        and ans9 and (ans9[0].get("payload") or {}).get("q_mid") == tw9[0]["mid"]
        and (ans9[0].get("payload") or {}).get("yes") is True
        and ta9 and ta9[0]["enabled_by"]
        and ta9[0]["enabled_by"][0] in {e["mid"] for e in da.net.ledger
                                        if e["ev"] == "deliver"
                                        and e["kind"] == "ANSWER"
                                        and e["to"] == "uav"},
        "the handshake is fully ledgered on both sides: rover_b ACCEPTs by "
        "citing the TASK delivered to it, its ANSWER cites that TASK's "
        "mid, and the UAV's task_accepted row cites an ANSWER delivered "
        "to the UAV — accept/reject tracked as COMMS TRAFFIC, not vibes")
    say(da.world_edits and da.agents["c2"].goal_met
        and da.audit_decisions() == []
        and Rollout(_deleg_wreck()).run().digest() == da.digest(),
        "the capped mission still FINISHES (one push, confirm chain, "
        "goal_met, audit clean) and the new mechanism is byte-reproducible")
    tl9 = tsend(dl)
    rej9 = [d for d in d9(dl, "rover_a")
            if d["chosen"].startswith("reject_task:")]
    say(tl9 and tl9[0]["to"] == "rover_a"
        and any(e["to"] == "rover_b" for e in tl9)
        and rej9 and rej9[0]["chosen"]
        == "reject_task:unarmed:push_debris:crash_w",
        "the DECLARED-but-UNARMED nearer rover IS selected (selection "
        "filters declared caps; armedness is invisible to the requester) "
        "and REJECTS honestly: reject_task:unarmed — never a fake accept "
        "that would shove with no lane installed")
    ar9 = [e for e in dl.net.ledger if e["ev"] == "send"
           and e["kind"] == "ANSWER" and e["frm"] == "rover_a"]
    tr9 = [d for d in d9(dl, "uav") if d["chosen"].startswith("task_rejected:")]
    tb9 = [e for e in tl9 if e["to"] == "rover_b"]
    ab9l = [d for d in d9(dl, "rover_b")
            if d["chosen"].startswith("accept_task:")]
    say(ar9 and (ar9[0].get("payload") or {}).get("yes") is False
        and (ar9[0].get("payload") or {}).get("why") == "unarmed"
        and tr9 and tr9[0]["chosen"] == "task_rejected:rover_a:crash_w"
        and tb9 and tb9[0]["t_sent"] > tl9[0]["t_sent"]
        and ab9l and ab9l[0]["chosen"] == "accept_task:push_debris:crash_w"
        and not [d for d in d9(dl, "rover_a")
                 if d["chosen"].startswith(("comply:", "work_start:"))],
        "the retry law is the REQUESTER's and it works: the UAV takes the "
        "NO (ANSWER yes False why unarmed), rows task_rejected, BANS "
        "rover_a for this site, re-tasks the next capable rover — and "
        "rover_a never moves (zero comply/work rows behind its reject)")
    say(dl.world_edits and dl.agents["c2"].goal_met
        and dl.audit_decisions() == []
        and Rollout(_deleg_wreck(declare_a=True)).run().digest()
        == dl.digest(),
        "reject-and-retry does not break the mission: same single push, "
        "goal_met, audit clean, byte-reproducible")

    # 10) DISCOVERY -> DECISION (DESIGN §12.5 step 4 / s4, 2026-11-20):
    # one stage, four ARMS over the _deleg_wreck backdrop plus crash_y.
    # The ONLY differences are knobs: the stale knob, hello_s, cap, and
    # which radio pair holds a cut. Every claim below is MEASURED.
    s4a = Rollout(_s4_twin()).run()                    # knob 60: STALE task
    s4b = Rollout(_s4_twin(stale_task_ok_s=None)).run()  # knob off: WAIT
    s4c = Rollout(_s4_twin(hello_s=0.0)).run()          # hand never met
    s4d = Rollout(_s4_twin(mission_s=240.0, cap=None, survey_a=False,
                           hello_s=5.0, cut_c2_uav=None,
                           cut_a=90.0, stale_task_ok_s=None)).run()  # busy
    ts4 = lambda r, to=None: [
        e for e in r.net.ledger if e["ev"] == "send" and e["kind"] == "TASK"
        and (e.get("payload") or {}).get("site") == "crash_y"
        and (to is None or e["to"] == to)]
    d4 = lambda r, a: [d for d in r.decisions if d["agent"] == a]
    rep_a = [e for e in s4a.net.ledger if e["ev"] == "deliver"
             and e["kind"] == "REPORT" and e["to"] == "uav"
             and (e.get("payload") or {}).get("note") == "contact"
             and (e.get("payload") or {}).get("site") == "crash_y"]
    saw4 = [d for d in d4(s4a, "uav") if d["chosen"] == "saw:crash_y"]
    rel_c2 = [e for e in s4a.net.ledger if e["ev"] == "deliver"
              and e["kind"] == "REPORT" and e["to"] == "c2"
              and (e.get("payload") or {}).get("site") == "crash_y"]
    say(rep_a and saw4 and rel_c2 and rep_a[0]["t"] < 2.0
        and saw4[0]["t"] > ts4(s4a)[0]["t_sent"]
        and min(e["t"] for e in rel_c2) >= 110.0,
        "the discovery is RADIO, not pixels: rover_a's contact REPORT is "
        "DELIVERED to the UAV at t<2 (rover eye 219.9 m resolve vs the "
        "air eye's 439.8 — crash_y is 450.4 m off home), the UAV never "
        "saw crash_y with its OWN lens until long AFTER tasking it, and "
        "c2 heard NOTHING of it until the [c2,uav] cut ended — "
        "requirement 6's story, a discovery at the net edge without C2")
    st = [d for d in d4(s4a, "uav")
          if d["chosen"].startswith("task:rover_a:crash_y")]
    tk = ts4(s4a)[0]
    pay = tk.get("payload") or {}
    acc = [d for d in d4(s4a, "rover_a")
           if d["chosen"] == "accept_task:survey:crash_y"]
    tacc = [d for d in d4(s4a, "uav")
            if d["chosen"] == "task_accepted:rover_a:crash_y"]
    cf = [d for d in d4(s4a, "rover_a") if d["chosen"] == "confirmed:crash_y"]
    say(len(st) == 1 and st[0]["chosen"] == "task:rover_a:crash_y:stale"
        and pay.get("stale_s") == 32.0 and 30.0 < pay["stale_s"] <= 60.0
        and pay.get("cap") == "survey" and pay.get("work_ok") is False
        and acc and acc[0]["enabled_by"] == [tk["mid"]]
        and tacc and len(cf) == 1
        and not [d for d in d4(s4a, "uav")
                 if d["chosen"].startswith("none_")],
        "the STALE-FIX law RUNS: one task:rover_a:crash_y:stale with the "
        "fix age riding the TASK payload (32 s — past the 30 s current "
        "tier, inside the scenario's 60 s knob), work_ok False (a look "
        "ordered, not a joule — a declared survey hand needs no armed "
        "lane to GO), the capped hand ACCEPTs citing that TASK and the "
        "UAV tracks the accept; rover_a then confirms crash_y on its own "
        "pixels — zero wait rows in this arm")
    nf = [d for d in d4(s4b, "uav") if d["chosen"] == "none_fix:crash_y"]
    stb = [d for d in d4(s4b, "uav")
           if d["chosen"].startswith("task:rover_a:crash_y")]
    say(len(nf) == 1 and len(stb) == 1
        and stb[0]["chosen"] == "task:rover_a:crash_y"
        and (ts4(s4b)[0].get("payload") or {}).get("stale_s") is None
        and stb[0]["t"] > nf[0]["t"]
        and [d for d in d4(s4b, "rover_a")
             if d["chosen"] == "confirmed:crash_y"]
        and s4b.agents["c2"].goal_met,
        "knob OFF flips the SAME facts into the other arm: exactly one "
        "none_fix:crash_y row (the fix I hold is older than I will act "
        "on — heard, but insufficient), the task WAITS, and the tasking "
        "that follows is against a FRESH beacon (no stale_s on the TASK) "
        "— the arms differ ONLY in the knob and both finish the mission: "
        "SCENARIOS.md's honest sub-question, measured directly")
    ne = [d for d in d4(s4c, "uav") if d["chosen"] == "none_eligible:crash_y"]
    say(len(ne) == 1 and not ts4(s4c)
        and s4c.agents["c2"].goal_met and len(s4c.world_edits) == 1
        and not [d for d in d4(s4c, "rover_a")
                 if d["chosen"] == "confirmed:crash_y"],
        "never-met hand = no command, recorded honestly: one "
        "none_eligible:crash_y row (rover_a is NEVER beaconing; rover_b "
        "IS heard but declares no survey — step 3's eligibility stall, "
        "not a comms excuse), ZERO crash_y TASKs, crash_y stays "
        "unconfirmed, and the mission still completes on the backdrop — "
        "requirement 7's no-command case")
    rb_tk, ra_tk = ts4(s4d, "rover_b"), ts4(s4d, "rover_a")
    rej = [d for d in d4(s4d, "rover_b")
           if d["chosen"] == "reject_task:busy:none:crash_y"]
    ansd = [e for e in s4d.net.ledger if e["ev"] == "send"
            and e["kind"] == "ANSWER" and e["frm"] == "rover_b"
            and (e.get("payload") or {}).get("why") == "busy"]
    trj = [d for d in d4(s4d, "uav")
           if d["chosen"] == "task_rejected:rover_b:crash_y"]
    w0 = next(d for d in d4(s4d, "rover_b")
              if d["chosen"].startswith("work_start"))
    w1 = next(d for d in d4(s4d, "rover_b")
              if d["chosen"].startswith("work_done"))
    dtask = next(e for e in s4d.net.ledger if e["ev"] == "deliver"
                 and e["kind"] == "TASK" and e["to"] == "rover_b"
                 and (e.get("payload") or {}).get("site") == "crash_y")
    ansu = next(e for e in s4d.net.ledger if e["ev"] == "deliver"
                and e["kind"] == "ANSWER" and e["to"] == "uav"
                and (e.get("payload") or {}).get("why") == "busy")
    say(rb_tk and len(rb_tk) == 1 and len(rej) == 1
        and rb_tk[0]["t_sent"] > w0["t"] and rb_tk[0]["t_sent"] < w1["t"]
        and len(ansd) == 1
        and (ansd[0].get("payload") or {}).get("yes") is False
        and (ansd[0].get("payload") or {}).get("q_mid") == dtask["mid"]
        and trj and trj[0]["enabled_by"] == [ansu["mid"]]
        and ra_tk and ra_tk[0]["t_sent"] >= trj[0]["t"]
        and len([d for d in d4(s4d, "rover_a")
                 if d["chosen"] == "confirmed:crash_y"]) == 1
        and len(s4d.world_edits) == 1 and s4d.agents["c2"].goal_met
        and not [d for d in d4(s4d, "rover_b")
                 if d["chosen"].startswith(("comply:crash_y",
                                            "confirmed:crash_y"))],
        "the BUSY redirect: the queued discovery finally reaches the UAV "
        "at ~90 (HELLOs are one-shot, the REPORT rides the first post-cut "
        "link), the nearest-hand pick lands on rover_b MID-JOULE (its "
        "crash_w push spans the TASK send), the busy law answers NO "
        "EXACTLY ONCE citing the delivered TASK, the UAV rows "
        "task_rejected CITING that delivered busy NO and re-picks onto "
        "rover_a the SAME tick (the reject row carries the ban; the "
        "re-task cites the discovery REPORT, the belief's real basis) — "
        "rover_a confirms crash_y while rover_b's ALREADY-RUNNING "
        "shove still lands its one edit. cap None: the busy ANSWER is the "
        "whole redirect rule, no handshake, no cancelled joule")
    m4 = {x["site"]: x for x in time_to_first_command(s4a)}
    m4b = {x["site"]: x for x in time_to_first_command(s4b)}
    m4c = {x["site"]: x for x in time_to_first_command(s4c)}
    m4d = {x["site"]: x for x in time_to_first_command(s4d)}
    say(m4["crash_y"]["command_s"] == 112.0
        and m4["crash_y"]["stale"] == 32.0
        and m4["crash_y"]["contact_s"] < 2.0
        and m4["crash_y"]["wait"] is None
        and m4b["crash_y"]["command_s"] == 122.0
        and m4b["crash_y"]["wait"] == "none_fix"
        and m4["crash_y"]["ttf_s"] < m4b["crash_y"]["ttf_s"]
        and m4c["crash_y"]["command_s"] is None
        and m4c["crash_y"]["ttf_s"] is None
        and m4c["crash_y"]["wait"] == "none_eligible"
        and 90.0 < m4d["crash_y"]["contact_s"] < 91.0
        and m4d["crash_y"]["command_s"] == 92.0,
        "time_to_first_command reads requirement 7 OUT OF THE LEDGERS "
        "only: contact = first radio delivery of the discovery to the "
        "UAV, command = first task row for that site — the stale arm "
        "commands at 112 (ttf strictly beats the knob-off arm's 122), the "
        "never-met arm reports command None WITH its wait reason, and the "
        "busy arm's contact is the queued REPORT finally delivered at ~90")
    say(len({s4a.digest(), s4b.digest(), s4c.digest(), s4d.digest()}) == 4
        and Rollout(_s4_twin()).run().digest() == s4a.digest()
        and Rollout(_s4_twin(stale_task_ok_s=None)).run().digest()
            == s4b.digest()
        and Rollout(_s4_twin(hello_s=0.0)).run().digest() == s4c.digest()
        and Rollout(_s4_twin(mission_s=240.0, cap=None, survey_a=False,
                             hello_s=5.0, cut_c2_uav=None, cut_a=90.0,
                             stale_task_ok_s=None)).run().digest()
            == s4d.digest()
        and s4a.audit_decisions() == s4b.audit_decisions()
        == s4c.audit_decisions() == s4d.audit_decisions() == [],
        "four arms, four pairwise-DISTINCT digests, each byte-"
        "reproducible, every decision audit clean: the response to a "
        "discovery is a SCENARIO KNOB (stale_task_ok_s / hello_s / which "
        "pair is cut), every arm's outcome differs for a LEDGERED reason, "
        "and none of it is reachable on s1/s2 (no cap, no knob, no such "
        "fault there)")

    # 11) entry 26: THE UAV GROWS ISAAC EYES — the rover's knob law,
    # mirrored: the feed rows are scenario DATA (built isaac-side from
    # rendered frames by isaac/live_seam.py; here hand-built, the same
    # row shape), and with the eye ON the fleet eye and the dwell ask
    # the PIXEL STATE, never the sim's LOS algebra.
    def irow(tcap, verdict, site="crash_x", agent="uav", lat=0.0):
        return {"agent": agent, "t_capture": tcap,
                "t_arrive": round(tcap + lat, 3), "site": site,
                "verdict": verdict, "blob_px": 40 if verdict == "detected"
                else 0, "min_px": 2.0,
                "source_frame": f"isaac/frames/{agent}/f_{tcap:07.2f}.png",
                "frame_sha256": f"sha{agent}{tcap:07.2f}",
                "capture_why": "gate twin"}

    eon = _mini_s1()
    eon["fleet"]["uav"]["isaac_eye"] = True
    eon["fleet"]["uav"]["isaac_feed"] = []          # eye ON, feed OFF
    eb = Rollout(eon).run()
    say(not [d for d in eb.decisions if d["agent"] == "uav"
             and d["chosen"].startswith(("saw:", "confirmed:"))]
        and [d for d in eb.decisions if d["agent"] == "rover_a"
             and d["chosen"].startswith("saw:")]
        and eb.audit_decisions() == [],
        "isaac eye ON + EMPTY feed: the UAV sees NOTHING anywhere — no "
        "saw, no aerial confirm — while rover_a (its eyes still the "
        "geometry law) sees normally: the isaac observation is LOAD-"
        "BEARING for THIS agent only; cameras off means blind, even "
        "where the world is clear")
    efd = _mini_s1()
    efd["fleet"]["uav"]["isaac_eye"] = True
    efd["fleet"]["uav"]["isaac_feed"] = [irow(1.0, "detected")]
    ef = Rollout(efd).run()
    usw = [d for d in ef.decisions if d["agent"] == "uav"
           and d["chosen"].startswith("saw:")]
    usc = [d for d in ef.decisions if d["agent"] == "uav"
           and d["chosen"].startswith("confirmed:")]
    say(usw and usw[0]["t"] == 2.0 and usc
        and usc[0]["t"] == 52.0 == [d for d in ro.decisions
                                    if d["agent"] == "uav"
                                    and d["chosen"].startswith(
                                        "confirmed:")][0]["t"]
        and ef.agents["c2"].goal_met and ef.audit_decisions() == []
        and ef.digest() != eb.digest(),
        "a DETECTED isaac row arriving at t=1.0 lights the UAV's own "
        "saw at its next act (t=2, the tempo grid) and the 40 s dwell "
        "credits from the LOCKED acts — the pixel state holds between "
        "captures, so the confirm lands at the SAME t as the geometry-"
        "eye arm (t=52: approach + 40 s of locked hover, not saw+40): "
        "where the pixels and the law agree, the eye REPRODUCES the "
        "timeline exactly; the digest differs from the blind arm — the "
        "feed is content-REACTIVE")
    efd2 = _wreck()
    efd2["fleet"]["uav"]["isaac_eye"] = True
    t_ed = Rollout(_wreck()).run().world_edits[0]["t"]
    efd2["fleet"]["uav"]["isaac_feed"] = [
        {"agent": "uav", "t_capture": 5.0, "t_arrive": 5.0,
         "site": "crash_w", "verdict": "not_detected", "blob_px": 0,
         "min_px": 2.0, "source_frame": "isaac/frames/uav/pre.png",
         "frame_sha256": "sha-pre", "capture_why": "gate twin"},
        irow(t_ed + 5.0, "detected", site="crash_w")]
    ewd = Rollout(efd2).run()
    usw = [d for d in ewd.decisions if d["agent"] == "uav"
           and d["chosen"].startswith("saw:")]
    usc = [d for d in ewd.decisions if d["agent"] == "uav"
           and d["chosen"].startswith("confirmed:")]
    say(usw and usw[0]["t"] >= t_ed + 5.0
        and usc and usc[0]["t"] == usw[0]["t"] + 40.0
        and ewd.digest() != w2.digest(),
        "on the wreck stage the isaac row at t_capture 5 says "
        "NOT_DETECTED (state False), the shove-row frame says DETECTED "
        "at t_ed+5: the UAV's own eye lands LATE the capture the frame "
        "grid carried (not at t_ed like the geometry eye), its confirm "
        "rides that later lock (+40 s), and the digest moves — the eye "
        "is the frames, the booking is the ledger's (entry 25 lesson: "
        "name WHICH clock every moment rides)")
    efd3 = _mini_s1() | {"instrument": True}
    efd3["fleet"]["uav"]["isaac_eye"] = True
    efd3["fleet"]["uav"]["isaac_feed"] = [irow(1.0, "detected")]
    ins3 = [n for n in Rollout(efd3).run().notes
            if n["rule"] == "uav.isaac_pixel_sight"]
    say(len(ins3) == 1 and ins3[0]["chosen"].startswith("saw:")
        and ins3[0]["frame_sha256"] == "shauav0001.00"
        and ins3[0]["source"] == "isaac_pixels_derived"
        and ins3[0]["source_frame"].startswith("isaac/frames/uav/"),
        "the uav.isaac_pixel_sight note names the EXACT frame (sha256 "
        "of the isaac PNG bytes) behind the belief — provenance beside "
        "the decision, the seventh ledger inert (notes never move a "
        "digest; entry 14 re-pinned on the UAV's isaac rows)")

    # 12) entry 26: RELAY PROVENANCE — the relay law keeps its cite,
    # the knob adds WHO reported. OFF = the shipped payload byte-law
    # untouched (the plain _wreck double-run above pins that digest).
    rp = _wreck()
    rp["fleet"]["uav"]["relay_provenance"] = True
    rp["fleet"]["uav"]["isaac_eye"] = False
    rp2 = Rollout(rp).run()
    rel2 = [e for e in rp2.net.ledger if e["ev"] == "send"
            and e["frm"] == "uav" and e["kind"] == "REPORT"
            and (e.get("payload") or {}).get("relays")]
    say(rel2 and all(e["payload"].get("relayed_from") == "rover_b"
                     for e in rel2
                     if (e["payload"] or {}).get("note") in ("contact",
                                                             "confirm"))
        and w2.digest() == Rollout(_wreck()).run().digest()
        and not any("relayed_from" in (e.get("payload") or {})
                    for e in w2.net.ledger
                    if e.get("kind") == "REPORT"),
        "relay_provenance ON: every relayed REPORT names the ORIGINAL "
        "reporter (relayed_from) while keeping the relays cite; OFF: "
        "no relayed_from key exists ANYWHERE and the plain wreck digest "
        "is UNMOVED — a knob-gated payload key, the bytes law intact")

    # 13) entry 26: TWO CONFIRMERS vs ONE, on the SAME wreck stage —
    # rover_b and the UAV both dwell (40 s each, their own rows); the
    # verification policy is the ONLY difference between the three arms.
    vv = _wreck()
    vv["fleet"]["uav"]["relay_provenance"] = True
    vv["fleet"]["c2"]["confirm_required"] = 2
    wv = Rollout(vv).run()
    a2v = [d for d in wv.decisions if d["agent"] == "c2"
           and d["klass"] == "confirm_accept"]
    say(len(a2v) == 1 and a2v[0]["chosen"] == "accept2:crash_w"
        and len(a2v[0]["enabled_by"]) == 2
        and wv.agents["c2"].goal_met and wv.audit_decisions() == []
        and wv.digest() != w2.digest(),
        "TWO independent confirmers (rover's relayed confirm names "
        "rover_b via provenance; the UAV's own names uav): c2 accepts "
        "only when BOTH have landed and cites BOTH msgs; with the same "
        "world and same dwell law, the first-arriver law (plain wreck "
        "arm) latched on ONE — the verification POLICY moved the "
        "accept row and the digest, nothing else moved")
    vc = _wreck()
    vc["fleet"]["c2"]["confirm_required"] = 2      # provenance OFF
    wc = Rollout(vc).run()
    say(not [d for d in wc.decisions if d["agent"] == "c2"
             and d["klass"] == "confirm_accept"]
        and not wc.agents["c2"].goal_met,
        "confirm_required=2 WITHOUT relay_provenance: the relayed rover "
        "confirm wears the RELAY's name (frm uav), collides with the "
        "UAV's own confirm, and the distinct count stays 1 — the "
        "mission NEVER ends. Two-source verification REQUIRES relay "
        "provenance; the collision is a MEASURED stall, not a hidden "
        "one (this pairing is exactly what check.py scores)")

    # 14) entry 30 (DESIGN §12.9): THE REPLACEABLE TASK-SELECTION SEAM.
    # Three EXECUTED facts: the rule_based arm re-expresses the inline
    # law without moving a byte; another arm changes ONLY the choice
    # among already-lawful hands (here: holding a site while its
    # single lawful hand is the same rover the rule would pick — the
    # mask on this stage caps rover_a OUT, so even a random arm may
    # never reach for it); and a hand outside the mask DIES at the
    # seam, never in the comms ledger.
    dl_i = Rollout(_deleg_wreck()).run()
    dl_p = _deleg_wreck()
    dl_p["fleet"]["uav"]["task_policy"] = {"name": "rule_based"}
    dl_r = Rollout(dl_p).run()
    s4_i = Rollout(_s4_twin()).run()
    s4_p = _s4_twin()
    s4_p["fleet"]["uav"]["task_policy"] = {"name": "rule_based"}
    s4_r = Rollout(s4_p).run()
    say(dl_r.digest() == dl_i.digest() and dl_r.audit_decisions() == []
        and s4_r.digest() == s4_i.digest() and s4_r.audit_decisions() == [],
        "the rule_based arm of the policy seam re-digests BYTE-"
        "IDENTICAL to the inline _pick_rover law on BOTH the step-3 "
        "AND the s4 gate stages: the seam re-expresses the shipped "
        "law, it cannot move the baseline — every pinned digest "
        "stands with the seam present")
    dl_x = _deleg_wreck()
    dl_x["fleet"]["uav"]["task_policy"] = {"name": "random", "seed": 5}
    dl_xr = Rollout(dl_x).run()
    holds = [d for d in dl_xr.decisions if d["chosen"].startswith("hold:")]
    say(len(holds) == 2 and dl_xr.digest() != dl_i.digest()
        and dl_xr.audit_decisions() == [] and dl_xr.agents["c2"].goal_met
        and dl_xr.agents["uav"].task_policy.n_select == 3
        and not [e for e in dl_xr.net.ledger if e["ev"] == "send"
                 and e["kind"] == "TASK" and e["to"] == "rover_a"],
        "a different ARM on the SAME stage: the OBSERVATION and the "
        "legal mask are identical to the rule's, the CHOICE differs — "
        "seed 5 holds crash_w twice (`hold:crash_w` rows) before "
        "tasking the ONE cap-declared hand, digest moves, audit clean, "
        "mission still closes. And rover_a is NEVER tasked: the cap "
        "filter MASKS it out of the action set for EVERY arm — "
        "capability is the law's, not the policy's to waive")
    class _Rogue(policy.Policy):
        kind = "rogue"

        def select(self, obs, legal):
            return "rover_a"          # cap-undeclared: masked out
    dg = Rollout(_deleg_wreck())
    dg.agents["uav"].task_policy = _Rogue({})
    try:
        dg.run()
        say("a masked hand -> the run dies at the seam", False)
    except ValueError:
        say(True, "a policy reaching for a MASKED hand (rover_a: never "
            "declares push_debris on this stage) raises at "
            "policy.choose — the mask is the shipped legality "
            "(fix grading, cap filter, ban memory), never a "
            "suggestion; the comms ledger never sees the doomed TASK")

    # 15) ENTRY 35 (DESIGN §12.9.13): the MINIMUM LAWFUL RESOURCE
    #     CHANNEL and its pair-by-refusal law. Battery reaches a policy
    #     ONLY through the declared air — knob off, the §12.9.3 key
    #     sets stand EXACT (entry 33's scan re-executed); knob on,
    #     candidates carry the LAST-HEARD level (send-stamped, moving
    #     as the rover spends); and a watch with no broadcast source
    #     REFUSES loudly rather than inventing a zero.
    class _CandSpy(policy.Policy):
        kind = "candspy"

        def __init__(self):
            policy.Policy.__init__(self, {"name": "candspy"})
            self.cands = []

        def select(self, obs, legal):
            self.cands.append([dict(c) for c in obs["candidates"]])
            return legal[0] if len(legal) == 1 else "wait"

    base_keys = {"rover", "grade", "fix_age_s", "dist_m", "site_dist_m",
                 "cap_declared", "banned", "already_tasked"}
    sp_off = _CandSpy()
    d_off = Rollout(_deleg_wreck())
    d_off.agents["uav"].task_policy = sp_off
    d_off.run()
    say(sp_off.cands and all(set(c) == base_keys for r in sp_off.cands
                             for c in r),
        "battery_watch OFF (the state of EVERY shipped scenario): "
        "candidate keys are EXACTLY the §12.9.3 set — no battery key, "
        "no energy number ANYWHERE (entry 33's field-by-field scan, "
        "re-executed on this gate stage)")
    d_on = _deleg_wreck()
    d_on["hello_battery"] = True
    d_on["fleet"]["uav"]["battery_watch"] = True
    sp_on = _CandSpy()
    ro_on = Rollout(d_on)
    ro_on.agents["uav"].task_policy = sp_on
    ro_on.run()
    say(sp_on.cands and all(set(c) == base_keys | {"battery_wh"}
                            for r in sp_on.cands for c in r)
        and all(0 < c["battery_wh"] <= 600.0 for r in sp_on.cands
                for c in r)
        and any(c["battery_wh"] < 600.0 for r in sp_on.cands for c in r)
        and ro_on.audit_decisions() == [],
        "hello_battery ON + battery_watch: candidates state the LAST-"
        "HEARD level (0 < level <= capacity, MOVING below the 600 Wh "
        "nameplate as the rover spends — a beacon describes NOW, like "
        "pos), keys EXACTLY base+battery_wh, audit clean — battery "
        "reaches a policy only THROUGH declared air, never a peek")
    d_noair = _deleg_wreck()
    d_noair["fleet"]["uav"]["battery_watch"] = True   # watch, NO broadcast
    d_noair["fleet"]["uav"]["task_policy"] = {"name": "rule_based"}
    # (the seam is where candidates are BUILT — inline law has none;
    #  a knob that can only bite through the seam must name the seam)
    try:
        Rollout(d_noair).run()
        say(False, "battery_watch with no hello_battery -> loud refusal")
    except ValueError:
        say(True, "battery_watch ON while beacons carry NO level -> the "
            "run REFUSES, naming the rover and the reason — the two "
            "halves of the energy channel PAIR BY REFUSAL, never by a "
            "silent zero (an invented 0 Wh would be hidden truth with "
            "a number on it)")

    # 14) ENTRY 46 (DESIGN §12.14) ON THE TASKER SIDE: rejected_whys.
    #     The WHY a hand stated when it refused rode the ANSWER payload
    #     long before entry 46 (no_cap/unarmed/busy are step-3 facts);
    #     the record now KEEPS it, so a seam re-pick CAN be informed by
    #     the reason instead of only by the bare ban. (a) the physics
    #     why from the item-9 stage lands in the uav's kept map:
    say(dl.agents["uav"].rejected_whys == {"crash_w": {"rover_a": "unarmed"}},
        "entry 46: the why this uav HEARD on the air (unarmed — a step-3 "
        "physics word) is KEPT beside the ban that already came with the "
        "NO: {site: {rover: why}}. Radio content, not sim truth: the "
        "ANSWER payload carried it into this uav's own ledger; nothing "
        "new reached the tasker, only something it already heard is now "
        "REMEMBERED")

    #     (b) the key rides ONLY the language arm, and only with
    #         content. The RULE arm's §12.9.3 field-exact observation
    #         is FROZEN — pytest's observation-scan trio
    #         (test_rl_b_probe / test_rl_ppo / test_rl_train) caught
    #         my first version the day I wrote it (training stages
    #         have busy-rejects, so the key entered TRAINING obs),
    #         and the fix is the CONSUMER law, never a wider field
    #         set: a prompt feature rides prompts, nothing else.
    class _WhySpy(policy.Policy):
        def __init__(self, kind, real):
            policy.Policy.__init__(self, {"name": kind})
            self.kind = kind
            self.real = real
            self.seen = []

        def select(self, obs, legal):
            self.seen.append((dict(obs), list(legal)))
            return self.real.select(obs, legal)

    dwhy = _deleg_wreck(declare_a=True)
    dwhy["fleet"]["uav"]["task_policy"] = {"name": "rule_based"}
    ro_w = Rollout(dwhy)
    spyw = _WhySpy("rule_based", policy.load_policy({"name": "rule_based"}))
    ro_w.agents["uav"].task_policy = spyw
    ro_w.run()
    say(spyw.seen
        and not any("rejected_whys" in s[0] for s in spyw.seen)
        and any(d["chosen"].startswith("task_rejected:")
                for d in ro_w.decisions)      # rejections DID happen...
        and ro_w.agents["uav"].rejected_whys  # ...and ARE kept...
        and ro_w.agents["c2"].goal_met and ro_w.audit_decisions() == [],
        "the rule arm NEVER sees the key even though the rejections "
        "happened and the uav REMEMBERS them: every rule-arm survey "
        "stayed field-exact per §12.9.3 — the frozen observation law "
        "gets no 'but it is radio-true content' exceptions; the scan "
        "tests caught my first version, and the CONSUMER gets "
        "narrowed, not the field set widened")
    dwhy2 = _deleg_wreck(declare_a=True)
    dwhy2["fleet"]["uav"]["task_policy"] = {"name": "rule_based"}
    ro_l = Rollout(dwhy2)
    spyl = _WhySpy("llm", policy.load_policy({"name": "rule_based"}))
    ro_l.agents["uav"].task_policy = spyl
    ro_l.run()
    trej = min((d["t"] for d in ro_l.decisions
                if d["chosen"].startswith("task_rejected:")), default=None)
    say(spyl.seen and trej is not None
        and not any("rejected_whys" in s[0] for s in spyl.seen
                    if s[0]["t"] < trej)          # before the NO: the
        #   language arm's survey is byte-identical to the pre-46 one
        and all(s[0].get("rejected_whys") for s in spyl.seen
                if "rejected_whys" in s[0])       # never key WITHOUT content
        and any(s[0].get("rejected_whys")
                == {"crash_w": {"rover_a": "unarmed"}}
                for s in spyl.seen if s[0]["t"] >= trej)
        and ro_l.agents["c2"].goal_met and ro_l.audit_decisions() == [],
        "the language arm DOES see it, and only with content: early "
        "surveys (nothing refused yet) are byte-identical to the "
        "pre-entry-46 observation — the committed x42-era llm replays "
        "keep passing their obs_sha law (the replay guard caught my "
        "always-key version: guard right, observer wrong, recorded); "
        "once rover_a's NO lands, the re-pick survey carries the why "
        "the bare ban never told")

    #     (c) THE THEATRE GUARD at the tasker seam: the executor arm
    #         that PRICES a rover's own bill must never sit at the
    #         tasker — the tasker has no gauge and must not gain one.
    dg = _deleg_wreck()
    dg["fleet"]["uav"]["task_policy"] = {"name": "feas_answer"}
    try:
        Rollout(dg).run()
        say(False, "task_policy feas_answer at the tasker seam -> "
                   "refused at load")
    except ValueError as ex:
        say("theatre" in str(ex),
            "feas_answer wired to the TASKER seam dies at construction: "
            "an arm at a seam it cannot operate looks like a decision "
            "while re-enacting a baseline — refused loudly; the hidden-"
            "pack law has a LOAD-TIME half (entry 46): the coordinator "
            "learns a level only if a rover PUT it on the air, and no "
            "arm choice smuggles the gauge the scenario did not")

    print("UAV_CHECK_OK" if ok else "UAV_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
