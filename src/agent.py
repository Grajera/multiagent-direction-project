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
    touches the battery — it just spends radio airtime)."""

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
                        chosen = f"reject_task:{why}:{cap}:{m.payload['site']}"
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

        # ---- work COMPLETION first (act order is the law): the world
        #      edit lands here, so the pixel loop below can SEE the
        #      result at this same t — "saw" at t_edit exactly
        if self.work and t >= self.work["ends_t"] - 1e-9:
            kind, wsite = self.work["kind"], self.work["site"]
            mid, self.work, self.work_mode = self.work["mid"], None, None
            sp = next((s for s in ctx.sites if s["name"] == wsite), None)
            if sp is not None:
                ctx.push_lane(wsite, kind, sp["pos"][0], sp["pos"][1],
                              float(self.work_action["lane_r_m"]))
            self.work_done.add(wsite)
            ctx.decide(klass="work", chosen=f"work_done:{kind}:{wsite}",
                       basis="order", enabled_by=[mid])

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

        # ---- leeway ladder: who is allowed to pick this target?
        unconf = sorted(n for n in self.beliefs if n not in self.confirmed)
        chase = None
        if self.task and any(s["name"] == self.task["site"] for s in ctx.sites):
            chase = self.task["site"]          # obeying is never "leeway"
        elif self.pursue and self.pursue in unconf:
            chase = self.pursue
        elif unconf:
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

    print("AGENT_CHECK_OK" if ok else "AGENT_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
