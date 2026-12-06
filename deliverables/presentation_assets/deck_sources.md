# deck_sources.md — provenance for ECE5510_Presentation.pptx (Asset 9B, built 2026-12-06)

Deck: `deliverables/presentation_assets/ECE5510_Presentation.pptx`
(editable, 12 slides, notes on all 12; built by `tools/e9b_build.py`, certified
by `tools/e9b_certify.py`; PDF + preview renders under `deck_preview/`).

## What was NOT used, and why
- `video/ppo_world_v1_comparison.mp4`, `video/ppo_robot_demo.mp4`,
  `video/rule_robot_demo.mp4` — visually reviewed by the author and REJECTED
  (slideshow-like); per the Asset 9B brief they are not embedded and not referenced.
- `video/sar_world_preview.mp4`, `video/ppo_presentation_demo.mp4` — no
  provenance/sources file exists for either; excluded.
- No figure was re-rendered, resized in pixels, or edited: the seven approved
  PNGs are embedded byte-for-byte (cert section [2] sha-matches every embedded
  image to its approved file).

## Embedded video (slide 8)
`video/rover_a_hover_follow_world_v1.mp4` — byte-identical copy (sha in
CHECKSUMS) of the 8W approved hover-follow recording's own `video.mp4` at
`out/rl_experiment_e8l_w1/runs/rl_coord_b_w1/rule_based/isaac/visual_recording/20261206_153113/`
(25 frames, 2.5 s @ 10 fps, sim t 39.3–45.3 s; 25/25 ticks passed all six
shipped follow-camera checks; interval exactly [39.3, 45.3]).
- Every frame's burned HUD states: "PLAYBACK — isaac-rendered replay of
  RECORDED decisions (NOT live control) | engine: Rule-Based Baseline" +
  "HOVER-FOLLOW — rover_a" + per-frame sim t (from the recording's own
  `events.jsonl` `hud_burned` rows). The label is inside the pixels.
- Slide label states: world_v1 stage, RULE-BASED arm, NOT PPO navigation;
  the PPO arm's rovers never move (0.00 m, positions ledger), so no rover
  clip exists for it.
- Poster/fallback still: `video/rover_a_hover_follow_world_v1_still.png`
  (= `frame_00012_follow.png` of that recording).

## Slide-by-slide claim → evidence map (numbers copied verbatim)
| Sl | content | figure/video | evidence |
|---|---|---|---|
| 1 | framing, no-hardware disclaimer | — | class report §7 playback law |
| 2 | 300 s clock, 40 s dwell, 80 Wh/7200 W, 265 m, unarmed A | mission_map.png | rl_coord_b.yaml; mission_map_sources.md; class report §2 |
| 3 | authority classes, never-delegable, grant schema, runtime refusal | architecture.png | architecture_sources.md; src/authority.py; entries 48–49 |
| 4 | obs/action/reward, mask x2, 2.5–3.7 decisions, pin-equal reward | — | class report §2–§4; research_results.md |
| 5 | 10 seeds, 6,144, KL ≤0.008, clip ≤3.4%, entropy 1.0→0.3, expl-var neg, +320 s init control | ppo_training_slide.png | training_sources.md; ppo_v1_s*.diagnostics.csv |
| 6 | 60 vs 80 s; −20 s all stages; 10/10 seeds, p=0.00195; 82.4/36.4 Wh; t=12 only divergence | ppo_vs_rule_timeline.png | timeline_sources.md; class report §5–§6 |
| 7 | battery 30/30, 64.14/80 Wh deaths, 10/10 bc, 4/6 parent; world_v1 60 vs 60 s, 0.00 vs 264.8+408.5 m, 17.81 vs 105.65 Wh, UAV confirm t=52.0, 778-box cache | ppo_battery_generalization.png + table | battery_sources.md; entry45 CONCLUSIONS; rl_coord_b_w1.yaml header; 8V sources ledger table |
| 8 | hover-follow, sim t 39.3–45.3, 25/25 checks | rover_a_hover_follow_world_v1.mp4 | recording sidecars (`follow_track.jsonl`, `events.jsonl`, `video_sidecar.jsonl`) |
| 9 | 21 calls/0 fallbacks; 12/12 report, 0/12 hold, digest-identical 4 maps; B130 5/12 holds, 5.96 Wh avoided; cost-aware 0/12, +56%, 0.95 flat | llm_results.png | entry46 CONCLUSIONS; entry47b + entry50 packages; llm_sources.md |
| 10 | hybrid 250 vs 290 s n=1 conf 0.85, p50 140/295/445 ms; 200/290/150 s; 306 drops, bytes 2,210 vs 2,241 flat; unbounded leeway UNMET; NOT RL | authority_comparison.png | entry42_report.md; entry48/49 RESULTS; authority_sources.md |
| 11 | lessons/limits incl. 18/18 visibility null, 0/10 refuse, 4/10 g5 habit, e100 0/10 trap-clean | — | research_results.md; class report §6, §8 |
| 12 | central RQ answered; MVA-1 PROPOSED-not-run; ICRA/IROS | — | next_phase_proposal.md (§0 status banner) |

## Verification (this session; all re-derived from raw parts)
- `tools/e9b_build.py` → `E9B_BUILD_OK` (12 slides).
- `soffice --convert-to pdf` → 12 pages, 16:9; `pdftoppm -r 110` → 12 previews.
- `tools/e9b_certify.py` → `E9B_CERT_SELFCHECK_OK` + `E9B_CERT_OK`:
  notes on all 12; every shape inside slide bounds; exactly 8 embedded images
  (7 approved figures + poster) each sha-identical to its approved file; one
  embedded video sha-identical to the recording; all media rels resolve;
  text-fit heuristic zero warnings; ~60 required literals present; forbidden
  phrasings absent (word-bound scan); every PDF word-box inside the page.
- Contact sheet: `deck_preview/contact_sheet_ece5510_deck.png`
  (rendered slides 1–12; `E9B_SHEET_OK`).

## HUMAN VISUAL INSPECTION: PENDING
This session has no image encoder: no pixel judgment was made. The author
must eyeball the 12 previews (and the embedded clip in PowerPoint) before
presenting. Mechanical checks above are green; they are not an eyeball pass.

## Boundaries honored
No Isaac launch, no Basalt interruption, no GPU/HPC use, no retraining, no
experiment or scenario/ledger/checkpoint change, no new video development
(the embedded clip is an as-is copy), research figures untouched. New files:
this deck, deck_preview/, the video/still copies, tools/e9b_build.py,
tools/e9b_certify.py, this file, CHECKSUMS.
