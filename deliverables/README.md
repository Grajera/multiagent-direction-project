# deliverables/ — entry 34 package, UPDATED BY ENTRIES 35 + 36 + 37 + 38

SEPARATION (required by the assignment brief): class materials and
research-paper foundation are kept as distinct documents; both cite
the SAME committed evidence (nothing is regenerated for one and not
the other).

## Class submission
* `class_rl_report.md` — the 3–5 page report: question, environment,
  reward, training, diagnostics, results, limitations — PLUS the
  entry-35 appendix (§10): the energy audit, the generalization
  grids, the ppo_ra/ppo_ev pair, the budget sweep, and the
  generalize/doesn't-generalize verdict; AND the entry-36 appendix
  (§11): the figure review (11 figures, geometry-audited, 21
  defects caught presentation-only), the e1 MANDATORY-leg energy
  crossover (86 ok / 84-85 NEVER, three-ledger failure), and the
  pack-blindness of every existing policy at that cliff. The
  entry-34 body is UNTOUCHED (the class submission still
  reproduces as submitted). ENTRY 38: three junk tool-tag lines
  found at the file tail (entry-37 write residue) were REMOVED and
  an ERRATUM (§12.5) records the fix WITH the measurement; §9 now
  states the trained-model LOAD instruction explicitly.
* `docs/history/submission_audit.md` (moved there 2026-12-10) —
  ENTRY 38's item-by-item audit of the
  eight brief requirements (all 8 met on committed evidence;
  mechanical checks only), the MEASURED page-count bracket, the
  EXACT external-inspection list (24 figures + the mp4 + the
  rendered report) and its per-item review CHECKLIST, and the two
  real defects the audit found (the report tail; the battery
  script's bad flag).
* `figures/` — the publication-quality figures, rendered by
  `viz/ppo_charts.py` from committed CSVs/JSON only, plus the six
  entry-35 figures `e35_*.png` rendered by `tools/rl_e35_figures.py`
  (time-vs-energy, generalization grid, budget, per-agent energy
  split AT THE GOAL LATCH, comms messages+bytes, g5 timelines),
  plus the five entry-36 figures `e36_*.png` rendered by
  `tools/rl_e36_figures.py` (success-vs-pack with MEASURED
  brackets, completion with hatched NEVER stubs, MANDATORY pre-
  latch energy + REMAINING pack, comms sends/bytes vs pack, and
  the failure/success TIMELINE of the rule arm at packs 84 vs 90).
  the seven entry-37 figures `e37_*.png` rendered by
  `tools/rl_e37_figures.py` (GRID-B choice-vs-pack with the
  COMMITTED bill line, GRID-A choice + success cells, energy vs
  pair, comms bytes/sends e2-vs-e2h, training curves bc-vs-bh,
  the two-pair decision timeline). TOTAL: 24 PNGs (6 entry-34 +
  6 entry-35 + 5 entry-36 + 7 entry-37). All pass the
  geometry+honesty audits (`tools/rl_e36_figcheck.py`
  E36_FIGCHECK_OK 51 over the e35/e36 set; `tools/
  rl_e37_figcheck.py` E37_FIGCHECK_OK 47 over the e37 set); the
  eyeball pass remains owed (entry 38's Read had NO image encoder
  either — stated, never glossed) and now has a PROCEDURE: the
  file list + checklist in `docs/history/submission_audit.md`.
* `ppo_b_hold_divert.mp4` — the side-by-side replay video
  (`tools/ppo_demo.py`) from the two run dirs' ledgers.
* Trained checkpoints: `tools/checkpoints/ppo_v1_s{0,1,2}.zip` +
  `.stats.json` sidecars (+ `.diagnostics.csv`, `.episodes.csv`);
  ablations `ppo_g99_v1_s{0,1}`, `ppo_l100_v1_s{0,1}`; no-learning
  control `ppo_init_v1_s0`; entry-35 pair `ppo_ra_v1_s{0,1,2}`
  (objective-only: energy priced −0.05/Wh) and `ppo_ev_v1_s{0,1,2}`
  (observation-only: battery_wh channel) — same shape, same
  budget, sidecars self-describe the ONE variable each moved;
  entry-37 pair `ppo_bc_v1_s{0,1,2}` (battery-crossover draws ON
  e2) and `ppo_bh_v1_s{0,1,2}` (the SAME draws blind on the
  e2h mirror).
* Entry-35 evidence tools (CPU, read-only or new-stage only):
  `tools/rl_energy_audit.py` (mandatory-vs-optional decomposition
  of EVERY entry-34 row, RL_ENERGY_AUDIT_OK), `tools/
  rl_budget_sweep.py` (battery as the only mutated field,
  RL_BUDGET_SWEEP_OK, `--budgets` for the declared addendum grid;
  entry 36 added `--stages/--agent/--arms`, per-row pre-latch /
  remaining-battery / chosen-rover / byte columns, and a 4th gate
  item pinning remaining battery == capacity − ledger spend),
  `tools/rl_e35_figures.py` (E35_FIGURES_OK).
* Entry-36 evidence (the MANDATORY-LEG resource axis): the NEW
  unpinned stage `scenarios/rl_coord_e1.yaml` (wreck slab + armed
  80 Wh push; TWO hands 250 m from the site; rover_a pack the ONE
  knob; certification history IN the file) + `tests/test_rl_e1.py`
  (6 pins: choice law, crossover law, NEVER≠saving, battery==
  ledger arithmetic, and the DEAD DRAFT rebuilt so it stays dead);
  `tools/rl_e36_report.py` (E36_REPORT_OK: brackets, flip-
  families, choice fractions, ev_choice_tracks_pack FALSE);
  `tools/rl_e36_figures.py` + `tools/rl_e36_figcheck.py` (render
  audit of all 11 figures). The entry-36 runs: GRID-4 (16 arms ×
  2) and the 91-row sweep (× 2), digest-identical pairs, every row
  five gates OK, zero authority failures.
* Reproduction: `RUN.md` STAGE-C block (venv creation, training,
  eval, charts, video commands) — everything runs CPU-only.

## Research-paper foundation
* `research_paper_draft.md` — hypothesis, design, baselines,
  figures index, failure analysis, honest novelty assessment,
  section-by-section outline for the real manuscript.
* `research_results.md` — ENTRY 38: the entries 30–37
  CONSOLIDATION — established / negative / limited-suggestive /
  unresolved / threats-to-validity / evidence-for-publication,
  plus the experiment-by-experiment TABLE (arms, baselines, eval
  conditions, seeds, size-limited conclusion). Numbers only from
  committed evidence; claims carry their size (n=3 everywhere is
  stated, not smoothed).
* `docs/history/next_phase_proposal.md` (moved there 2026-12-10) —
  ENTRY 38: the PROPOSAL for the
  cooperative-discovery-under-authority experiment (NOTHING
  built): research question + hypotheses, minimal roles,
  authority/comm model with the ALREADY-vs-OWED boundary executed
  at gate level, the 3-maps × 3-faults ≈ 24-row comparison
  matrix, metrics + baselines, honest feasibility + novelty, and
  the paper-quality figures + demo-video + eyeball-pass plan.

The repo's own evidence stays where it always was: `out/` run dirs
(gitignored, named in DESIGN), committed checkpoints + curves in
`tools/checkpoints/`, pinned digests in ledgers.
