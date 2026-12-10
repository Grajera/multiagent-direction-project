# video_sources — provenance for the two 8X robot demo clips (Asset 8X)

`deliverables/presentation_assets/video/ppo_robot_demo.mp4` — 1280×720,
H.264 (High, yuv420p), 30 fps, **17.30 s** (519 frames), faststart.

`deliverables/presentation_assets/video/rule_robot_demo.mp4` — 1280×720,
H.264 (High, yuv420p), 30 fps, **19.10 s** (573 frames), faststart.

CPU-only assembly of footage ALREADY on disk (the verified world_v1
Asset 8L evaluations + existing cinematic recordings + the approved 8W
Rover A hover-follow recording). NOTHING re-rendered: no Isaac Sim
launch, no GPU, no Basalt interruption, no HPC, no new evaluation, no
camera code, no simulation change, no interpolation, no invented motion.

Both clips show the **world_v1 map stage** (scenario `rl_coord_b_w1`),
NOT the original flat test grid; the on-screen header says so on every
frame. n = 1 per arm — no statistical claim.

## Source recordings (all under `out/rl_experiment_e8l_w1/runs/rl_coord_b_w1/`)

| key | recording | content used |
|---|---|---|
| ppo | `ppo_0/isaac/visual_recording/20261205_222106/` | cine frames, t 0.1–228.8 s |
| old | `rule_based/isaac/visual_recording/20261205_222153/` | cine UAV frames t 5.1/10.1 |
| dense | `rule_based/isaac/visual_recording/20261206_123549/` | cine UAV frames t 52.0–53.0 |
| follow | `rule_based/isaac/visual_recording/20261206_153113/` | APPROVED 8W Rover A hover-follow, 25/25 grid ticks, sim t 39.30→45.30 s |

## ppo_robot_demo.mp4 — segment table (wall time → simulated time)

| seg | wall (s) | sim t (s) | exact source frames | content |
|---|---|---|---|---|
| 1 | 0.00–2.50 | 0.1 | `222106/frame_00000_cine.png` | WIDE at mission start, all robots at recorded spawn |
| 2 | 2.50–6.50 | 5.1→10.1 (JUMP 0.1→5.1) | `frame_00001`, `frame_00002` | camera follows the flying UAV (discovery + first REPORT at t=2) |
| 3 | 6.50–13.30 | 64.492→84.667 (JUMP 10.1→64.5) | `frame_00013`, `frame_00015`, `frame_00018`, `frame_00021` | WIDE after goal_met t=60.0 — both rovers never moved (0.00 m total, ledger) |
| 4 | 13.30–17.30 | 95.703→100.526 (JUMP 84.7→95.7) | `frame_00026`, `frame_00027` | UAV still operating after the latch |

Anti-fabrication law (verified): the PPO clip contains **no hover-follow
frame and no rover-subject frame at all** — every cited cine frame's own
sidecar `seg.subject` ∈ {None, "uav"}, and `ppo_0/positions.jsonl` gives
rover_a and rover_b TOTAL travel 0.00 m. No rover movement is
manufactured anywhere; only the camera moves.

## rule_robot_demo.mp4 — segment table

| seg | wall (s) | sim t (s) | exact source frames | content |
|---|---|---|---|---|
| 1 | 0.00–4.00 | 5.1→10.1 | `222153/frame_00001`, `frame_00002` | camera follows the UAV (it tasks both rovers at t=12.0) |
| 2 | 4.00–14.00 | 39.30→45.30 (JUMP 10.1→39.3) | `153113/frame_00000..frame_00024_follow.png`, t = 39.30 + 0.25·k, k=0..24 | APPROVED Rover A hover-follow — one continuous recorded track; Rover A walked 15.00 m in this window (ledger) |
| 3 | 14.00–19.10 | 52.0→53.0 (JUMP 45.3→52.0) | `123549/frame_00026`, `frame_00027`, `frame_00028` | UAV's confirmation flight — `confirmed:crash_w` at t=52.0 s |

Every sim-time jump is labelled in the on-screen caption for the whole
segment; each frame prints its exact source sim t in the clock
(top-right). sim t is strictly increasing inside each clip. The
hover-follow track's own law is re-checked at verify: 25/25 ticks passed
all six shipped camera checks (a failing tick REFUSED the recording),
track ticks == filmed frames, interval == [39.3, 45.3] — the 45.8 tail
rejected by the tree in 8W is NOT included.

## Controller + stage labels (identification law)

Every frame carries the controller in the header ("PPO arm" /
"Rule-based arm"), the stage ("world_v1 map stage — NOT the flat test
grid" appears in the footer line), the per-frame `sim t` clock, and the
segment caption naming the interval. Controller identity comes from the
grid's own `out/rl_experiment_e8l_w1/results.json` rows (`arm: "ppo:0"` /
`arm: "rule_based"` for scenario `rl_coord_b_w1`) plus `ppo_0/scenario.json`
(which cites `ppo_v1_s0.zip`), NOT from the burned HUD: the 2026-12-05
recordings' burned engine row misprints "Rule-Based Baseline" over the
PPO arm — a KNOWN playback-tool bug documented and fixed in entry 8N
(the grid-layout walk); the row is cropped away and never shown.

