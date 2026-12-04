#!/usr/bin/env python3
"""agent.py — the tier-3 local loop (DESIGN.md §1, §4): the rovers.

implements the agent contract rollout.py already audits: act(t, ctx)
reads ctx.inbox (the sole window into other minds), the only side
effects are ctx.send/ctx.decide, and self.action = {"tgt": ...} is a
COMMAND THAT PERSISTS until the next act (rollout keeps executing it —
that is why speed_m_s is metres per second).

provenance law: a site enters belief only via ONE'S OWN PIXELS —
site_visible() below is resolve algebra + real LOS (world.cam_sees),
nothing else seeds a belief, so the who_decides chart is built on
contacts, not vibes. the contact REPORT goes out in the same act as
the sight, stamped with the SEND time (the C2 law, hop by hop).

leeway ladder (§4), one knob `roe` — this is the project's question
"when am I given the leeway to operate on my own":
  0 EXTENSION  obeys only TASK/ORDER; untasked it holds, and the hold
               is logged once (inaction is a decision too, basis
               standing).
  1 ASK        untasked sight -> QUERY up, then a grace window
               (grace_s, default 20 s): an ANSWER yes -> pursue citing
               that msg (basis order); silence past the window ->
               proceed anyway (basis own) or hold (grace_proceed:
               hold), which is exactly what s3's uplink_cut probes.
  2 ACT        pursue immediately (basis own), REPORT afterward.

the 40 s confirm law (§4): CONFIRMED = camera dwell. the `Dwell` clock
below samples every act tick: a sample is locked when BOTH the
commanded target is on that site (keeps_eye_on: pointing is part of
looking) AND the site resolves from where I stand (site_visible:
algebra + LOS). lock_law continuous: a failing sample resets the
clock; lock_law cumulative: gaps cost nothing, only locked samples
accumulate (never more than one tempo per act — a gap is free, not a
windfall). the gate re-runs world.cam_sees over the whole credited
window: every CONFIRMED must be backed by 40 s of geometrically real
lock, or the gate fails (CONFIRM_LAW_OK).

the s2 WORK law (§7): a rover may CLEAR an occlusion, but only when
the order that tasked it also authorised work — `work_ok` RIDES the
TASK payload (no separate work-QUERY to deadlock on). the rover must
be parked ON the site marker (dist <= 1e-6, not "somewhere in the
lane"), and spec["work_action"] = {kind, secs, lane_r_m} states what
the work costs and moves. act order is load-bearing: completion runs
BEFORE the pixel loop, so the world edit and the first "saw" land on
the SAME act instant t_edit — a confirm credited through a push must
have its sight dated at the edit, not before. while working the
rover sets self.work_mode, and rollout bills it under draw_w[kind]
(energy-honest: the gate counts exactly secs/dt rows of it). every
removal is ledgered by ctx.push_lane BEFORE it is applied — the third
side effect, next to send/decide.

THE FLAG IS NOT TAKEN ON FAITH (DESIGN §12.5 step 2, 2026-11-20):
before a single joule is spent, the rover verifies WHO ISSUED the
TASK and whether the scenario's authority map says THAT agent holds
the work_action class (ctx.holds — the same seam the decider sites
use, never the map itself). a tasker the map does not authorize
cannot authorize WORK: the shovel refuses, once, with a decision row
of its own (klass work, chosen refused_work_ok:<site>) citing the
TASK it refused, and nothing is pushed, edited or confirmed. this
belt sits on the shovel because the shovel pays the energy; the
decider sites in c2.py/uav.py already enforce the map from the other
end, and under the control map a TASK from the UAV passes the check
exactly as before — the s2 digest is untouched.

THE RELEASE (DESIGN §12.5 entry 17, 2026-11-23, behind the fleet knob
`revoke_on_unseat` — default OFF, every shipped digest byte-identical):
refusing the joule is HALF the story. The entry-16 falsification run
measured the rest: a rover that accepted a TASK and lost authorization
mid-flight keeps the order and chases a joule the map can no longer
buy — forever (the refusal row is ONCE; nothing cancels the
assignment). With the knob ON, a held TASK that CLAIMS work (work_ok
rode it) whose ISSUER no longer holds work_action under the CURRENT
map is RELEASED at the agent's own next act — the same ctx.holds seam,
the same half-open window boundary the joule check uses (a window
ending at 235.0 is GONE at 235.0), decided LOCALLY: the scenario-
declared map is the agent's only lawful authority knowledge (the comms
law; no remote override message is assumed — if handoff ever becomes a
REMOTE fact, that arrives with a protocol, not smuggled in here). The
row (klass work, chosen revoke_task:<site>, basis order, citing the
delivered TASK) and a note (issuer, flag, why) record WHAT was dropped
and WHOSE it was; the chase dies with the order, so the wheels stop
too, and the site re-enters play ONLY through a re-tasking by the
CURRENTLY seated assignment tier under the EXISTING laws — the law
never re-seats anyone and never aborts a RUNNING push. check.py's
AUTHORITY gate REQUIRES the knob for every revoke_task: row — a claim
with no mechanism behind it is the same forgery the timeout-knob law
catches (its 11th tamper catch).

BOUNDED DELEGATION (DESIGN §12.17, entry 49, 2026-12-04): entry 48
measured the ceiling on the ledger — a hand could SEE, REPORT and
even chase on its own eye, but it could never lawfully TASK ITSELF,
and it could never start a joule without a TASK from a seated issuer.
authority.py now parses AGENT GRANTS: named {id, agent, issuer,
klass, sites, window_s} delegations, ISSUED BY A TIER that holds the
class it delegates (issuer-seat law at parse time; an agent can
never sign for itself; the grant cannot exceed the issuer's seat;
goals/accepts/eyes are never grantable at anyone), BOUNDED by an
explicit site list and a half-open [t0,t1) window — and additive:
the tier map never moves, so the maps every shipped digest rode are
untouched BY CONSTRUCTION and re-proven by every anchor. The RUN
side is a rung of THIS file, inert wherever no grant was issued:
  * ctx.delegation(t) — MY live grants, NO name argument (the entry-
    46 gauge-law shape: a hand is structurally incapable of asking
    about ANOTHER hand's authority).
  * A granted site may be SELF-TASKED: a decision row
    (klass assignment, chosen self_task:<site>:delegated, basis
    "grant") — the first row in this sim's history whose authority
    is neither an order chain nor the naked own-basis leeway rung:
    it cites a RECORD. The granted site's position rides the
    scenario's own site declarations (ctx.sites), the same lawful
    source by which a c2 ORDER seeds belief — a belief-free drive
    to a marker occluded by the e1/e2 always-blocked law (crash_n!)
    is authorized knowledge, not imagined knowledge: the grant is
    a standing order signed on paper, not a pixel.
  * A TASK always outranks a standing grant (the shipped "obeying is
    never leeway" precedence, kept in the SAME cascade) — an
    arriving TASK yields the self_task with a note; the grant
    neither evicts the order chain nor is smuggled under it.
  * THE JOULE, re-scored at the instant of the joule exactly like
    the shipped issuer belt: the work_action grant must be LIVE
    (window law — an expired delegation cannot buy WORK: a
    refused_grant_expired row when the hand's work authority died
    after the drive started, via ctx.grant_ever telling "expired"
    from "never issued"), capability physics must say YES (the same
    capability.judge, never overridable: the site's task_cap when
    declared else its own armed lane — a grant buys MAY, NEVER CAN,
    and the survey-capped hangar site refuses a push_debris hand
    with the grant fully valid: that refusal is the independence of
    the three laws, printed), and the hand's OWN gauge must price
    its OWN datasheet bill (ctx.battery_left(), name-less;
    wh_left <= bill REFUSES — declining infeasible work IS the
    bounded authority being exercised, not evaded). All three belts
    score INDEPENDENTLY of authority — check.py re-derives each
    from the dump (caps, fleet lane, energy-row wh_left) so a run
    cannot print a grant joule the physics or the pack forbade.
  * EXPIRY mirrors entry 17's scope law: the drive leg releases
    (release_grant:<site>) at the first act no live grant covers the
    site; a push already RUNNING is never aborted (the energy/
    atomicity question stays deferred, same statement as
    revoke_on_unseat).
  * check.py's AUTHORITY gate rewrites its own s2-era law — "a
    work_start (s2) has basis=order" — to "basis=order OR basis=
    grant VERIFIED against the dump": grant live (agent/klass/site/
    window), lane armed, capability declared, pack able to pay; and
    four new tamper catches (a forged self_task row with no grants,
    a work_start basis relabel, a self-issued grant record, a
    release row with no expired grant) now refuse exactly those.

ISAAC EYES (DESIGN §12.6 STAGE B, entry 24, behind the fleet knobs
`isaac_eye` + `isaac_feed` — default OFF, every shipped digest byte-
identical): a rover's pixels may come from ISAAC-rendered frames
instead of the pinhole+LOS algebra. The rows are built isaac-side
(isaac/live_seam.py) from the PNG bytes through the stage-A witness
law and ride the scenario dict as DATA, so check.py's UNMODIFIED
DETERMINISM gate replays a live run from the dump alone; a capture
lands on the eye at the first act at or after t_capture + the
scenario-declared sensor latency (sim seconds — the wall clock never
enters), the last verdict HOLDS between captures, a new capture
REPLACES it, and only "detected" is positive (below_min_px =
insufficient, holds nothing). The saw row keeps basis own +
enabled_by None — pixels are not messages — and an isaac_pixel_sight
note names the exact frame (sha256 of its bytes) that lit the belief.
With the feed empty the rover is BLIND EVEN WHERE GEOMETRY IS CLEAR:
that is what makes the isaac observation load-bearing rather than
decorative (the gate's feed-off item, and live_seam's real-arm
control). Only Rover grows this branch: the UAV/C2 eyes stay law-
driven until their own milestones — live_seam REFUSES to put isaac
eyes on a brain that has no such law.

THE HANDSHAKE (DESIGN §12.5 step 3, 2026-11-20): a TASK may carry a
`cap` — the capability its site needs (capability.py derives WHO HAS
what from the fleet's own declarations; ctx.capset hands the fact to
the executor). NO cap in the payload -> the rover obeys EXACTLY as
before: the s1/s2 digests never see this branch. With one, the rover
JUDGES before it obeys (capability.judge over its OWN three facts:
declared? armed? busy?) and ANSWERS the TASK back the way an ANSWER
answers a QUERY (q_mid = the TASK's mid): ACCEPT -> the task stands
and an accept_task:<cap>:<site> row names the cap it took; REJECT ->
the task is NOT set (a good task is never evicted by a bad request),
a reject_task:<why>:<cap>:<site> row states the reason (no_cap /
unarmed / busy) and the ANSWER carries it home to the requester.
Acceptance is NOT authority: the parked rover still checks WHO ISSUED
the work_ok flag against the map (the flag paragraph above) — a
capable, armed, free rover that took a legitimate-looking TASK from
an issuer the map unseats ACCEPTS and still REFUSES to shovel, both
rows on the books. Capability answers CAN, the map answers MAY.

THE EXECUTOR SEAMS (DESIGN §12.14, entry 46; fleet keys
`task_answer_policy` + `report_policy`, default ABSENT = every shipped
digest byte-identical, same knob-behind-the-law rule): the handshake
above answers with capability physics ONLY — a declared+armed+free
hand ALWAYS accepts, even when its own battery cannot pay the job
(entry 45's measured death: the hand the fleet needs dies mid-push
because nothing in the law could know). Under the keys:

  * task_answer_policy — when judge physics says EXECUTABLE, the
    rover chooses {accept, reject, ask}. Physics NO (no_cap/unarmed/
    busy) stays the shipped law VERBATIM and the policy is NEVER
    consulted: a mask of {reject} is not a choice, it is a fact.
    REJECT reuses the shipped no-ANSWER + reject_task machinery with
    why in {energy, judgment}; ASK sends one QUERY tied to the TASK
    (q_task key) and defers the answer — the requester's shipped
    answer-TIMEOUT law treats the question as silence (retry, ban),
    which is the protocol's real shape, ledgered not hidden. The
    re-issued TASK for an already-accepted site does not reopen the
    question (one decision per dispatch episode — the shipped
    replace law's semantics without model churn).

  * report_policy — gates the rover's OPTIONAL voice only: a fresh
    own-eye contact REPORT (report / hold, each a decision row) and
    whether an energy-reject ANSWER states the rover's OWN battery
    level (state / withhold). MANDATORY comms never enter a mask:
    the ANSWER handshake, the CONFIRM report (rule 3's evidence),
    HELLO beacons, relays. "What it chose NOT to send" rides the
    decisions ledger beside "what it sent", so the comms ledger and
    the decision ledger together prove the silence was chosen.

  * THE FUEL-GAUGE LAW, stated as an amendment (it reads together
    with the "never SPENDS the battery" line above — spending stays
    with rollout; feeling the tank now stays with the agent): a rover
    may read its
    OWN gauge and its OWN datasheet (its work block + draw_w — the
    spec its body carries). The channels-only law bans ANOTHER
    mind's hidden state from an observation; it never banned one's
    own body state — a rover blind to its own pack cannot know it
    is about to die mid-shove, which is the exact e45 finding these
    seams exist to test. The gauge reaches the rover ONLY through
    Ctx.battery_left(), which takes NO name argument — an agent is
    structurally incapable of asking about another's pack. Every
    level that reaches another mind arrives ON THE AIR (the answer
    payload or entry 35's beacon), in the comms ledger, because the
    rover CHOSE to put it there; an arm B without a report_policy
    discloses its energy-reject level AUTOMATICALLY (automatic
    reporting is its definition), and the check.py ENERGY/comms
    gates can diff the bytes.

registers AGENT_KINDS["rover"] (and the gate partner "director",
imported by c2.py/uav.py gates too) at import.

gate: python3 -I src/agent.py -> AGENT_CHECK_OK / _FAILED
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rollout import AGENT_KINDS, Rollout     # import = registration
import capability
import policy          # entry 42 (DESIGN §12.10): optional target_policy
                      # seam for the leeway ladder — default ABSENT =
                      # the rung runs its shipped law VERBATIM


class Clocked:
    """the tempo clock shared by all three tiers — the same law as the
    HELLO beacon in comms.py: if several periods elapse between ticks,
    fire ONCE and catch the clock up in a while loop. each tier's
    __init__ sets self.tempo_s and self.next_due = self.tempo_s."""

    def clock_fires(self, t: float) -> bool:
        if t >= self.next_due - 1e-9:
            while self.next_due <= t + 1e-9:
                self.next_due += self.tempo_s
            return True
        return False


def site_visible(world, cam: dict | None, obs_pos, site_pos) -> bool:
    """the eye for every tier: the site SUBTENDS min_px pixels from
    obs_pos (pinhole algebra) and world.los is clear — the resolve +
    LOS half of the baseline camera law, nothing more."""
    if not cam:
        return False
    ok, _px, _d = world.cam_sees(cam, obs_pos, site_pos,
                                 cam.get("marker_size_m", 1.2),
                                 cam.get("min_px", 2.0))
    return ok


def keeps_eye_on(action: dict | None, site_pos) -> bool:
    """pointing is part of looking: the LAST COMMANDED target must be
    that site — or a hover point directly over it, which is how the
    UAV stares without its camera drifting off the marker."""
    tgt = (action or {}).get("tgt")
    if tgt is None:
        return False
    return abs(tgt[0] - site_pos[0]) <= 0.5 and abs(tgt[1] - site_pos[1]) <= 0.5


class Dwell:
    """the 40 s law's clock, one per looking agent (DESIGN §4). call
    credit(name, t, locked) once per site per ACT; it returns the
    dwell the chosen law currently credits — continuous (streak, a
    failed sample resets it) or cumulative (gaps free, one tempo max
    per act). the CALLER confirms: a confirmed site must never be
    dwelt on again, and the sender's REPORT is its business."""

    def __init__(self, tempo_s: float, law: str = "continuous"):
        assert law in ("continuous", "cumulative"), law
        self.tempo, self.law = float(tempo_s), law
        self.start: dict = {}
        self.prev_locked: dict = {}
        self.cum: dict = {}

    def credit(self, name: str, t: float, locked: bool) -> float:
        if locked:
            if self.start.get(name) is None:
                self.start[name] = t
            prev = self.prev_locked.get(name)
            if prev is not None and t - prev <= self.tempo + 1e-9:
                self.cum[name] = self.cum.get(name, 0.0) + (t - prev)
            self.prev_locked[name] = t
        else:
            if self.law == "continuous":
                self.start[name] = None
                self.cum[name] = 0.0
            self.prev_locked[name] = None
        if self.law == "continuous":
            start = self.start.get(name)
            return (t - start) if start is not None else 0.0
        return self.cum.get(name, 0.0)


