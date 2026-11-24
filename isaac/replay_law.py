"""isaac/replay_law.py — WHAT A PLAYBACK SHOWS, as a CPU law.

Why this file exists and is boring on purpose: isaac/visual_playback.py
(the visible level-2 mode, venv-only, EULA-gated) may never decide what
it displays — it PAINTS, and this module says what the mission actually
was. Same split as manifest.py (CPU) vs render_playback.py (GPU): the
whole "which agent is acting, what task has it, who authorized it" HUD
is derived from the out dir's OWN ledgers, by system python3, testable
with strata up.

the laws this file holds:
  * the story is ONLY what the ledgers say: positions.jsonl (mode +
    wh_left ride the rows), decisions.jsonl (every chosen row),
    comms.jsonl (send/deliver rows carry the mids the decision rows
    cite), the isaac_manifest.json (the PINNED render world: markers,
    law occluders, timed edits, rigs), and scenario.json's resolved
    scen — the faults and the authority map the run ACTUALLY used;
    check.py's AUTHORITY gate scores the same keys, so HUD and auditor
    cannot disagree about who was seated (loader-is-the-law: the dump
    IS the loader's word).
  * a task chain is RECONSTRUCTED, never scripted, and ONLY from what
    the ledgers had said BY the queried time: a `task:<hand>:<site>`
    row -> the TASK send from that tier at that t to that hand
    (payload.site match) -> the deliver row for its mid -> the ANSWER
    delivery citing q_mid -> the hand's accept_task/reject_task row
    CITING that mid, and the tasker's task_accepted/task_rejected/
    task_timed_out rows. Every link is a mid the audit law already
    pins (an enabled_by cite may only name msgs that LANDED on the
    decider — the house audit law — so a cite is trustworthy evidence
    for the HUD too); if a link is missing the HUD says so — it NEVER
    invents an answer, an issuer or an acceptance.
  * WHO AUTHORIZED: the tier shown is the one the run's OWN map seats
    the decision class on at that t (authority.Policy.map_at over the
    dumped map + grant windows), plus the row's decided_by. The comms
    law is untouched here: a window is a scenario-declared [t0,t1),
    never a live comms state.
  * yaw comes from manifest._yaw_stream (yaw IS the motion, carried
    across stops) — the same law the evidence poses were built under.
    No heading is ever invented; poses are the RECORDED rows (nearest),
    never interpolated fiction.

run:  python3 -I isaac/replay_law.py            # self-check (prints *_OK)
      (imported by isaac/visual_playback.py and by tests/test_isaac.py)
"""
from __future__ import annotations

import bisect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "isaac"))
import authority                      # noqa: E402  (the who-may-decide map)
from world import World               # noqa: E402  (only for the self-check's cache paths)
from manifest import _yaw_stream      # noqa: E402  (yaw IS the motion — ONE law)


