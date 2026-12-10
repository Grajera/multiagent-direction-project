# Battery generalization — sources

Scenarios: `scenarios/rl_coord_e45.yaml` (parent, rover packs 150/150 Wh) and the one-knob twins
`rl_coord_e45_la.yaml` (rover_a 65) / `rl_coord_e45_lb.yaml` (rover_b 65); packs verified from the
committed dumps (`out/e45_g1_run1/runs/*/ppo_bc_0/scenario.json`) — nothing else differs between twins.
Policies: `ppo` = frozen standard checkpoints — rover battery is absent from its observation; `ppo_bc` =
frozen battery-conditioned checkpoints — pack level is in its observation (deliverables/entry45_sar/BRIEFING.md).
Counts re-derived independently from committed run-1 evidence — `out/e45_g1_run1/results.json`
(success / shutdown_rows / completion) plus each run dir's `notes.jsonl` first crash_n assignment (the same pick
law as `tools/rl_e45_tables.py`) — matching `deliverables/entry45_sar/tables.md` T3 row-for-row.
Bar = which hand the UAV first tasked at crash_n, counted over the 10 seeds (gray = Rover A, blue = Rover B);
the line under each bar is the mission outcome, kept separate from the decision.
- Original (150/150): Blind PPO 10 A / 0 B, 10/10 completed (200 s). Battery-conditioned 4 A / 6 B, 10/10 completed (4 at 200 s, 6 at 290 s).
- Rover A 65 Wh: Blind PPO 10 A / 0 B, 0/10 — all 10 are battery-depleted shutdowns (shutdown_rows=10, dead hand ledgered as rover_a, billed 64.14/80 Wh per out/e45_cert_facts.json). Battery-conditioned 0 A / 10 B, 10/10 completed (290 s).
- Rover B 65 Wh: Blind PPO 10 A / 0 B, 10/10 completed (200 s). Battery-conditioned 10 A / 0 B, 10/10 completed (200 s).
- Blind PPO picked Rover A in 30/30 cells across all three twins — its decision is battery-invariant by construction.
Failure vs non-completion: every non-completion in these six cells is a battery-depletion failure (rows in
`shutdowns.jsonl`); no plain non-completion occurs in the cells shown.
Sample: n = 10, a deterministic census of the training seeds 0–9, matched across families; no significance
statistics claimed; run-2 (`out/e45_g1_run2`) is the digest-identity apparatus proof, not extra samples.
Limitations that matter: `ppo_bc` was TRAINED on the (65,150)/(150,65) pack pairs, so these twins match its
training battery values — the figure shows transfer of the battery lesson to a new MAP, not to unseen battery
levels; the parent 4/6 split shows it did not uniformly learn the fastest pick; only the tasking seam (which
hand is tasked first) is measured. Simulated research scenario, not real hardware.