## HUD masking + aspect law

The burned text is `isaac/cine_law.burn_hud`; the assembler re-implements
its wrap exactly (proven in 8V) and crops, per recording, the measured
worst-case strips over ONLY the cited frames: top 72 px everywhere;
bottom 66 px (ppo) / 48 px (old, dense) / 12 px (hover-follow, empty
band). Verify re-measures every cited frame's strips and refuses if the
crop would miss text, and that the crop equals the worst cited frame
(sufficient, never excess). The crops (1280×582 / ×600 / ×636) are then
UNIFORMLY scaled to a common 582-px image band (aspect ratio preserved,
≤ 5 % downscale; center-letterboxed) — never anamorphic. Agent name
tags (colored dot + name AT the agent) are kept; they are not edge text.
No chart, no table, no title card is rendered into the clips.

## Numbers on screen (re-derived from the runs' own ledgers at build time; printed literals REFUSED on mismatch)

| Metric | PPO | Rule-based | ledger |
|---|---|---|---|
| Mission completion | 60.0 s | 60.0 s | `decisions.jsonl` `goal_met` @ 60.0 (c2), both arms |
| Rover A total travel | 0.00 m | 264.8 m | `positions.jsonl` XY path sum (0.00 / 264.76) |
| Rover B total travel | 0.00 m | 408.5 m | 0.00 / 408.53 |
| Rover A move in 39.30–45.30 s | 0.00 m | 15.00 m | positions nearest-row pair |
| UAV `confirmed:crash_w` | 52.0 s | 52.0 s | `decisions.jsonl` |
| Total simulated energy | 17.81 Wh | 105.65 Wh | `energy.jsonl` Σ(wh_move+wh_tx) = 17.8133 / 105.6471 |

Simulated energy, labelled as such — never presented as measured
electrical energy.

## What the clips do NOT claim

* They are isaac-rendered PLAYBACK of recorded headless decisions, not
  live control (caption on every frame).
* n = 1 per arm — one world_v1 transfer evaluation, no statistics.
* They do NOT represent the original flat-grid experiment (header says
  so); PPO was trained on the flat grid and evaluated UNCHANGED on
  world_v1; the policy selects tasks, not navigation.
* No rover motion exists in the PPO arm, and none is implied: the PPO
  clip contains zero rover-follow footage by construction.

## Verification (all green)

* `out/e8x/assemble.log` — `E8X_ASSEMBLE_OK` (also `E8X_SELFCHECK_OK`:
  the crop/wrap/duration/monotonic laws bite). The assembler is
  deterministic: re-run produced BYTE-IDENTICAL mp4s (`sha256sum -c`).
* `out/e8x/verify.log` — `E8X_VERIFY_OK`, 268 checks by an independent
  path: container (h264/yuv420p/1280×720/30 fps/frame count/duration/
  faststart), FULL decode of both clips (519 + 573 frames), per-tick
  provenance (cited frame exists; its t equals the recording's own
  sidecar), strictly increasing sim t + jump labels on every non-first
  segment, crop law re-measured per cited frame, panel pixels of the
  DECODED frames == the source PNG crop+uniform scale (MAD < 10/255 at
  sampled ticks), PPO anti-fabrication (0.00 m travel; no rover-subject
  frame), all printed ledger literals re-derived, and the hover-follow
  recording's own six-check-clean law re-read from `follow_track.jsonl`.
* First verify runs caught three of the verifier's own API/key bugs and
  one REAL law violation (an unlabeled 0.1→5.1 s clock jump in the PPO
  clip) — fixed and re-shipped before sign-off. The crop law also
  correctly REFUSED a global 72/66 crop (the 222153/123549 UAV frames
  burn only 48 px bottom): crops are per-recording measured, as above.
* Contact sheets decoded FROM THE MP4s (for human eyes):
  `contact_sheet_ppo_robot_demo.png`, `contact_sheet_rule_robot_demo.png`
  — HUMAN VISUAL INSPECTION: PENDING (this session made no pixel
  judgement).

## Reproduce

```
.venv-rl/bin/python -I tools/e8x_assemble.py            # E8X_SELFCHECK_OK / E8X_ASSEMBLE_OK
.venv-rl/bin/python -I tools/e8x_verify.py              # E8X_VERIFY_OK (268)
.venv-rl/bin/python -I tools/e8x_contact_sheet.py       # E8X_SHEET_OK x2
```

Full per-tick provenance (every output tick -> source rec/frame/t):
`out/e8x/provenance_8x.json`.

## Boundaries honored

Added by this asset: `tools/e8x_assemble.py`, `tools/e8x_verify.py`,
`tools/e8x_contact_sheet.py`, the two mp4s, the two contact sheets, this
file, `out/e8x/` logs. No `src/` or `isaac/` file touched by 8X; no
scenario, ledger, digest, checkpoint or prior package changed; no Isaac
Sim, GPU, Basalt, HPC or Strata contact; the follow recording was READ
as-is (its own `video.mp4` left untouched — the 8X clips re-encode its
PNGs at 30 fps with the HUD cropped).
