# deliverables/ — entry 34 package index

SEPARATION (required by the assignment brief): class materials and
research-paper foundation are kept as distinct documents; both cite
the SAME committed evidence (nothing is regenerated for one and not
the other).

## Class submission
* `class_rl_report.md` — the 3–5 page report: question, environment,
  reward, training, diagnostics, results, limitations.
* `figures/` — the publication-quality figures, rendered by
  `viz/ppo_charts.py` from committed CSVs/JSON only.
* `ppo_b_hold_divert.mp4` — the side-by-side replay video
  (`tools/ppo_demo.py`) from the two run dirs' ledgers.
* Trained checkpoints: `tools/checkpoints/ppo_v1_s{0,1,2}.zip` +
  `.stats.json` sidecars (+ `.diagnostics.csv`, `.episodes.csv`);
  ablations `ppo_g99_v1_s{0,1}`, `ppo_l100_v1_s{0,1}`; no-learning
  control `ppo_init_v1_s0`.
* Reproduction: `RUN.md` STAGE-C block (venv creation, training,
  eval, charts, video commands) — everything runs CPU-only.

## Research-paper foundation
* `research_paper_draft.md` — hypothesis, design, baselines,
  figures index, failure analysis, honest novelty assessment,
  section-by-section outline for the real manuscript.

The repo's own evidence stays where it always was: `out/` run dirs
(gitignored, named in DESIGN), committed checkpoints + curves in
`tools/checkpoints/`, pinned digests in ledgers.
