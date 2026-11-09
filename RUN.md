# RUN.md — every way to run this project

started **2026-11-09** at scaffold time. rule inherited from the
baseline: whenever we add, remove or rename a way to run something,
this file gets edited in the SAME commit — the menu the code must keep
honest.

## honest status right now

**the brains run: c2, the UAV and the rovers all think, and the whole
mini-hierarchy replays byte-identical.** `src/world.py` (real terrain
+ 778 radio-cutting AABBs + the baseline camera law), `src/comms.py`
(links/latency/bitrate/store-and-forward/faults/partitions/fix-age +
ledger), `src/rollout.py` (fixed tick order, tempo clocks, capped
honest energy, decision ledger + audit, .jsonl trace writers,
double-run digest), and the brains: `src/agent.py` (tier-3 rover:
ROE ladder 0/1/2, own-pixels law, the 40 s Dwell), `src/uav.py`
(relay law, fresh-HELLO-fix dispatch law, fleet eye + aerial dwell)
and `src/c2.py` (one order ever; beliefs stamped at SEND time; the
confirm accept), and `src/run_mission.py` — the REAL yaml loader:
`scenarios/*.yaml` now drive missions end-to-end (radio/confirm/
authority mapping, NotImplementedError for unimplemented knobs,
out-dir dumps + printed summary). an out dir is now SELF-CONTAINED
evidence: 5 .jsonl ledgers + scenario.json, and `src/check.py` scores
the five gates (DETERMINISM / COMMS_AUDIT / AUTHORITY / CONFIRM_LAW /
ENERGY) from that dir ALONE — and it already caught its first bug:
comms iterated a frozenset link diff, so ledger ORDER (hence digest)
depended on PYTHONHASHSEED; two runs in one process could never see
that, two processes could (test_digest_survives_different_python_hash_
seeds now pins it; s1's canonical digest is a75cc32a… — the earlier
77c0a327 was a one-process artifact). all seven layers pass their
self-checks, check.py passes its own (clean s1 + 3 tamper catches),
and the 65-test pytest battery is green, all CPU-only. s1 on the REAL
map: 720 s mission, ~2 s wall, goal_met at t=60, audit clean. what
is STILL planned: the authority-map divergence work (`--variant vote`
etc. + `authority.py`) and the sweep and charts — each gets
un-marked as-stated, in the commit that makes it work.

## the layer self-checks (REAL — run after ANY change)

```bash
python3 -I src/world.py      # WORLD_CHECK_OK: grid 201x201, 778 AABBs, slab LOS
                             # (incl. axis-aligned regression), terrain occlusion,
                             # resolve algebra ~440 m at res_x 1920
python3 -I src/comms.py      # COMMS_CHECK_OK: latency never bypassed, delivered
                             # exactly once, range/hold caps, uplink_cut,
                             # store-and-forward, one-shot beacons, fix_age truth,
                             # double run byte-identical
python3 -I src/rollout.py    # ROLLOUT_CHECK_OK (12 items): double-run digest identical over
                             # positions+energy+decisions+comms (DETERMINISM, even through the
                             # real map), fixed tick order, capped death draw (battery never
                             # negative), SHUTDOWN = frozen + silent, relay chain c2->uav->rover,
                             # tempo clocks, decision audit clean (no citing undelivered msgs)
python3 -I src/agent.py      # AGENT_CHECK_OK (21 items): tier-3 rover — sees only what its
                             # geometry resolves (own pixels law), REPORT in the SAME act as the
                             # sight (stamped at SEND); ROE rungs 0/1/2 proven with the exact
                             # decision bases (rung 0 reports, never acts; rung 1 asks, grants
                             # cite the ANSWER; silence -> grace then own); the 40 s confirm in
                             # BOTH flavors on one interruption (continuous 92 s vs cumulative
                             # 72 s) and re-detecting cam_sees at EVERY tick of the credited
                             # window; rung0 frozen; double-run digest
python3 -I src/uav.py        # UAV_CHECK_OK (17 items): mini-hierarchy alive — order->task->
                             # comply cites land end-to-end (audit clean); no TASK before the
                             # rover's first HELLO reached the UAV, never to a robot with no fix
                             # (range-R discovery law); multihop is agent work (relays cite);
                             # C2's belief stamped at the rover's SEND time through 2 hops; the
                             # aerial 40 s dwell re-checked by geometry tick by tick; exactly
                             # one confirm accepted; double-run digest
python3 -I src/c2.py         # C2_CHECK_OK (11 items): exactly ONE order ever leaves tier 1;
                             # beliefs keyed by the payload's stamped_s (25.0), never arrival
                             # (~30.7); one confirm_accept (basis own) cites the delivered mid;
                             # goal_met latches — no sends, no re-litigating after; audit clean;
                             # double-run digest
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (19 items): loads the REAL s1 yaml —
                             # uplink->radio merge, confirm block injected on uav+rovers,
                             # unimplemented knobs (authority variants, seed, need:two_agents,
                             # site beacons, unregistered kind) refuse with NotImplementedError;
                             # whole 720 s mission on the REAL map replays identical, audit
                             # clean, chain markers order->accept_order->task->confirmed->accept,
                             # rover_a out of radio range all mission -> never tasked
```

