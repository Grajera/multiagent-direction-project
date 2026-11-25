#!/usr/bin/env python3
"""c2.py — tier 1: the decision maker with NO eyes (DESIGN.md §1, §5).

C2 is off-map on purpose. it has no camera, no site geometry, no
ground truth — the ONLY thing it ever knows about the crash comes in
as REPORT messages over the radio. that is what makes this project's
authority question answerable at all: every belief C2 holds has a
msg mid behind it, and every action it takes cites one. its whole
brain is three rules — plus a fourth that only the POLICY turns on
(rule 4, and the HELLO/QUERY plumbing it needs):

1. ONE ORDER, once: the mission goal leaves C2 exactly once as an
   ORDER to its uplink node (the UAV). basis standing — the goal is
   C2's own standing intent, nobody ordered it. no nagging, no
   re-sending: authority that repeats itself is authority that
   contradicts itself. the ORDER may also name `target_site` (s2):
   the ONE site the order authorises WORK on (push debris to open a
   line of sight). the UAV relays work_ok only for that site — the
   tier with no eyes is the one that decides where shovels touch the
   world.

2. BELIEF IS A STAMP: a REPORT's knowledge is stored at the
   payload's `stamped_s` — the time the ROVER pressed send — not at
   C2's arrival time. two hops of latency must not age or de-age what
   the fleet saw. and the belief keeps the EARLIEST report of a site:
   "when did this network first learn crash_x exists" is the
   auditable question, last-write-wins would erase it.

3. CONFIRM LAW ENDS THE MISSION: a REPORT with note "confirm" — which
   only exists because SOME robot held a camera on the marker for 40
   s and can prove it (agent/uav Dwell) — flips goal_met. one accept
   decision per mission, citing the msg that carried it (basis own:
   C2's own judgment call, made on radio evidence it cannot re-check).
   ENTRY 26 (DESIGN §4's one-vs-two question, now IMPLEMENTED):
   `confirm_required: N>1` (fleet.c2 spec, default 1) turns rule 3
   into N-CONFIRMER verification: c2 counts DISTINCT confirm reporters
   per site (reporter = relayed_from when the relay named one — the
   UAV's relay_provenance knob — else the sender), and only the Nth
   distinct confirmer flips goal_met, with the single accept row
   citing EVERY counted msg. Default 1 = the shipped rule VERBATIM,
   every shipped digest untouched. Independent = each confirmer's own
   40 s dwell (its own confirmed: row); c2 cannot manufacture the
   second one, and check.py refuses the pairings that fake it
   (accept2 with fewer landed mids; relayed_from without the UAV
   knob; goal_met on an under-counted arm).

4. DIRECT TASKING, ONLY WHEN THE MAP SAYS SO (DESIGN §12.5 step 2,
   2026-11-20): when the scenario's authority map gives ASSIGNMENT to
   C2 itself (policy: centralized), C2 tasks robots DIRECTLY with the
   same fresh-fix law the UAV obeys — a robot C2 has never heard via
   HELLO is untaskable (net.fix_age, no competing mechanism) — and it
   only ever tasks the site its OWN ORDER named: C2 has no eyes, so a
   site it never ordered work on is a site it cannot lawfully send
   anyone to. Under the control map this branch NEVER runs (holds()
   says no), which is why the s1/s2 digests survived. The minimal
   honesty: centralized here moves the two DELEGABLE legs (assignment,
   work_action) and NOTHING else — C2 still does not pick among
   capability-blind candidates beyond nearest-to-site, and if the
   c2->robot link is down the TASK simply QUEUES and waits
   (store-and-forward): waiting is the comms-law answer, no
   preauthorized fallback is invented.
   STEP 3 (2026-11-20) makes THAT direct tasking CAPABILITY-AWARE: a
   `task_cap` on the site routes the candidate list through the SAME
   capability.pick the UAV dispatcher uses (nearest-to-site robot that
   DECLARES the cap, minus the ones that already REJECTED it — the
   retry law, mirrored), the accept/reject ANSWER comes back on the
   radio C2 must hear, and a site nobody is built for WAITS with a
   none_eligible row. cap None (every shipped site) reproduces the
   shipped nearest-to-site law VERBATIM — digests untouched.

v1 honesty: C2 cannot order a SECOND confirm (the one-vs-two question
of DESIGN §4 landed in entry 26 as confirm_required — c2 can now
DEMAND two independent confirmers, but it still cannot send anyone a
second dwell order; the confirmers come from their own eyes and their
own 40 s law); no
waypointing, no map; under the CONTROL map no re-tasking individual
robots below the UAV either (that is the middle man's authority by
design) — policy: centralized moves THAT leg up on purpose, and rule
4 is what runs then.

registers AGENT_KINDS["c2"] at import.
gate: python3 -I src/c2.py -> C2_CHECK_OK / _FAILED
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rollout import AGENT_KINDS, Rollout
from agent import Clocked          # noqa: E402
import agent as _agentmod          # gate partner "director" + rover kind
import authority as _auth          # the CENTRALIZED map, for the gate twin
import capability                  # rule 4's selection filter (step 3)


class C2(Clocked):
    def __init__(self, name, pos, spec, world):
        self.name, self.pos, self.world = str(name), tuple(pos), world
        self.tempo_s = float(spec.get("tempo_s", 10.0))
        self.next_due = self.tempo_s
        self.up_to = spec.get("uplink", {}).get("to", "uav")
        self.goal = spec.get("goal")
        self.target_site = spec.get("target_site")  # s2: ORDER work authorisation
        self.accept_confirms = bool(spec.get("accept_confirms", True))
        # entry 26: N-confirmer verification (module docstring rule 3).
        # 1 = the shipped law, first confirm to arrive wins. The
        # per-site count of DISTINCT reporters is internal state — the
        # ledger records only the ONE accept, citing every counted msg.
        self.confirm_required = int(spec.get("confirm_required", 1))
        if self.confirm_required < 1:
            raise ValueError(
                f"fleet.c2.confirm_required={self.confirm_required}: at "
                "least ONE confirmer must be required — 0 would end the "
                "mission on nothing")
        self._confirmers: dict = {}        # site -> {reporter: mid}
        self.alive = True
        self.action: dict = {"tgt": None}   # immobile: c2 never moves
        self.order_mid: str | None = None
        self.goal_met = False
        self.goal_met_row = False
        self.belief: dict = {}              # site -> {seen_s, frm, arrived_s, note}
        # ---- rule 4 plumbing (only consulted when the POLICY grants
        # C2 the assignment leg): fixes learned from HELLOs, and the
        # sites C2 has already tasked. max_fix_age_s is the SAME knob
        # and default the UAV dispatcher obeys — one law, one number.
        self.fix: dict = {}                 # robot -> {pos, stamped_s, mid}
        self.tasked: dict = {}              # site -> robot tasked (rule 4)
        self.max_fix_age_s = float(spec.get("max_fix_age_s", 30.0))
        # x1: the SAME answer-timeout knob the UAV dispatcher obeys —
        # one law, one number, both tiers. Unset = shipped behavior.
        self.answer_timeout_s = spec.get("answer_timeout_s")
        if self.answer_timeout_s is not None:
            self.answer_timeout_s = float(self.answer_timeout_s)
        # step 3 plumbing — the SAME accept/reject/retry state the UAV
        # dispatcher keeps, mirrored so both tiers speak one handshake:
        self.delegate: dict = {}            # TASK mid -> {site, rover}
        self.accepted: dict = {}            # site -> rover that ACCEPTED
        self.ineligible: dict = {}          # site -> rovers that REJECTED
        self._none_logged: set = set()      # none_eligible row written once

    def act(self, t, ctx):
        # ---- rule 2: knowledge arrives stamped, first report wins
        for m in ctx.inbox:
            if m.kind == "HELLO":
                # rule 4's raw material — but ALWAYS consumed: a fix is
                # internal state, never the ledger, so consuming it
                # under any policy cannot touch a digest (measured:
                # s1/s2 have no rover->c2 HELLOs to consume anyway).
                self.fix[m.frm] = {"pos": tuple(m.payload["pos"]),
                                   "stamped_s": m.payload["stamped_s"],
                                   "mid": m.mid}
                continue
            if m.kind == "QUERY" and ctx.holds(self.name, "assignment", t):
                # rule 4's other half: a QUERY the UAV forwarded UP
                # because the map moved the assignment leg away from
                # it. C2 answers on ITS OWN fixes (the fresh-fix law,
                # same as the UAV's): a robot C2 cannot reach is a
                # robot C2 cannot authorize.
                site = m.payload.get("site")
                asker = m.payload.get("asker", m.frm)
                age = ctx.net.fix_age(self.name, asker, t)
                yes = (self.order_mid is not None and not self.goal_met
                       and site not in self.tasked
                       and age is not None and age <= self.max_fix_age_s)
                if yes:
                    self.tasked[site] = asker
                ctx.send(m.frm, "ANSWER",
                         {"q_mid": m.payload.get("q_mid"), "yes": yes,
                          "answered_s": round(t, 4), "asker": asker}, t)
                ctx.decide(klass="assignment",
                           chosen=f"answer_{'yes' if yes else 'no'}:{site}",
                           basis="own", enabled_by=[m.mid])
                # entry 14: every input the fresh-fix law actually read.
                # fix_age_s None is not a zero — it is NEVER HEARD: the
                # reason a YES died, on the record (no invention).
                ctx.note("assignment", "c2._answer_query",
                         chosen=f"answer_{'yes' if yes else 'no'}:{site}",
                         site=site, asker=asker,
                         fix_age_s=age,
                         fix_current=(age is not None
                                      and age <= self.max_fix_age_s),
                         has_order=self.order_mid is not None,
                         goal_met=self.goal_met,
                         already_tasked=site in self.tasked)
                continue
            if (m.kind == "ANSWER"
                    and m.payload.get("q_mid") in self.delegate):
                # step 3: the executor's verdict on a capped TASK rule 4
                # sent DIRECTLY (only centralized ever sends one — under
                # control this inbox branch is unreachable, so the
                # digests cannot see it). The retry law is the
                # REQUESTER's, exactly like the UAV's: NO -> un-task the
                # site, BAN that rover for it, let the next tick re-pick
                # (the fix is already in hand); YES -> the accept is
                # ledgered and tracked. q_mid pins which TASK — the
                # ANSWER kind is shared, the mid is not.
                d = self.delegate.pop(m.payload["q_mid"])
                if m.payload.get("yes"):
                    self.accepted[d["site"]] = d["rover"]
                    ctx.decide(klass="assignment",
                               chosen=f"task_accepted:{d['rover']}:{d['site']}",
                               basis="own", enabled_by=[m.mid])
                else:
                    self.tasked.pop(d["site"], None)
                    self.ineligible.setdefault(d["site"], set()).add(d["rover"])
                    ctx.decide(klass="assignment",
                               chosen=f"task_rejected:{d['rover']}:{d['site']}",
                               basis="own", enabled_by=[m.mid])
                continue
            if m.kind != "REPORT":
                continue
            p = m.payload
            site = p.get("site")
            if site is None:
                continue
            seen = float(p.get("stamped_s", t))
            b = self.belief.get(site)
            if b is None or seen < b["seen_s"]:
                self.belief[site] = {"seen_s": seen, "frm": m.frm,
                                     "arrived_s": round(t, 4),
                                     "note": p.get("note")}
            # ---- rule 3: the 40 s law, honored by the one who saw it,
            # ends the mission HERE, on the cite of a radio msg.
            # confirm_required == 1 (every shipped arm): the shipped
            # law VERBATIM. confirm_required = N > 1 (entry 26): count
            # DISTINCT confirm reporters per site and accept only when
            # N independent confirmations have LANDED — a reporter is
            # the ORIGINAL sender (relayed_from when the UAV's relay
            # named it, else the sender), each counted once, and the
            # single accept cites EVERY counted msg (the cite law:
            # all N landed before this act). C2 still cannot order a
            # second dwell — independence is the confirmers' own eyes
            # and their own Dwell rows, not a c2 command.
            if (p.get("note") == "confirm" and self.accept_confirms
                    and not self.goal_met):
                if self.confirm_required <= 1:
                    self.goal_met = True
                    ctx.decide(klass="confirm_accept",
                               chosen=f"accept:{site}",
                               basis="own", enabled_by=[m.mid])
                else:
                    who = p.get("relayed_from", m.frm)
                    cs = self._confirmers.setdefault(site, {})
                    if who not in cs:
                        cs[who] = m.mid
                    if len(cs) >= self.confirm_required:
                        self.goal_met = True
                        mids = sorted(cs.values())
                        ctx.decide(klass="confirm_accept",
                                   chosen=(f"accept{self.confirm_required}"
                                           f":{site}"),
                                   basis="own", enabled_by=mids)
                        # provenance, seventh-ledger only (entry 14):
                        # WHO confirmed, which msg carried each, what
                        # the policy required. Plain data — the note
                        # law's no-sets rule respected (sorted lists).
                        ctx.note("confirm_accept", "c2.rule3_multi",
                                 chosen=(f"accept{self.confirm_required}"
                                         f":{site}"),
                                 site=site,
                                 required=self.confirm_required,
                                 confirmers=sorted(cs),
                                 reporter_mids=mids,
                                 counted_at_t=round(t, 4))

        # ---- rule 1: one order, once, before the mission is over
        if self.goal and self.order_mid is None and not self.goal_met:
            pay = {"goal": self.goal, "stamped_s": round(t, 4)}
            if self.target_site is not None:
                pay["target_site"] = self.target_site
            self.order_mid = ctx.send(self.up_to, "ORDER", pay, t)
            ctx.decide(klass="mission_goal", chosen=f"order:{self.goal}",
                       basis="standing", enabled_by=None)
        if self.goal_met and not self.goal_met_row:
            self.goal_met_row = True
            ctx.decide(klass="mission_goal", chosen="goal_met",
                       basis="standing", enabled_by=None)

        # ---- the ANSWER TIMEOUT law, MIRRORED from the UAV (x1): a
        # capped TASK that never got an ANSWER is re-sent ONCE, then
        # the hand is BANNED for the site and rule 4 below re-picks
        # THIS step (the site leaves `tasked`). Cited the HELLO fix
        # the dispatch rode — the same basis rule 4's task row cites.
        # Same holds() seam: an unseated C2 issues no retry either.
        # Unset knob = unreachable, exactly as on the UAV.
        if (self.delegate and self.answer_timeout_s is not None
                and ctx.holds(self.name, "assignment", t)):
            for mid in sorted(self.delegate):
                d = self.delegate[mid]
                if t - d["t_sent"] < self.answer_timeout_s:
                    continue
                sfx = ":stale" if "stale_s" in d["p"] else ""
                self.delegate.pop(mid)
                cite = self.fix[d["rover"]]["mid"]
                if d["tries"] == 0:
                    d["tries"] += 1
                    d["t_sent"] = t
                    self.delegate[ctx.send(d["rover"], "TASK",
                                           d["p"], t)] = d
                    ctx.decide(klass="assignment",
                               chosen=f"task_retry:{d['rover']}"
                                      f":{d['site']}{sfx}",
                               basis="own", enabled_by=[cite])
                else:
                    self.tasked.pop(d["site"], None)
                    self.ineligible.setdefault(
                        d["site"], set()).add(d["rover"])
                    ctx.decide(klass="assignment",
                               chosen=f"task_timed_out:{d['rover']}"
                                      f":{d['site']}{sfx}",
                               basis="own", enabled_by=[cite])

        # ---- rule 4: DIRECT tasking, only when the POLICY grants C2
        # the assignment leg (policy: centralized). the SAME discovery
        # law the UAV dispatcher obeys: never heard via HELLO =
        # untaskable (net.fix_age, no competing mechanism), and the
        # robot's position is its LAST FIX — the most C2 legitimately
        # knows. the site is the one C2's OWN ORDER named: C2 has no
        # eyes, so a site it never ordered work on is a site it cannot
        # lawfully send anyone to. under the control map holds() says
        # no and this block never runs — which is why the s1/s2
        # digests are untouched by the existence of the policy.
        if (self.goal and self.order_mid is not None and not self.goal_met
                and self.target_site is not None
                and ctx.holds(self.name, "assignment", t)
                and self.target_site not in self.tasked):
            s = next((x for x in ctx.sites if x["name"] == self.target_site),
                     None)
            if s is not None:
                cap = s.get("task_cap")   # None on every shipped site
                cands = []
                cand_facts = []           # entry 14: every hand the
                banned = self.ineligible.get(self.target_site, ())
                # selection rule actually looked at, fix-first.
                for r in sorted(ctx.net.names):
                    if r == self.name or r == self.up_to:
                        continue        # the middle man is not a hand
                    fx = self.fix.get(r)
                    declared = cap is None or cap in ctx.capset(r)
                    if fx is None or ctx.net.fix_age(self.name, r, t) is None:
                        cand_facts.append(
                            {"rover": r, "fix_age_s": None,
                             "grade": "never_heard",
                             "cap_declared": declared, "banned": r in banned})
                        continue        # never heard -> untaskable
                    d = ((s["pos"][0] - fx["pos"][0]) ** 2
                         + (s["pos"][1] - fx["pos"][1]) ** 2) ** 0.5
                    cand_facts.append({"rover": r,
                                       "fix_age_s": ctx.net.fix_age(
                                           self.name, r, t),
                                       "dist_m": round(d, 2),
                                       # c2's tasking law grades ONLY
                                       # heard-vs-never (no age window
                                       # here — c2's fresh-fix WINDOW is
                                       # on its QUERY answer, not its
                                       # task pick; the note reports
                                       # what THIS rule read, not more):
                                       "grade": "heard",
                                       "cap_declared": declared,
                                       "banned": r in banned})
                    cands.append((r, d))
                # the SAME selection law as the UAV dispatcher (step 3):
                # cap None reproduces this loop's strict-< nearest
                # VERBATIM; cap set filters by DECLARED capability,
                # minus the rovers that already REJECTED this site.
                best = capability.pick(cands, cap,
                                       {n: ctx.capset(n) for n, _ in cands},
                                       self.ineligible.get(self.target_site,
                                                           ()))
                if best is None:
                    if (cap is not None
                            and self.target_site not in self._none_logged):
                        self._none_logged.add(self.target_site)
                        ctx.decide(klass="assignment",
                                   chosen=f"none_eligible:{self.target_site}",
                                   basis="standing",
                                   enabled_by=None)
                        # who the tier with no eyes actually saw, and
                        # why none of them could be pointed (never a
                        # silent stall — entry 14):
                        ctx.note("assignment", "c2.rule4_pick",
                                 chosen=f"none_eligible:{self.target_site}",
                                 site=self.target_site, cap=cap,
                                 considered=cand_facts,
                                 why="none_eligible")
                        # the task WAITS — the tier with no eyes cannot
                        # invent a hand either. no fallback, no re-row.
                        # standing basis cites NOTHING: the goal here is
                        # C2's own ORDER, and the audit law credits only
                        # msgs that LANDED on the decider (the uav's twin
                        # row cites its RECEIVED order; C2 sent this one,
                        # so citing it would be citing itself).
                else:
                    self.tasked[self.target_site] = best
                    p = {"site": self.target_site, "goal": self.goal,
                         "pos": [round(v, 2) for v in s["pos"]],
                         # the tasked site IS target_site by
                         # construction here, so work_ok rides purely
                         # on who holds the work leg right now
                         "work_ok": ctx.holds(self.name, "work_action", t),
                         "stamped_s": round(t, 4)}
                    if cap is not None:
                        p["cap"] = cap   # rides the comms ledger; cap-
                        mid = ctx.send(best, "TASK", p, t)
                        self.delegate[mid] = {"site": self.target_site,
                                              "rover": best, "t_sent": t,
                                              "tries": 0, "p": p}
                    else:
                        ctx.send(best, "TASK", p, t)
                    ctx.decide(klass="assignment",
                               chosen=f"task:{best}:{self.target_site}",
                               basis="own", enabled_by=[self.fix[best]["mid"]])
                    # entry 14: the choice AND the field it was picked
                    # from — "did c2 even know rover_a existed?" answers
                    # itself: a never-heard hand sits in considered
                    # with grade never_heard, never chosen, never lied.
                    ctx.note("assignment", "c2.rule4_pick",
                             chosen=f"task:{best}:{self.target_site}",
                             site=self.target_site, cap=cap,
                             chosen_dist_m=round(
                                 ((s["pos"][0] - self.fix[best]["pos"][0]) ** 2
                                  + (s["pos"][1] - self.fix[best]["pos"][1]) ** 2
                                  ) ** 0.5, 2),
                             considered=cand_facts,
                             banned=sorted(self.ineligible.get(
                                 self.target_site, ())))


AGENT_KINDS["c2"] = C2


# ------------------------------------------------------------------ gate

def _echo_scenario(mission_s=120.0) -> dict:
    """c2 + one stand-in "echo" (agent.py's gate-partner kind "director",
    here with a SCRIPT): the echo sends a note:confirm REPORT at t=30
    whose payload is stamped at SEND time 25.0 — c2 must believe the
    25.0 (the time the seeing happened) and NOT its own 30.x arrival.
    there is no site anywhere in c2's reach: the ONLY path to
    goal_met is the radio."""
    return {"mission_s": mission_s, "dt_s": 0.1, "world": {"empty": True},
            "sites": [], "faults": [],
            "fleet": {
                "c2": {"kind": "c2", "start": [0.0, 0.0], "z_m": 5.0,
                       "tempo_s": 10, "goal": "locate_and_confirm_crash",
                       "uplink": {"to": "echo"},
                       "radio": {"r_m": 500, "bitrate_bps": 4800,
                                 "latency_s": 0.5, "hello_s": 0}},
                "echo": {"kind": "director", "start": [100.0, 0.0], "z_m": 2.0,
                         "tempo_s": 1, "up": "c2",
                         "radio": {"r_m": 500, "hello_s": 0},
                         "battery_wh": 600,
                         "draw_w": {"idle": 15, "tx_wh_per_msg": 0.02},
                         "script": [{"at_s": 30, "to": "c2", "kind": "REPORT",
                                     "payload": {"note": "confirm",
                                                 "site": "crash_x",
                                                 "stamped_s": 25.0,
                                                 "lock_secs": 40.0}}]},
            }}


def _targeted_scenario() -> dict:
    """the s2 knob alone: c2 with target_site set. no confirm ever
    arrives — this scenario only proves WHAT rides in the ORDER."""
    sc = _echo_scenario(mission_s=40.0)
    sc["fleet"]["c2"]["target_site"] = "crash_w"
    sc["fleet"]["echo"]["script"] = []
    return sc


def _wrecktwin(mission_s=260.0) -> dict:
    """the centralized experiment's stage, shared VERBATIM by both arms
    (ONE builder — arm drift is impossible by construction): uav.py's
    mini-s2 wreck — a slab buries the marker, no eye resolves crash_w
    until a rover pushes — but rover_b's radio is lifted to r_m 1500
    so it sits INSIDE C2's own ring. that config is the whole honest
    dependency: the link law is min(r_m_a, r_m_b), so with the shipped
    s1/s2 rover radios (250 m) a rover-C2 link can NEVER form and the
    centralized arm on that geometry stalls (run_mission's gate scores
    exactly that stall). with the lifted radio, rover_b's HELLO beacon
    is the ONLY way C2 ever learns of a hand it is allowed to point —
    and rule 4 tasks from that knowledge alone.

    STEP 3 (2026-11-20) adds the capability test to the SAME shared
    stage (one builder, both arms, drift impossible): crash_w carries
    task_cap push_debris, and rover_a — roe 0, declaring NO work and
    NO lane, a plain wheeled robot — parks 117 m from the site,
    NEARER than rover_b's 152 m. nearest-to-site would point C2 at
    rover_a; cap-aware selection must skip it. rover_a never moves
    (roe 0, never tasked) but it does HELLO: its fix at C2 is what
    makes skipping it a capability call, not a comms call."""
    slab = [[-10.0, -10.0, 0.0], [10.0, 10.0, 3.0]]
    return {"mission_s": mission_s, "dt_s": 0.1,
            "world": {"empty": True, "boxes": [slab]},
            "sites": [{"name": "crash_w", "kind": "crash", "pos": [0.0, 0.0],
                       "task_cap": "push_debris"}],
            "faults": [],
            "fleet": {
                "c2": {"kind": "c2", "start": [-400.0, 150.0], "z_m": 5.0,
                       "tempo_s": 10, "goal": "locate_and_confirm_crash",
                       "target_site": "crash_w", "uplink": {"to": "uav"},
                       "radio": {"r_m": 1500, "bitrate_bps": 4800,
                                 "latency_s": 0.5, "hello_s": 0}},
                "uav": {"kind": "uav", "start": [-200.0, 150.0], "z_m": 80.0,
                        "tempo_s": 2, "speed_m_s": 15.0, "move_mode": "hover",
                        "camera": {"focal_mm": 8.0, "res_x": 1920,
                                   "apw_mm": 20.955, "min_px": 2.0,
                                   "marker_size_m": 1.2},
                        "up_to": "c2", "battery_wh": 500,
                        "draw_w": {"idle": 20, "hover": 140,
                                   "tx_wh_per_msg": 0.05},
                        "radio": {"r_m": 450, "hello_s": 10}},
                "rover_b": {"kind": "rover", "start": [-60.0, 140.0],
                            "z_m": 2.0, "tempo_s": 1, "speed_m_s": 2.5,
                            "roe": 2,
                            "camera": {"focal_mm": 8.0, "res_x": 960,
                                       "apw_mm": 20.955, "min_px": 2.0,
                                       "marker_size_m": 1.2},
                            "up": "uav", "battery_wh": 600,
                            "draw_w": {"idle": 15, "drive": 120,
                                       "push_debris": 7200,
                                       "tx_wh_per_msg": 0.02},
                            "radio": {"r_m": 1500, "hello_s": 5},
                            "work_action": {"kind": "push_debris",
                                            "secs": 40.0, "lane_r_m": 12.0}},
                "rover_a": {"kind": "rover", "start": [60.0, 100.0],
                            "z_m": 2.0, "tempo_s": 1, "speed_m_s": 2.5,
                            "roe": 0,
                            "camera": {"focal_mm": 8.0, "res_x": 960,
                                       "apw_mm": 20.955, "min_px": 2.0,
                                       "marker_size_m": 1.2},
                            "up": "uav", "battery_wh": 600,
                            "draw_w": {"idle": 15, "drive": 120,
                                       "tx_wh_per_msg": 0.02},
                            "radio": {"r_m": 1500, "hello_s": 5}},
            }}


def _check() -> bool:
    ok = True

    def say(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  {'ok ' if cond else 'FAIL'} {what}")

    ro = Rollout(_echo_scenario()).run()
    led = ro.net.ledger
    d_c2 = [d for d in ro.decisions if d["agent"] == "c2"]

    orders = [e for e in led if e["ev"] == "send" and e["frm"] == "c2"
              and e["kind"] == "ORDER"]
    say(len(orders) == 1 and orders[0]["to"] == "echo",
        "exactly ONE order ever leaves C2 — authority that repeats "
        "contradicts itself (mission ends at goal_met; t=%s)" % orders[0]["t_sent"])
    say([d for d in d_c2 if d["klass"] == "mission_goal"
         and d["chosen"].startswith("order:") and d["basis"] == "standing"],
        "the goal is C2's standing intent (basis standing) — nobody ordered it")

    accepts = [d for d in d_c2 if d["klass"] == "confirm_accept"]
    conf_deliver = [e for e in led if e["ev"] == "deliver" and e["to"] == "c2"
                    and (e.get("payload") or {}).get("note") == "confirm"]
    say(len(accepts) == 1 and accepts[0]["basis"] == "own",
        "exactly one CONFIRM accepted — C2's own judgment on radio evidence "
        "(basis own), and goal_met latches: no second accept decision ever")
    say(accepts and accepts[0]["enabled_by"]
        and accepts[0]["enabled_by"][0] == conf_deliver[0]["mid"]
        and conf_deliver[0]["t_delivered"] <= accepts[0]["t"] + 1e-9,
        "the accept cites the delivered REPORT mid, landed before the decision")
    say(len(conf_deliver) == 1,
        "one confirm REPORT ever reaches c2 in the whole run — nothing to "
        "re-litigate after goal_met")

    say(ro.agents["c2"].belief.get("crash_x", {}).get("seen_s") == 25.0,
        "belief stamped at the SEEING time (payload 25.0), not at c2's "
        "arrival (delivered ~30.7) — the stamp rides the hop, latency "
        "cannot re-age knowledge")
    say([d for d in d_c2 if d["chosen"] == "goal_met"],
        "mission_goal: goal_met recorded once, from that accept onward")
    say(len([d for d in d_c2 if d["klass"] == "mission_goal"]) == 2,
        "exactly two mission_goal rows (the order, the goal_met) — c2 is done "
        "and stays done")
    say(not [e for e in led if e["ev"] == "send" and e["frm"] == "c2"
             and e["t_sent"] > accepts[0]["t"]],
        "no sends from c2 after the mission is met — no nagging the middle man")

    say(ro.audit_decisions() == [],
        "audit clean — c2's one cite (confirm_accept -> mid) had that msg "
        "landed before the decision was made")
    say(Rollout(_echo_scenario()).run().digest() == ro.digest(),
        "double-run byte-identical (DETERMINISM)")

    t2 = Rollout(_targeted_scenario()).run()
    tord = [e for e in t2.net.ledger if e["ev"] == "send" and e["frm"] == "c2"
            and e["kind"] == "ORDER"]
    say(len(tord) == 1 and (tord[0].get("payload") or {}).get("target_site")
        == "crash_w",
        "the s2 ORDER carries target_site — the tier with NO eyes names the "
        "one site shovels may touch (payload rides the ledger, so check.py "
        "can re-detect it from the trace alone)")
    say((orders[0].get("payload") or {}).get("target_site") is None,
        "no target_site without the knob: s1's ORDER stays pure locate")
    say(Rollout(_targeted_scenario()).run().digest() == t2.digest(),
        "targeted scenario double-run byte-identical")

    # 8) POLICY-EXECUTED authority (DESIGN §12.5 step 2, 2026-11-20):
    # ONE builder built both stages — the only difference between the
    # arms is the authority map, and the behavior actually moves.
    # the twin needs the REAL Uav brain: an unregistered kind falls
    # back to Scripted, and then the control arm's silence would be
    # the map's fault when it is really a missing brain. imported
    # HERE, not at top level: uav.py imports c2.py, so the import
    # cycle resolves only once this module is fully bound.
    import uav as _uavbrain          # noqa: F401  (registers AGENT_KINDS["uav"])
    ctl = Rollout(_wrecktwin()).run()
    zen = Rollout(_wrecktwin() | {"authority_policy": "centralized",
                                  "authority": dict(_auth.CENTRALIZED)}
                  ).run()
    zt = [e for e in zen.net.ledger if e["ev"] == "send"
          and e["kind"] == "TASK"]
    ct = [e for e in ctl.net.ledger if e["ev"] == "send"
          and e["kind"] == "TASK"]
    say(zt and all(e["frm"] == "c2" and e["to"] == "rover_b" for e in zt)
        and not [e for e in zt if e["frm"] == "uav"],
        "policy: centralized MOVES the flow, not a label: every TASK send "
        "row is frm c2 (the radio it now must hear), and the UAV sends "
        "none — its dispatcher leg is OFF under this map")
    ztask = [d for d in zen.decisions if d["agent"] == "c2"
             and d["chosen"].startswith("task:")]
    say(ztask and ztask[0]["klass"] == "assignment"
        and ztask[0]["basis"] == "own" and ztask[0]["enabled_by"]
        and any(e["ev"] == "deliver" and e["mid"] == ztask[0]["enabled_by"][0]
                and e["to"] == "c2"
                and e["t_delivered"] <= ztask[0]["t"] + 1e-9
                for e in zen.net.ledger),
        "c2's task row cites a HELLO DELIVERED TO C2 — it tasks on radio "
        "knowledge it actually received (the fresh-fix law, c2's own), "
        "never on the fleet's eyes")
    say(not [d for d in ctl.decisions if d["agent"] == "c2"
             and d["klass"] == "assignment"]
        and ct and all(e["frm"] == "uav" for e in ct),
        "the control twin is UNCHANGED: c2 decides zero assignment rows "
        "and the UAV dispatches — the MAP moved the behavior, not the model")
    say(zen.agents["c2"].goal_met and len(zen.world_edits) == 1
        and zen.audit_decisions() == []
        and zen.digest() != ctl.digest()
        and Rollout(_wrecktwin() | {"authority_policy": "centralized",
                                    "authority": dict(_auth.CENTRALIZED)}
                    ).run().digest() == zen.digest(),
        "the centralized MISSION still completes — drive blind, one push, "
        "confirm accepted over the air — audit clean, the arms' digests "
        "DIFFER (a different agent made the decision), and the arm itself "
        "is byte-reproducible")

    # 9) CAPABILITY-AWARE direct tasking (DESIGN §12.5 step 3,
    # 2026-11-20): same shared stage, now with task_cap on the site
    # and rover_a nearer the site than rover_b (117 m vs 152 m).
    zt9 = [e for e in zen.net.ledger if e["ev"] == "send"
           and e["kind"] == "TASK" and e["frm"] == "c2"]
    say(zt9 and all(e["to"] == "rover_b" for e in zt9)
        and (zt9[0].get("payload") or {}).get("cap") == "push_debris"
        and [e for e in zen.net.ledger if e["ev"] == "deliver"
             and e["kind"] == "HELLO" and e["frm"] == "rover_a"
             and e["to"] == "c2"],
        "c2's DIRECT task skips the nearer hand: rover_a sits closer to "
        "crash_w AND is lawfully heard (its HELLO landed at c2, a fix in "
        "hand) — cap-aware nearest still tasks rover_b, the only rover "
        "that DECLARES push_debris; the skip is capability, not comms")
    zab9 = [d for d in zen.decisions if d["agent"] == "rover_b"
            and d["chosen"].startswith("accept_task:")]
    ztb9 = [e for e in zen.net.ledger if e["ev"] == "deliver"
            and e["kind"] == "TASK" and e["to"] == "rover_b"]
    zar9 = [e for e in zen.net.ledger if e["ev"] == "deliver"
            and e["kind"] == "ANSWER" and e["to"] == "c2"]
    zac9 = [d for d in zen.decisions if d["agent"] == "c2"
            and d["chosen"].startswith("task_accepted:")]
    say(zab9 and zab9[0]["chosen"] == "accept_task:push_debris:crash_w"
        and zab9[0]["enabled_by"] == [ztb9[0]["mid"]]
        and zar9 and zac9 and zac9[0]["enabled_by"]
        and zac9[0]["enabled_by"][0] in {e["mid"] for e in zar9}
        and zen.agents["c2"].goal_met and len(zen.world_edits) == 1
        and zen.audit_decisions() == [],
        "the handshake closes over c2's OWN radio: rover_b ACCEPTs citing "
        "the TASK delivered to it, its ANSWER lands at c2, and c2's "
        "task_accepted row cites THAT landing — the tier with no eyes now "
        "tracks who accepted its work on radio evidence alone, and the "
        "mission still finishes (one push, goal_met, audit clean)")

    # 10) the ANSWER TIMEOUT at C2's OWN tier (x1, 2026-11-22). The
    # law at the top of step() mirrors the UAV dispatcher's, and the
    # real x1 map never starves c2 this way (its centralized arm's
    # rover_b ANSWERS, and the arms that DO time out — delegated/
    # adaptive — have no assignment seat at c2 at all), so c2's copy
    # of the law was graded NOWHERE until this arm. Same shared
    # builder, same rules: rover_b's radio dies at t=8 — AFTER its
    # last lawful HELLO (beacon t=5, delivered ~5.5) and BEFORE c2's
    # t=10 TASK can reach it. c2 still tasks it: the fix was CURRENT
    # when the hand was chosen. authority + the fresh-fix law decide;
    # nobody peeks at comms state (authority.py law, structural).
    def _deadhand(tmo):
        sc = _wrecktwin() | {"authority_policy": "centralized",
                             "authority": dict(_auth.CENTRALIZED),
                             "faults": [{"kind": "node_down",
                                         "radio": "rover_b",
                                         "at_s": 8.0}]}
        if tmo is not None:
            sc["fleet"]["c2"]["answer_timeout_s"] = tmo
        return sc

    k10 = Rollout(_deadhand(20.0)).run()
    kr = [d for d in k10.decisions if d["agent"] == "c2"]
    krow = lambda pfx: [d for d in kr if d["chosen"].startswith(pfx)]
    ktk = [e for e in k10.net.ledger if e["ev"] == "send"
           and e["kind"] == "TASK" and e["frm"] == "c2"]
    say([d["chosen"] for d in krow("task:")] == ["task:rover_b:crash_w"]
        and krow("task:")[0]["t"] == 10.0
        and [d["t"] for d in krow("task_retry:")] == [30.0]
        and [d["t"] for d in krow("task_timed_out:")] == [50.0]
        and [d["chosen"] for d in krow("none_eligible")] == \
            ["none_eligible:crash_w"]
        and [d["t"] for d in krow("none_eligible")] == [50.0]
        and len(ktk) == 2 and ktk[0]["payload"] == ktk[1]["payload"]
        and ktk[0]["mid"] != ktk[1]["mid"]
        and not [e for e in k10.net.ledger if e["ev"] == "deliver"
                 and e["kind"] == "TASK"],
        "c2's OWN timeout law, on its own radio: ONE task to the dead "
        "hand (its fix was CURRENT when chosen), ONE retry at +20 s — "
        "identical payload, fresh mid — then timed_out + ban at +40 s; "
        "the SAME step re-picks and the cap-silent rover_a never "
        "inherits the job: one honest none_eligible wait (t=50, the "
        "timed-out row's own step), and ZERO TASKs delivered to a dead "
        "radio")
    say(krow("task_retry:")[0]["enabled_by"]
        and krow("task_timed_out:")[0]["enabled_by"]
        and krow("task_retry:")[0]["enabled_by"][0]
        == krow("task:")[0]["enabled_by"][0]
        and not krow("none_eligible")[0]["enabled_by"]
        and k10.audit_decisions() == []
        and not k10.agents["c2"].goal_met
        and Rollout(_deadhand(20.0)).run().digest() == k10.digest()
        and Rollout(_deadhand(None)).run().digest() != k10.digest(),
        "the rescue cites only msgs that LANDED at c2 — both timeout "
        "rows cite the SAME HELLO fix the dispatch rode (c2's fix law, "
        "no self-cites), the wait cites nothing (standing basis) — "
        "audit clean, and the mission STALLS honestly: the only hand "
        "declaring the cap is radio-dead, the other is cap-silent, so "
        "no fallback is invented — knob arm byte-reproducible, and the "
        "knob ON/OFF digests DIFFER (the law changed the trace)")
    n10 = Rollout(_deadhand(None)).run()
    nr = [d for d in n10.decisions if d["agent"] == "c2"]
    say([d["chosen"] for d in nr if d["chosen"].startswith("task:")]
        == ["task:rover_b:crash_w"]
        and not [d for d in nr if d["chosen"].startswith(
            ("task_retry:", "task_timed_out:", "none_eligible"))]
        and len([e for e in n10.net.ledger if e["ev"] == "send"
                 and e["kind"] == "TASK" and e["frm"] == "c2"]) == 1
        and not n10.agents["c2"].goal_met
        and n10.audit_decisions() == []
        and Rollout(_deadhand(None)).run().digest() == n10.digest(),
        "knob OFF on the SAME dead-hand stage: the task simply PENDS — "
        "one TASK send, zero retry/timeout rows, no re-pick row at all "
        "(the site stays tasked forever), mission stalls, audit clean, "
        "byte-reproducible: the ENTIRE rescue branch is UNREACHABLE "
        "without answer_timeout_s — which is exactly why the s1/s2/s4 "
        "digests don't move when the law exists")

    # ---- entry 26: N-CONFIRMER VERIFICATION (DESIGN §4's one-vs-two
    # question, now a law). Same echo stage, one extra voice: the
    # verification policy changes NOTHING but c2's counting rule.
    v2 = _echo_scenario()
    v2["fleet"]["c2"]["confirm_required"] = 2
    v2["fleet"]["echo2"] = {
        "kind": "director", "start": [120.0, 30.0], "z_m": 2.0,
        "tempo_s": 1, "up": "c2",
        "radio": {"r_m": 500, "hello_s": 0},
        "battery_wh": 600, "draw_w": {"idle": 15, "tx_wh_per_msg": 0.02},
        "script": [{"at_s": 40, "to": "c2", "kind": "REPORT",
                    "payload": {"note": "confirm", "site": "crash_x",
                                "stamped_s": 36.0, "lock_secs": 40.0}}]}
    r2 = Rollout(v2).run()
    a2 = [d for d in r2.decisions if d["agent"] == "c2"
          and d["klass"] == "confirm_accept"]
    gm2 = [d for d in r2.decisions if d["agent"] == "c2"
           and d["chosen"] == "goal_met"]
    conf_in = [e for e in r2.net.ledger if e["ev"] == "deliver"
               and e["kind"] == "REPORT"
               and (e.get("payload") or {}).get("note") == "confirm"]
    say(len(conf_in) == 2 and len(a2) == 1 and len(gm2) == 1
        and a2[0]["chosen"] == "accept2:crash_x"
        and len(a2[0]["enabled_by"]) == 2
        and set(a2[0]["enabled_by"]) == {e["mid"] for e in conf_in}
        and a2[0]["t"] >= max(e["t_delivered"] for e in conf_in) - 1e-9,
        "confirm_required=2: the FIRST confirm lands with no accept row "
        "(counted, not acted on); the SECOND distinct confirmer triggers "
        "ONE accept2 citing BOTH landed msgs, and goal_met follows only "
        "then — the accept never predates its weakest cite (audit clean)")
    v1 = _echo_scenario()
    v1["fleet"]["c2"]["confirm_required"] = 2   # one voice, two needed
    r1 = Rollout(v1).run()
    say(not [d for d in r1.decisions if d["agent"] == "c2"
             and d["klass"] == "confirm_accept"]
        and not r1.agents["c2"].goal_met
        and Rollout(v1).run().digest() == r1.digest(),
        "one confirmer where the POLICY demands two: the mission simply "
        "NEVER ends — c2 counts honestly and refuses to latch on one "
        "voice. The verification policy can change the OUTCOME; it can "
        "never be quietly satisfied (byte-reproducible)")
    say(Rollout(_echo_scenario()).run().digest() == ro.digest(),
        "confirm_required ABSENT (every shipped arm): rule 3 is the "
        "shipped first-confirm law VERBATIM — this gate's own "
        "s1-era echo digest above is UNMOVED by entry 26")
    try:
        Rollout({"mission_s": 10, "dt_s": 0.1, "world": {"empty": True},
                 "sites": [], "faults": [], "fleet": {
                     "c2": {"kind": "c2", "start": [0.0, 0.0],
                            "confirm_required": 0,
                            "uplink": {"to": "uav"},
                            "radio": {"r_m": 500, "hello_s": 0}},
                     "uav": {"kind": "uav", "start": [10.0, 0.0]}}})
        say(False, "confirm_required=0 must raise — a mission ended on "
                   "zero evidence is not a policy, it is a lie")
    except ValueError:
        ok = ok and True
        print("  ok  confirm_required=0 refused at construction (ValueError)")

    print("C2_CHECK_OK" if ok else "C2_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
