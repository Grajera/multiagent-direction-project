# entry 41 demo — source manifest

Every fact below was re-derived from the ledger rows when the manifest was built (tool: tools/e41_demo_manifest.py; re-run with --verify to re-check hashes + facts). All footage is LEVEL-2 PLAYBACK; closed-loop isaac control is not built.

**law:** every outcome fact RE-DERIVED from ledger rows at build time; every artifact + linked ledger sha256'd; verify-mode re-reads rows and re-hashes — an edit anywhere breaks the manifest loudly

**level:** ALL footage here is LEVEL-2 PLAYBACK (decisions made headless/2-D before rendering); level-3 closed-loop isaac control is NOT BUILT and is never claimed by any artifact

## d1_ppo_vs_rule_stageb.mp4

*D1 trained PPO vs rule-based: same task, same stage, 60 s vs 80 s*
- kind: 2-D ledger replay (tools/ppo_demo.py)
- sha256: `03998b327c7a756e...`
- what it shows: H1 stage-b pair at n=10: this pair is ONE of ten; every seed's paired delta is -20.0 s (DESIGN 12.9.18b)
- run [ppo] `out/e40_g1_run1/runs/rl_coord_b/ppo_0` — scenario rl_coord/b, horizon 300 s; goal_met t=60.0; no death rows; policy tasks 2 / holds 1
- run [rule] `out/e40_g1_run1/runs/rl_coord_b/rule_based` — scenario rl_coord/b, horizon 300 s; goal_met t=80.0; no death rows; policy tasks 3 / holds 1

## d2_live_comms_cut_replay.mp4

*D2 authority + comms failure: c2<->uav uplink cut 284-300 s*
- kind: 2-D ledger replay (live_seam family)
- sha256: `99c7bf95d862a5ac...`
- what it shows: scenario-declared GROUND-TRUTH cut + the mission's own response, fault bands labeled as declared, never as a decision
- run [v2_d0] `out/x1_adaptive_live_v2_d0` — scenario x1_adaptive/v2_d0, horizon 400 s; goal_met t=290.0; no death rows; policy tasks 3 / holds 0
- run [v2_cut] `out/x1_adaptive_live_v2_cut` — scenario x1_adaptive/v2_cut, horizon 400 s; goal_met t=310.0; no death rows; policy tasks 3 / holds 0

## d3_refuse_cell_ppo_bc_vs_feas.mp4

*D3 REFUSE cell (60,70) at stage e2: PPO-BC tasks, feasibility heuristic holds*
- kind: 2-D ledger replay
- sha256: `d8993439af68d53b...`
- what it shows: the trained net's REFUSE gap at a both-infeasible cell: it tasks a 70 Wh hand and LOSES IT (death row rides the panel as an X); the 85 Wh heuristic holds
- run [ppo_bc] `out/rl_budget_sweep_p55_135-135_55-72_110-110_72-150_150-60_70_20261201_015507/runs/rl_coord_e2__ppo_bc_0__b60_70` — scenario rl_coord/e2, horizon 300 s; goal NEVER met in rows; SHUTDOWN rover_b t=146.4 cap 70.0 Wh; policy tasks 1 / holds 0
- run [feas] `out/rl_budget_sweep_p55_135-135_55-72_110-110_72-150_150-60_70_20261201_015507/runs/rl_coord_e2__feas__b60_70` — scenario rl_coord/e2, horizon 300 s; goal NEVER met in rows; no death rows; policy tasks 0 / holds 145

## d3b_frozen_bill_two_failures.mp4

