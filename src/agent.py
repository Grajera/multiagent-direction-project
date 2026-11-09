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

registers AGENT_KINDS["rover"] (and the gate partner "director",
imported by c2.py/uav.py gates too) at import.

gate: python3 -I src/agent.py -> AGENT_CHECK_OK / _FAILED
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rollout import AGENT_KINDS, Rollout     # import = registration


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
        self.task: dict | None = None            # {site, pos, mid}
        self.beliefs: dict = {}                  # site -> {pos, seen_s}
        self.confirmed: set = set()
        self.pursue: str | None = None
        self.query: dict | None = None           # {site, mid, asked_t}
        self.dwell = Dwell(self.tempo_s, self.lock_law)
        self._hold_logged = False

    # ------------------------------------------------------------- eyes

    def _sees(self, ctx, site) -> bool:
        return site_visible(ctx.world, self.cam, self.pos, site["pos"])

    # ------------------------------------------------------------- act

    def act(self, t, ctx):
        # ---- radio first: act on what was actually DELIVERED by now
        for m in ctx.inbox:
            if m.kind in ("TASK", "ORDER") and m.to == self.name \
                    and "site" in m.payload:
                self.task = {"site": m.payload["site"],
                             "pos": tuple(m.payload.get("pos", ())),
                             "mid": m.mid}
                self.pursue = None
                self.query = None
                ctx.decide(klass="assignment",
                           chosen=f"comply:{m.payload['site']}",
                           basis="order", enabled_by=[m.mid])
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

        # ---- own pixels: the only thing that seeds a belief
        for s in ctx.sites:
            if s["name"] in self.beliefs or not self._sees(ctx, s):
                continue
            self.beliefs[s["name"]] = {"pos": s["pos"], "seen_s": t}
            ctx.decide(klass="local_distinction", chosen=f"saw:{s['name']}",
                       basis="own", enabled_by=None)
            ctx.send(self.up, "REPORT",
                     {"note": "contact", "site": s["name"],
                      "pos": [round(v, 2) for v in self.pos],
                      "stamped_s": round(t, 4)}, t)

        # ---- leeway ladder: who is allowed to pick this target?
        unconf = sorted(n for n in self.beliefs if n not in self.confirmed)
        chase = None
        if self.task and any(s["name"] == self.task["site"] for s in ctx.sites):
            chase = self.task["site"]          # obeying is never "leeway"
        elif self.pursue and self.pursue in unconf:
            chase = self.pursue
        elif unconf:
            if self.roe == 2:
                self.pursue = chase = unconf[0]
                ctx.decide(klass="assignment", chosen=f"pursue:{chase}",
                           basis="own", enabled_by=None)
            elif self.roe == 1:
                if self.query is None:
                    site = unconf[0]
                    mid = ctx.send(self.up, "QUERY",
                                   {"site": site, "asked_s": round(t, 4)}, t)
                    self.query = {"site": site, "mid": mid, "asked_t": t}
                    ctx.decide(klass="assignment", chosen=f"ask:{site}",
                               basis="own", enabled_by=None)
                elif t - self.query["asked_t"] >= self.grace_s - 1e-9:
                    site, self.query = self.query["site"], None
                    if self.grace_proceed == "anyway" and site in unconf:
                        self.pursue = chase = site
                        ctx.decide(klass="assignment",
                                   chosen=f"pursue:{site}:after_grace",
                                   basis="own", enabled_by=None)
                    else:
                        ctx.decide(klass="assignment",
                                   chosen=f"hold:{site}:asked",
                                   basis="standing", enabled_by=None)
            elif self.roe == 0 and not self._hold_logged:
                self._hold_logged = True       # inaction is a decision
                ctx.decide(klass="assignment", chosen="hold:orders_only",
                           basis="standing", enabled_by=None)

        # ---- the commanded target PERSISTS between acts (rollout law)
        site = next((s for s in ctx.sites if s["name"] == chase), None) \
            if chase else None
        self.action = {"tgt": site["pos"] if site else None}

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
DRAW_ROVER = {"idle": 15, "drive": 120, "tx_wh_per_msg": 0.02}


def _one_rover(mission_s=120.0, sites=None, **over) -> dict:
    """one rover + one Director, empty world, a site at the origin by
    default. rover at [20, 0] (in a 960px camera's ~220 m resolve
    cone); over keys "rover"/"director" patch the two specs."""
    rs = {"kind": "rover", "start": [20.0, 0.0], "z_m": 2.0, "tempo_s": 1,
          "speed_m_s": 2.5, "camera": dict(CAM_ROVER), "up": "director",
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
                 "fleet": {"director": ds, "rover": rs}}, **over)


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

    print("AGENT_CHECK_OK" if ok else "AGENT_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
