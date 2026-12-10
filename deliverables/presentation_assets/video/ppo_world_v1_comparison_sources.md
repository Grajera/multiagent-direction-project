# video_sources — provenance for ppo_world_v1_comparison.mp4 (Asset 8V)

`deliverables/presentation_assets/video/ppo_world_v1_comparison.mp4` —
1920×1080, H.264 (High, yuv420p), 30 fps, **35.0 s**, faststart.
CPU-only assembly of already-approved recorded frames (the 8U contact
sheet was visually reviewed by the author; this asset re-renders
NOTHING — no Isaac Sim, no camera/sim/policy/ledger change, no HPC).

## Segment timeline (video wall time → simulated time)

| # | wall (s) | sim t (s) | content | sim-time jump |
|---|---|---|---|---|
| 1 | 0.0–5.0 | 0.1→10.1 | opening, both arms, identical clock both panels (wide at 0.1, follow-uav at 5.1/10.1) | — |
| 2 | 5.0–15.0 | 39.5→45.0 | Rover A walking (rule; 13.8 m in window), PPO rovers stationary | 10.1 → 39.5 |
| 3 | 15.0–23.0 | 91.0→92.5 | Rover B walking (rule; 3.8 m in window; 4 cert-CLEAN close-up ticks), PPO rovers stationary | 45.0 → 91.0 |
| 4 | 23.0–35.0 | 93.5→105.0 | comparison continues + results overlay | 92.5 → 93.5 (93.0 skipped: camera fallback boundary) |

Every jump is labelled on screen for the whole segment.

## Sync law (the anti-'as-if-simultaneous' law)

* Panels align by SIMULATED TIME, never frame index.
* RIGHT (rule-based) panel: the dense 0.5 s recording (20261206_123549,
  361 frames, t 39.0–219.0) drives the clock; its frame t EQUALS the
  clock at every tick. The opening uses the older recording
  (20261205_222153) where the dense one does not exist.
* LEFT (PPO) panel: the NEWEST PPO frame with t ≤ clock — a panel never
  shows footage later than the shared clock (max lag 4.80 s, always
  printed in the per-panel sublabel with the source frame's own t).
* One shared SIM-time label, centered between the panels.

## Sources

* PPO: `out/rl_experiment_e8l_w1/runs/rl_coord_b_w1/ppo_0/isaac/visual_recording/20261205_222106/`
  (77 frames, ~5 s cadence, t 0.1–228.8)
* rule-based, movement + conclusion: `…/rule_based/isaac/visual_recording/20261206_123549/`
* rule-based, opening: `…/rule_based/isaac/visual_recording/20261205_222153/`
* every tick's two source frames are enumerated in `out/e8v/provenance.json`
  (re-derived from the recordings' own `events.jsonl` by `tools/e8v_verify.py`).
* cert-CLEAN close-up law re-checked from `out/e8r/cert_rule_based.json`:
  all 12 Rover-A ticks (interval [39.3, 45.8] CLEAN) and all 4 Rover-B
  ticks (interval [91.0, 93.0) CLEAN, subject rover_b) pass.

## HUD masking law

The burned HUD is `isaac/cine_law.burn_hud` (translucent strips, sizes
`w//84` / `w//96` at w=1280). `tools/e8v_assemble.py` replicates that
wrap exactly from each sidecar row's `hud_burned` text and crops the
worst-case strips over ALL 86 cited frames: **top 72 px / bottom 66 px**
(measured max == expected; verify re-checks that every frame's painted
strip edge lies inside the cropped region). The agent-name tags
(`cine_law.draw_tags`: colored dot + name AT the agent) are KEPT —
they answer "which robot is which" and are not edge text. No poses are
cropped, blended, interpolated or invented.

## Numbers on screen (re-derived from the run's own ledgers at encode time)

| Metric | PPO | Rule-based | ledger |
|---|---|---|---|
| Mission completion | 60.0 s | 60.0 s | `decisions.jsonl` `goal_met` @ t=60.0 (c2), both arms |
| Rover A travel | 0.0 m | 264.8 m | `positions.jsonl` XY path sum: 0.00 / 264.76 |
| Rover B travel | 0.0 m | 408.5 m | 0.00 / 408.53 |
| Total simulated energy | 17.81 Wh | 105.65 Wh | `energy.jsonl` Σ(wh_move+wh_tx) = 17.8133 / 105.6471 |

NOTE: the 8V brief's table listed PPO energy "17.82"; the ledger sums
to 17.8133, so the screen shows the MEASURED **17.81** (0.01 gap,
stated rather than papered over).

Goal footnote facts: the UAV `confirmed:crash_w` at t=52.0 s in BOTH
arms; c2 `goal_met` at 60.0 s one C2 cycle later. PPO rovers' travel is
exactly 0.00 m (the screen's 0.0 is the ledger, not an editing choice).

## What the video does NOT claim

* n = 1 per arm — one matched world_v1 transfer scenario; no statistical
  performance claim, stated on screen.
* PPO was trained on the flat test grid, evaluated unchanged on
  world_v1; the policy controls task selection, NOT navigation (on screen).
* Both arms reach goal at t=60 via the UAV's confirmation (on screen).
* The 3D imagery is isaac-rendered PLAYBACK of headless recorded
  decisions (context line on every frame), not live control.
* No charts, no title-card montages, no interpolated frames.

## Verification (all green, `out/e8v/verify.log`)

`tools/e8v_verify.py` — E8V_VERIFY_OK, 241 checks: full decode
(RC 0, 1050 frames), container (h264 High / yuv420p / 1920×1080 / 30 fps
/ 35.0 s / moov-before-mdat), per-tick provenance + file existence,
sync law (right t == clock, left t ≤ clock, lag ≤ 5.1 s), crop law +
pixel strip-edge cross-check, movement/energy/goal recomputed from
ledgers, cert CLEAN ticks, PRESENT-1 ink law on DECODED frames, panel
pixels == source crops (MAD < 10/255 on sampled ticks).

Contact sheet (decoded frames OF THE MP4, for human review):
`contact_sheet_ppo_world_v1_comparison.png` — HUMAN VISUAL INSPECTION: PENDING.

## Reproduce

```
.venv-rl/bin/python -I tools/e8v_assemble.py            # E8V_ASSEMBLE_OK
.venv-rl/bin/python -I tools/e8v_verify.py              # E8V_VERIFY_OK (241)
.venv-rl/bin/python -I tools/e8v_contact_sheet.py       # E8V_SHEET_OK
```
