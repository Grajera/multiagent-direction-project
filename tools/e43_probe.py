#!/usr/bin/env python3
"""e43_probe.py — entry 43 (DESIGN §12.11): the x43 cooperative stage,
MEASURED. The brief's verification pass, not an evaluation framework.

The x1_probe precedent (tools/x1_probe.py), ported to a planted stage:
the SHIPPED loader loads x43_base.yaml; everything printed is world +
comms + camera algebra or a completed Rollout's own ledgers.

FIVE runs answer the brief's questions:

  A  the STAGE AS CONFIGURED (confirm.need: two_agents, rover_b built
     without the survey hand): the rule arm's honest shape. THE STAGE
     ASSERTS: goal latches on crash_p with TWO DISTINCT confirmers;
     every crash_p confirm postdates the ledgered world edit; crash_v
     gets exactly ONE distinct reporter (never accepted); the push
     (work_start rows, the 40 s dwell law) carries the mission.
  B  knob ONLY (two_agents, rover_b's survey capability restored):
     proves the capability gate is NECESSARY — the shovel accepts the
     crash_v look-order, agent.py's replace law silently EVICTS the
     held-but-unstarted push, and two distinct reporters land on
     crash_v anyway. Mission "completes" with ZERO world edits.
  C  geometry ONLY (crash_v moved out of rover_b's spawn cone, survey
     still declared): proves NO geometry is sufficient — a tasked
     rover walks toward any open marker and its eye confirms; only a
     later timestamp changes. (And camera DOMINANCE, measured below:
     at these placements every point rover_a's eye resolves, the UAV's
     eye resolves too — hiding crash_v from the coordinator's lens
     while keeping it scout-discoverable is geometrically impossible.)
  D  counterfactual WITHOUT the push (rover_b's push capability
     removed; rover_a's declared-but-unarmed push still rejects
     honestly): the goal NEVER latches — debris clearing is genuinely
     necessary.
  E  the same stage with the site NAMES swapped (buried site sorts
     AFTER the open one): the shortcut returns by name alone, because
     uav.py's hover-chase law takes sorted(beliefs)[0] — a dependency
     every arm inherits; keep it on purpose or fix it with a law.

Also printed, pre-run, from algebra only: planted boxes; per-agent
camera resolves at SPAWN planes (pre-shove: crash_p blind to every
eye, crash_v resolved by uav + rover_a); the UAV aerial sweep over
crash_p vantages (0 resolving = the pile truly blinds every lawful
hover); rover camera dominance; the radio pair matrix (the exact
min(r_m)+LOS law comms.links_at uses, antennas included); first-HELO
taskable times. Post-run: the same camera matrix with the pile GONE
(run A's world, edited by the ledgered shove) — the shove opens the
observation path, measured.

Deterministic policies only (knobs OFF = the shipped rule laws);
zero scenario-code change between runs — B/C/D are honest in-memory
mutations of the LOADED scenario dict, each printed as it mutates.

run:  python3 tools/e43_probe.py
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "src"))

import run_mission                      # registers brains + loader
from rollout import Rollout


def d2(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def load(mut=None):
    scen = run_mission.load_scenario(run_mission.scenario_path("x43_base"))
    if mut:
        mut(scen)
    return scen


def spawn3(scen, name):
    sp = scen["fleet"][name]
    return (sp["start"][0], sp["start"][1], sp["z_m"])


def goal_of(ro):
    """(site, agent, t) of the accepted confirm that latched the goal,
    read from the decisions ledger — the same rows check.py scores."""
    agent, t = run_mission.goal_met(ro)
    site = None
    for d in ro.decisions:
        if d["klass"] == "confirm_accept":
            site = d["chosen"].split(":")[-1]
    return site, agent, t


def confirmers_of(ro):
    """site -> distinct reporters, straight from c2 rule 3's own count
    (a measurement read of state, never a mutation)."""
    return {s: sorted(cs) for s, cs in ro.agents["c2"]._confirmers.items()}


def edits_of(ro):
    return [(e["t"], e["agent"], e["site"], len(e["boxes"]))
            for e in ro.world_edits]


def rows(ro, kinds):
    """compact milestone rows: (t, agent, klass, chosen) matching any
    of the chosen-prefixes — what the brief's questions are answered
    from, quote-able verbatim."""
    out = []
    for d in ro.decisions:
        c = d["chosen"]
        if any(c.startswith(k) for k in kinds):
            out.append((d["t"], d["agent"], d["klass"], c))
    return out


def print_rows(rs, limit=None):
    for t, a, k, c in (rs if limit is None else rs[:limit]):
        print(f"    t={t:8.2f} {a:7s} {k:17s} {c}")
    if limit is not None and len(rs) > limit:
        print(f"    … {len(rs) - limit} more")


def verdict(cond, ok_msg, bad_msg):
    print(f"    {'PASS' if cond else 'FAIL'}  {ok_msg if cond else bad_msg}")
    return bool(cond)


def cam_matrix(w, scen, sites, label):
    print(f"\n-- camera resolves, {label} (SPAWN planes + own cam spec) --")
    for name in ("uav", "rover_a", "rover_b"):
        sp = scen["fleet"][name]["start"]
        obs = (sp[0], sp[1], scen["fleet"][name]["z_m"])
        cam = scen["fleet"][name]["camera"]
        for s in sites:
            ok, px, dd = w.cam_sees(cam, obs, s["pos"],
                                    cam["marker_size_m"], cam["min_px"])
            print(f"  {name:7s} -> {s['name']:8s} d={dd:7.1f} m "
                  f"resolves={ok}  px={px:.2f}")


def main():
    scen0 = load()
    ro_a = Rollout(scen0)
    w = ro_a.world
    fleet = scen0["fleet"]

    c2sp = scen0["fleet"]["c2"]
    print(f"== x43_base: world {len(w.lo)} planted boxes, "
          f"mission_s {scen0['mission_s']}, confirm_required "
          f"{c2sp.get('confirm_required', 1)} (the two_agents translation), "
          f"lock {scen0['fleet']['uav']['lock_secs']} s "
          f"{scen0['fleet']['uav']['lock_law']} law on every looking agent, "
          f"relay_provenance {scen0['fleet']['uav'].get('relay_provenance')} ==")
    for i in range(len(w.lo)):
        print(f"  box{i}: lo {tuple(round(v, 1) for v in w.lo[i])} "
              f"hi {tuple(round(v, 1) for v in w.hi[i])}")

    cam_matrix(w, scen0, ro_a.sites, "PRE-shove")

    print("\n-- uav aerial sweep over crash_p vantages (blind?) --")
    cp = next(s for s in ro_a.sites if s["name"] == "crash_p")
    ucam = fleet["uav"]["camera"]
    uz = fleet["uav"]["z_m"]
    resolved = 0
    for vx in [cp["pos"][0] + k for k in range(-440, 441, 55)]:
        for vy in [cp["pos"][1] + k for k in range(-440, 441, 55)]:
            if d2((vx, vy), cp["pos"]) > 440.0:
                continue
            ok, _px, _d = w.cam_sees(ucam, (vx, vy, uz), cp["pos"],
                                     ucam["marker_size_m"], ucam["min_px"])
            resolved += 1 if ok else 0
    print(f"  vantage grid +-440 m step 55 m: {resolved} resolving "
          f"vantages (0 = the pile truly blinds every lawful hover)")

    print("\n-- camera DOMINANCE lemma (geometry cannot hide a "
          "scout-visible site from the coordinator's eye) --")
    ra = spawn3(scen0, "rover_a")[:2]
    usp = fleet["uav"]["start"]
    rcam = fleet["rover_a"]["camera"]
    n_ra = n_uav_fail = 0
    fails = []
    for dx in range(-240, 241, 20):
        for dy in range(-240, 241, 20):
            pt = (ra[0] + dx, ra[1] + dy, 0.6)
            ok_ra, _px, _d = w.cam_sees(rcam, ra + (scen0["fleet"]["rover_a"]["z_m"],),
                                        pt, rcam["marker_size_m"],
                                        rcam["min_px"])
            if not ok_ra:
                continue
            n_ra += 1
            ok_u, _px2, _d2 = w.cam_sees(ucam, (usp[0], usp[1], uz), pt,
                                         ucam["marker_size_m"], ucam["min_px"])
            if not ok_u:
                n_uav_fail += 1
                fails.append((round(pt[0]), round(pt[1])))
    sep = d2(usp, ra)
    print(f"  grid +-240 m step 20 m about rover_a spawn: {n_ra} pts its eye "
          f"resolves; UAV fails to resolve {n_uav_fail} of them: {fails} "
          f"(the ONE shadow class: cells the 3 m pile itself occludes from "
          f"the 80 m hover — crash_p's own footprint, not a live crash_v "
          f"placement)")
    print(f"  algebra: same focal/aperture, res 1920 vs 960 -> max resolve "
          f"440.3 vs 220.2 m; uav<->rover_a separation {sep:.1f} m; "
          f"worst-case uav distance 220.2+{sep:.1f} = "
          f"{220.2 + sep:.1f} m < 440.3 m -> DOMINATED at every point "
          f"clear of the pile: geometry cannot hide a scout-discoverable "
          f"crash_v from the coordinator's eye")

    print("\n-- radio links at t=0 (range + LOS through the pile) --")
    radios = {n: ro_a.net.r[n] for n in ro_a.names}
    pos = {n: ro_a.agents[n].pos for n in ro_a.names}
    for a, b in itertools.combinations(sorted(ro_a.names), 2):
        pa, pb = (pos[a][0], pos[a][1], pos[a][2] + radios[a].ant_z_m), \
                 (pos[b][0], pos[b][1], pos[b][2] + radios[b].ant_z_m)
        dd = ((pa[0]-pb[0])**2 + (pa[1]-pb[1])**2 + (pa[2]-pb[2])**2) ** 0.5
        lim = min(radios[a].r_m, radios[b].r_m)
        los = w.los(pa, pb, terrain=False)
        print(f"  {a:7s}<->{b:7s} d={dd:7.1f} limit={lim:7.1f} "
              f"range_ok={dd <= lim} los={los}  link={dd <= lim and los}")

    print("\n-- first HELLO lands at uav (lawfully taskable from) --")
    for rv in ("rover_a", "rover_b"):
        hs = fleet[rv]["radio"]["hello_s"]
        print(f"  {rv}: hello_s {hs} -> first fix at uav "
              f"~{hs + fleet['uav']['radio']['latency_s'] + hs/9600*37:.1f} s"
              "   (never-heard before that: UNTASKABLE by law)")

    # ---------------------------------------------------------------- run A
    print("\n" + "=" * 72)
    print("RUN A — the stage AS CONFIGURED (two_agents; rover_b built "
          "without survey)")
    ro = ro_a.run()
    site, agent, gt = goal_of(ro)
    conf = confirmers_of(ro)
    print(f"  goal_met {site!r} accepted by {agent} at t={gt}   "
          f"digest {ro.digest()[:16]}…")
    print(f"  c2 rule-3 distinct confirmers per site: {conf}")
    print(f"  world edits: {edits_of(ro)}")
    print("  milestone rows:")
    print_rows(rows(ro, ("saw:", "confirmed:", "accept", "reject_task",
                         "task:", "task_", "none_", "work_", "hold:",
                         "ask:", "answer_", "stand_down", "pursue:",
                         "goal_met")))
    cam_matrix(ro.world, scen0, ro.sites,
               "POST-shove (the ledgered edit removed the pile)")
    print("  energy (Wh left / spent):")
    for n in sorted(ro.batteries):
        b = ro.batteries[n]
        print(f"    {n:8s} left {b.left:7.2f} / {b.capacity:.0f}  spent "
              + " ".join(f"{k}:{v:.2f}" for k, v in sorted(b.spent.items())))

    t_edit = edits_of(ro)[0][0] if ro.world_edits else None
    acc = [d["chosen"] for d in ro.decisions
           if d["klass"] == "confirm_accept"]
    confirms_t = {d["chosen"].split(":")[1]: d["t"] for d in ro.decisions
                  if d["chosen"].startswith("confirmed:")}
    okA = True
    okA &= verdict(site == "crash_p", "goal latches on crash_p (not the "
                                      "open marker)", f"goal latched on "
                                      f"{site!r} — the shortcut stands")
    okA &= verdict(acc == ["accept2:crash_p"],
                   "exactly one accept row: accept2:crash_p", f"accept rows {acc}")
    okA &= verdict(conf.get("crash_v") == ["rover_a"],
                   "crash_v has ONE distinct reporter (rover_a) — never "
                   "accepted, still its scout role", f"crash_v confirmers "
                   f"{conf.get('crash_v')}")
    okA &= verdict(sorted(conf.get("crash_p", [])) == ["rover_b", "uav"],
                   "crash_p confirmers = rover_b (the shovel's own eye at "
                   "the shove) + uav (hover-stare over the cleared marker)",
                   f"crash_p confirmers {conf.get('crash_p')}")
    okA &= verdict(t_edit is not None and all(
                   confirms_t[s] >= t_edit for s in ("crash_p",) if s in confirms_t)
                   and "work_start:push_debris:crash_p" in
                   [c for _t, _a, _k, c in rows(ro, ("work_start",))],
                   "every crash_p confirm postdates the ledgered push edit "
                   "(work_start:push_debris:crash_p on the record)",
                   "crash_p confirmed without a shove — impossible by law, "
                   "check the world")
    gaps = {a: t - t_edit for (t, a, _k, c) in rows(ro, ("confirmed:",))
            if c == "confirmed:crash_p" and t_edit is not None}
    okA &= verdict(gaps and min(gaps.values()) <= 40.15 and
                   all(40.0 <= g <= 42.5 for g in gaps.values()),
                   f"the 40 s dwell law UNCHANGED, measured per confirmer "
                   f"(lock start >= edit; each confirm = lock+40): "
                   f"confirm_t - t_edit = { {a: round(g,2) for a,g in gaps.items()} }",
                   f"dwell gaps {gaps} — the 40 s law moved?")
    okA &= verdict(
        not any(c == "saw:crash_p" and a == "rover_a"
                for _t, a, _k, c in rows(ro, ("saw:",)))
        and not any(c in ("ask:crash_p", "stand_down:crash_p",
                          "pursue:crash_p:granted")
                    for _t, _a, _k, c in rows(ro, ("ask:", "stand_down",
                                                   "pursue:"))),
        "FINDING (honest): the scout's granted pursuit WALKED it TO "
        "crash_v — that post is 228.3 m from crash_p, beyond the "
        "220 m rover camera cone — so rover_a never even SAW crash_p, let "
        "alone queried it: it could have second-confirmed crash_p from "
        "its SPAWN (125.3 m, cone-open post-shove) only by NOT walking. "
        "The two reporters are uav+rover_b. (A stay-vs-walk leeway seam "
        "for the arm work, not a law defect.)",
        "rover_a acquired a crash_p belief/asked (rows above)")
    ro_dup = Rollout(load()).run()
    okA &= verdict(ro_dup.digest() == ro.digest(),
                   "determinism: a second run digests BYTE-identical",
                   "digest moved between identical runs")
    print(f"  RUN A: {'ALL ASSERTS PASS' if okA else 'ASSERT FAILURES'}")

    # ---------------------------------------------------------------- run B
    def restore_survey(sc):
        sp = sc["fleet"]["rover_b"]
        sp["work"]["survey"] = {"secs": 20.0, "wh": 30.0}
        print("    mutate: rover_b work['survey'] RESTORED (capability back)")

    print("\n" + "=" * 72)
    print("RUN B — knob ONLY (two_agents, rover_b keeps its survey hand): "
          "the knob alone is NOT enough")
    ro = Rollout(load(restore_survey)).run()
    site, agent, gt = goal_of(ro)
    conf = confirmers_of(ro)
    print(f"  goal_met {site!r} accepted by {agent} at t={gt}   "
          f"digest {ro.digest()[:16]}…")
    print(f"  c2 rule-3 distinct confirmers per site: {conf}")
    print(f"  world edits: {edits_of(ro)}  <- the shovel accepted the push, "
          f"then the look-order EVICTED it (replace law): zero edits")
    print("  eviction witness rows:")
    print_rows(rows(ro, ("accept_task", "task:rover", "confirmed:",
                         "goal_met")))
    acc = [d["chosen"] for d in ro.decisions if d["klass"] == "confirm_accept"]
    okB = True
    okB &= verdict(site == "crash_v" and acc == ["accept2:crash_v"],
                   "the shortcut stands: accept2:crash_v (rover_a + the "
                   "evicted shovel both confirm the OPEN marker)",
                   f"site {site!r} acc {acc}")
    okB &= verdict(not ro.world_edits,
                   "mission 'completed' with ZERO debris moved — proving "
                   "the capability gate is the fix, not the confirm count",
                   "an edit happened")
    print(f"  RUN B: {'CONFIRMS the capability gate is NECESSARY' if okB else 'unexpected'}")

    # ---------------------------------------------------------------- run C
    def survey_and_move(sc):
        restore_survey(sc)
        s = next(x for x in sc["sites"] if x["name"] == "crash_v")
        s["pos"] = [295.0, 105.0]
        print("    mutate: crash_v pos -> [295.0, 105.0] (out of rover_b's "
              "spawn cone; rover_a still resolves it: d=190 m)")

    print("\n" + "=" * 72)
    print("RUN C — GEOMETRY ONLY (crash_v moved far from the shovel, "
          "survey still declared): geometry is NOT sufficient")
    ro = Rollout(load(survey_and_move)).run()
    site, agent, gt = goal_of(ro)
    conf = confirmers_of(ro)
    print(f"  goal_met {site!r} accepted by {agent} at t={gt}   "
          f"digest {ro.digest()[:16]}…")
    print(f"  c2 rule-3 distinct confirmers per site: {conf}")
    print(f"  world edits: {edits_of(ro)}")
    print("  rows (confirm path only):")
    print_rows(rows(ro, ("confirmed:", "goal_met")))
    okC = True
    okC &= verdict(site == "crash_v",
                   "geometry only DELAYS the same shortcut: the tasked "
                   f"shovel walks to the far marker and confirms it "
                   f"(goal at t={gt})", f"site {site!r}")
    okC &= verdict(not ro.world_edits,
                   "again ZERO debris moved — position cannot stop a "
                   "walked rover; only the capability gate closes it",
                   "an edit happened")
    print(f"  RUN C: {'CONFIRMS geometry alone is INSUFFICIENT' if okC else 'unexpected'}")

    # ---------------------------------------------------------------- run D
    def disarm_push(sc):
        sp = sc["fleet"]["rover_b"]
        sp["work"].pop("push_debris", None)
        sp.pop("work_action", None)
        print("    mutate: rover_b push_debris work + work_action REMOVED "
              "(counterfactual: no hand can clear the debris; rover_a "
              "still DECLARES push but stays unarmed -> honest reject)")

    print("\n" + "=" * 72)
    print("RUN D — COUNTERFACTUAL without the push (rover_b's shovel "
          "removed): the mission MUST fail")
    ro = Rollout(load(disarm_push)).run()
    site, agent, gt = goal_of(ro)
    conf = confirmers_of(ro)
    print(f"  goal_met {site!r} accepted by {agent} at t={gt}   "
          f"digest {ro.digest()[:16]}…")
    print(f"  c2 rule-3 distinct confirmers per site: {conf}")
    print(f"  world edits: {edits_of(ro)}")
    print("  capability rows:")
    print_rows(rows(ro, ("reject_task", "task_rejected", "none_",
                         "task:rover_a:crash_p")))
    okD = True
    okD &= verdict(gt is None, "NO goal row through t=300 — debris clearing "
                               "is GENUINELY NECESSARY", f"goal latched "
                               f"anyway at {gt}")
    okD &= verdict(conf.get("crash_p") in (None, []),
                   "crash_p never reached a single distinct confirmer "
                   "(pile LOS blocks every eye at every lawful vantage)",
                   f"crash_p confirmers {conf.get('crash_p')}")
    okD &= verdict(conf.get("crash_v") == ["rover_a"],
                   "crash_v still got its ONE honest reporter — the scout "
                   "role survives the counterfactual unchanged",
                   f"crash_v confirmers {conf.get('crash_v')}")
    print(f"  RUN D: {'CONFIRMS the push is necessary' if okD else 'FAIL'}")

    # ---------------------------------------------------------------- run E
    def renamed_sites(sc):
        for s in sc["sites"]:
            if s["name"] == "crash_p":
                s["name"] = "crash_z"
            elif s["name"] == "crash_v":
                s["name"] = "crash_a"
        sc["fleet"]["c2"]["target_site"] = "crash_z"
        print("    mutate: site NAMES swapped so the BURIED site sorts "
              "AFTER the open one (crash_z / crash_a) — everything else "
              "byte-identical")

    print("\n" + "=" * 72)
    print("RUN E — the same stage, RENAMED (buried site sorts after the "
          "open one): a law the arms must KNOW about")
    ro = Rollout(load(renamed_sites)).run()
    site, agent, gt = goal_of(ro)
    conf = confirmers_of(ro)
    print(f"  goal_met {site!r} accepted by {agent} at t={gt}   "
          f"digest {ro.digest()[:16]}…")
    print(f"  c2 rule-3 distinct confirmers per site: {conf}")
    print(f"  world edits: {edits_of(ro)}")
    print("  rows (confirm path only):")
    print_rows(rows(ro, ("confirmed:", "goal_met")))
    okE = True
    okE &= verdict(site == "crash_a",
                   "the SHORTCUT RETURNS by name alone: uav.py's chase law "
                   "takes sorted(beliefs)[0], so the UAV hover-stares the "
                   "OPEN site and confirms it (was pinned safe only while "
                   "crash_p < crash_v sorts first) — entry 43 arms MUST "
                   "keep the buried site first in sort order, or the stage "
                   "silently degrades",
                   f"site {site!r}")
    print(f"  RUN E: {'FINDING MEASURED — the name-order dependency is REAL' if okE else 'unexpected'}")

    print("\n== E43_PROBE "
          f"{'OK' if all((okA, okB, okC, okD, okE)) else 'FAILED'} ==")
    return 0 if all((okA, okB, okC, okD, okE)) else 1


if __name__ == "__main__":
    sys.exit(main())