## the missions (planned — headless, CPU, seconds; never any GPU)

```bash
python3 src/run_mission.py --scenario s1_hier_control  # REAL: ~2 s wall for 720 s sim,
                             # writes out/<name>_<variant>_<stamp>/ FIVE .jsonl ledgers
                             # + scenario.json (self-contained), prints
                             # digest/goal_met/audit/decisions/energy/partitions
python3 -I src/check.py $(ls -td out/*/ | head -1)   # REAL: score the newest run's
                             # five gates from its own trace; exit 1 if any fails
# PLANNED, not implemented:
python3 src/run_mission.py --scenario s3_uplink_cut --variant vote   # authority.py must land first
python3 tools/sweep.py --scenario s3_uplink_cut        # all variants, one seed -> scoreboard rows
```

scenarios live in `scenarios/*.yaml` (s1..s5, see SCENARIOS.md for
what each tests and the agreed build order s1 → s2 → s4 → s3 → s5).

## the gates (all CPU, deterministic, re-run after ANY change)

```bash
python3 -I -m pytest tests/ -q      # REAL (65 tests): world LOS/camera law,
                                    # comms laws, rollout laws (capped energy,
                                    # death = frozen+silent, relay chain,
                                    # decision audit), the BRAINS battery
                                    # (test_agents.py: authority chain cites,
                                    # no-fix-no-task, relay multihop, C2 send-
                                    # time stamps, ROE rungs, continuous-vs-
                                    # cumulative confirm law), determinism
                                    # everywhere incl. brains on the real
                                    # 778-box map and TWO FRESH PROCESSES
                                    # under different PYTHONHASHSEEDs (the
                                    # digest must not care how python was
                                    # launched), the LOADER (test_run_mission.
                                    # py: mapping laws, six refusal kinds,
                                    # mini-hierarchy in yaml end-to-end, CLI
                                    # dumps), and the FIVE GATES
                                    # (test_check.py: clean s1 passes all
                                    # five; every gate catches its tampering).
python3 -I src/check.py             # REAL: no args = CHECK_CHECK_OK (clean s1
                                    # scored from its dumps + 3 tamper catches).
                                    # With an out dir: prints DETERMINISM /
                                    # COMMS_AUDIT / AUTHORITY / CONFIRM_LAW /
                                    # ENERGY _OK or _FAILED with the run's own
                                    # numbers; exit 1 if any fails. Re-runs the
                                    # saved scenario, re-detects the confirms
                                    # by geometry, re-derives every Wh.
```

## the charts (planned — offline, PIL only; no matplotlib on this box)

```bash
# PLANNED, not implemented — one script per chart, reading out/<stamp>/:
python3 viz/mission_map.py  out/<stamp>    # map GIF with live radio-link edges
python3 viz/who_decides.py  out/<stamp>    # THE primacy chart
python3 viz/msg_flow.py     out/<stamp>    # swim-lanes: orders/reports/votes + outages
python3 viz/energy_time.py  out/<stamp>    # battery curves + task annotations
python3 viz/link_health.py  out/<stamp>    # adjacency-over-time + latency + t2fc
python3 viz/scoreboard.py   out/...        # variant comparison table
```

(viz code must load the dataviz skill before first chart is written.)

## Isaac (phase 2, optional)

same law as the baseline: Isaac launches are AUTHOR-run only, only in
a window where strata is down, and the sim never waits for video.
Nothing Isaac-related exists here yet.

## keep this menu honest

if a command in this file fails and is NOT marked PLANNED, that's a
bug in the repo, not a typo here.
