# Submission checklist — FINAL (entry 44, 2026-12-07)

Package: deliverables/final_20261207/ — this dir is THE FINAL
SUBMISSION. The entry-39 baseline (submission/ +
deliverables/class_rl_report.md) is UNTOUCHED as the fallback
(git: zero tracked files modified since; only NEW files added).

## 1. WHAT TO SUBMIT (map to the brief's eight requirements)
| file(s) | requirement satisfied | how verified |
|---|---|---|
| class_rl_report.pdf | #7 "complete 3–5 page written report" | **5 pages MEASURED** at 11pt/1.0in Letter, two independent counters (weasyprint + pdfinfo); regenerate: `python3 tools/e39_render_report.py --md deliverables/final_20261207/class_rl_report.md --out … --font 11 --margin 1.0` (tool ASSERTS 3–5) |
| class_rl_report.md | report source (same text as PDF) | provenance |
| figures/ppo_training_reward.png + ppo_training_diagnostics.png | #3 (episode reward, approx KL, clip frac, entropy loss graphs) | byte-identical copies of the entry-39 audited pair (sha-pinned in CHECKSUMS.sha256) |
| figures/ppo_eval_completion.png ppo_hold_divert_b.png ppo_ablation_delayed_credit.png ppo_resources.png | #3/#4 evidence | same provenance chain |
| figures/e44_robustness.png e44_reward_ablation.png | #3 robustness + reward-experiment panels | RE-RENDERED 2026-12-07 from committed rows: sha256 BYTE-IDENTICAL to the shipped copies |
| checkpoints/ (31 zips + 31 stats + 31 diagnostics: ppo s0–9, ppo_bc s0–9, ppo_ra/ppo_ev s0–2, ppo_g99/ppo_l100 s0–1, ppo_init s0) | #2 saved trained models; #5 hyper/architecture (full record inside each .stats.json) | zipfile.testzip clean (31/31); byte-identical to tools/checkpoints/ (sha-compared); arms load them via src/policy.py, refuse-loudly-before-torch gate EXECUTED in POLICY_CHECK_OK (44) |
| demo/ (combined_demo.mp4 + 4 clips + isaac_hud_review_clip.mp4 + stills + source_manifest.json/md) | #6 working demonstration | `python3 -I tools/e41_demo_manifest.py --verify` RE-RAN: E41_DEMO_MANIFEST_VERIFIED (21 items: every artifact, ledger, still re-hashed; every fact re-derived). ALL footage labeled LEVEL-2 LEDGER-DRIVEN PLAYBACK — no closed-loop control claim |
| REPRODUCE.md | #8 dependencies + reproduction; #1 env+training location | interpreter + pin law; every grid/train/figure/report command; re-executed this entry |
| RESULTS_TABLES.md + evidence/ | support the reported numbers (grids summaries, cited per-seed ledgers, cert brackets, e40 verdict JSON, entry-42 compare, all 25 tested scenario yamls) | every cell re-derived by tools/e44_report.py; independent verification pass re-computed every table cell from the raw JSONs (two prose claims corrected — see DESIGN §12.12) |
| CITED_ARTIFACTS.md + CHECKSUMS.sha256 | integrity + traceability | sha256sum -c clean |
| (repo) tools/rl_ppo.py CoordEnv + tools/rl_experiment.py | #1 working Gymnasium env + PPO training implementation | PPO_TRAIN_CHECK_OK (20 items: sequence-replay byte-identity, Σr==ledger return, determinism pins) + RL_EXPERIMENT_CHECK_OK (18) |

## 2. FINAL GATE BATTERY (2026-12-07, repo log out/e44_gates_full_20261203_120130.log + pytest logs)
CHECK_CHECK_OK 19; OBSERVE_CHECK_OK 21; RUN_MISSION_CHECK_OK 45;
POLICY_CHECK_OK 44; AGENT/UAV/C2/COMMS/ROLLOUT/LLM_CLIENT_CHECK_OK;
CAPABILITY_CHECK_OK 11; RL_EXPERIMENT_CHECK_OK 18;
RL_TRAIN_CHECK_OK 16; RL_BPROBE_CHECK_OK 7;
E40_REPORT_SELFCHECK_OK 18; E41_DEMO_MANIFEST_VERIFIED 21;
REPLAY_LAW_CHECK_OK 44 (the demo-panel label law);
PPO_TRAIN_CHECK_OK (bare venv, see log tail); E44_REPORT_OK (rows
g1=44 g2=16); E44_FIGURES_OK (re-render byte-identical);
E39_RENDER_OK (5 pages). pytest: SYSTEM interpreter in HALVES
(entry-41c OOM lesson; Strata running): 324+22 passed, 8 skipped,
PYTEST_RC=0 in each log; .venv-rl full suite: 365 passed,
PYTEST_RC=0. bash -n + py_compile on the new e44 tools.

## 3. WHAT IS INTENTIONALLY NOT DUPLICATED (cite, don't copy)
- full per-run grid trees (out/e40_*, out/e44_*: 115 MB + 42 MB
  for e44 run1s alone) — package carries results.json/summary/
  meta/surfaces + the SPECIFIC per-seed ledgers the report cites;
- entry-35/37 research figures + appendices (research thread,
  not the graded body);
- the full 29-family checkpoint tree (extra 15 MB: line learners,
  bh/ev extras) — package ships every PPO-family checkpoint the
  report itself arms.

## 4. NEEDS YOUR VISUAL REVIEW (mechanics done; eyes owed — I have
no image encoder this session and make NO visual claims)
- [ ] class_rl_report.pdf: open, skim all 5 pages (table fit, nothing clipped)
- [ ] the 8 figures/ PNGs at print size (labels readable; robustness
      panel values agree with RESULTS_TABLES.md; NEVER cells labeled)
- [ ] demo/combined_demo.mp4 in a player (both panes labeled, event
      marks at printed sim-times, REPLAY label every frame)
- [ ] demo/isaac_hud_review_clip.mp4 (3-D playback + HUD panel; the
      290.0 goal latch visible)
- [ ] demo/stills/*.png captions match the manifest rows
## 5. REMAINING LIMITATIONS (also report §8)
Robustness at n=10 learned / n=1 rule rows; ~17 stage families
not a distribution; energy/inference costs WORSE than rule arm;
ppo_bc memorized-bill cliff (§6c) + refuse gap 0/10 at (60,70);
g5 polarity n=3; dwell probe one stage; entry-42 LLM n=1/arm
(preliminary only). Nothing in the package depends on a retrain
or on any GPU window.