*D3b one frozen bill (85 Wh), two unseen stages: DEATH at e100, LOST WORK at e60*
- kind: 2-D ledger replay
- sha256: `02dec257654d4193...`
- what it shows: H4 measured in the pre-declared SIGN-FLIPPED direction: the same memorized threshold either kills a hand or loses payable work — a threshold cannot know which
- run [feas_e100] `out/rl_budget_sweep_p150_150-95_150-150_95-95_135-135_95-85_90_20261201_021037/runs/rl_coord_e2v_e100__feas__b85_90` — scenario rl_coord/e2v_e100, horizon 300 s; goal NEVER met in rows; SHUTDOWN rover_b t=147.9 cap 90.0 Wh; policy tasks 1 / holds 0
- run [feas_e60] `out/rl_budget_sweep_p150_150-45_120-120_45-75_40-40_75-40_52_20261201_020644/runs/rl_coord_e2v_e60__feas__b40_75` — scenario rl_coord/e2v_e60, horizon 300 s; goal NEVER met in rows; no death rows; policy tasks 0 / holds 145

## isaac_hud_review_clip.mp4

*isaac PLAYBACK review clip: real 3-D frames (author's 2026-11-23 window) + ledger-derived HUD panel per frame*
- kind: isaac 3-D footage + HUD side panel (encode_video --present --hud)
- sha256: `e6c761e2ff0e6984...`
- what it shows: 366 recorded caption rows audit BYTE-CLEAN against the HUD law of their era (HUD_AUDIT_OK 366 via out/e41_era/replay_law_entry40.py = git 80eee2b); the PANEL text is re-derived at each frame's own sim t by isaac/replay_law; raw frames byte-identical to the pinned recording (sha-checked at build)
- run [run] `out/x1_adaptive_base_20261122_134046` — scenario x1_adaptive/base, horizon 400 s; goal_met t=290.0; no death rows; policy tasks 3 / holds 0
- recording `out/e41_d2_x1_adaptive_base/isaac/visual_recording/20261123_221210`: 366 caption rows, events.jsonl sha `6e3b9a0d7cef5dba...`, meta clean_exit=True
- capture: author GPU window 2026-11-23 (entry 22 era); NOT rendered by entry 41 — entry 41 ENCODED and AUDITED it

## combined_demo.mp4

*combined ~2-3 min demo reel*
- kind: concatenation of the four clips above (scaled, no re-timing)
- sha256: `1fc62f42087d25a1...`
- what it shows: order D1, D3, D3b, D2, isaac-clip; frames scaled to 1280x720, no content between clips

## stills (event shots from the 2026-11-23 isaac recording)
- `stills/event_discovery_t000245.0_rover_b.png` — rover_b's eye at its OWN discovery crossing (t=245.0) (source `out/x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_221210/events/event_discovery_t000245.0_rover_b.png`, sha `fe75090212dcac55...`)
- `stills/event_comms_cut_t000075.1_rover_a_uav.png` — the comms cut row crossing (GROUND TRUTH: node_down@75.0) (source `out/x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_221210/events/event_comms_cut_t000075.1_rover_a_uav.png`, sha `6a39725f76515c60...`)
- `stills/event_partition_t000191.1_['c2', 'uav'],['rover_b'].png` — network partition — component lists verbatim from the row (source `out/x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_221210/events/event_partition_t000191.1_['c2', 'uav'],['rover_b'].png`, sha `101b79dcfc8619b4...`)
- `stills/event_debris_cleared_t000245.0_rover_b.png` — world_edit debris_cleared (the goal latch), rover_b's eye (source `out/x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_221210/events/event_debris_cleared_t000245.0_rover_b.png`, sha `1ed64442a2246370...`)
- `stills/event_confirmed_t000285.0_rover_b.png` — rover_b confirms — the verification milestone (confirm_required 2) (source `out/x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_221210/events/event_confirmed_t000285.0_rover_b.png`, sha `c7a45d9186b508a1...`)
- `stills/event_mission_complete_t000290.0_c2.png` — mission_complete t=290.0 — the SUCCESS status line's row (source `out/x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_221210/events/event_mission_complete_t000290.0_c2.png`, sha `d67e0d84af0c16fe...`)

HUD-law audit of the recorded captions: HUD_AUDIT_OK (366) against the capture-era law (git 80eee2b); the side PANEL text is the CURRENT 44-item replay_law re-derived at each frame's own sim t (encode_video --hud).