class Rover(Clocked):
    """the dispatchable lower tier: local loop, own eyes, own beliefs,
    leeway ladder, honest energy handled by rollout (this class never
    SPENDS the battery — rollout owns every joule, and since entry 46
    the rover may also FEEL its own gauge through Ctx.battery_left,
    read-only and nameless: seeing the tank is not spending it)."""

    def __init__(self, name, pos, spec, world):
        self.name, self.pos, self.world = str(name), tuple(pos), world
        self.tempo_s = float(spec.get("tempo_s", 1.0))
        self.next_due = self.tempo_s
        self.speed = float(spec.get("speed_m_s", 0.0))
        self.move_mode = spec.get("move_mode", "drive")
        self.cam = spec.get("camera")
        self.roe = int(spec.get("roe", 2))
        assert self.roe in (0, 1, 2), self.roe
        self.grace_s = float(spec.get("grace_s", 20.0))
        self.grace_proceed = spec.get("grace_proceed", "anyway")
        self.lock_secs = float(spec.get("lock_secs", 40.0))
        self.lock_law = spec.get("lock_law", "continuous")
        self.up = spec.get("up", "uav")          # the relay by presence
        self.alive = True
        self.action: dict = {"tgt": None}
        self.task: dict | None = None            # {site, pos, mid, work_ok, issuer}
        self.beliefs: dict = {}                  # site -> {pos, seen_s}
        self.confirmed: set = set()
        self.pursue: str | None = None
        self.query: dict | None = None           # {site, mid, asked_t}
        wa = spec.get("work_action")
        self.work_action = dict(wa) if wa else None   # {kind,secs,lane_r_m}
        self.work: dict | None = None            # {site,kind,ends_t,mid}
        self.work_done: set = set()              # sites already cleared
        self.work_mode: str | None = None        # rollout bills this W
        self.dwell = Dwell(self.tempo_s, self.lock_law)
        self._hold_logged = False
        self._work_refused: set = set()   # sites whose bogus work_ok was refused
        # ENTRY 49 BOUNDED DELEGATION (DESIGN §12.17): a job this hand
        # lawfully set for ITSELF under a named agent grant — inert
        # unless the scenario issued a grant (ctx.delegation() == ()
        # on every shipped run, no digest moves). The record is not a
        # TASK: no mid, no issuer on the wire — its authority basis is
        # the GRANT ID the decision row cites through basis "grant"
        # and the note beside it; check.py re-scores both from the
        # dumped grant.
        self.self_task: dict | None = None   # {site, klass, grant_ids}
        self._deleg_refused: set = set()     # joule-instant refusals, once
        # ENTRY 17 REVOCATION knob (fleet spec, default OFF — every
        # shipped digest byte-identical; check.py REQUIRES this key for
        # any revoke_task: row, the same knob-behind-the-law rule the
        # answer-timeout rows obey):
        self.revoke_on_unseat = bool(spec.get("revoke_on_unseat", False))
        # ENTRY 42 TARGET-SELECTION knob (fleet spec, default ABSENT —
        # every shipped digest byte-identical, the same knob-behind-the-
        # law rule): ABSENT = the roe-2 rung of the leeway ladder picks
        # unconf[0] VERBATIM (the shipped law). SET = the rung's CHOICE
        # among unconfirmed beliefs runs through src/policy.py behind
        # the shipped mask (unconfirmed IS the mask); the authority law
        # is untouched — a TASK still outranks a chase, the roe rungs
        # still decide WHETHER the rover may pick at all, and the
        # note ledger records the rung's inputs exactly as it does for
        # the rule. A policy is not a permission: ctx.holds still owns
        # MAY, the mask owns CAN.
        self.target_policy = policy.load_policy(spec.get("target_policy"))
        if (self.target_policy is not None
                and self.target_policy.kind == "feas_answer"):
            raise ValueError(
                "target_policy: feas_answer carries no law for the "
                "CHASE seam (it prices task bills; it does not pick "
                "sites) — an arm wired to a seam it cannot operate is "
                "theatre refused at load. The task-answering seam is "
                "task_answer_policy.")
        # ENTRY 46 EXECUTOR SEAMS (DESIGN §12.14; fleet-spec keys
        # task_answer_policy / report_policy / task_answer_grace_s,
        # all default ABSENT = every shipped digest byte-identical,
        # the same knob-behind-the-law rule the revocation and target
        # knobs obey). The module docstring carries the LAW; the
        # constructor only loads the arms and their sheets:
        #   * load_answer_policy / load_report_policy REFUSE any arm
        #     with no law for that seam (a rule_based/fixed/ppo arm at
        #     the answer seam would re-enact the shipped accept and
        #     CALL it a decision — worse than the knob being off);
        #   * the sheets below are the rover's OWN fleet-spec blocks,
        #     copied from the very spec its body was built from: the
        #     same work block capability.py derived caps from and the
        #     same draw_w table rollout.py bills joules against. No
        #     new authority, no new numbers — the agent reading the
        #     datasheet it was ASSEMBLED from is what a body reading
        #     its own gauge is.
        self.task_answer_policy = policy.load_answer_policy(
            spec.get("task_answer_policy"))
        self.report_policy = policy.load_report_policy(
            spec.get("report_policy"))
        # how long an entry-46 ASK may stay unanswered before the
        # rover must settle the TASK on its own numbers anyway: the
        # requester's shipped answer_timeout_s law re-sent or banned
        # the TASK long before this in every real trace (20 s + one
        # retry vs this floor) — the grace exists only so a DROPPED
        # QUERY cannot freeze the hand forever, and it is ledgered as
        # its own trigger, never smuggled into an accept:
        self.task_answer_grace_s = float(spec.get("task_answer_grace_s",
                                                  max(self.grace_s, 20.0)))
        self._work_sheet = {str(k): {"secs": float(v["secs"]),
                                     "wh": float(v["wh"])}
                            for k, v in (spec.get("work") or {}).items()
                            if isinstance(v, dict)}
        _dw = spec.get("draw_w") or {}
        self._drive_w = _dw.get("drive")
        self._idle_w = _dw.get("idle")
        # site -> ask record: a rover may carry ASKS on two sites at
        # once (the uav tasks per belief; goal and survey TASKs can
        # overlap — entry 45's measured double-tasking pairs), so the
        # slot is a dict, not one variable an overlapping TASK would
        # silently evict:
        self._pending_tasks: dict = {}          # entry-46 asks in flight
        self._asked_sites: set = set()          # ONE ask per site episode
        # §12.6 STAGE B — ISAAC EYES (DESIGN entry 24; fleet spec,
        # default OFF — no shipped scenario carries these keys, so
        # every shipped digest rides the ORIGINAL _sees path and is
        # byte-identical, the same knob-behind-the-law rule the
        # revocation and timeout knobs obey). With the knob ON this
        # rover's pixel evidence is rows built ISAAC-SIDE from rendered
        # PNG bytes through the stage-A witness law (isaac/live_seam.py
        # feeding isaac/isaac_observations.derive_observation over
        # isaac/pixel_audit.centered_marker + the rig's own min_px):
        # the sim's resolve/LOS prediction NEVER enters a row — the
        # claim must not contaminate the witness. The feed is scenario
        # DATA (it rides scenario.json, so check.py's UNMODIFIED
        # DETERMINISM gate replays a live run from the dump alone).
        # Sight is still never a message: pixels belong to the agent's
        # OWN camera, so the saw row keeps basis own + enabled_by None,
        # and a note records WHICH frame (sha256 of the exact PNG
        # bytes) lit the belief. EYE LAW: a row lands on the eye at
        # the first act at or after its t_arrive = t_capture + the
        # scenario-declared sensor latency (render+derive cost BOOKED
        # IN SIM SECONDS — the wall clock never touches the loop);
        # between captures the LAST verdict HOLDS (what a camera does
        # between frames), a new capture REPLACES it, and only verdict
        # "detected" is positive — below_min_px is INSUFFICIENT and
        # holds nothing (cannot-resolve is not see; entry 22).
        self.isaac_eye = bool(spec.get("isaac_eye", False))
        self.isaac_feed = sorted((dict(r) for r in spec.get("isaac_feed", ())),
                                 key=lambda r: (float(r["t_arrive"]),
                                                str(r["site"])))
        self._isaac_i = 0                  # feed cursor: rows arrive once
        self._isaac_state: dict = {}       # site -> last verdict positive?
        self._isaac_last: dict = {}        # site -> last row (provenance)

    # ------------------------------------------------------------- eyes

    def _sees(self, ctx, site) -> bool:
        # isaac eyes (STAGE B): the eye is then the last PIXEL VERDICT
        # delivered on the capture grid — world.cam_sees is NEVER asked
        # (that is the whole point: with the feed removed this agent is
        # blind even where the geometry is clear, and the feed-off
        # control proves the isaac observation is load-bearing).
        if self.isaac_eye:
            return self._isaac_state.get(site["name"], False)
        return site_visible(ctx.world, self.cam, self.pos, site["pos"])

    def _isaac_advance(self, t):
        """land every feed row whose arrival (capture t + the declared
        sensor latency, SIM seconds) is at or before this act; a capture
        REPLACES the site's last verdict. Returns the rows landed NOW
        (the act that consumed them — live_seam's O->D trail)."""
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

    def _ladder_note(self, ctx, chosen, unconf):
        """entry 14: what the leeway ladder weighed at the instant —
        its rung, the task it already carried, the unconfirmed beliefs
        (what it did NOT chase), and whether an ask was in flight."""
        ctx.note("assignment", "rover.leeway_ladder", chosen=chosen,
                 roe=self.roe,
                 task=self.task["site"] if self.task else None,
                 pursue=self.pursue,
                 query_open=self.query is not None,
                 grace_s=self.grace_s, grace_proceed=self.grace_proceed,
                 unconfirmed=list(unconf))

    def _comms_tail(self, ctx, n=6) -> list:
        """entry 42: the rover's OWN lawful radio memory — the last n
        events it was a PARTY to (its own sends, its own deliveries).
        Not the whole network: the agent observed those events happen
        to it; this is its message history, nothing else's."""
        out = []
        for r in reversed(ctx.net.ledger[-400:]):
            ev = r.get("ev")
            if not ((ev == "send" and r.get("frm") == self.name)
                    or (ev == "deliver" and r.get("to") == self.name)):
                continue
            p = r.get("payload") or {}
            row = {"ev": ev, "kind": r.get("kind"), "frm": r.get("frm"),
                   "to": r.get("to"), "t": r.get("t", r.get("t_sent"))}
            for k in ("site", "yes", "note", "why"):
                if k in p:
                    row[k] = p[k]
            out.append(row)
            if len(out) >= n:
                break
        out.reverse()
        return out

    def _target_select(self, ctx, t, unconf) -> str:
        """entry 42: the leeway rung's pick behind the policy seam. The
        OBSERVATION is ONLY the rover's own lawful state — own position,
        own beliefs, own task, own radio history. NO battery (the agent
        never touches it; rollout owns it), NO other mind's state, no
        hidden sim truth — the same channels-only law uav.py's seam
        docstring enforces for the tasker. The unconfirmed list IS the
        legal mask: policy.choose refuses anything else."""
        obs = {"t": round(t, 4), "agent": self.name,
               "pos": [round(v, 2) for v in self.pos],
               "task": self.task["site"] if self.task else None,
               "work_done": sorted(self.work_done),
               "beliefs": {k: round(v["seen_s"], 1) for k, v in
                           sorted(self.beliefs.items())},
               "confirmed": sorted(self.confirmed),
               "unconfirmed": list(unconf),
               "comms_recent": self._comms_tail(ctx)}
        pick = self.target_policy.choose(obs, list(unconf))
        ctx.note("assignment", "rover.target_policy.select",
                 chosen=f"pursue:{pick}",
                 obs_sha256=hashlib.sha256(json.dumps(
                     obs, sort_keys=True,
                     separators=(",", ":")).encode()).hexdigest()[:16],
                 legal=sorted(unconf), roe=self.roe)
        return pick

    # ------------------------------------------------- entry 46 seams
    # DESIGN §12.14 — the module docstring carries the LAW (physics
    # first and never overridable; the mask owns CAN; the gauge is
    # self-only by construction; mandatory comms never enter a mask;
    # the ask's cost is the requester's own retry/ban clock, ledgered
    # not hidden). These methods only EXECUTE that law.

    def _own_gauge(self, ctx):
        # the fuel-gauge law is ONE line and its shape is its force:
        # ctx.battery_left() takes NO argument — there is no door to
        # another agent's pack. None = no battery modelled for this
        # agent (c2, gate fixtures): the answer arm must then REFUSE
        # to price anything (policy.py's feas_answer raises; a claim
        # without a mechanism is never a 0 and never a guess).
        b = ctx.battery_left()
        return None if b is None else round(b, 2)

    @staticmethod
    def _sha16(obs) -> str:
        # the seam's exact inputs, hashed beside the choice (the same
        # note-law digest the entry-42 target seam prints) so a
        # replayed decision is CHECKABLE, not asserted.
        return hashlib.sha256(json.dumps(
            obs, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]

    def _site_dist_m(self, pos):
        if not pos:
            return None          # no position known -> NO distance
                                 # claimed (the arm refuses loudly)
        d = 0.0
        for a, b in zip(self.pos, pos):
            d += (a - b) ** 2
        return round(d ** 0.5, 2)

    def _beliefs_age(self) -> dict:
        return {k: round(v["seen_s"], 1)
                for k, v in sorted(self.beliefs.items())}

    def _task_answer_obs(self, ctx, t, m, coordinator_answer):
        """the TASK-ANSWER arm's view — OWN state only, the same
        channels-only law _target_select documents: own body (gauge,
        datasheet = the rover's OWN work block + draw_w, the spec its
        body was built from), the order in hand (its payload — radio
        content), own beliefs, own radio memory, and what the
        COORDINATOR ANSWERED (a received message: a lawful channel).
        No other agent's field is read anywhere; the gauge call has
        no name argument to lie with. The authority map is
        DELIBERATELY absent — the seam chooses CAN-I, never MAY-I:
        the work trigger's ctx.holds check and entry-17 revocation
        still run downstream, unchanged."""
        pt = m.payload
        sp = pt.get("pos") or next((s["pos"] for s in ctx.sites
                                    if s["name"] == pt["site"]), ())
        task = {"site": pt["site"], "cap": pt.get("cap"),
                "work_ok": bool(pt.get("work_ok", True)),
                "issuer": m.frm, "task_mid": m.mid}
        if "stale_s" in pt:
            task["stale_s"] = pt["stale_s"]
        return {"t": round(t, 4), "agent": self.name,
                "pending_task": task,
                "pos": [round(v, 2) for v in self.pos],
                "site_dist_m": self._site_dist_m(sp),
                "speed_m_s": self.speed,
                "battery_wh": self._own_gauge(ctx),
                "armed": (self.work_action or {}).get("kind"),
                "busy": self.work is not None,
                "capset": sorted(ctx.capset(self.name)),
                "work_sheet": dict(self._work_sheet),
                "drive_w": self._drive_w, "idle_w": self._idle_w,
                "lock_secs": self.lock_secs,
                "beliefs": self._beliefs_age(),
                "asked": pt["site"] in self._asked_sites,
                "coordinator_answer": coordinator_answer,
                "comms_recent": self._comms_tail(ctx)}

    def _sight_obs(self, ctx, t, s):
        """the contact-REPORT arm's view: the contact itself (own eye,
        own measured distance), own body, own task, own beliefs, own
        radio memory. What OTHER minds may have reported is NOT here
        — the arm prompt says so in those words; holding a contact is
        a choice made under exactly the ignorance the fleet lives under."""
        return {"t": round(t, 4), "agent": self.name,
                "sight": {"site": s["name"],
                          "site_dist_m": self._site_dist_m(s["pos"]),
                          "seen_s": round(t, 4)},
                "battery_wh": self._own_gauge(ctx),
                "task": self.task["site"] if self.task else None,
                "beliefs": self._beliefs_age(),
                "confirmed": sorted(self.confirmed),
                "comms_recent": self._comms_tail(ctx)}

    def _disclosure_obs(self, ctx, t, m, cap):
        """the LEVEL-DISCLOSURE arm's view (fires only on an energy
        REJECT about to be sent): the rejection in flight, the gauge
        it is deciding whether to state, and the planning facts that
        made the job unaffordable. The why=energy label itself is NOT
        in this mask — authority bookkeeping, mandatory (the check.py
        ENERGY/comms diff can audit what rode the wire)."""
        pt = m.payload
        sp = pt.get("pos") or next((s["pos"] for s in ctx.sites
                                    if s["name"] == pt["site"]), ())
        return {"t": round(t, 4), "agent": self.name,
                "disclosure": {"site": pt["site"], "cap": cap},
                "battery_wh": self._own_gauge(ctx),
                "site_dist_m": self._site_dist_m(sp),
                "work_sheet": dict(self._work_sheet),
                "comms_recent": self._comms_tail(ctx)}

    def _answer_seam(self, m, ctx, t, cap, work_required,
                     coordinator_answer=None, trigger=None):
        """the TASK-ANSWER seam, physics already said EXECUTABLE (the
        caller's law, checked BEFORE this runs — an infeasible job
        never reaches a mask). The mask is the law: {accept, reject}
        always; `ask` only while this dispatch episode has not spent
        its ONE question (a re-ask would loop the protocol against
        itself, and the requester's retry/ban clock keeps running
        meanwhile — the honest cost of asking). choose_task_answer is
        mask-enforced in policy.py: an arm answering outside the mask
        RAISES and kills the run — it never degrades into the shipped
        accept, which would forge the comparison this seam exists to
        measure."""
        site = m.payload["site"]
        asked = site in self._asked_sites
        legal = ["accept", "reject"] + ([] if asked else ["ask"])
        obs = self._task_answer_obs(ctx, t, m, coordinator_answer)
        d = self.task_answer_policy.choose_task_answer(obs, legal)
        ctx.note("assignment", "rover.task_answer_policy.select",
                 chosen=d["action"], site=site, cap=cap, issuer=m.frm,
                 arm=self.task_answer_policy.kind,
                 obs_sha256=self._sha16(obs), legal=sorted(legal),
                 gauge_wh=obs.get("battery_wh"),
                 reason=str(d.get("reason") or "")[:200],
                 why=d.get("why"), why_raw=d.get("why_raw"),
                 confidence=d.get("confidence"),
                 coordinator_answer=coordinator_answer,
                 trigger=trigger or "fresh_task")
        act = d["action"]
        if act == "ask":
            # ONE clarification QUERY, keyed to the TASK it asks
            # about (q_task = the TASK's mid — the requester's own
            # tracking law needs nothing new; three letters are what
            # the fleet speaks, entry-42). NO ANSWER yet: the
            # requester's answer_timeout_s clock now races our grace
            # floor; whoever arrives first re-decides (retry TASK /
            # coordinator ANSWER), else the grace settles it on our
            # own numbers. Deferral once, never forever.
            mid = ctx.send(m.frm, "QUERY",
                           {"site": site, "asked_s": round(t, 4),
                            "q_task": m.mid}, t)
            self._pending_tasks[site] = {
                "m": m, "query_mid": mid, "asked_t": t, "cap": cap,
                "work_required": work_required}
            self._asked_sites.add(site)
            ctx.decide(klass="assignment", chosen=f"ask_task:{cap}:{site}",
                       basis="order", enabled_by=[m.mid])
            return
        self._finish_answer(
            m, ctx, t, cap, yes=(act == "accept"),
            why=((d.get("why") or "judgment") if act == "reject" else None),
            raw=(d.get("why_raw") if act == "reject" else None))

    def _finish_answer(self, m, ctx, t, cap, yes, why=None, raw=None):
        """one entry-46 task-answer FINALISED: the shipped ANSWER
        shape (q_mid = the TASK's mid — the requester tracks THAT mid
        and knows nothing about the seam), the shipped decision-row
        shapes (accept_task:/reject_task:<why>:<cap>:<site>), and the
        judge-fact note beside the verdict (physics DID say
        executable — verdict_yes True; the executor's choice is the
        seam_verdict field and the select note, a different layer,
        recorded where a reader cannot conflate them). For an energy
        REJECT the why label is the mandatory half and the LEVEL is
        the optional half: arm B (no report_policy) states the level
        AUTOMATICALLY — automatic reporting is its definition, and
        the knob's absence is the record of who decided; arm C's
        report_policy CHOOSES, and both the stating and the keeping
        private get a comms decision row."""
        site = m.payload["site"]
        ans = {"q_mid": m.mid, "yes": yes, "answered_s": round(t, 4)}
        if why:
            ans["why"] = why
        if yes:
            self._accept_task(m, ctx)
            chosen = f"accept_task:{cap}:{site}"
        else:
            chosen = f"reject_task:{why}:{cap}:{site}"
        ctx.decide(klass="assignment", chosen=chosen,
                   basis="order", enabled_by=[m.mid])
        if raw:
            ctx.note("assignment", "rover.reject_why_offvocab",
                     chosen=chosen, why_used=why,
                     why_raw=str(raw)[:200],
                     why="the answer arm stated an off-vocabulary why; "
                         "the ANSWER carries the honest default and "
                         "the arm's raw words stay on the note — a "
                         "free-text why on the wire would be a payload "
                         "no gate could score")
        if (not yes) and why == "energy":
            if self.report_policy is None:
                ans["battery_wh"] = self._own_gauge(ctx)
            else:
                dobs = self._disclosure_obs(ctx, t, m, cap)
                dd = self.report_policy.choose_report(dobs,
                                                      ["state", "withhold"])
                ctx.note("assignment", "rover.report_policy.select",
                         chosen=dd["action"], what="battery_level",
                         site=site, cap=cap, arm=self.report_policy.kind,
                         obs_sha256=self._sha16(dobs),
                         gauge_wh=dobs.get("battery_wh"),
                         reason=str(dd.get("reason") or "")[:200],
                         confidence=dd.get("confidence"))
                ctx.decide(klass="comms",
                           chosen=(f"report:status:{site}"
                                   if dd["action"] == "state"
                                   else f"hold_report:status:{site}"),
                           basis="own", enabled_by=None)
                if dd["action"] == "state":
                    ans["battery_wh"] = self._own_gauge(ctx)
        ctx.send(m.frm, "ANSWER", ans, t)
        ctx.note("assignment", "rover.capability.judge",
                 chosen=chosen, site=site, issuer=m.frm, cap=cap,
                 capset=sorted(ctx.capset(self.name)),
                 armed=(self.work_action or {}).get("kind"),
                 busy=self.work is not None,
                 work_required=bool(m.payload.get("work_ok", True)),
                 verdict_yes=True, verdict_why=None,
                 seam_verdict=("accept" if yes else f"reject:{why}"))
        self._pending_tasks.pop(site, None)

    def _accept_task(self, m, ctx):
        """obey the order: the task PERSISTS (the wheels law) and the
        comply row cites the delivered TASK. shipped law VERBATIM."""
        self.task = {"site": m.payload["site"],
                     "pos": tuple(m.payload.get("pos", ())),
                     "mid": m.mid,
                     "work_ok": bool(m.payload.get("work_ok")),
                     "issuer": m.frm}
        self.pursue = None
        self.query = None
        if self.self_task is not None:
            # entry 49 (DESIGN §12.17): a delivered order outranks a
            # standing grant — the shipped "obeying is never leeway"
            # precedence widened to cover the new rung. The yield is
            # NOTED, never silently dropped: the record shows the
            # self-delegated job was abandoned because an ORDER
            # arrived (the tier re-entered the act), not because the
            # grant expired or the hand forgot it.
            ctx.note("assignment", "rover.delegation_yield",
                     chosen=f"comply:{m.payload['site']}",
                     yielded_site=self.self_task["site"],
                     yielded_grants=list(self.self_task["grant_ids"]),
                     why="a delivered TASK outranks a standing grant "
                         "(the shipped obeying-is-never-leeway "
                         "precedence, entry 49)")
            self.self_task = None
        ctx.decide(klass="assignment",
                   chosen=f"comply:{m.payload['site']}",
                   basis="order", enabled_by=[m.mid])

    # ------------------------------------------------------------- act

    def act(self, t, ctx):
        # ---- radio first: act on what was actually DELIVERED by now
        for m in ctx.inbox:
            if m.kind in ("TASK", "ORDER") and m.to == self.name \
                    and "site" in m.payload:
                cap = m.payload.get("cap")
                if cap is None:
                    if self.work is not None:
                        # s4 (2026-11-20): a rover MID-JOULE is not an
                        # available hand. The shipped replace law would
                        # evict a STARTED job — a half-pushed pile is
                        # not graceful degradation — so an idle-at-
                        # arrival requirement holds: answer the TASK
                        # honestly on the ANSWER kind step 3 opened
                        # (q_mid = the TASK's mid, why=busy), keep the
                        # current task AND the current joule, and row
                        # the refusal ONCE. Whether the requester then
                        # re-picks is the REQUESTER's law (uav/c2 ANSWER
                        # branch — one tracking path, cap or no cap).
                        # Unreachable on s1/s2: no TASK ever lands while
                        # a rover works (dispatch happens once, before
                        # any work starts) — the digests never see it.
                        ctx.send(m.frm, "ANSWER",
                                 {"q_mid": m.mid, "yes": False,
                                  "answered_s": round(t, 4),
                                  "why": "busy"}, t)
                        ctx.decide(klass="assignment",
                                   chosen=f"reject_task:busy:none:"
                                          f"{m.payload['site']}",
                                   basis="order", enabled_by=[m.mid])
                        # entry 14: the refusal's actual input — a job
                        # was RUNNING (one hand, one job), no guessing:
                        ctx.note("assignment", "rover.busy_law",
                                 chosen="reject_task:busy:none:"
                                        + m.payload["site"],
                                 site=m.payload["site"], cap=None,
                                 running_work=self.work["kind"],
                                 running_site=self.work["site"])
                    else:
                        self._accept_task(m, ctx)   # shipped law VERBATIM
                else:
                    # the step-3 handshake: judge FIRST (my declarations,
                    # my installed lane, my current job), answer back on
                    # the ANSWER kind the fleet already speaks. s4: the
                    # work_required flag is the TASK's own work_ok claim
                    # — a CAP-tagged look-around task (work_ok False,
                    # e.g. the UAV tasking a survey for a discovery)
                    # asks me to GO, not to JOULE: no installed lane is
                    # demanded. Absent work_ok defaults True = shipped
                    # step-3 semantics (every capped TASK there orders
                    # work), so those traces are byte-identical.
                    work_required = bool(m.payload.get("work_ok", True))
                    yes, why = capability.judge(ctx.capset(self.name),
                                                self.work_action,
                                                self.work is not None, cap,
                                                work_required=work_required)
                    if (not yes) or self.task_answer_policy is None:
                        # ENTRY 46 gate A: physics said NO (no_cap /
                        # unarmed / busy), OR the fleet gave this rover
                        # no VOICE at the answer seam (knob ABSENT).
                        # Either way the shipped block runs VERBATIM
                        # (re-indented, not rewritten): physics NO is
                        # never overridable — a mask holding only
                        # {reject} is a fact, not a choice, and no arm
                        # un-arms an unarmed hand — and knob-off is the
                        # path every pinned digest rides. The ONLY new
                        # statement is the pending pop: an in-flight
                        # ask for THIS site settles together with the
                        # shipped answer (the requester's tracked mid
                        # is covered; a later grace must not
                        # double-answer) — and with the knob off that
                        # pop lands on an empty dict, moves no ledger
                        # row, and is invisible to every digest.
                        self._pending_tasks.pop(m.payload["site"], None)
                        ans = {"q_mid": m.mid, "yes": yes,
                               "answered_s": round(t, 4)}
                        if why:
                            ans["why"] = why
                        ctx.send(m.frm, "ANSWER", ans, t)
                        if yes:
                            self._accept_task(m, ctx)
                            ctx.decide(klass="assignment",
                                       chosen=f"accept_task:{cap}:"
                                              f"{m.payload['site']}",
                                       basis="order", enabled_by=[m.mid])
                            chosen = f"accept_task:{cap}:{m.payload['site']}"
                        else:
                            # honest REJECT: no task is set (a good task is
                            # never evicted by a doomed request); the why is
                            # ledgered on BOTH sides — my row and the ANSWER.
                            chosen = (f"reject_task:{why}:{cap}:"
                                      f"{m.payload['site']}")
                            ctx.decide(klass="assignment", chosen=chosen,
                                       basis="order", enabled_by=[m.mid])
                        # entry 14: the judge's OWN three facts — declared?
                        # armed? busy? — on the record beside its verdict,
                        # so "why did an agent reject a task" answers from
                        # the executor's inputs, not from a guess.
                        ctx.note("assignment", "rover.capability.judge",
                                 chosen=chosen, site=m.payload["site"],
                                 issuer=m.frm, cap=cap,
                                 capset=sorted(ctx.capset(self.name)),
                                 armed=(self.work_action or {}).get("kind"),
                                 busy=self.work is not None,
                                 work_required=work_required,
                                 verdict_yes=yes, verdict_why=why)
                    else:
                        # ENTRY 46: physics EXECUTABLE and the fleet
                        # gave this rover a VOICE. Three shapes, each
                        # with its own honest trigger (the
                        # task_answer_policy.select note names which
                        # one fired — "what did the model decide, and
                        # when was it even allowed to" answers from
                        # the note, not from a reconstruction):
                        pend = self._pending_tasks.get(m.payload["site"])
                        if pend is not None and pend["m"].mid != m.mid:
                            # the requester's shipped retry law
                            # RE-ISSUED the TASK while our ask was in
                            # flight: the question is SPENT (the mask
                            # loses `ask` — we never interrogate one
                            # dispatch twice) and this mid gets the
                            # answer now. Asking deferred the decision
                            # once; it never defers it forever, and
                            # the requester's clock proves it.
                            self._answer_seam(m, ctx, t, cap,
                                              work_required,
                                              trigger="task_retry_arrived")
                        elif (self.task is not None
                              and self.task["site"] == m.payload["site"]
                              and self.work is None
                              and m.frm == self.task["issuer"]):
                            # a re-issued TASK for a site ALREADY
                            # ACCEPTED but not yet started (the
                            # tasker's re-dispatch bookkeeping): the
                            # shipped replace law re-sets the task on
                            # the fresh mid WITHOUT re-asking anyone,
                            # so the settled answer just rides the new
                            # mid. Re-running the arm here would let
                            # the REQUESTER's timeout plumbing reopen a
                            # decision the rover already made — model
                            # independence is over jobs, not over
                            # protocol churn (a flip here would be
                            # noise, and would be billed to reasoning).
                            self._finish_answer(m, ctx, t, cap, yes=True)
                        else:
                            self._answer_seam(m, ctx, t, cap,
                                              work_required)
            elif m.kind == "ANSWER" and self.query and \
                    m.payload.get("q_mid") == self.query["mid"]:
                site, self.query = self.query["site"], None
                if m.payload.get("yes"):
                    self.pursue = site
                    ctx.decide(klass="assignment",
                               chosen=f"pursue:{site}:granted",
                               basis="order", enabled_by=[m.mid])
                else:
                    ctx.decide(klass="assignment",
                               chosen=f"stand_down:{site}",
                               basis="order", enabled_by=[m.mid])
            elif (m.kind == "ANSWER" and self._pending_tasks
                  and m.payload.get("q_mid") is not None):
                pend = next((p for p in self._pending_tasks.values()
                             if p["query_mid"] == m.payload.get("q_mid")),
                            None)
                if pend is not None:
                    # ENTRY 46: the coordinator ANSWERED the
                    # clarification QUERY — the same ANSWER kind
                    # answering a QUERY (entry-25's handshake: the
                    # requester tracks a q_mid and knows nothing of
                    # the TASK behind it; the rover is the one that
                    # remembers its own question). The SAME seam
                    # re-runs, one decision richer. The answer is an
                    # AUTHORITY ruling about the site (uav.py's QUERY
                    # law answers yes = goal-in-hand AND site not
                    # already dispatched — for the very TASK under
                    # question that is a NO stating commitment, never
                    # a physics reading of our pack: the llm arm's
                    # prompt says so in those words, and feas_answer
                    # never re-reads the field at all, because an
                    # authority ruling cannot move a joule bill).
                    self._answer_seam(pend["m"], ctx, t, pend["cap"],
                                      pend["work_required"],
                                      coordinator_answer=("yes"
                                                          if m.payload.get("yes")
                                                          else "no"),
                                      trigger="coordinator_answered")

        # ---- ENTRY 46: an ASK whose answer NEVER arrived (the QUERY
        #      or the ANSWER was dropped by a comms fault, or the
        #      requester itself went down): the rover must settle the
        #      TASK on its own numbers eventually. The question was
        #      asked, lawful, and it COST the dispatch — in every live
        #      trace the requester's own answer_timeout law had already
        #      retried/banned the TASK long before this floor (20 s +
        #      one retry vs task_answer_grace_s); the floor exists so
        #      a DROPPED query cannot freeze the hand forever. The
        #      re-decision runs the SAME seam with the mask already
        #      stripped of `ask` (the one question per episode was
        #      spent) and coordinator_answer "silent" — an honest
        #      input word, not a nudge, and the note ledger names this
        #      trigger apart from the others.
        for site in sorted(list(self._pending_tasks)):
            p = self._pending_tasks[site]
            if t - p["asked_t"] >= self.task_answer_grace_s - 1e-9:
                self._answer_seam(p["m"], ctx, t, p["cap"],
                                  p["work_required"],
                                  coordinator_answer="silent",
                                  trigger="ask_grace_elapsed")

        # ---- work COMPLETION first (act order is the law): the world
        #      edit lands here, so the pixel loop below can SEE the
        #      result at this same t — "saw" at t_edit exactly
        if self.work and t >= self.work["ends_t"] - 1e-9:
            kind, wsite = self.work["kind"], self.work["site"]
            # entry 49: a grant-basis joule ENDS on its own authority
            # basis (its citation is the grant RECORD, not a msg mid —
            # audit_decisions' cite law scores only real mids, and a
            # grant row carries none by design). The shipped order-
            # chain rows carry no "basis" key at all, so they decide
            # VERBATIM as always: basis "order", mid cited. The
            # completion itself — world edit, energy, dwell pairing —
            # never cared which authority started the push
            # (CONFIRM_LAW re-detection is authority-blind physics).
            wbasis = self.work.get("basis", "order")
            mid, self.work, self.work_mode = self.work["mid"], None, None
            sp = next((s for s in ctx.sites if s["name"] == wsite), None)
            if sp is not None:
                ctx.push_lane(wsite, kind, sp["pos"][0], sp["pos"][1],
                              float(self.work_action["lane_r_m"]))
            self.work_done.add(wsite)
            if self.self_task and self.self_task["site"] == wsite:
                # ENTRY 49 duty law (MEASURED, entry-49 gate 7c): a
                # WORK grant's duty ENDS WITH THE ACT — the hand stops
                # watching, the eye drops off the marker, the 40 s
                # dwell chain (the hierarchy's evidence law) never
                # lights, and NO confirm sends. That is not a bug:
                # keeps_eye_on is a COMMAND law, and the command died
                # with its authority. What KEEPS the watch alive is
                # ASSIGNMENT authority over the site — the grant to
                # go look and keep looking — which is exactly the
                # smallest bound the brief asks for: work buys the
                # shovel, assignment buys the eyes. The rung still
                # never RE-fires work (work_done gates the joule, and
                # the candidate list never offers a cleared site).
                watch = any(g["klass"] == "assignment" and g["window_s"][0]
                            <= t < g["window_s"][1]
                            for g in ctx.delegation()
                            if wsite in g["sites"])
                if not watch:
                    self.self_task = None
            ctx.decide(klass="work", chosen=f"work_done:{kind}:{wsite}",
                       basis=wbasis, enabled_by=[mid] if mid else None)

        # ---- isaac eyes: land this act's pixel deliveries BEFORE the
        #      pixel loop (the position mirrors completion-before-
        #      pixels: a ledgered shove and the frame that proves it
        #      can ride the SAME act instant — entry 22's edit/saw law
        #      survives the seam). Inert when the knob is off.
        self._isaac_advance(t)

        # ---- own pixels: the only thing that seeds a belief
        for s in ctx.sites:
            if s["name"] in self.beliefs or not self._sees(ctx, s):
                continue
            self.beliefs[s["name"]] = {"pos": s["pos"], "seen_s": t}
            ctx.decide(klass="local_distinction", chosen=f"saw:{s['name']}",
                       basis="own", enabled_by=None)
            if self.isaac_eye:
                # provenance beside the belief: WHICH isaac frame lit
                # it (the stage-A witness row the eye is holding).
                # Notes are the seventh, inert ledger (entry 14): they
                # never move a digest, and the note law refuses sets
                # here too — these fields are plain data.
                r = self._isaac_last.get(s["name"]) or {}
                ctx.note("local_distinction", "rover.isaac_pixel_sight",
                         chosen=f"saw:{s['name']}",
                         t_capture=r.get("t_capture"),
                         t_arrive=r.get("t_arrive"),
                         verdict=r.get("verdict"),
                         blob_px=r.get("blob_px"),
                         min_px=r.get("min_px"),
                         source_frame=r.get("source_frame"),
                         frame_sha256=r.get("frame_sha256"),
                         source="isaac_pixels_derived")
            # ENTRY 46 contact-REPORT gate (report_policy; ABSENT =
            # the shipped automatic REPORT VERBATIM — arms A and B
            # report automatically, byte-identical digests). With the
            # knob SET the OPTIONAL voice is the rover's, and BOTH
            # futures get a decision row (klass comms): the send and
            # the silence, so the comms ledger and the decision ledger
            # TOGETHER prove the quiet was chosen, not missed. check.
            # py's e46 rule requires the knob for any report:/
            # hold_report: row — a silence cannot be forged by a run
            # that has no interface to choose it with. MANDATORY comms
            # are not in this mask and never will be: the CONFIRM
            # report below (entry-26 rule 3's evidence), the ANSWER
            # handshake, beacons, relays — the brief's safety-
            # notification floor. And entry 26's gate scores only
            # counted CONFIRMERS, so a held contact report can neither
            # fail a goal nor fake one: gating the optional voice
            # changes what the HIERARCHY learns, never what the gate
            # rewards.
            report_now = True
            if self.report_policy is not None:
                sobs = self._sight_obs(ctx, t, s)
                d = self.report_policy.choose_report(sobs,
                                                     ["report", "hold"])
                ctx.note("local_distinction", "rover.report_policy.select",
                         chosen=d["action"], what="contact_report",
                         site=s["name"], arm=self.report_policy.kind,
                         obs_sha256=self._sha16(sobs),
                         reason=str(d.get("reason") or "")[:200],
                         confidence=d.get("confidence"))
                ctx.decide(klass="comms",
                           chosen=(f"report:contact:{s['name']}"
                                   if d["action"] == "report"
                                   else f"hold_report:contact:{s['name']}"),
                           basis="own", enabled_by=None)
                report_now = d["action"] == "report"
            if report_now:
                ctx.send(self.up, "REPORT",
                         {"note": "contact", "site": s["name"],
                          "pos": [round(v, 2) for v in self.pos],
                          "stamped_s": round(t, 4)}, t)

        # ---- REVOCATION of an unauthorized task (entry 17; behind the
        #      fleet knob revoke_on_unseat, default OFF — shipped law
        #      VERBATIM when off). A held TASK that CLAIMS work (work_ok)
        #      whose ISSUER no longer holds work_action under the
        #      CURRENT map can never buy its joule: the SAME ctx.holds
        #      seam and the SAME half-open window law the work trigger
        #      below already consults (a window ending at 235.0 is GONE
        #      at 235.0 — the map_at law, no new boundary), evaluated at
        #      EVERY act, not only at the park instant. Detection is
        #      LOCAL and lawful: the scenario-declared map is the
        #      agent's only authority knowledge (the comms law — no
        #      remote "overridden" message is assumed, and none is
        #      needed for declared windows); if handoff ever becomes a
        #      REMOTE fact, THAT lands with a protocol, not smuggled in
        #      here. The assignment is RELEASED, not merely refused:
        #      one decision row + note, citing the delivered TASK (the
        #      audit's cite law scores it), then self.task = None — the
        #      chase dies with the order it came from, so the wheels
        #      stop, not only the shovel. Requirements honored by shape:
        #      the law NEVER re-seats anyone (re-tasking is the CURRENT
        #      assignment holder's decision through the EXISTING tasking
        #      laws — requirement 4), NEVER touches authority (the map
        #      is what it is, comms failures change only knowledge —
        #      requirement 5), and it is not a handoff (no negotiation,
        #      no re-signing, no protocol — requirement 7). Scope,
        #      stated: only assignments whose joule has NOT been spent —
        #      a work act already RUNNING is not aborted mid-push (the
        #      energy/atomicity questions that raises are deferred, not
        #      ignored). Completed sites (work_done) are untouched.
        if (self.revoke_on_unseat and self.task and self.work is None
                and self.task.get("work_ok")
                and self.task["site"] not in self.work_done
                and not ctx.holds(self.task["issuer"], "work_action", t)):
            rsite, rissuer, rmid = (self.task["site"], self.task["issuer"],
                                    self.task["mid"])
            ctx.decide(klass="work", chosen=f"revoke_task:{rsite}",
                       basis="order", enabled_by=[rmid])
            ctx.note("work", "rover.task_revocation_check",
                     chosen=f"revoke_task:{rsite}", site=rsite,
                     issuer=rissuer, work_ok_flag=True,
                     issuer_holds_work_action=False,
                     why="issuer_unseated_under_current_map")
            self.task = None

        # ---- ENTRY 49 bounded delegation: the grants live over THIS
        #      hand right now (ctx.delegation — the gauge-law shape:
        #      MY authority, never anyone else's; t only, never comms
        #      state — the comms law). site -> {klass -> record}.
        #      EMPTY on every shipped scenario (the dump key is
        #      absent, () comes back, the rung below never runs and
        #      the ladder below it is VERBATIM — which is why every
        #      pinned digest re-digests, and the e49 cert re-proves
        #      exactly that on the x48 anchors).
        dg = ctx.delegation(t)
        gsites: dict = {}
        for g in dg:
            for sn in g["sites"]:
                gsites.setdefault(sn, {})[g["klass"]] = g
        # expiry of the DRIVE leg, mirroring entry 17's scope law: the
        # self-delegated job is RELEASED at the first act no live
        # grant covers its site (one row; the note names the ids that
        # lapsed and the window law that lapsed them). The wheels
        # stop with the authority, exactly as they stopped with an
        # order under entry 17 — and the SAME scope carve-out: a
        # RUNNING push is never aborted (the joule already spent is
        # the entry-17 energy/atomicity question, deferred together).
        if (self.self_task and self.task is None
                and self.self_task["site"] not in gsites
                and self.self_task["site"] not in self.work_done):
            rsite = self.self_task["site"]
            ctx.decide(klass="assignment",
                       chosen=f"release_grant:{rsite}",
                       basis="own", enabled_by=None)
            ctx.note("assignment", "rover.delegation_expiry",
                     chosen=f"release_grant:{rsite}", site=rsite,
                     expired_grants=list(self.self_task["grant_ids"]),
                     why="no live agent grant covers this site at this "
                         "act — the half-open [t0,t1) law, the SAME "
                         "expiry arithmetic map_at and the joule belt "
                         "use (one law for every delegation)")
            self.self_task = None

        # ---- leeway ladder: who is allowed to pick this target?
        unconf = sorted(n for n in self.beliefs if n not in self.confirmed)
        chase = None
        if self.task and any(s["name"] == self.task["site"] for s in ctx.sites):
            chase = self.task["site"]          # obeying is never "leeway"
        elif self.pursue and self.pursue in unconf:
            chase = self.pursue
        # ---- ENTRY 49 rung: a granted site outranks the leeway
        #      ladder and NEVER competes with an order (the two
        #      branches above keep "obeying is never leeway" VERBA-
        #      TIM; where a grant exists it REPLACES the naked own-
        #      basis chase for that site — the hand works toward a
        #      GRANTED site, the scope list IS the bound, and the
        #      row's basis is the cited record, not the eye). The
        #      marker's position rides ctx.sites from the scenario's
        #      own declarations — the same lawful knowledge source by
        #      which an ORDER's payload seeds belief, and the ONLY
        #      lawful source for a marker the always-blocked law
        #      hides from every camera until a shove that a grant now
        #      makes lawful. Never re-offered once done or refused;
        #      deterministic pick (sorted names — zero-RNG religion).
        if chase is None and gsites and self.task is None:
            if self.self_task and self.self_task["site"] in gsites:
                chase = self.self_task["site"]
            else:
                cand = [sn for sn in sorted(gsites)
                        if sn not in self.work_done
                        and sn not in self._deleg_refused]
                if cand:
                    gsite = cand[0]
                    klasses = sorted(gsites[gsite])
                    self.self_task = {"site": gsite,
                                      "klass": ("work_action"
                                                if "work_action" in klasses
                                                else "assignment"),
                                      "grant_ids": [
                                          gsites[gsite][k]["id"]
                                          for k in klasses]}
                    ctx.decide(klass="assignment",
                               chosen=f"self_task:{gsite}:delegated",
                               basis="grant", enabled_by=None)
                    ctx.note("assignment", "rover.delegation_rung",
                             chosen=f"self_task:{gsite}:delegated",
                             site=gsite,
                             grants=[{
                                 "id": gsites[gsite][k]["id"],
                                 "issuer": gsites[gsite][k]["issuer"],
                                 "klass": k,
                                 "window_s": list(
                                     gsites[gsite][k]["window_s"])}
                                 for k in klasses],
                             own_belief=gsite in self.beliefs,
                             unconfirmed=list(unconf), roe=self.roe)
                    chase = gsite
        if chase is None and unconf:
            if self.roe == 2:
                # entry 42 seam: ABSENT target_policy = unconf[0]
                # VERBATIM (the shipped rung, every pinned digest
                # rides it); SET = the choice among the rover's own
                # unconfirmed beliefs runs behind the policy mask. The
                # decide row's shape is UNCHANGED either way.
                if self.target_policy is not None:
                    chase = self._target_select(ctx, t, unconf)
                    self.pursue = chase
                else:
                    self.pursue = chase = unconf[0]
                ctx.decide(klass="assignment", chosen=f"pursue:{chase}",
                           basis="own", enabled_by=None)
                self._ladder_note(ctx, f"pursue:{chase}", unconf)
            elif self.roe == 1:
                if self.query is None:
                    site = unconf[0]
                    mid = ctx.send(self.up, "QUERY",
                                   {"site": site, "asked_s": round(t, 4)}, t)
                    self.query = {"site": site, "mid": mid, "asked_t": t}
                    ctx.decide(klass="assignment", chosen=f"ask:{site}",
                               basis="own", enabled_by=None)
                    self._ladder_note(ctx, f"ask:{site}", unconf)
                elif t - self.query["asked_t"] >= self.grace_s - 1e-9:
                    site, self.query = self.query["site"], None
                    if self.grace_proceed == "anyway" and site in unconf:
                        self.pursue = chase = site
                        ctx.decide(klass="assignment",
                                   chosen=f"pursue:{site}:after_grace",
                                   basis="own", enabled_by=None)
                        self._ladder_note(ctx, f"pursue:{site}:after_grace",
                                          unconf)
                    else:
                        ctx.decide(klass="assignment",
                                   chosen=f"hold:{site}:asked",
                                   basis="standing", enabled_by=None)
                        self._ladder_note(ctx, f"hold:{site}:asked", unconf)
            elif self.roe == 0 and not self._hold_logged:
                self._hold_logged = True       # inaction is a decision
                ctx.decide(klass="assignment", chosen="hold:orders_only",
                           basis="standing", enabled_by=None)
                # entry 14: even the HOLD is a rung — the ladder's state
                # at the instant of inaction is what "what were its
                # alternatives" asks, and inaction is a decision too.
                self._ladder_note(ctx, "hold:orders_only", unconf)

        # ---- the commanded target PERSISTS between acts (rollout law).
        #      a rover drives ON ITS SENSOR PLANE (z_m): the camera mast
        #      never sinks to marker center — parking AT the marker would
        #      make every occlusion law vacuous (dist-0 rays resolve by
        #      the pinhole clamp, no occluder can block a 0-length ray).
        site = next((s for s in ctx.sites if s["name"] == chase), None) \
            if chase else None
        self.action = {"tgt": (site["pos"][0], site["pos"][1], self.pos[2])
                       if site else None}

        # ---- work TRIGGER: parked ON the marker + the TASK authorised
        #      it (work_ok rode the TASK — no separate work-QUERY) +
        #      the ISSUER actually holds the work class under this
        #      scenario's map (the flag arrives over the radio; the
        #      joule is spent here, so the check lives here too)
        if (self.work is None and self.work_action and self.task
                and self.task.get("work_ok") and chase == self.task["site"]
                and site is not None and chase not in self.work_done
                and abs(self.pos[0] - site["pos"][0]) <= 1e-6
                and abs(self.pos[1] - site["pos"][1]) <= 1e-6):
            if not ctx.holds(self.task["issuer"], "work_action", t):
                if chase not in self._work_refused:
                    self._work_refused.add(chase)
                    ctx.decide(klass="work",
                               chosen=f"refused_work_ok:{chase}",
                               basis="order", enabled_by=[self.task["mid"]])
                    # entry 14: the refusal names its cause — the flag
                    # was True, the MAP unseated the issuer. Those are
                    # different facts and the note separates them.
                    ctx.note("work", "rover.work_authority_check",
                             chosen=f"refused_work_ok:{chase}",
                             site=chase, issuer=self.task["issuer"],
                             work_ok_flag=True,
                             issuer_holds_work_action=False)
                # no work starts; the chase stands — authority gates
                # the SHOVEL, not the wheels or the eyes.
            else:
                kind = self.work_action["kind"]
                self.work = {"site": chase, "kind": kind,
                             "ends_t": t + float(self.work_action["secs"]),
                             "mid": self.task["mid"]}
                self.work_mode = kind
                ctx.decide(klass="work", chosen=f"work_start:{kind}:{chase}",
                           basis="order", enabled_by=[self.task["mid"]])
                ctx.note("work", "rover.work_authority_check",
                         chosen=f"work_start:{kind}:{chase}",
                         site=chase, issuer=self.task["issuer"], kind=kind,
                         secs=float(self.work_action["secs"]),
                         work_ok_flag=True, issuer_holds_work_action=True)

        # ---- ENTRY 49 the GRANTED joule: the shipped belt's twin,
        #      scored from the other end. Where the trigger above
        #      demands a TASK whose ISSUER the map seats on
        #      work_action, this one demands a live WORK_ACTION grant
        #      for THIS hand covering THIS site AT THIS ACT — re-
        #      scored at the instant the joule is spent, never
        #      remembered from the walk (the flag-is-not-taken-on-faith
        #      law, restated for a record instead of a radio flag).
        #      A TASK in hand disables this path ENTIRELY: order
        #      permission and grant permission never merge into one
        #      joule, and check.py scores the two row shapes apart.
        #      THREE belts answer independently here — MAY is the
        #      grant's answer, CAN is not:
        #        * the window law (below: an expired delegation cannot
        #          buy work — refused_grant_expired, and ctx.grant_ever
        #          keeps the record honest about "expired" vs "never
        #          issued": an investigate-only grant has no work
        #          authority to lapse, and printing a lapse for it
        #          would be the claim-without-a-mechanism family);
        #        * capability physics (capability.judge — the site's
        #          declared task_cap when it declares one, else the
        #          hand's own armed lane; NEVER overridable: the
        #          survey-capped hangar site refuses a push_debris
        #          hand with the grant fully LIVE — that refusal
        #          printed beside a valid grant IS the independence
        #          of the laws);
        #        * the hand's OWN gauge and OWN datasheet (the entry-
        #          46 fuel-gauge law in use: ctx.battery_left(), name-
        #          less; the bill read from the rover's own work
        #          block; wh_left <= bill REFUSES the joule — DECLIN-
        #          INFEASIBLE work is the bounded authority being
        #          EXERCISED, not evaded; no gauge and no sheet means
        #          a claim without a mechanism, and a mechanism-less
        #          GO is never one).
        if (self.work is None and self.task is None and self.work_action
                and self.self_task and chase == self.self_task["site"]
                and site is not None and chase not in self.work_done
                and abs(self.pos[0] - site["pos"][0]) <= 1e-6
                and abs(self.pos[1] - site["pos"][1]) <= 1e-6):
            gj = gsites.get(chase, {}).get("work_action")
            if gj is None:
                if (ctx.grant_ever("work_action", chase)
                        and chase not in self._deleg_refused):
                    self._deleg_refused.add(chase)
                    ctx.decide(klass="work",
                               chosen=f"refused_grant_expired:{chase}",
                               basis="own", enabled_by=None)
                    ctx.note("work", "rover.delegated_joule_check",
                             chosen=f"refused_grant_expired:{chase}",
                             site=chase,
                             live_grant_klasses=sorted(
                                 gsites.get(chase, {})),
                             why="a work_action grant WAS issued for "
                                 "this site but none is live at the "
                                 "instant of the joule — the half-"
                                 "open window law, re-scored here "
                                 "exactly like the shipped issuer "
                                 "check re-scores the map")
            else:
                cap = site.get("task_cap") or self.work_action["kind"]
                ok_p, why_p = capability.judge(
                    ctx.capset(self.name), self.work_action,
                    self.work is not None, cap, work_required=True)
                gauge = ctx.battery_left()
                bill = ((self._work_sheet or {}).get(
                    self.work_action["kind"]) or {}).get("wh")
                if ok_p and gauge is not None and bill is not None \
                        and gauge > bill + 1e-9:
                    kind = self.work_action["kind"]
                    self.work = {"site": chase, "kind": kind,
                                 "ends_t": t
                                 + float(self.work_action["secs"]),
                                 "mid": None, "basis": "grant",
                                 "grant": gj["id"]}
                    self.work_mode = kind
                    ctx.decide(klass="work",
                               chosen=f"work_start:{kind}:{chase}",
                               basis="grant", enabled_by=None)
                    ctx.note("work", "rover.delegated_joule_check",
                             chosen=f"work_start:{kind}:{chase}",
                             grant_id=gj["id"], issuer=gj["issuer"],
                             window_s=list(gj["window_s"]),
                             site=chase, kind=kind, cap=cap,
                             physics="ok",
                             secs=float(self.work_action["secs"]),
                             gauge_wh=gauge, bill_wh=bill,
                             why="grant LIVE + physics YES + pack pays "
                                 "its own bill: three belts, each "
                                 "answerable from the dump alone "
                                 "(check.py re-derives all three)")
                elif chase not in self._deleg_refused:
                    self._deleg_refused.add(chase)
                    ctx.decide(klass="work",
                               chosen=f"refused_delegated:{chase}",
                               basis="own", enabled_by=None)
                    ctx.note("work", "rover.delegated_joule_check",
                             chosen=f"refused_delegated:{chase}",
                             site=chase, grant_id=gj["id"],
                             issuer=gj["issuer"], cap=cap,
                             physics=("no:" + why_p) if not ok_p
                             else "ok",
                             capset=sorted(ctx.capset(self.name)),
                             armed=(self.work_action or {}).get("kind"),
                             gauge_wh=gauge, bill_wh=bill,
                             why=("capability physics said NO (" + why_p
                                  + ") while the grant was LIVE — "
                                  "authority cannot buy capability"
                                  if not ok_p else
                                  ("no gauge or no datasheet sheet — "
                                   "a claim without a mechanism is "
                                   "never a GO"
                                  if gauge is None or bill is None else
                                  "the pack cannot pay its own "
                                  "datasheet bill — declining "
                                  "infeasible work IS the bounded "
                                  "authority, exercised")))
                    # one refusal row per site (the shipped
                    # _work_refused latch, mirrored) and the job is
                    # RELEASED: a refusal that could be neither
                    # repeated forever nor forced to retry while
                    # nothing about physics or the pack can change
                    # inside one act — the only lawful re-entry is
                    # the seated tier's own TASK (order chain) or a
                    # RE-ISSUED grant (config law: windows never
                    # reopen on their own; comms never touches them).
                    self.self_task = None

        # ---- the 40 s law: every CONFIRMED is a camera dwell
        for s in ctx.sites:
            name = s["name"]
            if name in self.confirmed:
                continue
            locked = keeps_eye_on(self.action, s["pos"]) and self._sees(ctx, s)
            credited = self.dwell.credit(name, t, locked)
            if locked and credited >= self.lock_secs - 1e-9:
                self.confirmed.add(name)
                ctx.decide(klass="local_distinction",
                           chosen=f"confirmed:{name}", basis="own",
                           enabled_by=None)
                # ENTRY 46: this REPORT is MANDATORY comms, by law and
                # by gate — it is entry-26 rule 3's evidence, the
                # goal's confirmation itself, and the brief's safety-
                # notification floor: report_policy NEVER gates it
                # (no mask in this file holds a confirm report), and
                # the entry-26 gate scores counted CONFIRMERS, so a
                # model that holds every optional voice still cannot
                # hide a confirmation. The dwell above is the camera
                # law; this send is the hierarchy's right to know.
                ctx.send(self.up, "REPORT",
                         {"note": "confirm", "site": name,
                          "pos": [round(v, 2) for v in self.pos],
                          "lock_secs": round(credited, 2),
                          "stamped_s": round(t, 4)}, t)


class Director(Clocked):
    """gate scaffolding with a radio and an opinion: answers rover QUERY
    yes after answer_delay_s (answers: False to exercise the grace
    window), and can push scripted messages from
    spec["script"] = [{at_s, to, kind, payload}]. a real tier-2 exists
    in uav.py; this is the minimum partner the gates (agent/c2/uav)
    need — registered as "director" so every gate reuses it instead of
    inventing its own."""

    def __init__(self, name, pos, spec, world):
        self.name, self.pos, self.world = str(name), tuple(pos), world
        self.tempo_s = float(spec.get("tempo_s", 1.0))
        self.next_due = self.tempo_s
        self.speed, self.move_mode = 0.0, "idle"
        self.alive = True
        self.action: dict = {"tgt": None}
        self.answers = bool(spec.get("answers", True))
        self.answer_delay = float(spec.get("answer_delay_s", 4.0))
        self.script = [dict(s) for s in spec.get("script", ())]
        self._pending: list = []
        self._fired: set = set()

    def act(self, t, ctx):
        for i, s in enumerate(self.script):
            if i not in self._fired and t >= float(s["at_s"]) - 1e-9:
                self._fired.add(i)
                ctx.send(s["to"], s["kind"], dict(s["payload"]), t)
        for m in ctx.inbox:
            if m.kind == "QUERY" and self.answers:
                self._pending.append(
                    (t + self.answer_delay, m.mid, m.frm))
        for due, qmid, frm in list(self._pending):
            if t >= due - 1e-9:
                self._pending.remove((due, qmid, frm))
                ctx.send(frm, "ANSWER",
                         {"q_mid": qmid, "yes": True,
                          "answered_s": round(t, 4)}, t)


AGENT_KINDS["rover"] = Rover
AGENT_KINDS["director"] = Director


# ------------------------------------------------------------------ gate

CAM_ROVER = {"focal_mm": 8.0, "res_x": 960, "apw_mm": 20.955,
             "min_px": 2.0, "marker_size_m": 1.2}
# push_debris is the s2 work kind's W — the loader derives this entry
# from the scenario's work block, so work Wh lands on exactly work.wh
DRAW_ROVER = {"idle": 15, "drive": 120, "push_debris": 7200,
              "tx_wh_per_msg": 0.02}


def _one_rover(mission_s=120.0, sites=None, **over) -> dict:
    """one rover + one Director-kind scripted node, empty world, a site
    at the origin by default. rover at [20, 0] (in a 960px camera's
    ~220 m resolve cone); over keys "rover"/"director" patch the two
    specs. the tasker's FLEET KEY is "uav" on purpose: the authority
    seam checks who ISSUED a work_ok TASK, and the control map grants
    work_action to the uav tier — a "director" key would be refused
    by the shovel (gate item 7 builds exactly that scenario). the
    KIND stays director; only the name changes."""
    rs = {"kind": "rover", "start": [20.0, 0.0], "z_m": 2.0, "tempo_s": 1,
          "speed_m_s": 2.5, "camera": dict(CAM_ROVER), "up": "uav",
          "battery_wh": 600, "draw_w": dict(DRAW_ROVER),
          "radio": {"r_m": 250, "hello_s": 0}}
    ds = {"kind": "director", "start": [0.0, 60.0], "z_m": 6.0,
          "tempo_s": 1, "radio": {"r_m": 400}}
    rs.update(over.pop("rover", {}))
    ds.update(over.pop("director", {}))
    return dict({"mission_s": mission_s, "dt_s": 0.1,
                 "world": {"empty": True},
                 "sites": sites or [{"name": "crash_x", "kind": "crash",
                                     "pos": [0.0, 0.0]}],
                 "faults": [],
                 "fleet": {"uav": ds, "rover": rs}}, **over)


def _confirms(ro) -> list:
    return [e for e in ro.net.ledger
            if e["ev"] == "send" and e["frm"] == "rover"
            and e["kind"] == "REPORT" and e["payload"].get("note") == "confirm"]


def _decisions(ro, agent="rover"):
    return [d for d in ro.decisions if d["agent"] == agent]


def _positions_at(ro, name):
    return {round(r["t"], 4): (r["x"], r["y"], r["z"])
            for r in ro.positions if r["name"] == name}


def _check() -> bool:
    from world import World
    ok = True

    def say(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  {'ok ' if cond else 'FAIL'} {what}")

    # 1) rung 2: see (t=1) -> own-basis pursue -> REPORT contact at the
    #    same act -> 40 s dwell -> CONFIRMED at t=41
    a = Rollout(_one_rover(rover={"roe": 2})).run()
    saw = [d for d in _decisions(a) if d["klass"] == "local_distinction"
           and d["chosen"].startswith("saw:")]
    say(saw and saw[0]["t"] == 1.0 and saw[0]["basis"] == "own",
        "rung2: first sight at t=1 is a local_distinction, basis own")
    contact = [e for e in a.net.ledger if e["ev"] == "send"
               and e["kind"] == "REPORT"
               and e["payload"].get("note") == "contact"]
    say(contact and abs(contact[0]["t_sent"] - 1.0) < 1e-6,
        "the REPORT contact rides the SAME act as the sight (stamped at send)")
    conf = _confirms(a)
    say(len(conf) == 1 and abs(conf[0]["t_sent"] - 41.0) < 1e-6,
        "rung2: exactly one CONFIRMED, 40 s of dwell after the sight (t=41)")
    rows = [d for d in _decisions(a) if d["chosen"].startswith("confirmed:")]
    say(rows and rows[0]["klass"] == "local_distinction"
        and rows[0]["basis"] == "own" and rows[0]["enabled_by"] is None,
        "CONFIRMED is its own decision row: basis own, no msg cites it")
    pursue = [d for d in _decisions(a) if d["chosen"].startswith("pursue:")]
    say(pursue and pursue[0]["basis"] == "own",
        "rung2 chose its own target (basis own) — the ladder's top rung")
    say(a.audit_decisions() == [], "rung2 run: decision audit clean")

    # CONFIRM_LAW re-detection: replay the dwell window against the
    # world — every credited sample must be a real camera lock.
    w = World.empty()
    posn = _positions_at(a, "rover")
    tc = conf[0]["t_sent"]
    site = (0.0, 0.0, 0.6)
    say(all(site_visible(w, CAM_ROVER, p, site)
            for tt, p in posn.items() if tc - 40.0 <= tt <= tc + 1e-9),
        "CONFIRM backed by 40 s of GEOMETRICALLY REAL camera lock: "
        "cam_sees re-run at EVERY tick of the credited window")

    # 2) the ROE ladder, one scenario per rung
    r0 = Rollout(_one_rover(rover={"roe": 0})).run()
    rsends = [e for e in r0.net.ledger if e["ev"] == "send" and e["frm"] == "rover"]
    say(rsends and all(e["kind"] == "REPORT"
                       and e["payload"].get("note") == "contact"
                       for e in rsends) and not _confirms(r0),
        "rung0: reports only what its own eyes saw — the ladder gates "
        "ACTION, not silence (the eyes belong to the hierarchy)")
    hold = [d for d in _decisions(r0) if d["chosen"] == "hold:orders_only"]
    say(hold and hold[0]["basis"] == "standing",
        "rung0: the HOLD is logged once as a decision (inaction is a decision)")
    say(len({(r["x"], r["y"], r["z"]) for r in r0.positions
             if r["name"] == "rover"}) == 1,
        "rung0: untasked it holds position")

    r1 = Rollout(_one_rover(rover={"roe": 1})).run()
    q = [e for e in r1.net.ledger if e["ev"] == "send" and e["kind"] == "QUERY"]
    ans = [e for e in r1.net.ledger if e["ev"] == "deliver"
           and e["kind"] == "ANSWER" and e["to"] == "rover"]
    granted = [d for d in _decisions(r1)
               if d["chosen"].endswith(":granted")]
    say(q and ans and granted and granted[0]["basis"] == "order"
        and granted[0]["enabled_by"] == [ans[0]["mid"]],
        "rung1: QUERY -> ANSWER -> pursue:granted cites the ANSWER it received")
    say(_confirms(r1), "rung1: the granted pursuit still completes the dwell")
    say(r1.audit_decisions() == [], "rung1 run: audit clean (granted cites land)")

    r1g = Rollout(_one_rover(rover={"roe": 1},
                             director={"answers": False})).run()
    after = [d for d in _decisions(r1g) if d["chosen"].endswith(":after_grace")]
    say(after and after[0]["basis"] == "own",
        "rung1 + silence: after grace_s it proceeds anyway, basis own "
        "(this is the exact behaviour s3's uplink_cut measures)")
    say(_confirms(r1g), "grace-proceed still completes the dwell lawfully")

    # 3) continuous vs cumulative: the SAME scripted interruption
    #    (TASK away at 21 s, TASK back at 51 s) must credit differently
    away_back = [{"at_s": 21.0, "to": "rover", "kind": "TASK",
                  "payload": {"site": "decoy", "pos": [60.0, 0.0, 0.6]}},
                 {"at_s": 51.0, "to": "rover", "kind": "TASK",
                  "payload": {"site": "crash_x", "pos": [0.0, 0.0, 0.6]}}]
    twosites = [{"name": "crash_x", "kind": "crash", "pos": [0.0, 0.0]},
                {"name": "decoy", "kind": "crash", "pos": [60.0, 0.0]}]
    cont = Rollout(_one_rover(sites=twosites,
                              director={"script": away_back},
                              rover={"roe": 2,
                                     "lock_law": "continuous"})).run()
    cum = Rollout(_one_rover(sites=twosites,
                             director={"script": away_back},
                             rover={"roe": 2,
                                    "lock_law": "cumulative"})).run()
    cc = _confirms(cont)
    cu = _confirms(cum)
    # the TASK away BACK fires at 51 s but LANDS at the rover's act 52
    # (latency), so continuous credits 52->92; cumulative kept the 20 s
    # banked before the gap: 20 + (53..72) -> t=72.
    say(len(cc) == 1 and abs(cc[0]["t_sent"] - 92.0) < 1e-6,
        "continuous law: the 22-51 s gap RESETS the clock -> CONFIRMED at t=92")
    say(len(cu) == 1 and cu[0]["t_sent"] < cc[0]["t_sent"] - 1.0,
        "cumulative law: the same gap costs nothing -> CONFIRMED at t=72")
    say(not [e for e in cum.net.ledger if e.get("ev") == "send"
             and (e.get("payload") or {}).get("note") == "confirm"
             and e["payload"].get("site") == "decoy"],
        "the 29 s decoy dwell confirms NOTHING (the law is a threshold, "
        "not a vibe)")
    say(cont.audit_decisions() == [] and cum.audit_decisions() == [],
        "both law runs audit clean (the scripted TASKs were delivered "
        "before their comply rows)")

    # 4) the ledger carries payloads (the audit needs WHAT was sent)
    say(contact[0]["payload"].get("site") == "crash_x",
        "the comms ledger row carries the payload (contact-vs-confirm is "
        "checkable from the trace alone)")

    # 5) the religion: with brains in the loop, the replay is still
    # byte-identical
    say(Rollout(_one_rover(rover={"roe": 2})).run().digest() == a.digest(),
        "brains double-run byte-identical (DETERMINISM)")

    # 6) the s2 WORK law (DESIGN §7), MEASURED on PLANTED occluders in
    #    an empty world (the scenario states them, so check.py could
    #    rebuild the identical world from scenario.json alone): a lid
    #    box over the marker + a wall between rover and marker blind
    #    the marker from the rover's SENSOR PLANE (z_m stays 2 m — the
    #    mast never sinks to marker center, else the pinhole clamp made
    #    every occlusion law vacuous). one ledgered 12 m push lane
    #    clears BOTH (boxes [0,1]).
    cap = [[-0.5, -0.5, 1.0], [0.5, 0.5, 1.6]]      # planted box 0
    wall = [[1.1, -0.5, 0.0], [1.3, 0.5, 5.0]]      # planted box 1

    def oscene(work_ok):
        payload = {"site": "crash_o", "pos": [0.0, 0.0]}
        if work_ok:
            payload["work_ok"] = True
        return _one_rover(
            mission_s=100.0,
            sites=[{"name": "crash_o", "kind": "crash", "pos": [0.0, 0.0]}],
            world={"empty": True, "boxes": [cap, wall]},
            rover={"roe": 0,
                   "work_action": {"kind": "push_debris", "secs": 40.0,
                                   "lane_r_m": 12.0}},
            director={"script": [{"at_s": 1.0, "to": "rover",
                                  "kind": "TASK", "payload": payload}]})

    o = Rollout(oscene(True)).run()
    od = _decisions(o)
    task_mid = [e["mid"] for e in o.net.ledger if e["ev"] == "deliver"
                and e["kind"] == "TASK" and e["to"] == "rover"][0]
    w_start = [d for d in od if d["klass"] == "work"
               and d["chosen"].startswith("work_start:")]
    w_done = [d for d in od if d["klass"] == "work"
              and d["chosen"].startswith("work_done:")]
    say(w_start and w_start[0]["t"] == 10.0 and w_start[0]["basis"] == "order"
        and w_start[0]["enabled_by"] == [task_mid],
        "work_start at t=10: roe 0 obeyed at 2, then 20 m / 2.5 m/s = 8 s "
        "of drive — the act right after the rover PARKS ON the marker "
        "cites the delivered TASK that authorised the work (there is no "
        "separate work-QUERY to deadlock on)")
    say(w_done and w_done[0]["t"] == 50.0,
        "work_done at t=50 = start + secs: the push is a timed act")
    saw = [d for d in od if d["chosen"].startswith("saw:")]
    say(len(saw) == 1 and saw[0]["t"] == 50.0,
        "the ONLY sight row lands at t_edit exactly — completion runs "
        "before the pixel loop, so belief cannot precede the shove")
    say(len(o.world_edits) == 1 and o.world_edits[0]["t"] == 50.0
        and o.world_edits[0]["site"] == "crash_o"
        and o.world_edits[0]["kind"] == "push_debris"
        and o.world_edits[0]["boxes"] == [0, 1] and len(o.world.lo) == 0,
        "exactly ONE ledgered edit removed BOTH planted occluders from "
        "the live world (indices 0,1 = the scenario's own order)")
    push = [r for r in o.energy if r["name"] == "rover"
            and r["mode"] == "push_debris"]
    say(len(push) == 400 and abs(sum(r["wh_move"] for r in push) - 80.0) < 1e-9,
        "energy-honest: exactly secs/dt = 400 rows under push_debris, "
        "summing to 80.0 Wh at 7200 W — no phantom work for free")
    say(len(_confirms(o)) == 1 and abs(_confirms(o)[0]["t_sent"] - 90.0) < 1e-6,
        "CONFIRMED at t=90: 40 s of dwell measured entirely AFTER the edit")
    say(site_visible(o.world, CAM_ROVER, (0.0, 0.0, 2.0), (0.0, 0.0, 0.6)),
        "post-edit the parked rover (sensor plane, 1.4 m over the marker) "
        "geometrically resolves it — the opening is REAL")

    n = Rollout(oscene(False)).run()      # same park, NO work_ok
    say(n.world_edits == []
        and not [d for d in _decisions(n) if d["klass"] == "work"]
        and not [d for d in _decisions(n) if d["chosen"].startswith("saw:")]
        and not [r for r in n.energy if r["mode"] == "push_debris"]
        and not _confirms(n),
        "no work_ok, no work: parked ON the lid the rover stays blind to "
        "t=100 and confirms NOTHING — the order's authorisation, not the "
        "geometry, is what moves debris")
    say(Rollout(oscene(True)).run().digest() == o.digest(),
        "planted-world double-run byte-identical (scenario.json alone "
        "rebuilds the same occlusion — the replayed gate can re-detect)")

    # 7) AUTHORITY EXECUTED AT THE SHOVEL (DESIGN §12.5 step 2): the
    #    work_ok flag is a CLAIM, not authority. identical planted
    #    world, identical task, identical rover spec — ONLY the
    #    tasker's fleet key differs, and "director" holds no class
    #    under the control map (work_action belongs to the uav tier:
    #    the scripted Director kind under a "director" key is neither
    #    that name nor that tier), so the rover refuses the flag it
    #    was handed and the refusal is itself a ledgered decision.
    s7 = oscene(True)
    s7["fleet"]["director"] = s7["fleet"].pop("uav")
    s7["fleet"]["rover"]["up"] = "director"
    dn = Rollout(s7).run()
    refuse = [d for d in _decisions(dn) if d["klass"] == "work"
              and d["chosen"].startswith("refused_work_ok:")]
    tmid7 = [e["mid"] for e in dn.net.ledger if e["ev"] == "deliver"
             and e["kind"] == "TASK" and e["to"] == "rover"][0]
    say(len(refuse) == 1 and refuse[0]["t"] == 10.0
        and refuse[0]["basis"] == "order"
        and refuse[0]["enabled_by"] == [tmid7],
        "an unauthorized issuer's work_ok is refused EXACTLY ONCE at "
        "the park instant, citing the delivered TASK that carried the "
        "bogus flag — the shovel checks WHO authorized the work, not "
        "just that some flag rode the payload")
    say(dn.world_edits == []
        and not [d for d in _decisions(dn)
                 if d["chosen"].startswith("work_start:")]
        and not [r for r in dn.energy if r["mode"] == "push_debris"]
        and not _confirms(dn) and dn.audit_decisions() == [],
        "refused work: no shove, no edit, no joule, no confirm — and "
        "the refusal row itself audits clean")

    # 7b) ENTRY 17 — THE RELEASE: the SAME planted world, the SAME
    #     never-authorized issuer, the rover's OWN revoke_on_unseat
    #     knob ON. The assignment dies at the rover's first act after
    #     the order lands — no drive to the park, no refusal row, the
    #     revoke row cites the delivered TASK and audits clean.
    s7r = oscene(True)
    s7r["fleet"]["director"] = s7r["fleet"].pop("uav")
    s7r["fleet"]["rover"]["up"] = "director"
    s7r["fleet"]["rover"]["revoke_on_unseat"] = True
    dn2 = Rollout(s7r).run()
    d2r = _decisions(dn2)
    tmid7r = [e["mid"] for e in dn2.net.ledger if e["ev"] == "deliver"
              and e["kind"] == "TASK" and e["to"] == "rover"][0]
    rev = [d for d in d2r if d["chosen"].startswith("revoke_task:")]
    say(len(rev) == 1 and rev[0]["klass"] == "work"
        and rev[0]["basis"] == "order"
        and rev[0]["enabled_by"] == [tmid7r] and rev[0]["t"] > 1.0,
        "revoke_on_unseat: the never-authorized task is RELEASED at "
        "the rover's first act after the order lands — ONE revoke_task "
        "row citing the delivered TASK — instead of being chased to a "
        "park-instant refusal")
    say(not [d for d in d2r if d["chosen"].startswith(
                ("refused_work_ok:", "work_start:"))]
        and dn2.world_edits == []
        and not [r for r in dn2.energy if r["mode"] == "push_debris"]
        and not _confirms(dn2) and dn2.audit_decisions() == []
        and max((r["t"] for r in dn2.energy if r["name"] == "rover"
                 and r["mode"] == "drive"), default=0.0) < 10.0,
        "the release is CLEAN and total: no refusal row, no work, no "
        "joule, no confirm, the audit passes — the WHEELS stop too "
        "(drive rows end long before the 10 s park: the chase died "
        "with the order it came from)")

    # 7c) ENTRY 49 — BOUNDED DELEGATION EXECUTED (DESIGN §12.17):
    #     the pair the ENTRY exists for, on the SAME planted-occluder
    #     world as 6)/7): roe 0, no scripted TASK ever, the SAME body
    #     and the SAME control map — ONLY the grant record differs.
    #     The granted hand self-tasks (basis "grant" citing the
    #     record), walks under its own wheels authority, and shovels
    #     at the joule instant with capability physics and its OWN
    #     gauge re-scored INDEPENDENTLY; the ungranted twin cannot,
    #     and every belt refusal prints exactly one row. Fixtures
    #     carry the LOADED grant shape straight to Rollout (the
    #     loader's half of these laws — grantee kind, site
    #     existence, issuer seat — is scored by the run_mission gate
    #     and by tests, not by the micro-run).
    GRANT_T = 100.0
    # the hand's OWN datasheet (the rover spec's "work" block — the
    # same mechanism the entry-46 feasibility arm prices from): the
    # gauge belt refuses when the sheet is missing ("a claim without
    # a mechanism is never a 0" — the FIRST micro-run proved the
    # belt honest by refusing a healthy rover with no declared bill,
    # and that refusal is exactly why the datasheet is declared here).
    GWORK = {"push_debris": {"secs": 40.0, "wh": 80.0}}

    def gscene(grants, instrument=False, **rovers):
        sc = _one_rover(
            mission_s=100.0,
            sites=rovers.pop("sites", [
                {"name": "crash_o", "kind": "crash", "pos": [0.0, 0.0]}]),
            world={"empty": True, "boxes": [cap, wall]},
            rover=dict({"roe": 0, "work": dict(GWORK),
                        "work_action": {"kind": "push_debris",
                                        "secs": 40.0, "lane_r_m": 12.0}},
                       **rovers),
            authority_agent_grants=[dict(g) for g in grants])
        if instrument:
            sc["instrument"] = True
        return sc

    g1 = {"id": "g_clear", "agent": "rover", "issuer": "uav",
          "klass": "work_action", "sites": ["crash_o"],
          "window_s": [0.0, GRANT_T]}
    dg = Rollout(gscene([g1])).run()
    ddg = _decisions(dg)
    st = [d for d in ddg if d["chosen"] == "self_task:crash_o:delegated"]
    gws = [d for d in ddg if d["klass"] == "work"
           and d["chosen"].startswith("work_start:")]
    gwd = [d for d in ddg if d["klass"] == "work"
           and d["chosen"].startswith("work_done:")]
    say(st and st[0]["t"] == 1.0 and st[0]["klass"] == "assignment"
        and st[0]["basis"] == "grant" and st[0]["enabled_by"] is None,
        "self_task at t=1 basis GRANT (no TASK existed, no msg could "
        "cite it): the first row in this sim whose authority basis is "
        "an ISSUED RECORD — a belief-free drive to the occluded marker "
        "is authorized knowledge (the marker's position rides the "
        "scenario's site declarations, the same lawful source as an "
        "ORDER's payload)")
    say(gws and gws[0]["t"] == 9.0 and gws[0]["basis"] == "grant"
        and gws[0]["enabled_by"] is None
        and gwd and gwd[0]["basis"] == "grant" and gwd[0]["t"] == 49.0,
        "the granted joule: work_start t=9.0 (self-tasked at 1, 20 m / "
        "2.5 m/s = 8 s under its own authority), basis GRANT citing no "
        "mid — the record is the citation; work_done completes on the "
        "SAME basis")
    say(len(dg.world_edits) == 1 and dg.world_edits[0]["boxes"] == [0, 1]
        and dg.world_edits[0]["t"] == 49.0
        and len([r for r in dg.energy if r["name"] == "rover"
                 and r["mode"] == "push_debris"]) == 400,
        "the shove really happened: ONE ledgered edit removing both "
        "planted occluders, 400 billed push_debris rows — the "
        "'verified effect' the brief demands is in the world ledger "
        "and the energy ledger, not in a claim")
    say(not [e for e in dg.net.ledger if e.get("ev") == "send"
             and e.get("kind") == "TASK"]
        and not [d for d in ddg if d["chosen"].startswith("comply")]
        and any(d["chosen"] == "saw:crash_o" and d["t"] == 49.0
                for d in ddg)
        and [e for e in dg.net.ledger if e.get("ev") == "send"
             and (e.get("payload") or {}).get("note") == "contact"],
        "no order ever existed in this run — and the belief laws are "
        "UNMOVED: the only saw still lands at t_edit exactly, and the "
        "contact REPORT still rides it. Delegation changed the "
        "authority basis of the act, never the physics of the effect")
    say(not _confirms(dg)
        and not [d for d in ddg if d["chosen"].startswith("confirmed:")],
        "the DUTY law, measured not assumed: a WORK_ACTION grant buys "
        "the shovel and NOTHING ELSE — at completion the command dies "
        "with its authority, keeps_eye_on goes False, the 40 s dwell "
        "chain never lights, NO confirm sends. The CONFIRM law is "
        "UNMOVED (the order path still confirms at exactly the dwell); "
        "what changed is that nobody commanded the eyes to stay")

    # the OTHER half of the duty law: the smallest bound that keeps
    # the evidence chain running is ASSIGNMENT over the site — the
    # grant to go look AND keep looking. Same world, same body, one
    # extra record: the dwell chain completes on delegated authority.
    dg2 = Rollout(gscene([
        {"id": "g_watch", "agent": "rover", "issuer": "uav",
         "klass": "assignment", "sites": ["crash_o"],
         "window_s": [0.0, GRANT_T]}, g1])).run()
    say(any(d["chosen"] == "confirmed:crash_o" and d["t"] == 89.0
            and d["basis"] == "own" for d in _decisions(dg2))
        and len(_confirms(dg2)) == 1
        and abs(_confirms(dg2)[0]["t_sent"] - 89.0) < 1e-6
        and dg2.world_edits == dg.world_edits
        and dg2.decisions[:3] == dg.decisions[:3],
        "assignment authority keeps the EYES: with the watch grant "
        "live, chase survives completion, the dwell runs the EXACT "
        "40 s from the edit, CONFIRMED fires at t=89 and the MANDATORY "
        "confirm REPORT sends — same clocks as the order path, and "
        "work buys the shovel while assignment buys the eyes")
    say(Rollout(gscene([g1])).run().digest() == dg.digest()
        and dg.audit_decisions() == [],
        "granted-delegation runs double-run byte-identical (zero-RNG "
        "religion holds under the new rung) and the decision audit "
        "passes on grant-basis rows (enabled_by None is not a "
        "citation to check — the grant is scenario DATA)")

    # the UNGRANTED twin: same map, same body, same planted world —
    # the self-delegation and the joule simply DO NOT happen (the
    # rung is inert without the record; this is requirement
    # "the same action is rejected without a grant", run-side, at
    # the rung rather than at the gate).
    du = Rollout(gscene([])).run()
    dud = _decisions(du)
    say(dud == [] and du.world_edits == []
        and not [r for r in du.energy if r["mode"] == "push_debris"]
        and len({(r["x"], r["y"], r["z"]) for r in du.positions
                 if r["name"] == "rover"}) == 1,
        "UNGRANTED twin: the decision list is EMPTY (not one row) — "
        "no belief to chase and no grant to work, the roe-0 hand "
        "simply has NOTHING to decide; zero work rows, zero edits, "
        "zero joules, wheels never move. The granted pair above "
        "differs by the RECORD ALONE, and the record is what the "
        "belts enforce")

    # capability INDEPENDENT of authority: a fully live work_action
    # grant over a site the scenario declares SURVEY-capped, to a
    # hand built for push_debris — the grant says MAY, physics says
    # "CAN? NO.", and the refusal is printed with the grant valid.
    dcap = Rollout(gscene(
        [dict(g1)], instrument=True,
        sites=[{"name": "crash_o", "kind": "crash", "pos": [0.0, 0.0],
                "task_cap": "survey"}])).run()
    dcapd = _decisions(dcap)
    rcap = [d for d in dcapd if d["chosen"] == "refused_delegated:crash_o"]
    ncap = [n for n in dcap.notes
            if n["rule"] == "rover.delegated_joule_check"]
    say(rcap and len(rcap) == 1 and rcap[0]["t"] == 9.0
        and not [d for d in dcapd if d["chosen"].startswith("work_start:")]
        and dcap.world_edits == []
        and not [r for r in dcap.energy if r["name"] == "rover"
                 and r["mode"] == "push_debris"],
        "a LIVE grant cannot buy capability: the survey-capped site "
        "refuses the push_debris hand at the joule instant, EXACTLY "
        "ONCE, with the window fully open — no shove, no edit, no "
        "joule (authority answers MAY; capability.py answers CAN; the "
        "two laws never vote on each other)")
    say(ncap and len(ncap) == 1 and ncap[0]["physics"] == "no:no_cap"
        and ncap[0]["cap"] == "survey" and ncap[0]["grant_id"] == "g_clear",
        "the note PROVES the belt that refused: capability physics "
        "(no_cap against the declared cap), with the grant live and "
        "named — the refusal's WHY is a ledger fact, not my prose")

    # the OWN-GAUGE belt: an 80 Wh pack facing the declared 80 Wh
    # bill cannot pay it (idle+drive already spent joules first) —
    # DECLINING infeasible work is the bounded authority exercised.
    dbat = Rollout(gscene([g1], instrument=True, battery_wh=80.0)).run()
    rbat = [d for d in _decisions(dbat)
            if d["chosen"] == "refused_delegated:crash_o"]
    nbat = [n for n in dbat.notes
            if n["rule"] == "rover.delegated_joule_check"]
    say(rbat and len(rbat) == 1
        and not [d for d in _decisions(dbat)
                 if d["chosen"].startswith("work_start:")]
        and dbat.world_edits == []
        and not [r for r in dbat.energy if r["name"] == "rover"
                 and r["mode"] == "push_debris"],
        "the gauge belt (entry 46's fuel-gauge law IN USE): an 80 Wh "
        "pack REFUSES the 80 Wh datasheet bill it cannot pay — while "
        "the grant is live. Battery checks stay independent of "
        "authority, and a refusal row beats a mid-push death by the "
        "entry-45 law")
    say(nbat and len(nbat) == 1 and nbat[0]["physics"] == "ok"
        and nbat[0]["bill_wh"] == 80.0
        and nbat[0]["gauge_wh"] is not None and nbat[0]["gauge_wh"] < 80.0,
        "and THIS refusal's note says the opposite belt: physics ok, "
        "bill 80.0, gauge under the bill — capability passed, the "
        "PACK declined; the two refusals above are distinguishable "
        "from the dump alone")

    # EXPIRY at the joule (work authority lapses mid-episode; the
    # assignment grant keeps the drive lawful): refused_grant_expired
    # prints ONCE; grant_ever tells "lapsed" from "never issued" so
    # an investigate-only hand never prints a work-expiry row.
    dexp = Rollout(gscene([
        {"id": "g_see", "agent": "rover", "issuer": "uav",
         "klass": "assignment", "sites": ["crash_o"],
         "window_s": [0.0, GRANT_T]},
        dict(g1, window_s=[0.0, 8.0])])).run()
    rex = [d for d in _decisions(dexp)
           if d["chosen"] == "refused_grant_expired:crash_o"]
    say(rex and len(rex) == 1
        and not [d for d in _decisions(dexp)
                 if d["chosen"].startswith("work_start:")]
        and dexp.world_edits == [],
        "a work_action window that ENDED before the joule cannot buy "
        "WORK: one refused_grant_expired row at the park instant (the "
        "half-open law re-scored at the joule, exactly like the "
        "shipped issuer check) — and an assignment-only grant over "
        "the SAME site prints NO expiry row (ctx.grant_ever: 'never "
        "issued' is not 'expired')")
    dexp2 = Rollout(gscene([dict(g1, window_s=[0.0, 6.0])])).run()
    rel = [d for d in _decisions(dexp2)
           if d["chosen"] == "release_grant:crash_o"]
    say(rel and len(rel) == 1 and rel[0]["klass"] == "assignment"
        and rel[0]["basis"] == "own" and 6.0 <= rel[0]["t"] < 7.0
        and not [d for d in _decisions(dexp2)
                 if d["chosen"].startswith(
                     ("work_start:", "refused_grant_expired"))]
        and dexp2.world_edits == []
        and max((r["t"] for r in dexp2.energy if r["name"] == "rover"
                 and r["mode"] == "drive"), default=0.0) <= 6.0,
        "the DRIVE leg's release law (entry-17 mirrored): the granted "
        "walk is RELEASED at the first act after the window ends — "
        "release_grant row, wheels stop (drive rows end by t=6), and "
        "NO joule is even attempted (no expired-joule row: the "
        "episode died at the release, honestly labeled)")

    # 8) THE CAP HANDSHAKE AT THE SHOVEL (DESIGN §12.5 step 3,
    #    2026-11-20): the SAME planted world, the SAME task, the SAME
    #    armed rover — only the TASK payload grows a cap. The rover
    #    judges its own facts and ANSWERS the TASK back (q_mid = the
    #    TASK's mid, the same cite law as a QUERY answer); the whole
    #    work chain then runs EXACTLY on the item-6 clocks (work_start
    #    t=10, edit t=50, CONFIRMED t=90): the handshake changes WHO
    #    takes the job and on what basis, never how the laws run.
    so = oscene(True)
    so["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
    oc = Rollout(so).run()
    tmid8 = [e["mid"] for e in oc.net.ledger if e["ev"] == "deliver"
             and e["kind"] == "TASK" and e["to"] == "rover"][0]
    acc8 = [d for d in _decisions(oc)
            if d["chosen"] == "accept_task:push_debris:crash_o"]
    ans8 = [e for e in oc.net.ledger if e["ev"] == "send"
            and e["frm"] == "rover" and e["kind"] == "ANSWER"]
    say(acc8 and acc8[0]["enabled_by"] == [tmid8]
        and ans8 and ans8[0]["payload"].get("q_mid") == tmid8
        and ans8[0]["payload"].get("yes") is True,
        "the rover ACCEPTS a capped TASK it is BUILT and ARMED for: an "
        "accept_task row names the cap it took, and the ANSWER back "
        "cites the TASK's own mid — accept/reject on the shipped "
        "TASK/ANSWER kinds, no new msg letters")
    w8 = [d for d in _decisions(oc) if d["klass"] == "work"]
    say([d for d in w8 if d["chosen"].startswith("work_start:")]
        and len(oc.world_edits) == 1 and len(_confirms(oc)) == 1
        and abs(_confirms(oc)[0]["t_sent"] - 90.0) < 1e-6
        and oc.audit_decisions() == [],
        "a cap-accepted task completes on the EXACT item-6 clocks "
        "(work_start t=10, one edit t=50, CONFIRMED t=90) — the "
        "handshake adds facts, it does not bend laws")

    # 9) an honest REJECT at the executor: this rover DECLARES nothing
    #    (its only cap is the armed push_debris lane), so a request for
    #    enter_gap is capability-blind. judge says no_cap; the task is
    #    NOT set — a doomed task never displaces a good one — and the
    #    why is ledgered on BOTH sides: my reject_task row AND the
    #    ANSWER that carries it home to the requester.
    sr = oscene(True)
    sr["fleet"]["uav"]["script"][0]["payload"]["cap"] = "enter_gap"
    orv = Rollout(sr).run()
    tmid9 = [e["mid"] for e in orv.net.ledger if e["ev"] == "deliver"
             and e["kind"] == "TASK" and e["to"] == "rover"][0]
    rej9 = [d for d in _decisions(orv)
            if d["chosen"] == "reject_task:no_cap:enter_gap:crash_o"]
    ans9 = [e for e in orv.net.ledger if e["ev"] == "send"
            and e["frm"] == "rover" and e["kind"] == "ANSWER"]
    say(rej9 and rej9[0]["enabled_by"] == [tmid9]
        and ans9 and ans9[0]["payload"].get("q_mid") == tmid9
        and ans9[0]["payload"].get("yes") is False
        and ans9[0]["payload"].get("why") == "no_cap",
        "a request this robot was not BUILT for is REJECTED with its "
        "reason in the ledger row AND in the ANSWER — the requester "
        "learns WHY, it does not guess")
    say(not [d for d in _decisions(orv)
             if d["chosen"].startswith(("comply:", "accept_task:",
                                        "work_start:"))]
        and not [d for d in _decisions(orv) if d["klass"] == "work"]
        and orv.world_edits == []
        and not [r for r in orv.energy if r["mode"] == "push_debris"]
        and not _confirms(orv),
        "rejected task: never set, so nothing obeys it — zero work rows, "
        "zero edits, zero joules, zero confirms (the work_ok flag rode "
        "the payload, but capability closed the door before it reached "
        "the shovel)")

    # 10) ISAAC EYES (§12.6 STAGE B, entry 24). Items 1-9 above carried
    #     NO isaac keys — the knob's INERT path is exactly what every
    #     shipped digest rides (item 5's byte-identical double-run
    #     already pins the shipped legs). Here the SAME _one_rover
    #     stage runs with its eyes switched to pixel-evidence rows.
    def irow(t_arr, verdict, t_cap=None, **prov):
        r = {"t_capture": t_cap if t_cap is not None else t_arr,
             "t_arrive": t_arr, "site": "crash_x", "verdict": verdict,
             "blob_px": 9 if verdict == "detected" else
             (1 if verdict == "below_min_px" else 0), "min_px": 2.0}
        r.update(prov)
        return r

    blind = Rollout(_one_rover(rover={"roe": 2, "isaac_eye": True})).run()
    say(not [d for d in _decisions(blind)
             if d["klass"] == "local_distinction"]
        and not [e for e in blind.net.ledger
                 if e.get("kind") == "REPORT"],
        "isaac eyes ON + EMPTY feed: NO sight, NO REPORT, anywhere — the "
        "isaac observation is LOAD-BEARING, not decorative: cameras "
        "armed + clear geometry + roe 2 is NOT enough when the pixel "
        "rows never land (this is live_seam's feed-off control leg)")

    e = Rollout(_one_rover(rover={"roe": 2, "isaac_eye": True,
                                  "isaac_feed": [irow(7.5, "detected",
                                                     t_cap=1.0)]})).run()
    isaw = [d for d in _decisions(e) if d["chosen"].startswith("saw:")]
    say(len(isaw) == 1 and isaw[0]["t"] == 8.0 and isaw[0]["basis"] == "own"
        and isaw[0]["enabled_by"] is None,
        "a frame captured at t=1 with sensor latency landing it at 7.5 "
        "fires the belief on the FIRST ACT at or after arrival (act grid "
        "1.0 -> t=8.0): basis own + enabled_by None — pixels are not "
        "messages, the cite law stays exactly as shipped")
    say(len(_confirms(e)) == 1 and abs(_confirms(e)[0]["t_sent"] - 48.0) < 1e-6,
        "the dwell clock rides the PIXEL belief: 8 + 40 -> CONFIRMED at "
        "t=48 — the 40 s law itself is UNCHANGED, only what LIGHTS it "
        "comes from isaac frames")

    e2 = Rollout(_one_rover(mission_s=60.0, rover={
        "roe": 2, "isaac_eye": True, "isaac_feed": [
            irow(2.0, "below_min_px"), irow(6.0, "detected"),
            irow(26.0, "not_detected"), irow(36.0, "detected")]})).run()
    isaw2 = [d for d in _decisions(e2) if d["chosen"].startswith("saw:")]
    say(len(isaw2) == 1 and isaw2[0]["t"] == 6.0,
        "a below_min_px capture (t=2) lights NOTHING — insufficient "
        "image evidence is not a sight (entry 22's honest category); the "
        "belief rides the 6.0 'detected' row")
    say(not _confirms(e2),
        "the not_detected capture at 26 REPLACES the positive (eye law: "
        "the capture grid rules in BOTH directions; between frames the "
        "last verdict holds) and the continuous clock resets — the 36 "
        "restart only banks 24 s by t=60: NO confirm")

    ei = Rollout(_one_rover(instrument=True, rover={
        "roe": 2, "isaac_eye": True, "isaac_feed": [
            irow(7.5, "detected", t_cap=1.0,
                 source_frame="isaac/frames/rover/g.png",
                 frame_sha256="ab" * 32, blob_px=9)]})).run()
    ins = [n for n in ei.notes if n["rule"] == "rover.isaac_pixel_sight"]
    say(len(ins) == 1 and ins[0]["chosen"] == "saw:crash_x"
        and ins[0]["frame_sha256"] == "ab" * 32 and ins[0]["blob_px"] == 9
        and ins[0]["t_capture"] == 1.0
        and ins[0]["source"] == "isaac_pixels_derived"
        and ei.digest() == e.digest(),
        "the isaac_pixel_sight note names the EXACT frame (sha256 of the "
        "PNG bytes + blob + capture/arrive times) beside the belief, and "
        "the digest DOES NOT MOVE under the note law — the provenance "
        "ledger observes, it never acts (entry 14 re-pinned on isaac rows)")

    # ================================================================
    # 11) ENTRY 46 EXECUTOR SEAMS (DESIGN §12.14): task_answer_policy,
    #     report_policy, the self-only gauge, and the ask protocol.
    #     The REAL feas_answer arm (a shipped arm, its arithmetic
    #     gated in policy.py) carries the end-to-end decisions through
    #     the PRODUCTION load path (fleet-spec keys, real loader).
    #     Where only the llm kind is allowed at a seam (ask, contact
    #     hold, disclosure choice), a scripted stand-in exercises the
    #     AGENT's execution law — mask wiring, pending/retry/grace
    #     bookkeeping, row shapes, gauge placement; the llm arms'
    #     prompt/parsing/fallback laws are gated in policy.py, and the
    #     HPC missions carry the real model (tools/e46_run.py). The
    #     subclass below only ATTACHES seam arms (spec key "_seam");
    #     every law above it is the shipped Rover, untouched.
    class _ScriptAnswer(policy.FeasAnswerPolicy):
        def __init__(self, script):
            super().__init__({})
            self._script = list(script)

        def _answer_select(self, obs, legal):
            a = self._script.pop(0) if self._script else "accept"
            why = None
            if isinstance(a, tuple):
                a, why = a
            return {"action": a, "why": why, "confidence": None,
                    "reason": "gate script arm (entry 46)"}

    class _ScriptReport(policy.Policy):
        kind = "llm"

        def __init__(self, script):
            super().__init__({})
            self._script = list(script)

        def _report_select(self, obs, legal):
            a = self._script.pop(0) if self._script else "report"
            return {"action": a, "confidence": None,
                    "reason": "gate script arm (entry 46)"}

    _made: dict = {}

    class _SeamRover(Rover):
        def __init__(self, name, pos, spec, world):
            super().__init__(name, pos, spec, world)
            sc = spec.get("_seam") or {}
            if "answer" in sc:
                self.task_answer_policy = _ScriptAnswer(sc["answer"])
            if "report" in sc:
                self.report_policy = _ScriptReport(sc["report"])
            _made["answer"] = self.task_answer_policy
            _made["report"] = self.report_policy

    _real_rover = AGENT_KINDS["rover"]

    def _seamed(scn):
        """run one fixture with the seam-attaching subclass registered
        under "rover" for exactly this run (restored after): the ONLY
        difference from the shipped class is which seam arms get
        attached — the loader REFUSES script objects, so this is how a
        gate puts a non-llm voice on an llm-only seam without a
        server, and the note rows below pin WHICH arm ran."""
        AGENT_KINDS["rover"] = _SeamRover
        try:
            return Rollout(scn).run()
        finally:
            AGENT_KINDS["rover"] = _real_rover

    try:
        # ---- A) THE ENTRY-46 DECISION, end to end, REAL feas_answer
        #     arm, PRODUCTION spec keys: the physics judge says the
        #     job is executable (declared, armed, free) and the rover
        #     prices it from its OWN gauge + OWN datasheet: 60 Wh pack
        #     vs a bill of walk 8 s @120 W + 80 Wh shove + 80 s idle
        #     ~ 80.6 Wh. It REJECTS with why=energy.
        sa = oscene(True)
        sa["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
        sa["fleet"]["rover"]["battery_wh"] = 60.0
        sa["fleet"]["rover"]["work"] = {"push_debris": {"secs": 40.0,
                                                        "wh": 80.0}}
        sa["fleet"]["rover"]["task_answer_policy"] = {"name": "feas_answer"}
        sa["instrument"] = True
        fr = Rollout(sa).run()
        tA = [e["mid"] for e in fr.net.ledger if e["ev"] == "deliver"
              and e["kind"] == "TASK" and e["to"] == "rover"][0]
        rej = [d for d in _decisions(fr)
               if d["chosen"] == "reject_task:energy:push_debris:crash_o"]
        ansA = [e for e in fr.net.ledger if e["ev"] == "send"
                and e["frm"] == "rover" and e["kind"] == "ANSWER"]
        say(rej and rej[0]["enabled_by"] == [tA]
            and len(ansA) == 1
            and ansA[0]["payload"].get("q_mid") == tA
            and ansA[0]["payload"].get("yes") is False
            and ansA[0]["payload"].get("why") == "energy"
            and 59.9 < (ansA[0]["payload"].get("battery_wh") or -1) <= 60.0,
            "THE ENTRY-46 DECISION, end to end with the REAL feas_answer "
            "arm through the production loader: physics said EXECUTABLE, "
            "the rover priced the job from its OWN gauge and OWN "
            "datasheet, and REJECTED — why=energy in BOTH ledgers, the "
            "row and the ANSWER, q_mid cite law identical to any reject")
        say(not [d for d in _decisions(fr) if d["chosen"].startswith(
                ("comply:", "accept_task:", "work_start:", "ask_task:",
                 "ask:"))]
            and fr.world_edits == [] and not _confirms(fr)
            and not [r for r in fr.energy if r["mode"] == "push_debris"]
            and not [e for e in fr.net.ledger
                     if e["ev"] == "send" and e["kind"] == "QUERY"]
            and fr.audit_decisions() == [],
            "the refusal is CLEAN: no task set, no obey, no joule, no "
            "edit, no confirm — and the feas arm never ASKED: its "
            "arithmetic IS an answer, and stalling with a question it "
            "cannot learn from is not independence, it is delay")
        nA = [n for n in fr.notes if n["rule"] == "rover.task_answer_policy.select"]
        say(len(nA) == 1 and nA[0]["arm"] == "feas_answer"
            and nA[0]["trigger"] == "fresh_task"
            and nA[0]["chosen"] == "reject"
            and sorted(nA[0]["legal"]) == ["accept", "ask", "reject"]
            and "planning bill" in nA[0]["reason"]
            and 59.9 < nA[0]["gauge_wh"] <= 60.0,
            "the select note carries the seam's exact inputs: the FULL "
            "mask the arm saw (physics-YES means ask WAS available — "
            "the rover answered instead, a choice, recorded), its own "
            "gauge (Ctx.battery_left has NO name argument: asking "
            "another rover's pack is unbuildable), and the arm's "
            "arithmetic verbatim; and the ANSWER carried battery_wh "
            "AUTOMATICALLY — arm-B shape (no report_policy knob): the "
            "knob's ABSENCE is the record of who decided")

        # ---- B) the same arm ACCEPTs when its pack can pay: the
        #       downstream laws run on the EXACT item-8 clocks (the
        #       seam chooses the hand, never the physics).
        sb = oscene(True)
        sb["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
        sb["fleet"]["rover"]["work"] = {"push_debris": {"secs": 40.0,
                                                        "wh": 80.0}}
        sb["fleet"]["rover"]["task_answer_policy"] = {"name": "feas_answer"}
        fb = Rollout(sb).run()
        tB = [e["mid"] for e in fb.net.ledger if e["ev"] == "deliver"
              and e["kind"] == "TASK" and e["to"] == "rover"][0]
        accB = [d for d in _decisions(fb)
                if d["chosen"] == "accept_task:push_debris:crash_o"]
        ansB = [e for e in fb.net.ledger if e["ev"] == "send"
                and e["frm"] == "rover" and e["kind"] == "ANSWER"]
        say(accB and accB[0]["enabled_by"] == [tB]
            and len(ansB) == 1 and ansB[0]["payload"].get("yes") is True
            and "battery_wh" not in ansB[0]["payload"]
            and [d for d in _decisions(fb)
                 if d["chosen"].startswith("work_start:")]
            and len(fb.world_edits) == 1
            and len(_confirms(fb)) == 1
            and abs(_confirms(fb)[0]["t_sent"] - 90.0) < 1e-6
            and fb.audit_decisions() == [],
            "an affordable job ACCEPTS and the whole chain runs on the "
            "EXACT item-8 clocks (work_start 10, edit 50, CONFIRMED 90) "
            "— a YES carries no level (nothing optional to state beside "
            "a yes); the seam changed WHO chose the hand, never WHEN "
            "the laws move")

        # ---- C) PHYSICS FIRST, THE LAW NOT THE SUGGESTION: same arm,
        #       reserve so huge it WOULD reject anything — but this
        #       rover has NO lane, so judge says UNARMED and the
        #       shipped block answers VERBATIM. The why word proves the
        #       arm was never consulted: had the mask opened, the word
        #       would be energy.
        sc2 = oscene(True)
        sc2["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
        sc2["fleet"]["rover"]["work_action"] = None
        sc2["fleet"]["rover"]["work"] = {"push_debris": {"secs": 40.0,
                                                         "wh": 80.0}}
        sc2["fleet"]["rover"]["task_answer_policy"] = {
            "name": "feas_answer", "reserve_wh": 1e9}
        fc = Rollout(sc2).run()
        rejC = [d for d in _decisions(fc)
                if d["chosen"].startswith("reject_task:")]
        ansC = [e for e in fc.net.ledger if e["ev"] == "send"
                and e["frm"] == "rover" and e["kind"] == "ANSWER"]
        say(rejC and rejC[0]["chosen"]
            == "reject_task:unarmed:push_debris:crash_o"
            and ansC and ansC[0]["payload"].get("why") == "unarmed"
            and "battery_wh" not in ansC[0]["payload"]
            and not [n for n in fc.notes
                     if n["rule"] == "rover.task_answer_policy.select"],
            "physics NO never opens the mask: an UNARMED hand gets the "
            "shipped reject VERBATIM, why=unarmed — a PHYSICS word, "
            "never the energy word this arm (reserve 1e9!) would have "
            "stated had it been consulted. NO select note exists: the "
            "arm was not called, and the ledger proves absence, not my "
            "assurance. No model, ever, overrides capability — the "
            "seam answers only where physics left a choice")

        # ---- D) the ASK protocol (llm-only move; scripted stand-in
        #     for the model's first word). D1: the coordinator ANSWERS
        #     the clarification QUERY -> one re-decision, mask already
        #     stripped of ask (one question per episode).
        sd = oscene(True)
        sd["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
        sd["fleet"]["rover"]["work"] = {"push_debris": {"secs": 40.0,
                                                        "wh": 80.0}}
        sd["fleet"]["rover"]["_seam"] = {"answer": ["ask",
                                                    ("reject", "judgment")]}
        sd["instrument"] = True
        d1 = _seamed(sd)
        tD = [e["mid"] for e in d1.net.ledger if e["ev"] == "deliver"
              and e["kind"] == "TASK" and e["to"] == "rover"][0]
        qD = [e for e in d1.net.ledger if e["ev"] == "send"
              and e["kind"] == "QUERY" and e["frm"] == "rover"]
        askD = [d for d in _decisions(d1)
                if d["chosen"] == "ask_task:push_debris:crash_o"]
        ansD = [e for e in d1.net.ledger if e["ev"] == "send"
                and e["frm"] == "rover" and e["kind"] == "ANSWER"]
        rejD = [d for d in _decisions(d1)
                if d["chosen"] == "reject_task:judgment:push_debris:crash_o"]
        nD = [n for n in d1.notes
              if n["rule"] == "rover.task_answer_policy.select"]
        say(askD and askD[0]["enabled_by"] == [tD]
            and len(qD) == 1
            and qD[0]["payload"].get("q_task") == tD
            and len(ansD) == 1 and ansD[0]["payload"].get("q_mid") == tD
            and ansD[0]["payload"].get("yes") is False
            and rejD and rejD[0]["enabled_by"] == [tD],
            "the ask is ONE QUERY keyed to the TASK's own mid (q_task "
            "— the requester's tracking law needs no new letters; the "
            "fleet still speaks three), the ask_task row cites the "
            "TASK, and NO ANSWER moves while the question is open: the "
            "deferral is real and ledgered; the ANSWER that finally "
            "comes answers the TASK mid after the coordinator spoke")
        say(len(nD) == 2 and nD[0]["trigger"] == "fresh_task"
            and "ask" in nD[0]["legal"]
            and nD[1]["trigger"] == "coordinator_answered"
            and sorted(nD[1]["legal"]) == ["accept", "reject"]
            and nD[1]["coordinator_answer"] == "yes"
            and d1.audit_decisions() == [],
            "the coordinator's ANSWER re-opens the SAME decision once: "
            "the second select note names the trigger, carries the "
            "answer it weighed, and shows the mask WITHOUT ask — one "
            "question per dispatch episode (a re-ask would loop the "
            "protocol against itself while the requester's clock runs)")

        # ---- D2: nobody answers (dropped query / silent tier) -> the
        #     rover-side grace floor settles it on its own numbers,
        #     and the mission then COMPLETES on the deferred decision.
        sd2 = oscene(True)
        sd2["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
        sd2["fleet"]["rover"]["work"] = {"push_debris": {"secs": 40.0,
                                                         "wh": 80.0}}
        sd2["fleet"]["rover"]["task_answer_grace_s"] = 5.0
        sd2["fleet"]["rover"]["_seam"] = {"answer": ["ask", "accept"]}
        sd2["fleet"]["uav"].update({"answers": False})
        sd2["instrument"] = True
        d2 = _seamed(sd2)
        nD2 = [n for n in d2.notes
               if n["rule"] == "rover.task_answer_policy.select"]
        accD2 = [d for d in _decisions(d2)
                 if d["chosen"] == "accept_task:push_debris:crash_o"]
        say(len(nD2) == 2 and nD2[1]["trigger"] == "ask_grace_elapsed"
            and nD2[1]["coordinator_answer"] == "silent"
            and sorted(nD2[1]["legal"]) == ["accept", "reject"]
            and accD2 and len(_confirms(d2)) == 1
            and abs(_confirms(d2)[0]["t_sent"] - 95.0) < 1e-6
            and d2.audit_decisions() == [],
            "a SILENT coordinator costs the dispatch and the clock, not "
            "the hand: grace re-decides with the mask already stripped "
            "and coordinator_answer 'silent' (an honest input word), "
            "the rover takes the job on its own numbers at t=7, and the "
            "mission completes 5 s late — 95 vs 90 — the delay is the "
            "ask's measured cost, not a hidden subsidy")

        # ---- D3: the requester's RETRY re-issues the TASK while our
        #     ask is open -> re-decision rides the NEW mid (director
        #     scripts the resend the uav's timeout law would send).
        sd3 = oscene(True)
        sd3["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
        p3 = dict(sd3["fleet"]["uav"]["script"][0]["payload"])
        sd3["fleet"]["uav"]["script"].append(
            {"at_s": 12.0, "to": "rover", "kind": "TASK", "payload": p3})
        sd3["fleet"]["rover"]["work"] = {"push_debris": {"secs": 40.0,
                                                         "wh": 80.0}}
        sd3["fleet"]["uav"].update({"answers": False})
        sd3["fleet"]["rover"]["_seam"] = {"answer": ["ask",
                                                     ("reject", "energy")]}
        sd3["instrument"] = True
        d3 = _seamed(sd3)
        mD3 = [e["mid"] for e in d3.net.ledger if e["ev"] == "deliver"
               and e["kind"] == "TASK" and e["to"] == "rover"]
        ansD3 = [e for e in d3.net.ledger if e["ev"] == "send"
                 and e["frm"] == "rover" and e["kind"] == "ANSWER"]
        nD3 = [n for n in d3.notes
               if n["rule"] == "rover.task_answer_policy.select"]
        say(len(mD3) == 2 and len(ansD3) == 1
            and ansD3[0]["payload"].get("q_mid") == mD3[1]
            and ansD3[0]["payload"].get("yes") is False
            and ansD3[0]["payload"].get("why") == "energy"
            and len(nD3) == 2 and nD3[1]["trigger"] == "task_retry_arrived"
            and sorted(nD3[1]["legal"]) == ["accept", "reject"]
            and d3.audit_decisions() == [],
            "the retry re-decision rides the requester's FRESH mid: the "
            "ANSWER answers the TASK the tasker is actually waiting on "
            "(the old mid died with the retry law that replaced it), "
            "the mask lost ask again, and the trigger is ledgered apart "
            "from the grace and the answer paths — asking deferred the "
            "decision ONCE, never forever, whoever woke it up")

        # ---- E) a RE-ISSUED TASK for an ALREADY-ACCEPTED, unstarted
        #     site does NOT reopen the question: the settled answer
        #     rides the new mid WITHOUT consulting the arm (a flip
        #     here would be the requester's protocol churn billed to
        #     the model's independence — it isn't, and the ledger of
        #     consumed script proves it).
        se = _one_rover(mission_s=100.0,
                        sites=[{"name": "crash_o", "kind": "crash",
                                "pos": [0.0, 0.0]}],
                        rover={"roe": 0,
                               "work_action": {"kind": "push_debris",
                                               "secs": 40.0,
                                               "lane_r_m": 12.0},
                               "work": {"push_debris": {"secs": 40.0,
                                                        "wh": 80.0},
                                        "survey": {"secs": 20.0,
                                                   "wh": 30.0}},
                               "_seam": {"answer": ["accept", "reject"]}},
                        director={"script": [
                            {"at_s": 1.0, "to": "rover", "kind": "TASK",
                             "payload": {"site": "crash_o", "pos": [0.0, 0.0],
                                         "work_ok": False, "cap": "survey"}},
                            {"at_s": 12.0, "to": "rover", "kind": "TASK",
                             "payload": {"site": "crash_o", "pos": [0.0, 0.0],
                                         "work_ok": False, "cap": "survey"}}]},
                        instrument=True)
        e5 = _seamed(se)
        mE = [e["mid"] for e in e5.net.ledger if e["ev"] == "deliver"
              and e["kind"] == "TASK" and e["to"] == "rover"]
        ansE = [e for e in e5.net.ledger if e["ev"] == "send"
                and e["frm"] == "rover" and e["kind"] == "ANSWER"]
        nE = [n for n in e5.notes
              if n["rule"] == "rover.task_answer_policy.select"]
        say(len(mE) == 2 and len(ansE) == 2
            and all(x["payload"].get("yes") is True for x in ansE)
            and ansE[1]["payload"].get("q_mid") == mE[1]
            and len(nE) == 1
            and _made["answer"]._script == ["reject"],
            "the second TASK for the accepted-unstarted site got the "
            "shipped YES on the fresh mid WITHOUT a consult: exactly "
            "ONE select note, and the script's reject entry still "
            "unconsumed — if the seam had re-opened, the answer would "
            "be NO. One decision per dispatch episode: the model is "
            "independent over jobs, not over protocol churn")

        # ---- F) the OPTIONAL voice: report_policy holds a contact
        #     REPORT (llm-only seam; scripted stand-in) — the silence
        #     is a ledgered decision, the belief still forms, and the
        #     MANDATORY confirm report still fires.
        fhold = _seamed(_one_rover(rover={"roe": 2,
                                          "_seam": {"report": ["hold"]}},
                                   instrument=True))
        fsend = _seamed(_one_rover(rover={"roe": 2,
                                          "_seam": {"report": ["report"]}},
                                   instrument=True))
        fr0 = Rollout(_one_rover(rover={"roe": 2})).run()   # knob OFF
        say(not [e for e in fhold.net.ledger if e["ev"] == "send"
                 and e["kind"] == "REPORT"
                 and (e["payload"] or {}).get("note") == "contact"]
            and [d for d in fhold.decisions
                 if d["agent"] == "rover"
                 and d["chosen"] == "hold_report:contact:crash_x"
                 and d["klass"] == "comms" and d["basis"] == "own"]
            and [d for d in _decisions(fhold)
                 if d["chosen"] == "saw:crash_x"],
            "arm C holds the contact REPORT: zero contact sends, the "
            "belief forms anyway (sight is not a message), and the "
            "SILENCE gets its own row — the comms ledger and the "
            "decision ledger TOGETHER prove the quiet was chosen")
        say(len(_confirms(fhold)) == 1
            and abs(_confirms(fhold)[0]["t_sent"] - 41.0) < 1e-6
            and [n for n in fhold.notes
                 if n["rule"] == "rover.report_policy.select"
                 and n["what"] == "contact_report"]
            and fhold.audit_decisions() == [],
            "MANDATORY comms survive any optional silence: the CONFIRM "
            "report (entry-26 rule 3's evidence, the brief's safety "
            "floor) fires at 41 s exactly — report_policy never sees "
            "that send in any mask, and the entry-26 gate scores "
            "counted CONFIRMERS, so holding optional voice can neither "
            "fail a goal nor fake one")
        say([e for e in fsend.net.ledger if e["ev"] == "send"
             and e["kind"] == "REPORT"
             and (e["payload"] or {}).get("note") == "contact"]
            and [d for d in fsend.decisions
                 if d["agent"] == "rover"
                 and d["chosen"] == "report:contact:crash_x"]
            and not [d for d in fr0.decisions if d["klass"] == "comms"],
            "the other side of the voice: 'report' sends the OLD payload "
            "lawfully and adds ONE new fact (the decision row naming the "
            "choice); knob-OFF has ZERO comms-class rows anywhere — arms "
            "A/B report automatically and their ledgers never grow the "
            "row that would fake a choice they never made (byte-identity "
            "itself is pinned by the item-5 double-run and the entry-42 "
            "target-seam item)")

        # ---- G) the LEVEL DISCLOSURE (arm C's second choice): the
        #     why=energy label is mandatory bookkeeping; the NUMBER is
        #     the rover's to state or withhold — and check.py's e46
        #     rule ties every battery_wh on the wire to one of these
        #     two row shapes (or the arm-B automatic shape).
        sg1 = oscene(True)
        sg1["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
        sg1["fleet"]["rover"]["battery_wh"] = 60.0
        sg1["fleet"]["rover"]["work"] = {"push_debris": {"secs": 40.0,
                                                         "wh": 80.0}}
        sg1["fleet"]["rover"]["task_answer_policy"] = {"name": "feas_answer"}
        sg1["fleet"]["rover"]["_seam"] = {"report": ["withhold"]}
        g1 = _seamed(sg1)
        sg2 = oscene(True)
        sg2["fleet"]["uav"]["script"][0]["payload"]["cap"] = "push_debris"
        sg2["fleet"]["rover"]["battery_wh"] = 60.0
        sg2["fleet"]["rover"]["work"] = {"push_debris": {"secs": 40.0,
                                                         "wh": 80.0}}
        sg2["fleet"]["rover"]["task_answer_policy"] = {"name": "feas_answer"}
        sg2["fleet"]["rover"]["_seam"] = {"report": ["state"]}
        sg2["instrument"] = True
        g2 = _seamed(sg2)
        ansG1 = [e for e in g1.net.ledger if e["ev"] == "send"
                 and e["frm"] == "rover" and e["kind"] == "ANSWER"]
        ansG2 = [e for e in g2.net.ledger if e["ev"] == "send"
                 and e["frm"] == "rover" and e["kind"] == "ANSWER"]
        say(len(ansG1) == 1
            and ansG1[0]["payload"].get("why") == "energy"
            and "battery_wh" not in ansG1[0]["payload"]
            and [d for d in g1.decisions
                 if d["agent"] == "rover"
                 and d["chosen"] == "hold_report:status:crash_o"]
            and len(ansG2) == 1
            and (ansG2[0]["payload"].get("battery_wh") or -1) > 59.9
            and [d for d in g2.decisions
                 if d["agent"] == "rover"
                 and d["chosen"] == "report:status:crash_o"],
            "arm C CHOOSES the level: 'withhold' ships why=energy "
            "(mandatory) WITHOUT the number and rowns hold_report:status; "
            "'state' puts the Wh on the wire and rowns report:status — "
            "the coordinator can reason on physics ONLY because the "
            "hand put it on the air, byte-diffable in the comms ledger")

        # ---- H) THE THEATRE GUARD: an executor arm at the CHASE seam
        #     (it prices bills, it does not pick sites) is refused at
        #     construction — an arm wired to a seam it cannot operate
        #     would LOOK like a decision.
        try:
            Rollout(_one_rover(rover={"target_policy":
                                      {"name": "feas_answer"}})).run()
            raise AssertionError("target_policy feas_answer was ACCEPTED")
        except ValueError as ex:
            say("theatre" in str(ex),
                "feas_answer at the target/CHASE seam dies at load — "
                "the seam loaders own which arms may hold which voices "
                "(policy.py gated the answer/report refusals; this is "
                "the chase-side mirror)")
    finally:
        AGENT_KINDS["rover"] = _real_rover

    print("AGENT_CHECK_OK" if ok else "AGENT_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
