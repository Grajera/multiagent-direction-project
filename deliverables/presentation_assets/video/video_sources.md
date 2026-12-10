# video_sources — provenance for ppo_decision_demo.mp4 (Asset 8)

`deliverables/presentation_assets/video/ppo_decision_demo.mp4` — 1920×1080,
30 fps, 63.0 s, H.264 (yuv420p). A visualization of **simulated** behavior;
the on-screen clock always reads simulated seconds, and section 3 advances
sim time at ~2.7× playback speed (13→80 s sim in 24 s of video).

## Source data (single recorded pair, stage rl_coord/b)

- Scenario: `scenarios/rl_coord_b.yaml` (`scenario: rl_coord`, `variant: b`) —
  same stage and the same two run rows the approved mission-map (Asset 1) and
  PPO-timeline (Asset 2) assets cite.
- Rule-based arm: `out/rl_experiment_20261127_ppo_eval1/runs/rl_coord_b/rule_based/`
  (`positions.jsonl`, `decisions.jsonl`, `scenario.json`).
- Trained PPO arm: `out/rl_experiment_20261127_ppo_eval1/runs/rl_coord_b/ppo_0/`
  (same three files).
- Both arms' `decisions.jsonl` are byte-identical in the eval2 replicate
  (`out/rl_experiment_20261127_ppo_eval2/runs/rl_coord_b/…`, `diff -q` clean,
  re-checked 2026-12-04) — re-verification, not extra samples. n = 1 per arm;
  the video makes no statistical claim.

## Events asserted from `decisions.jsonl` before any frame rendered

Build tool (`out/e8_video/build.py`, prints `EVENTS_VERIFIED`) refuses to
render unless each row below exists at its exact recorded `t`:

| time | rule_based rows | ppo_0 rows |
|---|---|---|
| 12 s | uav `task:rover_a:crash_y` | uav `task:rover_b:crash_y` |
| 14 s | uav `task:rover_b:crash_w` (re-task after rover_a's 13 s `reject_task:unarmed:push_debris:crash_w`) | — |
| 31 s | rover_a `saw:crash_y` (rover_a drove 45 m and was 219 m from the site at sight) | — |
| 53 s | — | rover_b `confirmed:crash_y` |
| 71 s | rover_a `confirmed:crash_y` | — |
| 60 / 80 s | c2 `accept:crash_y` + `goal_met` @80 | c2 `accept:crash_y` + `goal_met` @60 |

Rover B spawns exactly at crash_y (−150, 380) — asserted against
`positions.jsonl` t = 0.1 rows; that is the basis of "Rover B starts at the
crash site". The confirmation rings drawn in section 3 span the ledgers' own
40 s dwells: sight 31 → confirm 71 (rule) and accept 13 → confirm 53 (PPO).
The rejected debris task is shown honestly (log line at 14 s) but is NOT the
cause of the 20 s: in the rule arm Rover B's debris shove only starts at
t = 179 s, long after the latch — the gap is Rover A's walk-into-view plus
confirmation timing, matching Asset 2's causal note.

## What is drawn, and from where

- Every marker position and every path point is a recorded `positions.jsonl`
  row with t ≤ current sim time (paths subsampled every 0.5 s of sim time;
  markers snap to the nearest recorded row). No motion is interpolated beyond
  the 0.1 s recording grid and none is invented.
- Wreck-site rectangle: the scenario's single `world.boxes` entry (20×20 m at
  origin). Site labels: `scenario.json` sites `crash_w`, `crash_y`.
- "265 m away" = 264.8 m Euclidean from Rover A's spawn to crash_y, the same
  number Asset 1 prints.
- Learned vs deterministic: the video states on screen that only the t = 12 s
  tasking comes from the policy; rover movement, the 40 s dwell, and the 10 s
  C2 cycle are the simulator's fixed rules.

## Visual simplifications (declared)

- The c2 station (−400, 150), radio-range circles, and the UAV's
  `forward:REPORT` comms rows are not drawn; mission completion is labeled
  directly from the `goal_met` rows.
- The PPO panel freezes at t = 60 s (its recorded completion) while the
  rule panel runs on to 80 s, so the two tracks stay on one mission clock.
- Section 2 freezes the map at t = 12 s to show both arms' assignment arrows
  (the two arms' ledgers share an identical prefix up to that row — the
  tasking choice is the only divergence).
- Section 4's timeline re-places the same verified rows on a 0–90 s axis;
  the "20 simulated s earlier" bracket is 60 vs 80 from the ledgers.
- Colors: Utah State Aggie Blue #002F6C (PPO / Rover B), white, neutral gray
  (rule-based / Rover A). No Isaac footage is used — no 3-D capture exists
  for this stage, so the overhead replay is generated from the recorded
  2-D position ledger instead.

## Build & check

- Build: `.venv-rl/bin/python3 out/e8_video/build.py` (matplotlib Agg +
  imageio-ffmpeg libx264; the tool itself runs the event assertions first).
- The build script lives in the git-ignored `out/` tree, so the deliverable
  is exactly the mp4 plus this file.
