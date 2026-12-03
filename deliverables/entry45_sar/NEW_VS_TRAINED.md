# Entry 45 — what is genuinely new relative to training (per family)

The brief asks to "distinguish between new and trained conditions."
The honest axis map, grounded in the TRAINING scenario files and the
committed family definitions (§12.9.12/.13/.15), not in impressions.

## What the observation contract actually is (inspect first, per the brief)

`src/policy.py`: global features `(t/100, goal_in_hand, n_unconfirmed,
n_dispatched, n_ineligible, cap_push, cap_survey)` + at most TWO
candidate-site rows `(current?, outdated?, fix_age/60, dist_to_tasker/100,
site_dist/100, already_tasked)`, plus (battery families only)
`pack/100`. **There is no action, and no feature, for drone
navigation, rover reasoning, or mission planning** — the action is
`wait` or `task candidate i` at the uav's seam, and eval is argmax
(deterministic). The candidate cap is 2; this stage never exceeds 2
candidates per cap-consult, so the contract never raises (all 75 rows
gate-OK).

## The families and what each had ever seen

| axis on `e45` | `ppo` (train `rl_coord_a/b/c`) | `ppo_bc` (train `rl_coord_e2` only) |
|---|---|---|
| competing beliefs / two sites | TRAINED (a/b have `crash_w` + `crash_y`) | **NEW** — e2 has ONE site, ONE consult |
| both beliefs at first act vs arriving mid-mission | trained at t≈2 (uav spawn sees `crash_y` at 235 m) | n/a |
| **belief arrival at the hover (426.2 m resolve)** | **NEW** — no trained family ever met a mid-mission belief arrival | **NEW** (same) |
| freshness tiers + stale-tier dispatch | TRAINED (c: uplink_cut 0..75, `hello_s: 40` beacons) | **NEW** — e2 fixes are ALL fresh (5 s beacons; an `outdated_ok` candidate never crossed its seam) |
| uplink_cut mechanism | TRAINED (same kind, window moved 75→100) | **NEW** — e2 declares `faults: []` |
| near/far SITE-distance asymmetry | TRAINED (a/b: near hand 156.2 m vs far 408.5 m, names swapped between a and b) | **NEW** — e2 is deliberately 250/250 EQUAL |
| **the magnitudes here (site 20/250 m; fix 248/299 m)** | numbers partly OUTSIDE trained range (fix/100 ≈ 2.48–2.99 vs trained ≈ 1.04–2.35) — same sign, mild extrapolation | e45 is e2's magnitude on the far side, new on the near side |
| capability mask (one hand can't survey) | TRAINED (a/b caps) | partially — e2 has one cap, no second site |
| `already_tasked=True` candidate | TRAINED (2nd-site consults) | **NEW** — always False on a one-consult map |
| **battery capacity / pack death** | **NEW, and structurally invisible** — no battery feature exists in its vector; training packs are (600, 600); no trained episode ever had a pack death | TRAINED AS A LESSON on e2 (the (65,150)/(150,65) pairs are in `E2_DRAWS`; deaths there are the training signal) — but on a single-site, all-fresh, 250/250, fault-free map |
| two-agent confirmation (c2 rule) | changed acceptance law at the c2 tier (affects WHEN the mission ends, not the seam's inputs) | same |

## What that predicts, and what the grid measured

- For `ppo`, the only axis that flipped between the three twins —
  pack capacity — is precisely the one its observation can never
  carry. Prediction (written from the axis map before scoring): its
  DECISION is invariant across twins; its OUTCOME flips. Measured:
  **30/30 identical picks (near hand), 10/10 / 0/10 / 10/10 outcomes**
  across parent / `la` / `lb`. The pick column of T3 shows the
  invariance cell-by-cell; the death ledgers show the flip.
- For `ppo_bc`, the capacity lesson is trained but the map, comms,
  staleness, second site and asymmetry are not. Measured: correct
  pick on 10/10 seeds on BOTH twins (flip follows the 65 Wh pack),
  with a 4/6 split on the parent where capacity is uninformative —
  the battery lesson transfers; the speed lesson does not uniformly.
- For the law arms, nothing is "learned": `rule_based`/`inline` pay
  with the mission on `lb` (fresh-first tasks the 65 Wh far hand),
  `feas` closes all three because its gate (85.0, certified on e2's
  geometry) is 20.9 Wh above the `lb` beacon level.

## What did NOT generalize (also measured, so the story is two-sided)

Blind PPO's transferred rule (task the hand nearest the SITE) is not
some brittle artifact: it is the same rule that made it 10/10 at 200 s
on the parent where the law takes 290 s. The entry's conclusion is
not "PPO failed" — it is that **a policy can generalize its decision
with perfect fidelity and still fail the mission, exactly when the
condition that changed is not in its observation** — and that a
channel added at training (battery) buys the flip on maps that were
never in training.
