# RUN.md — every way to run this project

started **2026-11-09** at scaffold time. rule inherited from the
baseline: whenever we add, remove or rename a way to run something,
this file gets edited in the SAME commit — the menu the code must keep
honest.

## honest status right now

**nothing here runs yet.** the repo is docs + scenario stubs; no sim
code exists. the commands below are the PLANNED menu (names decided at
kickoff so the code grows into this file, not the reverse). each gets
un-marked as-stated when it actually works, in the commit that makes
it work.

## the missions (planned — headless, CPU, seconds; never any GPU)

```bash
# PLANNED, not implemented:
python3 src/run_mission.py --scenario s1_hier_control
python3 src/run_mission.py --scenario s3_uplink_cut --variant vote
python3 tools/sweep.py --scenario s3_uplink_cut        # all variants, one seed -> scoreboard rows
```

scenarios live in `scenarios/*.yaml` (s1..s5, see SCENARIOS.md for
what each tests and the agreed build order s1 → s2 → s4 → s3 → s5).

## the gates (planned — all CPU, deterministic, re-run after ANY change)

```bash
# PLANNED, not implemented:
python3 -I -m pytest tests/ -q      # comms/authority/confirm-law/determinism battery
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