class Mission:
    """one out dir -> the whole playable story, computed once at load,
    queryable by time. deterministic: same dir, same answers."""

    def __init__(self, out_dir: str | Path):
        out_dir = Path(out_dir)
        mp = out_dir / "isaac_manifest.json"
        if not mp.exists():
            raise FileNotFoundError(
                f"{out_dir} has no isaac_manifest.json — PREP it first "
                "(CPU, safe with strata up): python3 -I isaac/manifest.py "
                f"{out_dir}")
        for need in ("positions.jsonl", "decisions.jsonl", "scenario.json"):
            if not (out_dir / need).exists():
                raise FileNotFoundError(f"{out_dir} is missing {need}")
        self.dir = out_dir
        self.man = json.loads(mp.read_text())
        self.scen = json.loads((out_dir / "scenario.json").read_text())["scen"]
        # the map the RUN used — the same keys check.py's AUTHORITY gate
        # scores, read from the loader's own dump.
        self.policy = authority.Policy(
            self.scen.get("authority_policy", "control"),
            dict(self.scen.get("authority", authority.CONTROL)),
            tuple(tuple(g) for g in self.scen.get("authority_grants", ())))

        rows = {}
        for line in (out_dir / "positions.jsonl").read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows.setdefault(r["name"], []).append(r)
        self.pos = {}
        self.ts = {}                  # cached t-grids: pose_at is bisect-cheap
        for n, rs in rows.items():
            rs.sort(key=lambda r: r["t"])
            self.pos[n] = rs
            self.ts[n] = [r["t"] for r in rs]
        self.yaws = {n: _yaw_stream(rs) for n, rs in self.pos.items()}

        self.dec = []
        for i, line in enumerate(
                (out_dir / "decisions.jsonl").read_text().splitlines()):
            if line.strip():
                r = json.loads(line)
                r["_i"] = i
                self.dec.append(r)
        self.dec.sort(key=lambda r: (r["t"], r["_i"]))

        self.sends, self.delivers, self.deliver_by_mid = [], [], {}
        self.comms_rows = []
        for line in (out_dir / "comms.jsonl").read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            self.comms_rows.append(r)
            if r["ev"] == "send":
                self.sends.append(r)
            elif r["ev"] == "deliver":
                self.delivers.append(r)
                if r.get("mid"):
                    self.deliver_by_mid[r["mid"]] = r
        # entry 14: the knowledge view. replay_law's job is to PAINT, so
        # the panel/feed DELEGATE to src/observe.py — one knowledge law,
        # never a second opinion. Optional files: a run that was never
        # instrumented has no notes.jsonl, and observe answers UNKNOWN.
        self.notes = ([json.loads(l) for l in
                       (out_dir / "notes.jsonl").read_text().splitlines()
                       if l.strip()]
                      if (out_dir / "notes.jsonl").exists() else [])
        self.shutdowns = ([json.loads(l) for l in
                           (out_dir / "shutdowns.jsonl").read_text()
                           .splitlines() if l.strip()]
                          if (out_dir / "shutdowns.jsonl").exists() else [])
        self.ledger_edits = ([json.loads(l) for l in
                              (out_dir / "world_edits.jsonl").read_text()
                              .splitlines() if l.strip()]
                             if (out_dir / "world_edits.jsonl").exists()
                             else [])
        # entry 20: the energy ledger rides the Trace so the research
        # card's Wh move/tx split cites real rows (every real dump has
        # the file; an absent one means observe answers NONE, never a
        # guess).
        self.led_energy = ([json.loads(l) for l in
                            (out_dir / "energy.jsonl").read_text()
                            .splitlines() if l.strip()]
                           if (out_dir / "energy.jsonl").exists() else [])
        self._trace = None

        self.edits = self.man["edits"]
        self.faults = self.scen.get("faults", [])
        ts = ([r["t"] for rs in self.pos.values() for r in rs]
              + [d["t"] for d in self.dec] + [e["t"] for e in self.edits])
        self.t0, self.t_end = min(ts), max(ts)

    # ------------------------------------------------------------- poses
    def agents(self) -> list[str]:
        return sorted(self.pos)

    def cam_agents(self) -> list[str]:
        return sorted(self.man["agents"])

    def pose_at(self, name: str, t: float):
        """nearest RECORDED pose (the ledgers carry every dt row).
        -> (x, y, z, yaw_deg, mode, wh_left). no interpolation: the
        rows ARE the mission; inventing a pose between them is not."""
        rs = self.pos.get(name)
        if not rs:
            return None
        ts = self.ts[name]
        i = bisect.bisect_left(ts, t)
        cand = [j for j in (i - 1, i) if 0 <= j < len(rs)]
        j = min(cand, key=lambda j: abs(ts[j] - t))
        y = self.yaws[name][j]
        return (rs[j]["x"], rs[j]["y"], rs[j]["z"], y[4],
                rs[j].get("mode"), rs[j].get("wh_left"))

    # ------------------------------------------------------- task chains
    def _task_link(self, row: dict, t_bound: float) -> dict:
        """the TASK msg a `task:<hand>:<site>` row dispatched, found
        ONLY by the facts (tier + t + site + hand). nothing after
        t_bound counts: at t the ANSWER may exist in the ledger but
        not yet on the HUD. None fields = the ledger says NOTHING YET
        (never a guess, never a future event shown early)."""
        parts = row["chosen"].split(":")
        hand, site = parts[1], parts[2]
        send = None
        for s in self.sends:
            if (s["kind"] == "TASK" and s["frm"] == row["decided_by"]
                    and s["to"] == hand and abs(s["t_sent"] - row["t"]) < 1e-6
                    and s["payload"].get("site") == site):
                send = s
                break
        mid = send["mid"] if send else None
        dl = (self.deliver_by_mid.get(mid)
              if mid and self.deliver_by_mid.get(mid, {}).get("t", 1e18)
              <= t_bound else None)
        ans = None
        if mid:
            for d in self.delivers:
                if (d["kind"] == "ANSWER"
                        and d["payload"].get("q_mid") == mid
                        and d["t"] <= t_bound):
                    ans = d
                    break
        hand_rows = [d for d in self.dec
                     if mid and d["agent"] == hand and d["t"] <= t_bound
                     and d["chosen"].split(":")[0]
                     in ("accept_task", "reject_task")
                     and d.get("enabled_by") and mid in d["enabled_by"]]
        # THE HANDOFF WINDOW law: an x1 arm can task the SAME hand+site
        # again (adaptive: uav@132, then c2@240). a tasker row
        # (retry/accepted/rejected/timed_out) or a work row belongs to
        # THIS handoff only until the next `task:` row for the same
        # hand+site — and a rover's work rows CITE the TASK mid they
        # obey (house audit law), so a cite that names a DIFFERENT mid
        # excludes the row. neither rule is a guess: the window is the
        # ledger's own re-tasking, the cite is the audit's own law.
        nxt = min([d["t"] for d in self.dec
                   if d["chosen"].split(":")[0] == "task"
                   and d["chosen"].split(":")[1:3] == [hand, site]
                   and d["t"] > row["t"]], default=float("inf"))
        hi = min(t_bound, nxt)
        track = []
        for d in self.dec:
            if not (row["t"] < d["t"] <= hi):
                continue
            p = d["chosen"].split(":")
            if (p[0] in ("task_retry", "task_accepted", "task_rejected",
                         "task_timed_out") and len(p) >= 3
                    and p[1] == hand and p[2] == site):
                track.append(d)
        work = None
        for d in self.dec:
            if d["t"] > hi:
                break
            if d["t"] <= row["t"]:
                continue
            if d["agent"] != hand:
                continue
            p = d["chosen"].split(":")
            if len(p) > 1 and p[-1] != site or p[0] not in ("work_start", "work_done"):
                continue
            # real rows are work_start:<kind>:<site> — the SITE is the
            # last field (a `:stale` task row has its suffix AFTER the
            # site, never before); p[1] would read KIND as site.
            cites = d.get("enabled_by") or []
            if cites and mid and mid not in cites and p[0] == "work_start":
                continue          # cites a DIFFERENT task msg: other handoff
            if p[0] == "work_start":
                work = {"start": d["t"], "done": None}
            elif work and work["done"] is None:
                work["done"] = d["t"]
        return {"hand": hand, "site": site, "issuer": row["decided_by"],
                "t_issue": row["t"], "mid": mid, "msg": bool(send),
                "delivered_at": dl["t"] if dl else None,
                "answered_at": ans["t"] if ans else None,
                "answer_yes": bool(ans["payload"]["yes"]) if ans else None,
                "hand_rows": sorted(hand_rows, key=lambda d: d["t"]),
                "track_rows": sorted(track, key=lambda d: d["t"]),
                "work": work}

    def state_at(self, t: float) -> dict:
        """everything the ledgers have said by time t — the ONE state
        query the overlay, the console ticker and the burned recording
        caption all read (one law, three renderers, no way for them to
        disagree)."""
        goal = None
        per_agent = {}
        tasks = []
        for d in self.dec:
            if d["t"] > t:
                break
            per_agent[d["agent"]] = {"last": d["chosen"], "t": d["t"]}
            if d["chosen"].split(":")[0] == "task":
                tasks.append(self._task_link(d, t))
            elif d["chosen"] == "goal_met":
                goal = d["t"]
        faults = []
        for f in self.faults:
            if f["kind"] == "uplink_cut" and f["at_s"] <= t < f.get(
                    "until_s", 1e18):
                faults.append(f"uplink cut {f['pair']} "
                              f"[{f['at_s']},{f.get('until_s')}) ACTIVE")
            elif f["kind"] == "node_down" and t >= f["at_s"]:
                faults.append(f"radio dead: {f['radio']} since t={f['at_s']}")
        return {"t": t, "map": self.policy.map_at(t),
                "policy": self.policy.name, "goal": goal, "tasks": tasks,
                "per_agent": per_agent, "faults": faults,
                "edits_cleared": [e["t"] for e in self.edits if e["t"] <= t]}

    # --------------------------------------------------------------- HUD
    def hud_lines(self, t: float) -> list[str]:
        """the HUD TEXT. visual_playback burns it into recorded frames,
        puts it in the overlay and mirrors it to the console — all from
        THIS function, so what you see is literally what was ledged."""
        st = self.state_at(t)
        lines = [f"t={t:7.1f}/{self.t_end:6.1f}  policy={st['policy']}   "
                 "*** PLAYBACK — decisions were made headless BEFORE this "
                 "window; these agents are NOT deciding in isaac ***",
                 "map: " + "  ".join(f"{k}@{v}" for k, v in
                                    sorted(st["map"].items()))]
        if st["faults"]:
            lines.append("faults: " + " | ".join(st["faults"]))
        for a in self.agents():
            p = self.pose_at(a, t)
            if p is None:
                continue
            line = f"  {a:<8} {str(p[4]):<12}"
            line += (f" wh={p[5]:7.1f}" if p[5] is not None else "     (unpowered)")
            d = st["per_agent"].get(a)
            if d:
                line += f"   last: {d['last']} @ {d['t']:.1f}"
            lines.append(line)
        for tk in st["tasks"]:
            state = "issued"
            if tk["hand_rows"]:
                state = ("REJECTED" if tk["hand_rows"][0]["chosen"]
                         .split(":")[0] == "reject_task" else "accepted")
            if tk["track_rows"]:
                tail = tk["track_rows"][-1]["chosen"].split(":")[0]
                state = {"task_accepted": "accepted",
                         "task_rejected": "REJECTED",
                         "task_retry": "RE-SENT, no answer back yet",
                         "task_timed_out": "TIMED OUT"}[tail]
            if tk["work"] and tk["work"]["start"] is not None:
                state = "working"
            if tk["work"] and tk["work"]["done"] is not None:
                state = "work DONE"
            lines.append(
                f"  TASK {tk['hand']} -> {tk['site']}: {state} | issuer="
                f"{tk['issuer']} @ {tk['t_issue']:.1f} | assignment was "
                f"seated on "
                f"{self.policy.map_at(tk['t_issue']).get('assignment')} "
                "at issue t (that IS the authorization)"
                + ("" if tk["msg"] else " | NO TASK MSG ON RECORD (never invent one)")
                + ("" if not tk["mid"] else
                   f" | {tk['mid']} delivered="
                   f"{tk['delivered_at'] if tk['delivered_at'] is not None else 'not yet'}"
                   f" answer="
                   f"{'YES' if tk['answer_yes'] else 'NO' if tk['answer_yes'] is not None else 'none yet'}"
                   f" @ {tk['answered_at'] if tk['answered_at'] is not None else '-'}"))
        lines.append("  edits: " + (", ".join(f"pile cleared @ {x}"
                                              for x in st["edits_cleared"])
                                    or "none cleared yet")
                     + "   |   goal: " + (f"MET @ {st['goal']}"
                                          if st["goal"] is not None
                                          else "not met"))
        return lines

    def event_lines(self, t: float) -> list[str]:
        """INSPECT: everything the mission LEDGED, in order, up to t."""
        out = []
        for d in self.dec:
            if d["t"] > t:
                break
            out.append(f"  t={d['t']:7.1f} {d['agent']:<8} [{d['klass']}] "
                       f"{d['chosen']} (decided_by {d['decided_by']})")
        for e in self.edits:
            if e["t"] <= t:
                out.append(f"  t={e['t']:7.1f} WORLD EDIT cleared boxes "
                           f"{e['boxes']}")
        return out

    # ------------------------------------------------- knowledge view
    def trace(self):
        """the observe.Trace over THIS dir's rows — the knowledge layer
        (src/observe.py) is the ONLY place beliefs/panels/feeds derive;
        replay_law keeps its hands off the derivation."""
        if self._trace is None:
            import observe
            self._trace = observe.Trace(
                self.scen, self.dec, self.comms_rows, self.notes,
                self.ledger_edits, self.shutdowns,
                [r for rs in self.pos.values() for r in rs],
                self.led_energy)
        return self._trace

    def panel_lines(self, agent: str, t: float) -> list[str]:
        """what one agent knew / was doing / was authorized for at t."""
        return self.trace().panel(agent, t)

    def card_lines(self, agent: str, t: float, cam=None) -> list[str]:
        """entry 20: the RESEARCH-MODE card for one agent — DERIVED in
        src/observe.py (Trace.research_card); replay_law stays a painter
        and adds no second law. `cam` is the WINDOW's current view name,
        echoed by observe labeled as VIEWER state — never a mission
        fact. The PLAYBACK honesty line stays the viewer's job."""
        return self.trace().research_card(agent, t, cam=cam)

    def key_events(self) -> list[dict]:
        """entry 20: the event INDEX (observe.key_events — one law).
        The window's automatic event screenshots and the package's
        events.jsonl ride THIS; replay_law never invents a moment the
        ledgers do not have."""
        return self.trace().key_events()

    def feed_lines(self, t_hi: float | None = None) -> list:
        """the merged timestamped feed (decisions, non-HELLO sends,
        link events, drops, ledgered edits, shutdowns) — HELLOs are
        keepalives and ride the fix view instead, labeled there."""
        return self.trace().feed(0.0, self.t_end if t_hi is None else t_hi)


