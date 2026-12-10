# Class RL submission — final audit against the brief (entry 38, 2026-11-29)

METHOD (what this audit is, and what it is NOT): every claim
below was checked against COMMITTED artifacts — files read,
committed CSVs inspected, the demo video decoded with the venv's
bundled ffmpeg, the report rendered and PAGE-COUNTED — with ZERO
retraining, ZERO figure regeneration, ZERO code moved. Visual
REVIEW was NOT done and is NOT claimed: this session's image tool
has NO encoder (verified again this entry — a PNG Read returns
"no image encoder"), so the geometry auditors (E36 51 items, E37
47 items) and this entry's mechanical checks remain NOT a human
eyeball pass. Section 5 lists exactly what still needs eyes and
how to check it. The author's verdict line at the bottom is part
of the submission record.

## 1. THE EIGHT REQUIREMENTS, ITEM BY ITEM

| # | requirement | status | where satisfied | verified THIS entry |
|---|---|---|---|---|
| 1 | Working Gymnasium env + PPO training implementation | PASS | tools/rl_ppo.py: `CoordEnv(gymnasium.Env)` (line 399), Discrete(cand_slots+1) action + Box obs spaces, standard reset/step; MaskablePPO (SB3 2.9.2) training; the env IS the sim paused (queue rendezvous), never a wrapper | `rl_ppo.py --self-check` RE-RAN this entry: **PPO_TRAIN_CHECK_OK (20 items)** (gates_e38_20261129.log) incl. sequence-replay byte-identity and Σr == raw-ledger re-derivation |
| 2 | Saved trained model + reproducible loading instructions | PASS | 29 checkpoint families committed (116 tracked files under tools/checkpoints/): ppo ×3 + g99 ×2 + l100 ×2 + init + qlearn ×3 + sarsa sets + ra ×3 + ev ×3 + bc ×3 + bh ×3, each .zip + .stats.json (norm stats as plain arithmetic + FULL hyper/origin/training record incl. library versions) + .diagnostics.csv + .episodes.csv | report §9 now STATES the load path explicitly (added this entry): `rl_experiment --arms ppo:0/1/2` loads the .zip+.stats through src/policy.py, which REFUSES loudly BEFORE any torch import on missing/mismatched files (POLICY gate item EXECUTED in the battery: "ppo arm missing checkpoint or stats -> ValueError ... refused BEFORE importing torch") |
| 3 | Episode reward, approx KL, clip fraction, entropy-loss graphs | PASS on existence+provenance; NOT visually reviewed | figures/ppo_training_reward.png (episode reward + success vs timesteps, 3 seeds) + figures/ppo_training_diagnostics.png (six panels: approx KL, clip fraction, entropy loss, policy/value loss, explained variance) — both from the committed .diagnostics.csv via viz/ppo_charts.py | committed CSV header inspected: columns train/approx_kl, train/clip_fraction, train/entropy_loss, rollout/ep_rew_mean PRESENT; viz/ppo_charts.py fig_diagnostics plots exactly those keys — no retrain needed, none done |
| 4 | Reward design + normalization explanation | PASS | report §2: ONE reward law shared by qlearn/SARSA/PPO (−0.02/s, −0.02/Wh, −0.05 per non-HELLO send, +10/−10 terminal), the documented interval partition, and normalization law (VecNormalize obs ON, reward OFF — undiscounted return IS the metric; stats exported as JSON arithmetic keeping the trained arm determinism-gate replayable) | read in full this entry; constants match the pinned sidecar `hyper`/origin record |
| 5 | PPO hyperparameter + architecture documentation | PASS | report §4: MLP[64,64] tanh; n_steps 256, batch 64, 4 epochs, clip 0.2, ent_coef 0, lr 3e-4, γ=1.0, λ=0.95, seed=k, torch 1 thread, 6144-decision budget, CPU-only | cross-checked report §4 against the committed sidecar (ppo_v1_s0.stats.json hyper: net_arch [64,64], n_steps 256, batch 64, n_epochs 4, clip_range 0.2, ent_coef 0.0, lr 3e-4, gamma 1.0, gae_lambda 0.95) — IDENTICAL |
| 6 | Working demonstration video of the trained policy's decisions | PASS mechanically; content NOT reviewed | deliverables/ppo_b_hold_divert.mp4 — side-by-side rule vs PPO at stage b from committed ledgers, every frame labeled "REPLAY of SIMULATOR LEDGERS" | FULL DECODE CLEAN (no stderr) via imageio-ffmpeg n9.0.2; H.264 High yuv420p 1100x560 @30 fps, 20.03 s ≈ 601 frames (matches the report's stated 601); 5 sampled frames NON-BLANK (luma std ~20, 226–230 distinct values; saved in out/e38_frames/); the label law verified in tools/ppo_demo.py. Playability + content = external eyes (§5) |
| 7 | Complete 3–5 page written report | FLAG — borderline, AUTHOR DECISION | deliverables/class_rl_report.md body §1–§9 = 2,029 words; appendices §10–§12 (entries 35–37) add ~6 more pages | PAGE-COUNT MEASURED (weasyprint, letter): 9.5pt/0.75in → 5 pp; 10pt/0.9in → 5 pp; 10.5pt/1.0in → 6 pp; 11pt/1.0in → 6 pp; 12pt → 7 pp. So the body SATISFIES 3–5 only at compact settings and EXCEEDS at typical ones; whether appendices count is the brief-reading call. NOT trimmed here (the submitted body is only cut by its author). DEFECT FOUND+FIXED: three junk tool-tag lines at the file tail (entry-37 write residue) — §12.5 erratum added; repo-wide scan: only this file affected |
| 8 | Dependency + reproduction instructions | PASS (improved this entry) | RUN.md STAGE-C block: venv creation + pip line (NOW version-pinned: sb3/sb3-contrib 2.9.2, gymnasium 1.4.0, numpy 2.5.3, matplotlib 3.11.2, imageio-ffmpeg 0.8.2, torch 2.14.0 system-site, Python 3.14), the BARE-venv law (−I kills site-packages), CUDA_VISIBLE_DEVICES="" before torch, every train/eval/chart/video command, gate inventory; report §9 reproduce block | commands executed this entry as the close battery (see §4 here); nothing in the chain required a retrain |

