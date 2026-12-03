# Final robustness roll-up — entry 44 (class submission, 2026-12-07)

Every number below is RE-DERIVED at write time from committed run
dirs (paths inline). `n/m` = successes over rows; arms: rule_based =
shipped nearest-fix law, feas = hand-set battery-feasibility rule
(bill 85 Wh frozen), ppo / ppo_bc = MaskablePPO checkpoints
(seeds 0–9, FIXED — nothing retrained); completion = sim seconds to
the c2 goal latch; Wh = energy_wh_total (whole fleet).

## e44_g1: 44 rows, gates_all_ok = True, run1≡run2 digests: True
## e44_g2: 16 rows, gates_all_ok = True, run1≡run2 digests: True

### F1 COMMS DISRUPTION + INFORMATION STALENESS — the battery-aware arms
The never-run cells: stage c's battery-visible twin ra_c
(uplink_cut [c2,uav] 0–75 s; rover_a hello_s 40 → its fix is ~35 s
OLD at first tasking) and g4b (battery-VISIBLE low pack 140 Wh). The
blind-twin rows ride out/e40_g1_run1 / e40_g2_run1 (committed:
c: rule 140 s / ppo 120 s; g4 low pack: rule 80 s / ppo 60 s);
THIS grid is the matched fill, the
same checkpoints, the same seeds. Source: out/e44_g1_run1/

| stage | rule_based | feas | ppo (10 seeds) | ppo_bc (10 seeds) |
|---|---|---|---|---|
| ra_c | 1/1 · 140 s · 16.7 Wh | 1/1 · 140 s · 16.7 Wh | 10/10 · 120 s · 96.5 Wh | 10/10 · 120–230 s · 72.6 Wh |
| g4b | 1/1 · 80 s · 19.9 Wh | 1/1 · 80 s · 19.9 Wh | 10/10 · 60 s · 99.6 Wh | 10/10 · 60 s · 99.7 Wh |

ra_c per-seed ppo_bc completions: 0:120 1:120 2:140 3:140 4:120 5:140 6:230 7:120 8:120 9:230 — 10/10 SUCCEED; 5/10 pay the delay vs the blind family's 120 s:
seeds 2/3/5 land on 140 s (+20, riding the rule arm's OWN digest
31adf457), seeds 6/9 land on 230 s (+110). The other 5 close at
120 s — three on the blind digest, seeds 7/8 on their own 120 s
digest 59c449a0 (different sends, same clock). After the cut lifts (the
ORDER can only reach the UAV at t=76) the battery-conditioned nets
vary WHICH rover gets the survey task at the one mixed-freshness
consult (stale rover_a fix at the survey site vs fresh rover_b fix
at the shovel spot); the law-pinned arms and blind PPO make the
same choice on every seed here. Ledger evidence per seed:
out/e44_g1_run1/runs/rl_coord_ra_c/ppo_bc_{0,6,9}/decisions.jsonl.

### Confirm-dwell sensitivity (class Task 3 — disclosure, NOT a benchmark)
rl_coord_e2_l20/_l60: ONE knob from e2 (confirm.lock_secs 40→20/60),
baseline pair (150,150). Lock-40 comparison rows are the COMMITTED
e40_g3 cells at (150,150). Source: out/e44_g2_run1/ + e40_g3 row list.

| arm | lock 20 s | lock 40 s (committed) | lock 60 s |
|---|---|---|---|
| rule_based | 180 s · 99.4 Wh | 200 s · 99.4 Wh | 220 s · 99.4 Wh |
| feas | 180 s · 99.4 Wh | 200 s · 99.4 Wh | 220 s · 99.4 Wh |
| ppo:0 | 180 s · 99.4 Wh | 200 s · 99.4 Wh | 220 s · 99.4 Wh |
| ppo:1 | 180 s · 99.4 Wh | 200 s · 99.4 Wh | 220 s · 99.4 Wh |
| ppo:2 | 180 s · 99.4 Wh | 200 s · 99.4 Wh | 220 s · 99.4 Wh |
| ppo_bc:0 | 180 s · 99.4 Wh | 200 s · 99.4 Wh | 220 s · 99.4 Wh |
| ppo_bc:1 | 180 s · 99.4 Wh | 200 s · 99.4 Wh | 220 s · 99.4 Wh |
| ppo_bc:2 | 180 s · 99.4 Wh | 200 s · 99.4 Wh | 220 s · 99.4 Wh |

