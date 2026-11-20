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

registers AGENT_KINDS["uav"] at import.
gate: python3 -I src/uav.py -> UAV_CHECK_OK / _FAILED
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rollout import AGENT_KINDS, Rollout
from agent import Clocked, Dwell, site_visible, keeps_eye_on   # noqa: E402
import c2 as _c2mod        # gate scenarios need the tier above too
import agent as _agentmod  # and the gate partner "director"
import authority as _auth  # the CENTRALIZED map, for the gate twin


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
        self.fix: dict = {}              # rover -> {pos, stamped_s}
        self.dwell = Dwell(self.tempo_s, self.lock_law)

    # ------------------------------------------------------------- parts

    def _site_of(self, ctx, name):
        return next((s for s in ctx.sites if s["name"] == name), None)

    def _rovers(self, ctx):
        if self.lower is not None:
            return [n for n in self.lower if n in ctx.net.r]
        return [n for n in ctx.net.names
                if n != self.name and n != self.up_to]

    def _pick_rover(self, ctx, t):
        """nearest rover with a FIX: never heard = untaskable (that is
        the HELLO-discovery law), too stale = untaskable too."""
        best, bd = None, None
        for r in self._rovers(ctx):
            age = ctx.net.fix_age(self.name, r, t)
            if age is None or age > self.max_fix_age_s:
                continue
            d = ((self.pos[0] - self.fix[r]["pos"][0]) ** 2
                 + (self.pos[1] - self.fix[r]["pos"][1]) ** 2) ** 0.5
            if bd is None or d < bd:
                best, bd = r, d
        return best

    # -------------------------------------------------------------- act

    def act(self, t, ctx):
        for m in ctx.inbox:
            if m.kind == "HELLO":
                self.fix[m.frm] = {"pos": tuple(m.payload["pos"]),
                                   "stamped_s": m.payload["stamped_s"]}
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

        # ---- the fleet eye: the best camera on the network.
        # "believed via radio" and "seen with my own lens" are DIFFERENT
        # facts: a rover at the net edge can report first, but the saw
        # row is about MY pixels, so _seen gates it, not beliefs.
        for s in ctx.sites:
            if not site_visible(ctx.world, self.cam, self.pos, s["pos"]):
                continue
            self.beliefs.setdefault(s["name"], {"pos": s["pos"],
                                                "seen_s": t, "own": True})
            if s["name"] in self._seen:
                continue
            self._seen.add(s["name"])
            ctx.decide(klass="local_distinction", chosen=f"saw:{s['name']}",
                       basis="own", enabled_by=None)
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
            for name in sorted(self.beliefs):
                if name in self.dispatched or name in self.confirmed:
                    continue
                r = self._pick_rover(ctx, t)
                if r is None:
                    break
                s = self._site_of(ctx, name)
                if s is None:
                    continue
                self.dispatched[name] = r
                ctx.send(r, "TASK",
                         {"site": name, "goal": self.goal,
                          "pos": [round(v, 2) for v in s["pos"]],
                          "work_ok": (name == self.target_site
                                      and ctx.holds(self.name,
                                                    "work_action", t)),
                          "stamped_s": round(t, 4)}, t)
                ctx.decide(klass="assignment", chosen=f"task:{r}:{name}",
                           basis="order", enabled_by=[self.goal_mid])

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
            locked = keeps_eye_on(self.action, s["pos"]) and \
                site_visible(ctx.world, self.cam, self.pos, s["pos"])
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

    print("UAV_CHECK_OK" if ok else "UAV_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