No requirement was submission-blocking, so NOTHING was retrained
(brief law). Both defects found are DOCUMENT defects, fixed as
described and recorded in class_rl_report.md §12.5 and DESIGN
§12.9.16 — never silently.

## 2. The two real defects the audit found (so the auditor can be trusted, name what it caught)

1. **Inside the submitted report:** the entry-37 write of
   class_rl_report.md left THREE JUNK LINES at the tail
   (tool-tag residue: an unclosed parameter tag, a malformed
   slash tag, an invoke tag). Every automated figure auditor
   passed entry 37 because they audit PNG RENDERS — report TEXT
   was never read end-to-end. Removed (verified byte-level: the
   file now ends "…entry 38 audit)."), erratum recorded as §12.5
   with the entry-37 numbers UNCHANGED, and a repo-wide scan of
   the tag sequences shows NO other file affected.
2. **Inside the gate battery AND the reproduce menu (one defect
   family, three lines):**
   (a) run_gates_e37.sh runs `rl_energy_audit --self-check` — a
   flag the tool has NEVER had (its args are --evidence/--out).
   The usage ERROR is in the committed gates_e37 log (lines
   375–377) and was reproduced in the first gates_e38 run; the
   battery's verdict grep greps capital-E "Error", so lowercase
   "error:" was never surfaced.
   (b) RUN.md's reproduce lines and the class report §9 printed
   `python3 -I tools/rl_energy_audit.py` and
   `python3 -I tools/rl_budget_sweep.py` — BARE python CANNOT
   replay the ppo arms (no sb3/torch). This entry PROVED it: the
   first corrected-audit attempt, copied from those lines, died
   with `ImportError: No module named 'sb3_contrib'` mid-replay.
   Both tools' OWN DOCSTRINGS always said `.venv-rl` BARE (the
   correct interpreter); the printed lines were wrong.
   (c) All three sites are CORRECTED in this commit
   (run_gates_e38.sh, RUN.md ×2 with in-place correction notes,
   report §9 ×2). The audit's real gate — its DEFAULT run under
   the bare venv — executed clean this entry: RL_ENERGY_AUDIT_OK
   (5), entry 34's 100 rows byte-identical AGAIN (the failed
   attempt-1 section was TRUNCATED at its header and the section
   re-executed ONCE, entry-37 precedent; the incident is recorded
   in the log itself).

## 3. Video + figure mechanical verification logs (this entry)

* out/e38_video_check.log — decode + frame statistics (above).
* out/e38_frames/frame_t*.png — five sampled frames for the
  reviewer's convenience (not a review).
* Figure provenance: every deliverables/figures PNG is the
  committed output of its render tool from committed rows; the
  geometry+honesty auditors already passed (E36_FIGCHECK_OK 51
  over the e35/e36 set, E37_FIGCHECK_OK 47 over the e37 set; the
  entry-34 six ride the ppo_charts pipeline pinned by
  PPO_TRAIN/RL_EXPERIMENT gates).