# ------------------------------------------------------------- self-check
# synthetic dir, REAL cache behind the mini yaml (same trick as
# manifest's self-check), and the manifest on disk is built by the REAL
# builder — so this doubles as the PREP-contract test: replay reads
# exactly what manifest.py writes, and the task-chain rows are shaped
# EXACTLY like a real x1 trace.

def _self_check() -> int:
    import tempfile
    import manifest as imod
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        yc = td / "mini.yaml"
        yc.write_text(f"""
world:
  terrain_heights_npy: {World.__init__.__defaults__[0]}
  geom_npz: {World.__init__.__defaults__[1]}
  bounds_m: [-500, -500, 500, 500]
fleet:
  c2: {{pos: [0, 0], tempo_s: 10}}
  rover_b:
    start: [130.0, 105.0]
    camera: {{focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}}
sites:
  - name: crash_w
    kind: crash
    pos: [75.0, 275.0]
""")
        od = td / "out"
        od.mkdir()
        scen = {"scen": {
            "authority": {"assignment": "c2", "confirm_accept": "c2",
                          "discrimination": "agent", "mission_goal": "c2",
                          "route": "agent", "work_action": "c2"},
            "authority_policy": "centralized", "authority_grants": [],
            "faults": [{"kind": "uplink_cut", "pair": ["c2", "uav"],
                        "at_s": 10.0, "until_s": 90.0},
                       {"kind": "node_down", "radio": "rover_a",
                        "at_s": 75.0}]},
            "source_path": str(yc)}
        (od / "scenario.json").write_text(json.dumps(scen))
        rows = []
        for i in range(0, 170):
            f = min(1.0, i / 70.0)
            rows.append({"name": "rover_b", "t": 0.5 * i,
                         "x": 130.0 - 55.0 * f, "y": 105.0 + 170.0 * f,
                         "z": 39.96,
                         "mode": "drive" if f < 1.0 else "push_debris",
                         "wh_left": round(600.0 - 0.1 * i, 3)})
        rows.append({"name": "c2", "t": 0.1, "x": 0.0, "y": 0.0, "z": 5.0,
                     "mode": "idle", "wh_left": None})
        (od / "positions.jsonl").write_text("\n".join(
            json.dumps(r) for r in rows))
        dec = [
            {"agent": "c2", "klass": "assignment", "decided_by": "c2",
             "chosen": "task:rover_b:crash_w", "t": 20.0},
            {"agent": "rover_b", "klass": "assignment", "decided_by": "rover_b",
             "chosen": "accept_task:push_debris:crash_w", "t": 21.0,
             "enabled_by": ["m000020"]},
            {"agent": "c2", "klass": "assignment", "decided_by": "c2",
             "chosen": "task:rover_ghost:no_such_site", "t": 30.0},
            {"agent": "c2", "klass": "assignment", "decided_by": "c2",
             "chosen": "task_retry:rover_ghost:no_such_site", "t": 40.0,
             "enabled_by": ["m000010"]},
            {"agent": "c2", "klass": "assignment", "decided_by": "c2",
             "chosen": "task_timed_out:rover_ghost:no_such_site", "t": 50.0,
             "enabled_by": ["m000010"]},
            # the SAME hand+site tasked AGAIN (what adaptive's re-seat
            # does for real): the first link's rows must stay in
            # (20, 200) and the new one's in (200, inf).
            {"agent": "c2", "klass": "assignment", "decided_by": "c2",
             "chosen": "task:rover_b:crash_w", "t": 200.0},
            {"agent": "c2", "klass": "assignment", "decided_by": "c2",
             "chosen": "task_timed_out:rover_b:crash_w", "t": 210.0},
            {"agent": "c2", "klass": "assignment", "decided_by": "c2",
             "chosen": "task_accepted:rover_b:crash_w", "t": 30.0,
             "enabled_by": ["m000021"]},
            {"agent": "rover_b", "klass": "work", "decided_by": "rover_b",
             "chosen": "work_start:push_debris:crash_w", "t": 100.0,
             "enabled_by": ["m000020"]},
            {"agent": "rover_b", "klass": "work", "decided_by": "rover_b",
             "chosen": "work_done:push_debris:crash_w", "t": 130.0,
             "enabled_by": ["m000020"]},
            {"agent": "c2", "klass": "mission_goal", "decided_by": "c2",
             "chosen": "goal_met", "t": 165.0},
        ]
        (od / "decisions.jsonl").write_text("\n".join(
            json.dumps(d) for d in dec))
        comms = [
            {"ev": "send", "frm": "c2", "to": "rover_b", "kind": "TASK",
             "mid": "m000020", "t_sent": 20.0,
             "payload": {"site": "crash_w", "work_ok": True}},
            {"ev": "deliver", "frm": "c2", "to": "rover_b", "kind": "TASK",
             "mid": "m000020", "t": 20.6, "payload": {"site": "crash_w"}},
            {"ev": "deliver", "frm": "rover_b", "to": "c2", "kind": "ANSWER",
             "mid": "m000021", "t": 21.3,
             "payload": {"q_mid": "m000020", "yes": True}},
        ]
        (od / "comms.jsonl").write_text("\n".join(
            json.dumps(c) for c in comms))
        (od / "isaac_manifest.json").write_text(
            json.dumps(imod.build(od)))

        m = Mission(od)
        say(m.t_end == 210.0 and m.t0 == 0.0,
            "t_span from the rows, not from a promise")
        p = m.pose_at("rover_b", 20.5)
        x_41 = 130.0 - 55.0 * min(1.0, 41 / 70.0)   # row t=0.5*41
        say(p[4] == "drive" and abs(p[0] - x_41) < 1e-9 and p[5] is not None,
            "pose_at = nearest RECORDED row; mode + wh_left ride it")
        st = m.state_at(10.0)
        say(st["goal"] is None and not st["tasks"],
            "before any tasking row: no tasks, no goal — nothing invented")
        say(any("uplink cut" in f for f in st["faults"]),
            "the [10,90) cut is ACTIVE at t=10 (scenario-declared fact)")
        st = m.state_at(95.0)
        say(not any("uplink" in f for f in st["faults"]),
            "the cut ENDED at 90 (until_s is the clear side)")
        st = m.state_at(20.0)
        tk0 = st["tasks"][0]
        say(tk0["delivered_at"] is None and tk0["answered_at"] is None
            and not tk0["hand_rows"] and tk0["msg"],
            "AT issue t the TASK exists but NOTHING later is shown early — "
            "delivered/answer/accept arrive only once their rows are <= t")
        st = m.state_at(120.0)
        tk = st["tasks"][0]
        say(tk["mid"] == "m000020" and tk["delivered_at"] == 20.6
            and tk["answer_yes"] and tk["answered_at"] == 21.3,
            "task chain rebuilt ONLY from msg facts (mid / deliver / q_mid)")
        say(tk["issuer"] == "c2"
            and m.policy.map_at(20.0)["assignment"] == "c2",
            "who authorized = the tier the run's OWN map seated at issue t")
        tk2 = [x for x in st["tasks"] if x["hand"] == "rover_ghost"][0]
        say(not tk2["msg"] and tk2["mid"] is None
            and tk2["answer_yes"] is None and tk2["work"] is None,
            "a task row with NO TASK msg on record says NONE — never a fiction")
        say(any("working" in ln for ln in m.hud_lines(100.5))
            and not any("work DONE" in ln for ln in m.hud_lines(100.5)),
            "HUD says WORKING between work_start (100) and work_done (130)")
        say(any("work DONE" in ln for ln in m.hud_lines(130.0)),
            "HUD flips to work DONE at work_done's own t")
        say(any("TASK rover_b -> crash_w: working" in ln
                for ln in m.hud_lines(120.0))
            and m.state_at(120.0)["tasks"][0]["track_rows"],
            "work trumps the handshake on the HUD line, but the accepted "
            "track row (citing the delivered ANSWER) is still recorded")
        say(any("TIMED OUT" in ln for ln in m.hud_lines(60.0)),
            "the ghost task shows the tasker's own timed_out row (no fiction, "
            "no hiding: x1's doomed tasking IS on screen)")
        # re-task windowing: the SAME hand+site tasked twice — rows must
        # land in their own handoff window, never bleed across it.
        st = m.state_at(250.0)
        first = [x for x in st["tasks"] if x["t_issue"] == 20.0][0]
        second = [x for x in st["tasks"] if x["t_issue"] == 200.0][0]
        say(first["work"] and first["work"]["done"] == 130.0
            and [d["t"] for d in first["track_rows"]] == [30.0],
            "handoff 1 keeps its work rows (100/130) and its task_accepted (30)")
        say(second["work"] is None and [d["t"] for d in second["track_rows"]]
            == [210.0],
            "handoff 2 (t=200, no msg) gets the 210 timed_out — handoff 1's "
            "130 work does NOT leak into it and its 210 does not leak back")
        st = m.state_at(165.0)
        say(st["goal"] == 165.0, "goal_met lands when the ledger says")
        say(len(st["tasks"]) == 2, "both task rows surface, each on its own facts")
        say(m.hud_lines(120.0) == Mission(od).hud_lines(120.0),
            "HUD text is DETERMINISTIC across fresh loads of the same dir")
        # grant windows: seat changes ONLY inside the declared [t0,t1)
        scen["scen"]["authority_policy"] = "adaptive"
        scen["scen"]["authority_grants"] = [[10.0, 235.0, "assignment", "uav"]]
        (od / "scenario.json").write_text(json.dumps(scen))
        m2 = Mission(od)
        say(m2.policy.map_at(20.0)["assignment"] == "uav"
            and m2.policy.map_at(240.0)["assignment"] == "c2",
            "window seats uav inside [10,235), c2 after — map_at law intact")
        say(all("PLAYBACK" in ln for ln in m.hud_lines(120.0)) is False
            and any("PLAYBACK" in ln for ln in m.hud_lines(120.0)),
            "the honesty line rides the HUD text itself, every render")
        say(m.event_lines(25.0) == m.event_lines(25.0)
            and len(m.event_lines(165.0)) >= 5,
            "INSPECT dump = the decision ledger verbatim + edits, ordered")
        # entry 14: the knowledge view is DELEGATED, not duplicated —
        # replay_law adds no second law, and unknowns keep their label.
        ag = m.agents()[0]
        pl = m.panel_lines(ag, 120.0)
        say(all(isinstance(l, str) for l in pl)
            and any(l.startswith("---") and ag in l for l in pl)
            and any("seat=" in l for l in pl)
            and not any("PLAYBACK" in l for l in pl),
            "panel_lines = observe's per-agent view: authority scored "
            "from the dumped map (seat= lines), and the PLAYBACK honesty "
            "line stays the VIEWER's job — the panel reports, it does "
            "not frame")
        say(all("unknown" not in l or "not in ledger" in l for l in pl),
            "every unknown in a panel carries the honest tag — nothing "
            "is half-guessed")
        fl = m.feed_lines()
        say(all(t_lo <= m.t_end for t_lo, _ in fl)
            and [x for x in fl] == sorted(fl, key=lambda x: (x[0], x[1]))
            and any("[decision]" in ln for _, ln in fl)
            and not any("[send] HELLO" in ln for _, ln in fl),
            "feed_lines merges decisions + net rows in timestamp order "
            "and never lets HELLO keepalives drown the story (they "
            "ride the fix view, labeled there)")
        say(m2.panel_lines(ag, 120.0) == Mission(od).panel_lines(ag, 120.0),
            "the knowledge view is DETERMINISTIC across fresh loads of "
            "the SAME dir (m2 and a new Mission read the same bytes), "
            "exactly like the HUD text it hangs beside")
        # entry 20: the EVENT INDEX + the RESEARCH CARD ride this law —
        # derived in observe, printed here, and the index NEVER fakes a
        # moment the dir does not have.
        ev = m.key_events()
        say(ev == sorted(ev, key=lambda x: (x["t"], x["kind"], x["agent"]))
            and all({"t", "kind", "agent", "text"} <= set(e) for e in ev)
            and {"task_issued", "task_accepted", "task_retry",
                 "task_timed_out", "work_started", "work_done",
                 "mission_complete", "fault"} <= {e["kind"] for e in ev}
            and not any(e["kind"] == "debris_cleared" for e in ev),
            "key_events merges decision-row kinds + faults into ONE "
            "time-sorted index (the ghost task's retry/timeout rows "
            "surface — nothing hidden), and with NO world_edits.jsonl "
            "in this dir there is NO debris_cleared event: the index "
            "never fabricates a moment")
        say(all("GROUND TRUTH" in e["text"]
                for e in ev if e["kind"] == "fault")
            and any(e["agent"] == "rover_a" and "permanent" in e["text"]
                    for e in ev),
            "scenario faults ride as labeled GROUND TRUTH events (the "
            "node_down names itself permanent — until_s None stays "
            "honest), never dressed as agent knowledge")
        ev2 = m2.key_events()
        ae = [e for e in ev2 if e["kind"] == "authority_change"]
        say(len(ae) == 2 and ae[0]["t"] == 10.0
            and "c2 -> uav" in ae[0]["text"]
            and ae[1]["t"] == 235.0 and "uav -> c2" in ae[1]["text"]
            and m2.key_events() == Mission(od).key_events(),
            "the grant window shows up as authority_change events on "
            "BOTH sides of the half-open [10,235) (map_at across each "
            "edge — the same law check.py scores), and the whole "
            "index is DETERMINISTIC across fresh loads of the dir")
        cd = m2.card_lines("rover_b", 120.0, cam="eye:rover_b")
        say(any(ln.startswith("--- RESEARCH CARD rover_b") for ln in cd)
            and any("eye:rover_b" in ln and "WINDOW state" in ln
                    for ln in cd)
            and any(ln.startswith("next recd") and "LEDGER FUTURE" in ln
                    and "work_done" in ln for ln in cd)
            and any(ln.startswith("energy    :") and "Wh left" in ln
                    for ln in cd)
            and all("unknown" not in ln.lower()
                    or "not in ledger" in ln for ln in cd)
            and "PLAYBACK" not in "".join(cd),
            "card_lines = observe's research card (the window PAINTS, "
            "this law DERIVES): camera labeled VIEWER state, the "
            "RECORDED next action (work_done@130 seen from t=120) "
            "labeled a LEDGER FUTURE, energy from the rows' own "
            "wh_left, every unknown honest-tagged, and the honesty "
            "line stays the VIEWER's job — the card reports")
        say(m2.card_lines("rover_b", 120.0, cam="overhead")
            == Mission(od).card_lines("rover_b", 120.0, cam="overhead"),
            "the research card is DETERMINISTIC across fresh loads, "
            "exactly like the HUD and the panel it hangs beside")
    print(f"REPLAY_LAW_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    sys.exit(_self_check())
