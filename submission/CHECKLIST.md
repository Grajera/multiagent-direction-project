# Submission checklist — entry 39 (2026-11-30)

## 1. WHAT TO SUBMIT (this package, ~2 MB total)
| file | role | brief requirement it satisfies |
|---|---|---|
| class_rl_report.pdf | THE GRADED REPORT: body §1–§9 | #7 "complete 3–5 page written report" — **5 pages MEASURED** (letter, 11pt/1.0in margins; weasyprint count == pdfinfo count; regenerate: `python3 tools/e39_render_report.py --font 11 --margin 1.0`, which ASSERTS the 3–5 bound) |
| class_rl_report.md | report source (same text as PDF) | provenance |
| figures/ppo_training_reward.png | episode reward + success vs timesteps | #3 |
| figures/ppo_training_diagnostics.png | six panels: approx KL, clip frac, entropy loss, policy/value loss, expl-var | #3 |
| figures/ppo_eval_completion.png | §5 grid, NEVER as hatched stubs | evidence |
| figures/ppo_hold_divert_b.png | stage-b hold-vs-completion | evidence |
| figures/ppo_ablation_delayed_credit.png | γ/λ ablation (the honest NULL) | §6 |
| figures/ppo_resources.png | energy + comms panels | §5 honesty costs |
| ppo_b_hold_divert.mp4 | demo: rule vs PPO at stage b, 601 frames, every frame labeled "REPLAY of SIMULATOR LEDGERS" | #6 |
| checkpoints/ppo_v1_s{0,1,2}.zip + .stats.json | the three trained PPO seeds + norm stats + full hyper record | #2, #4, #5 |
| REPRODUCE.md | env pins + every command | #1, #8 |
| CHECKSUMS.sha256 | integrity of every file above | — |

## 2. INTENTIONALLY NOT DUPLICATED (cite, don't copy)
- The FULL 29-family checkpoint tree (12 MB, tools/checkpoints/) —
  this package carries only the three ppo_v1 seeds the report §5
  headline arms use; byte-verified identical to the repo files.
- The 18 research figures (e35/e36/e37) + research appendices —
  repo paths: deliverables/figures/e3*_*.png,
  deliverables/class_rl_report_appendices.md.
- Every run log / grid dir / evidence dir — repo out/ (named in
  DESIGN/PROGRESS/RUN.md).

## 3. CORRECTIONS CARRIED (recorded, never silent)
- §5 Q-LEARNING TABLE was malformed since entry-34 authoring (a
  "NEVER×…" shorthand + two label-less rows). Corrected at entry 39
  from the committed evaluation summary — seed 0: 1/5, only stage b
  at 260 s; seed 1: 0/5; seed 2: 5/5 at 60/60/120/60/60, sum 360.
  §5 erratum + new qlearn bullet; §8 updated to the full spread.
  The correction CHANGES the honest claim: vs qlearn the PPO
  advantage is cross-seed CONSISTENCY, not the peak (qlearn:2 ties
  360 s once). Recorded: report §5 erratum + appendices §13 +
  DESIGN §12.9.17.
- 3–5 pp packaging call (open since the entry-38 audit): body §1–§9
  is the submission (5 pp at 11pt/1.0in — fits at 10.5/1.0 and at
  10/0.9 too); entries 35–37 appendices moved to
  deliverables/class_rl_report_appendices.md and are NOT in the PDF.
  If the grader counts appendices against the limit, this split is
  the answer — the body alone satisfies 3–5.

## 4. NEEDS YOUR VISUAL REVIEW (mechanics done; eyes owed — procedure in deliverables/submission_audit.md §5)
- [ ] the PDF render itself: open it, skim all 5 pages — fonts,
      table fit at print size, nothing clipped
- [ ] the six figures/ ppo_*.png in this package: checklist items
      (a)–(f) in submission_audit §5 (numbers agree with §5 tables,
      labels READ at print size, NEVER hatched AND labeled, seeds
      distinguishable by marker, nothing clipped, caption matches)
- [ ] ppo_b_hold_divert.mp4 in a player: both panes labeled, event
      marks land at printed sim-time, goal latch visible, REPLAY
      label legible on every frame
- [ ] sign the author-verdict line at the bottom of
      deliverables/submission_audit.md §5
- NOT required for this package (research thread): the 18 e3*/
      research figures — only review if appendices are submitted.

## 5. REMAINING BLOCKERS
- The eyeball pass above (nothing in the package depends on a
  retrain; the sign-off is a human step).
- Nothing else: all 8 brief requirements PASS on committed
  evidence (deliverables/submission_audit.md §1) and this entry
  fixed the only remaining document defect (the qlearn table).