## 4. Close battery (re-proof that nothing moved — entry 38 touched no code paths that any gate guards)

gates_e38_20261129.log: EVERY src gate UNCHANGED (WORLD 17 /
COMMS 14 / ROLLOUT 19 / CAPABILITY 11 / AGENT 44 / UAV 57 / C2
27 / AUTHORITY 26 / RUN_MISSION 45 / POLICY 31 / OBSERVE 21 /
CHECK 19); RL_EXPERIMENT 18 / RL_TRAIN 16 / RL_BPROBE 7 + the
corrected RL_ENERGY_AUDIT_OK (5); EVERY isaac CPU gate UNCHANGED
WITH its documented honest states riding (cam2_blind_u's
unconverged capture still prints its honest ISAAC_DETECTIONS/
PIXEL_AUDIT FAILED lines and the render_unconverged REFUSE row —
the Stage-B GPU debt, NEVER hidden; batch_check still prints its
documented BATCH_CHECK FAILED); PPO_TRAIN_CHECK_OK (20) — the
class-critical gate re-run. Pytest pair: SYSTEM suite 294
passed / 6 skipped in 625.4 s — IDENTICAL counts to entry 37 —
and the .venv-rl RL-thread 4-file pair 51 passed in 559.8 s
(out/e38_pytest_system.log, out/e38_pytest_rl.log). Battery-chain
honesty note (also in DESIGN §12.9.16): two background command
chains misfired during this entry (an unterminated heredoc; an
&& short-circuit that silently skipped the system-pytest step) —
NOTHING reported here rides an interrupted run; every battery was
re-executed from a script file and only exit-0 completions are
quoted.

## 5. WHAT STILL NEEDS EXTERNAL EYES (the eyeball pass — with a procedure)

This session had NO image encoder (again). Review these files in
ANY environment with eyes — a browser or VLC for the mp4, any
image viewer or the report render for the PNGs. The geometry
auditors say the figures are STRUCTURALLY honest; eyes are for
what geometry cannot judge: misleading scales, color perception,
label meaning, and anything a human reader would call WRONG even
though every mark traces to a committed row.

CHECKLIST — for each PNG: (a) do printed numbers agree with the
tables in class_rl_report.md / the paper draft; (b) do axes,
units and series labels READ at print size; (c) NEVER/dead rows:
hatched AND labeled; (d) three-seed series distinguishable by
MARKER not only hue, and still readable in grayscale; (e) nothing
clipped, overlapping or off-figure; (f) does the caption match
what the panel actually shows.

1. Class-submission figures (6): figures/ppo_training_reward.png
   (episode reward + success, 3 seeds — is the rise legible?
   saturation visible?), ppo_training_diagnostics.png (6 panels —
   KL band, clip fraction, ENTROPY LOSS from ~−ln3 toward −0.30:
   does the sharpening read? explained-variance panel carries the
   "numerically unstable" note?), ppo_eval_completion.png (NEVER
   hatched stubs), ppo_hold_divert_b.png, ppo_ablation_delayed_
   credit.png, ppo_resources.png (energy + comms panels).
2. Research figures (18): figures/e35_*.png (6),
   figures/e36_*.png (5), figures/e37_*.png (7). Especially:
   e36_mandatory_energy.png (the 0.00-survivor annotation + dead
   rows hatched in BOTH panels), e37_choice_vs_pack.png (flip at
   the committed 85-WH bill line), e37_training.png (bc-vs-bh
   curves — the coin-flip twin must READ different from bc),
   e37_success_grid.png + e37_choice_grid.png (cell values +
   success fractions legible side by side).
3. Video: deliverables/ppo_b_hold_divert.mp4 — plays in browser/
   VLC; both panes labeled (rule LEFT, PPO RIGHT per
   tools/ppo_demo.py); task/HOLD event marks land at the printed
   sim-time; the goal latch visible; the "REPLAY of SIMULATOR
   LEDGERS — abstract sensors, not physical robots" label legible
   on every frame.
4. Report render: convert class_rl_report.md with the renderer
   the professor will use; COUNT BODY-ONLY PAGES (§1–§9) against
   the 3–5 limit and decide the trim/appendix question (§1 here,
   row 7).

AUTHOR VERDICT (fill in — this line is part of the submission
record): "Eyeball pass of the 24 figures + video + report render:
______________ (reviewed by, date, findings / 'no findings')."
