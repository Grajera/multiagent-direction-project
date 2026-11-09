# RUN.md — every way to run this project

started **2026-11-09** at scaffold time. rule inherited from the
baseline: whenever we add, remove or rename a way to run something,
this file gets edited in the SAME commit — the menu the code must keep
honest.

## honest status right now

**world, comms and the mission loop run; the brains do not exist
yet.** `src/world.py` (real terrain + 778 radio-cutting AABBs + the
baseline camera law), `src/comms.py` (links/latency/bitrate/
store-and-forward/faults/partitions/fix-age + ledger) and
`src/rollout.py` (fixed tick order, tempo-clocked `Scripted` stand-in
agents, capped honest energy, decision ledger + audit, .jsonl trace
writers, double-run digest) all pass their self-checks and the pytest
battery, all CPU-only. the real agents (c2/uav/agent), the sweep,
charts and the big multi-gate `check.py` are still PLANNED — each
gets un-marked as-stated, in the commit that makes it work.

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
```

## the missions (planned — headless, CPU, seconds; never any GPU)

```bash
# PLANNED, not implemented:
python3 src/run_mission.py --scenario s1_hier_control
python3 src/run_mission.py --scenario s3_uplink_cut --variant vote
python3 tools/sweep.py --scenario s3_uplink_cut        # all variants, one seed -> scoreboard rows
```

scenarios live in `scenarios/*.yaml` (s1..s5, see SCENARIOS.md for
what each tests and the agreed build order s1 → s2 → s4 → s3 → s5).

## the gates (all CPU, deterministic, re-run after ANY change)

```bash
python3 -I -m pytest tests/ -q      # REAL (27 tests): world LOS/camera law,
                                    # comms laws, rollout laws (capped energy,
                                    # death = frozen+silent, relay chain,
                                    # decision audit), double-run determinism
                                    # everywhere. authority/confirm-law tests
                                    # join this battery as those modules land.
# PLANNED, not implemented:
python3 -I src/check.py             # prints DETERMINISM / COMMS_AUDIT_OK /
                                    # AUTHORITY_OK / CONFIRM_LAW_OK / ENERGY_HONEST
                                    # (or *_FAILED) with the run's own numbers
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
