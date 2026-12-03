## T1 — the hand bracket (measured full bills; cert-facts json is the only source)

| scenario | packs a/b | fixed_a: rover_a bill / outcome | fixed_b: rover_b bill / outcome |
|---|---|---|---|
| rl_coord_e45 | 150/150 | 81.7 Wh -> YES @ 200.0 | 87.66 Wh -> YES @ 290.0 |
| rl_coord_e45_la | 65/150 | 65.0 Wh -> **DIES mid-push** (billed 64.14/80 Wh, slab intact, NEVER) | 87.66 Wh -> YES @ 290.0 |
| rl_coord_e45_lb | 150/65 | 81.7 Wh -> YES @ 200.0 | 65.0 Wh -> **DIES mid-push** (billed 58.45/80 Wh, slab intact, NEVER) |

Brackets re-checked by `rl_e45_cert.py`: every paying bill sits strictly inside the certified E2_DRAWS pair (65, 150); both deaths ledgered: rl_coord_e45_la/fixed_a billed 64.14/80; rl_coord_e45_lb/fixed_b billed 58.45/80.

## T2 — law-family rows (hand-held/in-sim laws, n=1 spec arm)

| scenario | inline | rule_based | feas | fixed_a | fixed_b |
|---|---|---|---|---|---|
| rl_coord_e45 (150/150) | YES 290 | YES 290 | YES 290 | YES 200 | YES 290 |
| rl_coord_e45_la (65/150) | YES 290 | YES 290 | YES 290 | **NEVER** (sdn 1) | YES 290 |
| rl_coord_e45_lb (150/65) | **NEVER** (sdn 1) | **NEVER** (sdn 1) | YES 200 | YES 200 | **NEVER** (sdn 1) |

## T3 — frozen learned families, seeds 0..9 (TRAINING seeds, matched across families)

| scenario | family | success | completions (successes) | shutdown rows | first-crash_n picks (seeds 0-9) |
|---|---|---|---|---|---|
| rl_coord_e45 (150/150) | ppo | 10/10 | 200, 200, 200, 200, 200, 200, 200, 200, 200, 200 | 0 | a* a* a* a* a* a* a* a* a* a* |
| rl_coord_e45 (150/150) | ppo_bc | 10/10 | 200, 200, 200, 200, 290, 290, 290, 290, 290, 290 | 0 | a* a* b b a* a* b b b b |
| rl_coord_e45_la (65/150) | ppo | 0/10 | - | 10 | a* a* a* a* a* a* a* a* a* a* |
| rl_coord_e45_la (65/150) | ppo_bc | 10/10 | 290, 290, 290, 290, 290, 290, 290, 290, 290, 290 | 0 | b b b b b b b b b b |
| rl_coord_e45_lb (150/65) | ppo | 10/10 | 200, 200, 200, 200, 200, 200, 200, 200, 200, 200 | 0 | a* a* a* a* a* a* a* a* a* a* |
| rl_coord_e45_lb (150/65) | ppo_bc | 10/10 | 200, 200, 200, 200, 200, 200, 200, 200, 200, 200 | 0 | a* a* a* a* a* a* a* a* a* a* |

Pick rows read from each run dir's notes.jsonl (the armed decision surface): the blind `ppo` family picks rover_a on ALL 30 cells (all 10 seeds x all 3 twins) — its decision is provably battery-invariant; `ppo_bc` flips exactly with where the 65 Wh pack sits, and splits 4a/6b where BOTH hands are feasible. (`a`/`b` = the first-tasked hand on crash_n; `*` = that TASK row carries the sim's own stale-tier marker — the fix was 42 s old at the first consult, dispatched under the shipped stale_task_ok_s law; the marker rides the ledger row, not a rendering.)

## T4 — run identity

75/75 rows: run-2 digest == run-1, success ==, completion == (row-for-row). Run-2 is the DETERMINISM APPARATUS PROOF, NOT an independent sample; run-1 is the sample the tables report. The DETERMINISM gate inside every row already re-ran that rollout once more (six-ledger digest re-derived), so each row is internally double-run and the two grid runs prove the whole-grid reproducibility of the apparatus.

