# Entry 45 results — frozen-policy evaluation + matched baselines

Deliverables 2 and 3. Every number below is a committed row of
`out/e45_g1_run1/results.json` (run-2 `out/e45_g1_run2/results.json`
is digest-identical row-for-row — the apparatus proof, NOT an
independent sample); the machine-generated tables ride
`tables.md`, the ledgers ride `evidence/`, and
`out/e45_cert_facts.json` is the only source for bill numbers.

Arms (all on the same three one-knob scenarios, seeds = TRAINING
seeds, matched across families): `inline`, `rule_based` (the shipped
law, in-sim and hand-held), `feas` (hand-held feasibility heuristic,
committed FEAS_BILL 85.0), `fixed_a`/`fixed_b` (literal always-pick
control arms — the bracket that attributes outcomes to the CHOICE),
`ppo:0..9` (frozen standard checkpoints, battery-blind),
`ppo_bc:0..9` (frozen battery-conditioned checkpoints). Nothing was
retrained; checkpoints are read-only files.

## The finding

1. **Blind PPO transfers its decision perfectly — and the decision
   was battery-invariant by construction.** All 10 seeds task the
   NEAR hand (rover_a) at the first crash_n consult on **all three
   twins**: 30/30 cells, same pick, every consult (pick matrix,
   figure E45-2). On the parent that pick is better than the law's:
   **10/10 close at 200 s vs the law's 290 s**. On twin `lb` the near
   hand can pay, so 10/10 close at 200 s again. On twin `la` the near
   hand holds a 65 Wh pack against an 81.70 Wh bill: **0/10 — every
   seed's hand dies mid-shove (billed 64.14/80 Wh), slab intact,
   site stays dispatched, objective NEVER.** A generalization that is
   100% faithful as a DECISION and 100% fatal as an OUTCOME, because
   the axis that flipped is invisible to its observation.
2. **The battery-conditioned family repairs both twins without ever
   having seen this map:** `ppo_bc` 10/10 at 290 s on `la` (flips away
   from the 65 Wh near hand) and 10/10 at 200 s on `lb` (flips away
   from the 65 Wh far hand) — its pick flips exactly with where the
   pack sits. On the parent, where BOTH hands are feasible, it splits
   4@200/6@290: it did not uniformly learn the faster near-hand pick;
   the speed gain is blind-ppo's and part of battery-ppo's, not all
   learners'.
3. **The shipped law fails on the mirror twin:** fresh-fix-first
   tasks rover_b on every twin — that is the 150 Wh hand on
   parent/`la` (YES 290) and the 65 Wh hand on `lb` (**NEVER +
   SHUTDOWN**, measured push 58.45/80 billed). `feas` (last-heard
   level ≥ 85.0 gate) is the only law-family arm that closes all
   three (200 s on `lb`).
4. **The choice IS the consequence, quantitatively:** fixed_a 200 s,
   fixed_b 290 s on every twin where the pick can pay; the 90-second
   difference is pure travel cost on identical maps. The `fixed_*`
   deaths on the twins (T1) pin the physics: each outcome's blame
   belongs to the hand chosen, not to the arm's cleverness.

## Rejected / delayed / overwritten assignments (the brief's bookkeeping item)

- **Rejected:** every crash_s consult that met a committed hand is a
  `reject_task:busy:...` row (all `ppo`/`fixed_a`/`ppo_bc`-near-pick
  rows carry rej=1), immediately followed by the ban +
  `none_eligible:crash_s` at 122 (see `la/ppo_0` timeline).
- **Delayed:** stale-tier dispatches carry the sim's own `:stale`
  marker (pick column `a*` = the task rode a 42 s-old fix under the
  60 s knob); `fixed_b` on every twin holds the crash_s consult for
  91 rows (its law never picks the survey-ineligible hand).
- **Overwritten (evictions): NEVER fired in 150 rows.** The entry-43
  replace law (a second accepted TASK evicts a held-but-UNSTARTED
  job) has zero footprint here — the busy law at t=120-122 closes the
  window. The only two double-accept pairs (`ppo_bc_0` on parent and
  lb, rover_a push@103 + survey@213) are POST-goal tasking: the
  mission latched at t=200 and the sim runs to 300; the push job had
  COMPLETED at t=151, so nothing was displaced.

## Honest limits

- n=10 per family per twin is a **deterministic census of the ten
  training seeds**, not a random sample; no significance statistics
  are claimed anywhere. Per-seed rows are printed so any statistic
  can be counted by hand.
- `feas`'s committed 85.0 gate is certified for e2's geometry. On
  THIS far hand the true bill is 87.66 Wh, so a hypothetical 86 Wh
  pack would pass the gate and still die — the gate under-calls by
  2.66 Wh here (same family as entry 40's CERT-1 mis-margin). The
  measured crossover is safe because the actual beacon level (~64 Wh)
  sits 20.9 Wh under the gate, not because the gate matches this
  bill.
- `ppo_bc` was TRAINED on the (65,150)/(150,65) pack pairs — the
  capacity lesson itself is not novel; what is novel is that it
  transfers on a map with an uplink cut, a 42 s stale candidate,
  asymmetric 20/250 m costs, a second site, and mid-mission belief
  arrival (see NEW_VS_TRAINED.md for the exact axis split).
- The decision under test is the tasking seam ONLY (which hand /
  wait). Rover walking, uav chasing, dwell, confirmation and
  acceptance are shipped simulator behavior under every arm.

## Figures

- `figures/e45_1_choice_consequence.png` — per-twin completion times:
  laws (ink markers), ppo/ppo_bc seed columns (house hues), NEVER
  as dark X at the bound.
- `figures/e45_2_pick_matrix.png` — first crash_n pick per seed per
  twin; letters carry identity, borders+X mark the 10 dead seeds.
Palette validated (CVD/contrast checks pass; green-contrast WARN
relieved by letters + table views). HUMAN VISUAL INSPECTION: PENDING
on both figures and all clips (no in-session image encoder).