READ: the dwell moves the goal clock ±20 s for EVERY arm identically;
completions, energies, holds and rejects show the choice NEVER moved
(holds 0, rejects 0 in all probe rows; the (150,150) cell is
both-feasible so the pick is forced). Whether the dwell MATTERS is
a stage-structure question: s2_confirm40 (wreck) shows the 40 s law
becoming load-bearing only when a world edit must first reopen the
line of sight. On every rl_coord benchmark 40 s is DECLARED, and
these probe rows say the policy conclusions are dwell-invariant.

### F3 WORK-ENERGY / TRAVEL-COST generalization (committed, entry 40)
Held-out one-factor stages; the checkpoints NEVER trained on any
e2v stage (never_trained_on_e2v: True). ppo_bc trap-clean seeds (of 10), per stage, from H3:

| stage (one factor) | certified cliff shift | ppo_bc trap-clean | verdict |
|---|---|---|---|
| e60 | 80→60 Wh push: cliff 85.5→65.5 (exactly the declared Δ) | 10/10 | RELATIONAL (>=8/10 trap-clean) |
| e100 | 80→100 Wh push: cliff 85.5→105.5 (exactly the declared Δ) | 0/10 | MEMORIZED (>=5/10 fail a trap) |
| d180 | drive 250→180 m: cliff ~85.5→83.5 | 10/10 | RELATIONAL (>=8/10 trap-clean) |
| d300 | drive 250→300 m: cliff ~85.5→86.5 | 8/10 | RELATIONAL (>=8/10 trap-clean) |

H4 frozen-bill heuristic (feas, bill 85.0 UNTOUCHED): the frozen-bill heuristic PAYS on e2 and FAILS on e2v in the pre-declared DIRECTION (e60: holds at payable values; e100: tasks and DIES) — measured fact, NO p-value, the bill was NOT re-fit (H4 freeze)
| d180: wrong cells 0 | clean |
| d300: wrong cells 1 | 86_130: M tasked and DIED |
| e100: wrong cells 3 | 95_150: M tasked and DIED; 95_135: M tasked and DIED; 85_90: M tasked and DIED |
| e60: wrong cells 2 | 75_40: M held while work was payable; 40_75: M held while work was payable |

### F2 battery crossover read at held-out pairs (H2, n=10)
VERDICT LEARNED-at-n=10: ppo_bc gets the correct hand on 4/4
crossover pairs at ALL 10 seeds; blind ppo 2/4 at every seed
(constant pick survives by luck of the pair); feas agrees with the
truth 4–5/6 — it READS battery but its bill is FROZEN (H4).
bc refuse-gap (both-low (60,70) pair: should HOLD): 0/10 bc seeds hold.

### Training-vs-evaluation conditions (what was and was not seen)
train stages touched by ALL 20 checkpoint families: train_stages across ALL 20 checkpoints touch: ['rl_coord_a', 'rl_coord_b', 'rl_coord_c', 'rl_coord_e2']. Evaluation adds held-out
h1/h2 (capability/spatial), g1–g5 (availability/reach/cut/low-pack/
polarity), e1/e2 (packs/pair-draws) and the four e2v one-factor
stages — thirteen families, STILL not a distribution (the
honesty_ceilings row travels with every verdict).

### Entry-42 LLM extension (exploratory, n=1 per arm — no superiority claim)
Rule/PPO arms close C2 at 290 s (digest cf50e659…, byte-equal the
pinned base); all-LLM and hybrid close at 250 s (digest f0ec22ae).
ONE recorded model call changed the tasking hand on stated
confidence 0.85 (hybrid arbitration row ppo rover_a -> llm rover_b,
reason: fresher fix 2.0 s vs 22.0 s). Three independent llama-server
processes ran real inference (bench p50 140/295/445 ms for 1/2/3 on
one RTX 5090); the rover-side endpoints were armed but this map
never asked them a non-forced question. Full rows:
deliverables/entry42_compare/, deliverables/entry42_report.md.

HONESTY CEILINGS carried from entry 40 (verbatim): thirteen stage families + the e2v four: STILL not a distribution — the ceiling prints with every verdict | paired deterministic evals: intervals are OVER seeds; the e2v trap verdicts are 10-point binomials with CIs printed | H1/H2 p-values are EXACT and FEW (two, pre-declared); no third claim borrows them | figures and the EYEBALL PASS remain OWED until tools/rl_e40_figures.py + rl_e40_figcheck.py run and a human signs — this tool measures VALUES, never pixels
