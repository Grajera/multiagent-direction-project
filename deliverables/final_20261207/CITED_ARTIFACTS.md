# CITED_ARTIFACTS — every report claim -> its committed source

The package (this dir) is self-contained for the NUMBERS it prints;
the repo carries the full run trees. Paths below are repo-relative;
files copied INTO this package are marked (pkg) and sha256'd in
CHECKSUMS.sha256. A claim's numbers were re-derived from these rows
by tools/e44_report.py / tools/rl_e40_report.py at write time.

| report ref | claim | committed source |
|---|---|---|
| §5 table | 20 arms x 5 stages x 2 runs; all rows digest-identical across the pair | out/rl_experiment_20261127_ppo_eval1 + _ppo_eval2 (100 rows each; RE-VERIFIED row-for-row for this package 2026-12-07 — the qlearn family rides the arm names rl:0/1/2; entry-39 erratum verified there) |
| §3 training row | wall/episodes/KL/entropy/value/expl-var, sat. success | tools/checkpoints/ppo_v1_s{0,1,2}.diagnostics.csv (pkg), committed trainer logs out/rl_train_ppo_* |
| §4a ablation NULL | g99/l100 digest-identical to ppo family | out/rl_experiment_20261127_ppo_eval1/2 rows ppo_g99:*/ppo_l100:* |
| §4b energy pricing | 7/10 digest-identical; g5 {60,60,270} vs {60,60,60}; 15/15 successes | DESIGN §12.9.13 (entry 35 record) + out/e35_numbers_20261128.txt + pkg figures/e44_reward_ablation.png (training curves) |
| §4c seeing != using | 18/18 ppo_ev pairs digest-identical to blind | DESIGN §12.9.13 entry-35 record; checkpoints (pkg) ppo_ev_v1_s{0,1,2} |
| §6a g1/g2/g3/g4/g5 at n=10 | rule 60/NEVER/140/80/80; PPO 60/200/120/60/{60,270} | out/e40_g2_run1/run2 (grid dirs in out/e40_grid_dirs.txt (pkg)) |
| §6a c-stage | rule 140 / PPO 120 x10 | out/e40_g1_run1/runs/rl_coord_c/* (ppo_0 + rule_based ledgers pkg) |
| §6a ra_c, g4b fills | 10/10 success; ppo_bc 5/10 pay +20 (seeds 2/3/5) / +110 (seeds 6/9); mechanism ledgers | out/e44_g1_run1/run2 (summaries pkg; cited per-run decisions.jsonl pkg in evidence/runs_cited/) |
| §6b e1 zero deaths, 8/13 tracks | both families, 10 seeds | out/e40_report.json e1_choice (pkg); grid e40_g4 (dir in manifest) |
| §6b e2 crossover 4/4 x 10/10 seeds; blind 2/4; feas 4-5/6; refuse gap 0/10 | H2 block, exact sign test | out/e40_report.json H2 (pkg); grids e40_g3_run1/run2 sweep.json (pkg copies) |
| §6c measured cliff moves exactly the declared push Wh | brackets 85 fail/86 ok -> 65/66, 105/106; 83/84, 86/87 | out/e40_cert_brackets.json (pkg); cert scan logs out/e40_cert_*.log |
| §6c MEMORIZED verdict | ppo_bc trap-clean 0/10 on e60 AND e100; 10/10 + 8/10 on geometry stages | out/e40_report.json H3 (pkg); grids e40_g5_e2v_* (dirs in manifest) |
| §6c frozen-bill heuristic failures | 6/6 on e2; e100 3 deaths; e60 2 held-while-payable; d300 1 death | out/e40_report.json H4 (pkg); sweep grids e40_g3/g5 |
| §6d dwell probe | 180/200/220 s, 99.4 Wh, 0 holds/0 rejects for ALL arms; lock-40 rows = committed e40_g3 (150,150) cells | out/e44_g2_run1/run2 (pkg) + e40_g3_run{1,2}_sweep.json (pkg) |
| §8 LLM preliminary | 290 vs 250 s; one arbitration row conf 0.85; p50 140/295/445 ms; n=1/arm | deliverables/entry42_compare/ (pkg), deliverables/entry42_report.md, out/x42_* |
| §7 demo facts | every clip's run dir, goal times, event times, sha256 | demo/source_manifest.json (pkg; re-verify: python3 -I tools/e41_demo_manifest.py --verify) |
| scenario configs | exact tested populations (packs, cuts, bills, dwell) | evidence/scenarios/rl_coord_*.yaml (pkg; 25 files) + repo scenarios/ |

HONESTY CEILINGS carried from entry 40 (print with every verdict;
out/e40_report.json honesty_ceilings): thirteen stage families +
the e2v four are STILL not a distribution; paired deterministic
re-evals are SAME-condition re-verifications — intervals are OVER
SEEDS only; H1/H2 p-values are exact and FEW (two, pre-declared).
