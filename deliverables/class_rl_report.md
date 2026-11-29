# PPO for hierarchical task coordination under fixed information laws
### class RL report — entry 34 (repo: direction-2-agent-sim)

## 1. Question
Can PPO — using ONLY the information the simulated UAV is allowed
to have and the SAME action authority as every other policy — learn
task-coordination decisions more reliably (and sometimes faster)
than rule-based, hand-set, random-legal, Q-learning and SARSA
baselines, especially for the delayed consequences of hold-vs-
divert decisions? PPO's advantage is the hypothesis, not a
premise; the evaluation can (and does) reject parts of it.

## 2. Environment (not a wrapper — the simulator itself, paused)
One episode = one full 300 s mission of the real simulator. The
sim runs on a worker thread and BLOCKS at every policy consult
(queue rendezvous); reset/step hand the next legal action across.
The anti-wrapper proof is pinned (tests + PPO_TRAIN_CHECK): replay-
ing a scripted action sequence through the env yields a six-ledger
digest BYTE-IDENTICAL to the synchronous run, consult times match
one-for-one (including the two consults sharing t=12.0 on stage b),
and the sum of step rewards equals the independently re-derived
ledger return to 1e-6.
* **terminated**: goal latch (success +10) or mission clock
  (fail −10) — exactly one terminal transition per episode,
  including NEVER missions (end_t = 300.0 is a REAL terminal,
  pin-covered); **truncated NEVER** (intrinsic horizon only).
* **Observation** = the field-exact §12.9.3 lawful set (t, site,
  beliefs, dispatched, ineligible, candidates with grade/fix_age/
  distances/cap/banned/already_tasked). Rover ARMEDNESS, battery
  internals, energy and future comms events are ABSENT BY
  CONSTRUCTION; a hidden key added to the obs changes zero numbers
  in the vector (invariance pin). No information law was changed
  to help PPO.
* **Actions**: 1 + CAND_SLOTS(2); index 0 = wait, 1+i = survey-
  order candidate. The mask is enforced at SAMPLING (SB3
  action_masks) and at EXECUTION (Policy.choose raises). The hold
  loop cannot farm reward: all-wait FAILS at the clock and scores
  strictly worse (−16.1 vs +8.1 on b, pinned).
* **Reward** (ONE law shared by qlearn/SARSA/PPO — pinned equal
  constants): −0.02/s time, −0.02/Wh energy, −0.05 per non-HELLO
  send over the interval the action opened (documented partition:
  env intervals own [t_i, t_{i+1}); rows at/below the first consult
  are excluded by the TIME predicate; the terminal interval owns
  the end tick), plus the +10/−10 terminal. Undiscounted return ≈
  the mission metric, so reward normalization is OFF
  (VecNormalize norm_reward=False); obs normalization ON with
  running stats exported to a JSON sidecar and re-applied as plain
  arithmetic at eval — keeping the trained arm DETERMINISM-gate
  replayable (byte-identical).

## 3. Why MaskablePPO (justified)
The legal action set is candidate-indexed and DYNAMIC (the b stage
shrinks it after a ban). MaskablePPO's action_masks layer enforces
it at sampling; plain PPO would need rejection sampling that
changes the policy's effective distribution. Observation/reward
semantics are untouched — the wrapper is only an interface.

## 4. Training (CPU-only; measured wall 1343–1677 s/run: the
primaries ran 3-at-once (1613–1677 s ≈ 27–28 min); near-solo runs
hit 1343 s (≈22 min); at the measured uncontended ≈5.6 dec/s the
6144-decision budget alone is ≈18 min — the budget was chosen to
keep a SOLO run inside the class's 5–20-min window; concurrency
cost is reported, not hidden)
SB3 2.9.2 MaskablePPO, MLP[64,64] tanh; n_steps 256, batch 64,
4 epochs, clip 0.2, ent_coef 0, lr 3e-4, **γ = 1.0** (the metric is
undiscounted — same honesty law as entries 31/32), **λ = 0.95**,
seed = k, torch 1 thread, CUDA hidden (CPU-only entry; Strata owns
the GPU). Budget 6144 decisions (24 rollouts of 256): reduced from
the pre-declared 12288 by measured wall-clock arithmetic ONLY
(≈5.6 dec/s uncontended → 12288 would exceed the class's 5–20 min
window), decided BEFORE any primary run. 3 seeds; ablations
ppo_g99 (γ0.99) and ppo_l100 (λ1.00) move ONE knob each;
ppo_init is the zero-episode random-MLP control.
Measured (committed .diagnostics.csv/.episodes.csv):
| seed | wall_s | episodes | ep_rew first→final | approx KL first→final (max) | clip frac | entropy_loss | value loss | explained var |
|---|---|---|---|---|---|---|---|---|
| 0 | 1677 | 1957 | 7.11→8.74 | 4.2e-4→2.2e-3 (6.7e-3) | 0→0.011 | −1.01→−0.30 | 45.3→1.87 | −33.6 |
| 1 | 1613 | 1895 | 7.22→8.73 | 3.3e-4→4.2e-4 (7.8e-3) | 0→0.002 | −0.98→−0.30 | 45.9→0.30 | −8.1 |
| 2 | 1639 | 1932 | 6.91→8.69 | 4.1e-4→1.1e-3 (5.0e-3) | 0→0.003 | −0.99→−0.33 | 42.5→2.56 | −2.4 |
Reading honestly: KL never exceeded 7.8e-3 (healthy band) and
entropy_loss rises from ≈−ln 3 (uniform over 3 slots) toward −0.30 —
the policy SHARPENS decisively; value loss falls 45→~1. Training
SUCCESS is SATURATED at 1.00 from the first 50 episodes — even the
random init closes a/b/c — so what learning buys on train stages
is TIME (ep_rew 7.1→8.7), not feasibility. Explained variance
ends NEGATIVE on all seeds: train-stage returns are nearly
deterministic (Var(return) ≈ 0), making the ratio numerically
unstable — the value-loss residual (~0.1–1.5 late) is the honest
value-quality signal there. This instability is reported, not
hidden, and is one reason the γ/λ ablations exist.

## 5. Evaluation grid (same five check.py gates on every row)
Arms: inline, rule_based, hand-set weights, random×3, qlearn×3,
SARSA×3, ppo_init, ppo×3, ppo_g99×2, ppo_l100×2 — 20 arms × 5
stages (a/b/c train; h1/h2 HELD-OUT) × 2 identical runs
(digest-identity re-verification).
completion_s per arm (a/b/c/h1/h2; 100 rows/run, 200/200 gates OK,
100/100 digests identical across eval1+eval2):

| arm | a | b | c | h1 | h2 | succ | stage-sum |
|---|---|---|---|---|---|---|---|
| rule_based (=inline) | 80 | 80 | 140 | 80 | 80 | 5/5 | 460 |
| weights (hand-set) | 60 | **270** | 120 | 60 | 60 | 5/5 | 570 |
| random:0/1/2 | 80/80/60 | 60/60/80 | 140/140/120 | 170/60/60 | 80/80/60 | 5/5 | 530/420/380 |
| qlearn rl:0/1/2 | NEVER×… | 260 | NEVER | NEVER | NEVER | 1/5 | 260 |
|  | NEVER NEVER NEVER NEVER NEVER | | | | | 0/5 | 0 |
|  | 60 | 60 | 120 | 60 | 60 | 5/5 | 360 |
| rl_sarsa:0/1/2 | 60/60/80 | 270/270/80 | 120/120/230 | 60/60/80 | 60/60/80 | 5/5 | 570/570/550 |
| **ppo_init (0 learning)** | 190 | 80 | 140 | 80 | 190 | 5/5 | 680 (+269 holds) |
| **ppo:0/1/2** | 60 | 60 | 120 | 60 | 60 | 5/5 ×3 | 360 ×3 |
| **ppo_g99:0/1** | 60 | 60 | 120 | 60 | 60 | 5/5 ×2 | 360 ×2 |
| **ppo_l100:0/1** | 60 | 60 | 120 | 60 | 60 | 5/5 ×2 | 360 ×2 |

Headlines (all in the committed grid):
* all SEVEN PPO-family runs (3 seeds + 2 γ/λ ablations) are
  DIGEST-IDENTICAL per stage — zero eval variance across the whole
  family. At a/h1/h2 the digest EQUALS the hand-set parallel arm's
  (46f73f83c395 / a797ec383472 — the MLP re-learned the parallel
  law); at b it is its OWN 60 s digest (fe470b6a1873, shared only
  with random:0's one lucky draw), at c its own 120 s.
* paired deltas vs rule_based: **[−20, −20, −20, −20, −20] — faster
  at EVERY stage including both held-outs** (stage sums 360 vs 460).
* vs the hand-set heuristic: identical everywhere EXCEPT stage b,
  where the human-written parallel law falls into the 270 s trap
  and PPO closes at 60: the PPO row tasks the FARTHER rover_b
  (armed, visible via site_dist_m) at t=12.0 with NO reject round
  trip — the exact decision entry 33's audit proved the observation
  already covers, and where the linear class's margin was 0.09 units.
* vs ppo_init (same representation, learn() NEVER): learning buys
  −320 s stage-sum and 269→0 hold rows; the untrained MLP is still
  5/5 — reliability of success was NEVER the MLP's gift; TIME was.
* vs random null: PPO 360 beats all three draws (380–530) AND
  carries no luck (digest-stable); the random null proves 60 s at b
  is REACHABLE by one draw — PPO's claim is it does it EVERY time.
* honesty costs: energy mean 82.4 Wh (PPO) vs 36.4 (rule) — the
  faster missions PUSH the buried crash chain (world_edits 1 at c)
  the rule skips; select_ms 0.40–0.56 vs 0.004 (linear) — the MLP
  costs ~100× inference, reported not hidden; comms sends ≈434 for
  every arm (HELLO duty cycle constant).

## 6. Delayed credit — the ablation the design pre-declared
Stage b: HOLD at the post-ban fork closes at ~60 s; DIVERT (the
already_tasked near hand) closes at 270 s — the consequence lands
~150 s after the decision. γ=1 vs γ=0.99 and λ=0.95 vs λ=1.00
probe whether the credit HORIZON (not capacity) is what separates
PPO from the linear class on this fork.
RESULT (pre-declared, honest NULL): **the knobs moved NOTHING** —
γ0.99 and λ1.00 runs are digest-identical to the γ1/λ0.95 runs on
every stage (stage sums 360, 5/5). The env's episodes are only
2.5–3.7 decisions long (committed ep_len_mean): the "150 s late"
consequence lands INSIDE the same short episode, so even γ=0.99
reaches it. The linear class's failure was therefore NOT a horizon
problem — it was VALUE RESOLUTION: the 8-parameter θ's score margin
at the fork was 0.09 units; the MLP with the SAME features and the
SAME mask resolves that margin, and the 270 s trap disappears.
Reported as designed: an ablation that fails to separate is a
finding, not a failed finding.

## 7. Diagnostics figures + demo video
figures/ (viz/ppo_charts.py, committed-data-only): training reward
& success vs timesteps; six-panel PPO diagnostics; eval completion
grid with NEVER drawn as hatched stubs; stage-b hold-vs-completion;
ablation panels; energy+comms resource panels.
ppo_b_hold_divert.mp4 (tools/ppo_demo.py): side-by-side rule vs PPO
at stage b, 601 frames from positions.jsonl/decisions.jsonl with
task/hold events marked and the goal latch printed; every frame
labeled "REPLAY of SIMULATOR LEDGERS — abstract sensors, not
physical robots".

## 8. Limitations (no dramatizing)
n=3 seeds/family (n=2 for ablations); five stage families only;
γ=1 PPO shares the stall-amplification risk the linear learners had
(monitored by the committed diagnostics; no run diverged — no hold
stall anywhere: PPO family hold_rows = 0 across all 100 eval rows);
the 6144-decision budget is small — a budget sweep is owed before
any scaling claim; the b-trap is CLOSED behaviorally (270→60 on
every trained seed) but the WIN is time-only — energy and inference
cost are WORSE than the rule arm, and held-out generalization was
tested on these five stages only; the qlearn family's diverged
seeds (1/5, 0/5) remain in the grid as committed evidence — PPO's
comparison stands next to them, not over an edited baseline.

## 9. Reproduce
$ .venv-rl/bin/python3 tools/rl_ppo.py --self-check          # PPO_TRAIN_CHECK_OK (11 -> 16, entry 35)
$ .venv-rl/bin/python3 tools/rl_ppo.py --seed K [--algo ppo_g99|ppo_l100|ppo_init|ppo_ra|ppo_ev]
$ .venv-rl/bin/python3 tools/rl_experiment.py --arms …(§5) --seeds 0,1,2
# HOW THE TRAINED MODELS LOAD: the ppo:0/1/2 arms name the committed
# checkpoints tools/checkpoints/ppo_v1_s{0,1,2}.zip + .stats.json
# sidecars (norm stats as plain JSON arithmetic + identity/hyper-
# parameters); src/policy.py loads them and REFUSES loudly, BEFORE
# any torch import, if the zip or sidecar is missing or mismatched
# (pinned). Running that one command IS the loading instruction.
$ .venv-rl/bin/python3 viz/ppo_charts.py --eval out/<dir>
$ .venv-rl/bin/python3 tools/ppo_demo.py --eval out/<dir>
# entry 35 (appendix §10):
# (entry-38 audit CORRECTION: these two replay the ppo arms, so they
# need the BARE VENV — bare python REFUSES with ImportError; the
# tools' own docstrings always said so; the printed lines were wrong)
$ .venv-rl/bin/python3 tools/rl_energy_audit.py              # RL_ENERGY_AUDIT_OK (5)
$ .venv-rl/bin/python3 tools/rl_budget_sweep.py [--budgets 80,60,40]   # RL_BUDGET_SWEEP_OK (3; 4 since entry 36)
$ .venv-rl/bin/python3 tools/rl_e35_figures.py               # E35_FIGURES_OK (6)
# entry 36 (appendix §11):
$ python3 -I -m pytest tests/test_rl_e1.py                   # the e1 stage CERTIFICATION (6)
$ .venv-rl/bin/python3 tools/rl_experiment.py --scenarios rl_coord_e1 --arms inline,rule_based,weights,random:0,random:1,random:2,ppo:0,ppo:1,ppo:2,ppo_ra:0,ppo_ra:1,ppo_ra:2,ppo_ev:0,ppo_ev:1,ppo_ev:2,ppo_init:0 --out out/e36_grid4_runK
$ .venv-rl/bin/python3 tools/rl_budget_sweep.py --stages rl_coord_e1 --agent rover_a --budgets 150,120,100,90,86,84,82,80,78,75,70,60,40 --arms rule_based,weights,random:0,ppo:0,ppo_ra:0,ppo_ev:0,ppo_init:0
$ .venv-rl/bin/python3 tools/rl_e36_report.py --grid out/e36_grid4_run1 --sweeps <run1> <run2>   # E36_REPORT_OK (4)
$ .venv-rl/bin/python3 tools/rl_e36_figures.py --grid out/e36_grid4_run1 --sweeps <run1> <run2> --pack 84 --pack-ok 90   # E36_FIGURES_OK (5)
$ .venv-rl/bin/python3 tools/rl_e36_figcheck.py              # E36_FIGCHECK_OK (51) — audits ALL 11 figures
# entry 37 (appendix §12):
$ python3 -I -m pytest tests/test_rl_e2.py tests/test_rl_experiment.py  # e2/e2h CERTIFICATION + mirror/hand-set/guard law
$ .venv-rl/bin/python3 tools/rl_ppo.py --self-check          # PPO_TRAIN_CHECK_OK (16 -> 20, entry 37)
$ .venv-rl/bin/python3 -u tools/rl_ppo.py --seed K --algo ppo_bc   # (and --algo ppo_bh): 3 seeds each
$ bash tools/run_grids_e37.sh                                # GRIDS A/B/C each run TWICE; dirs -> out/e37_grid_dirs.txt
$ .venv-rl/bin/python3 tools/rl_e37_report.py --gridA <A1> <A2> --gridB <B1> <B2> --gridC <C1> <C2>  # E37_REPORT_OK (7)
$ bash tools/run_figs_e37.sh                                 # E37_FIGURES_OK (7) + E37_FIGCHECK_OK (47)
Full law/gate inventory: RUN.md STAGE-C block.

## 10. ENTRY 35 APPENDIX — audit, generalization, resource-awareness
(pre-declared BEFORE the runs — DESIGN §12.9.13; everything here is
the measured answer, including the parts that came back NULL)

### 10.1 Is §5's −20 s real work? (the energy audit)
`tools/rl_energy_audit.py` re-ran ALL 100 §5 rows BYTE-IDENTICAL,
then decomposed the ledgers. EVERY successful arm latched exactly
ONE confirmed site by the SAME authority (c2) — the mandatory
objective is IDENTICAL across arms, so completion_s is comparable
and the −20 s is real work, not a different definition of done.
The 82.4-vs-36.4 Wh invoice splits at the goal latch: at stage a,
Δtotal = +79.7 Wh = −1.7 Wh BEFORE the latch (PPO reaches the goal
SLIGHTLY CHEAPER than the rule) + **+81.4 Wh AFTER it** — optional
push work the mission clock bills but the completion does not
(rover_b 84.2 vs 4.7 Wh post-latch). At stage b PPO is BOTH faster
AND −89.0 Wh (the rule is the one pushing there). Energy-per-
successful-mission is apples-to-apples ONLY once optional post-
latch work is separated — so §5's "honesty costs" bullet is now
quantified: the PPO energy cost is bought BY MORE COMPLETED
OPTIONAL WORK at stages a/c/h1/h2/g*, never at the objective.

### 10.2 Does the result generalize? (GRID-1: 5 NEW stages × 13
arms × 2 runs; 130 rows × 2, every row five gates OK, digests
identical across the pair; a–h2 re-measured for continuity)
| new stage | factor (one recorded change, SCENARIOS.md) | rule | ppo×3 | verdict |
|---|---|---|---|---|
| g1 | rover_b late HELLO (availability) | 60 | 60/60/60 | tie |
| g2 | crash_y moved (distance × reachability) | **NEVER** | 200/200/200 | **PPO transfers the deliverable-chain choice the rule misses** (the rule's parking leaves the confirm out of every radio; every PPO seed closes) |
| g3 | uplink cut 100–170 + late rover_a (comms timing) | 140 | 120/120/120 | −20 transfers |
| g4 | rover_b budget 140 Wh (energy) | 80 | 60/60/60 | −20 transfers; the budget never bites (see 10.4) |
| g5 | wait-vs-divert POLARITY INVERTED vs stage b | 80 | 60/60/**270** | the b-trained HOLD habit pays the inverted price at seed 0 — the policy's b lesson does NOT come with polarity metadata |
ppo_init (never-learned MLP) is 5/5-successful but slow on ALL ten
stages (e.g. 250 at g3) — the class alone is not the explanation;
random still wins individual stages (b: 60). So: PPO's TIME win
GENERALIZES to 4 of 5 new factors and its failure mode generalizes
too (the g5 inversion) — an honest, two-sided transfer.

### 10.3 Can it be made resource-aware? (two conditions, ONE
variable each, vs the committed ppo_v1 family)
* **ppo_ra — PRICING energy** (reward −0.02 → −0.05/Wh, nothing
  else moved; trained a/b/c like §4): identical digests on 7 of 10
  stages; the only OUTCOME-level difference is g5 — {60,60,60} at
  60 s / 16.8 Wh for all three seeds vs ppo's {60,60,270}: pricing
  energy moved the wait-vs-divert fork 3/3 vs 2/3. **AT n=3 THAT
  IS SUGGESTIVE, NOT ESTABLISHED.** No abandonment anywhere
  (15/15 successes; the pre-declared sizing keeps success first
  by 6+ reward units); training energy falls (last-10 episodes
  49.6–74.4 Wh vs ~101 early).
* **ppo_ev — SEEING energy** (hello-beacon battery channel, the
  minimum LAWFUL resource observation — real extra beacon bytes;
  half-knob states REFUSE in both directions; trained on ra_*
  mirrors, reward VERBATIM): **NEGATIVE in its strongest form** —
  all 18 stage×seed pairs DIGEST-IDENTICAL to the blind ppo nets.
  The battery level was delivered and legal, and changed BEHAVIOR
  ZERO TIMES, because no consult on these stages requires it.
  Seeing energy ≠ using energy; in this family the PRICING moved
  behavior, the SEEING did not.

### 10.4 Does the energy budget select better policies? (budget
sweep: battery is the ONLY field mutated; 55 + 33 rows, all gates
OK) budgets {600…100}: ZERO deaths, success 1.0 everywhere (the
push bill 86.6 Wh never crosses the floor); {80,60,40}: rover_b
SHUTS DOWN mid-push at ≤80 for every push-basin arm — and the
mission STILL CLOSES at 60 s with success 1.0: the death lands on
OPTIONAL post-latch work. The success-vs-budget axis is FLAT here;
a benchmark like this can rank policies by OPTIONAL WORK BOUGHT,
not by resource reliability.

### 10.5 Which conclusions generalize beyond the original five
stages (the brief's closing question)?
GENERALIZES (measured on new factors): (i) the digest-stability and
−20 s time win on stages where the rule has a cost to pay (g3, g4,
g2-close); (ii) g2's qualitative win — rule NEVER vs every PPO
seed — the strongest transfer in the entry; (iii) ppo_init/random
controls keep their roles (representation ≠ competence; null hands
still win single stages); (iv) the audit's mandatory/optional
decomposition holds at every stage it covers.
DOES NOT generalize / unresolved: (i) polarity of the hold-vs-
divert lesson (g5 — ppo seed 0 pays 270 s); (ii) ppo_ra's g5 fix
(n=3, suggestive only); (iii) ANY energy-efficiency claim from
this benchmark family — its Wh axis bills mostly optional work,
and ppo_ev shows the cheap fix (broadcast battery) does nothing;
(iv) resource-budget selection pressure (flat success-vs-budget);
(v) the original five stages remain a five-point benchmark — five
new stages is TEN, not a distribution.

### 10.6 Figures (all from committed rows; palette validated)
e35_time_vs_energy, e35_generalization, e35_budget_success,
e35_per_agent_energy (per-agent Wh SPLIT AT THE GOAL LATCH — the
audit made visual), e35_comms (messages AND bytes — the battery
beacon costs ~+12% bytes), e35_g5_timeline (rule 80 / ppo:0 hold
270 / ppo_ra:0 divert 60). See figures/e35_*.png.

## 11. ENTRY 36 APPENDIX — the figures REVIEWED, and the first
MANDATORY-LEG energy crossover (pre-declared DESIGN §12.9.14;
measured answer §12.9.14b — the corrections the design went through
are part of it, not footnotes)

### 11.1 Were the figures correct? (audited geometrically — no eyes)
`tools/rl_e36_figcheck.py` REBUILDS all eleven figures (six §10 +
five new) from their committed inputs and MEASURES the render: text
collisions, off-figure text, legend/marker/color distinctness, unit
labels, and honesty invariants DERIVED FROM THE DATA (the NEVER set,
SHUTDOWN marker counts, pre/post-latch segments recomputed from the
committed rows — never hand-counted). It caught 16 real defects in
the §10 figures (colliding NEVER labels, death markers stacked at
identical points, annotations crossing panels, timeline labels and
xlabel off-figure, crowded ticks) and 5 more on the new set (legend
landing on xlabels ×2, NEVER labels colliding, row-label gutter,
tick crowding) — all fixed PRESENTATION-ONLY, ZERO committed values
touched. It also caught ONE BUG IN THE AUDITOR ITSELF (it demanded
the no-saving text in a subtitle; the figure carries it in a panel
title — the audit followed the figure). E36_FIGCHECK_OK (51 items),
exit-gated. HONEST LIMIT: this session has no image encoder — the
audit is GEOMETRIC; the author's eyeball pass remains OWED.

### 11.2 Does energy EVER gate the mandatory outcome? YES — now measured
Stage `rl_coord_e1`: a wreck slab over the ONLY site blocks the
UAV's eye; the ONLY way to open it is an ARMED push — `push_debris
{secs:40, wh:80, lane_r_m:12}` — so the mandatory leg's bill is the
push itself: ~85 Wh (80 push + 3.33 drive + idle/tx). TWO lawful
hands sit EXACTLY 250 m from the site (the cost of a choice is the
rover's PACK, not the map); rover_a's `battery_wh` is the ONE knob;
hello_battery is ON, so the pack is LAWFULLY visible. The
certification history is honest and LOUD (DESIGN §12.9.14): a
lane-less survey is UNARMED (rejects), an unoccluded site closes on
the UAV's OWN eye, and the loader's shoveled-plane law REFUSED the
spawn — it runs against the REAL terrain map even for empty-world
scenarios (rover_b relocated, still 250.0 m). tests/test_rl_e1.py:
6/6. MEASURED (GRID-4 16 arms × 2 runs + SWEEP 13 packs × 7 arms ×
2 runs, ALL FIVE GATES OK EVERY ROW, PAIRS DIGEST-IDENTICAL, NEW
gate item "REMAINING BATTERY IS LEDGER ARITHMETIC"):
* the rule/weights arms pick rover_a at EVERY pack and NEVER at
  ≤ 84 — the cliff 86 ok / 85 fail is in THREE LEDGERS AT ONCE
  (goal None, world_edits 0 — the slab STAYS, SHUTDOWN rover_a
  mid-push whose row CARRIES the pack capacity); at 86 the pack
  drains to 0.00 EXACTLY at the goal tick. The death IS the
  objective — the entry-35 finding (budget only ever billed
  OPTIONAL work) is REVERSED on a stage built for it.
* the doomed run spends FEWER Wh than the succeeding one (94.17 vs
  96.82) — pinned by test and figure, so a low-Wh failure can
  NEVER be misread as efficiency.
* THE STRONGEST NULL: random:0 AND ALL FOUR PPO families pick
  rover_b at EVERY pack 150→40, DIGEST-IDENTICAL per pack across
  families INCLUDING the untrained ppo_init — survival by CONSTANT,
  not by awareness; and ppo_ev (battery-VISIBLE on a MANDATORY
  decision) is digest-identical to blind ppo at every pack:
  ev_choice_tracks_pack == FALSE. PRICING energy moved a fork once
  (§10.3, n=3 suggestive); SEEING it moves this fork ZERO times.
* the decision protocol (§12.9.14) answered IN ORDER: (a) crossover
  EXISTS; (b) NO existing policy conditions on the pack; (c) →
  documented limitation + a PRE-DECLARED pack-augmented training
  proposal (§12.9.14b) — NOT run this entry, no tuning.
VERDICT UPDATE for §10.5: beyond the original five stages the
instrument now measures a MANDATORY resource cliff; NOTHING here
supports a superiority claim — the surviving arms survive by a
constant pick the untrained checkpoint also makes. What generalizes
further: pack-blindness of every existing policy at the cliff
(n=2 families die, n=6 survive — ALL constant).

### 11.3 Figures (see figures/e36_*.png)
e36_success_vs_budget (MEASURED bracket spans printed per family,
never smoothed), e36_completion_vs_budget (NEVER = hatched LABELED
stubs), e36_mandatory_energy (pre-latch Wh + REMAINING pack; dead
rows hatched in BOTH panels; the 0.00-survivor annotated),
e36_comms_vs_budget (sends AND bytes), e36_failure_timeline (the
rule arm at packs 84 vs 90: task 12 s → work_start 113 s →
SHUTDOWN 152.3 s carrying the pack; star = the world edit on the
ok row only — the mechanism in ledger events).

## 12. ENTRY 37 APPENDIX — DOES PPO LEARN RESOURCE-AWARE
## SELECTION? THE ANSWER IS YES, AND IT TIES THE RULE THAT
## READS THE NUMBER (pre-declared BEFORE the runs — DESIGN
§12.9.15; the measured answer INCLUDING its negative half)

### 12.1 The question, made answerable
Entry 36 proved every existing policy is PACK-BLIND at e1's
mandatory cliff, and pre-declared the one move that could convert
that into capability: train where the battery DECIDES. Stage e2 is
e1's CERTIFIED mechanism with rover_b's nominal pack at 150 Wh, so
which hand is pack-risky FLIPS with the battery PAIR (a constant is
right on exactly HALF the pairs); e2h is the ONE-knob mirror
(`hello_battery: false`). ppo_bc trains ON e2 with the pair drawn
per episode from a declared 12-pair list; ppo_bh trains on e2h with
the SAME draws — the two families are ONE observation key apart on
the same stage mechanism, class, reward and 6144-decision budget.
SIX pairs are HELD-OUT (four crossovers with unseen values, the
both-sufficient (150,150), the both-insufficient (60,70)) and NEVER
drawn. Controls: the hand-set constants fixed_a/fixed_b, the
feasibility heuristic feas (reads the lawfully visible pack against
the single-source 85.0 Wh bill — "does PPO beat a straightforward
rule that reads the number?" gets its own arm), and EVERY entry-
34/35/36 family re-evaluated.

### 12.2 Measured — the decision protocol, in order
(A) LEARNED: on the four held-out crossover pairs, the first task
names the hand whose stated pack clears the bill — feas 4/4, and
ppo_bc 4/4 AT EVERY SEED; the mirrored-exchange counterfactual
(55/135↔135/55, 72/110↔110/72) flips the choice 2/2 for feas and
for every ppo_bc seed. EVERY other family — fixed constants, rule,
weights, random, ppo/ppo_ra/ppo_ev/ppo_init and THE ppo_bh BLIND
TWIN — sits at exactly 2/4 (half the crossovers, BY CONSTRUCTION of
a constant) and flips 0/2. The blind twin lands 51.7/48.8/49.2%
training success — a COIN FLIP on which hand to name — while ppo_bc
lands 90.2/89.5/90.1% with last-20 windows 20/20: the battery
channel is CAUSALLY load-bearing for the learner. Entry 35/36's
"seeing changed behavior ZERO times" is now bounded, not retracted:
it was true of policies that never NEEDED to read; make the number
DECISIVE in training and it gets read at values never seen.
(B) SURVIVAL IS NOT CREDIT: on entry 36's UN-CHANGED e1 pack grid,
the new hand-set arm fixed_a reproduces the committed [86 ok .. 84
fail] cliff exactly — while feas, fixed_b, ppo_bc AND the blind
ppo_bh all "never fail" there, INCLUDING the constant that always
picks the always-surviving rover. The discriminator is the CHOICE
columns, never the success count — exactly the trap the design
warned about, caught by construction.
(C) LEARNING vs THE RULE THAT READS: NO WIN. feas (one rule, one
READ) ties ppo_bc on 4/4, 2/2 flips and the cliff grid; agreement
is 13/18 cells, and bc's only systematic divergence is the REFUSE
case (60,70 — nobody can pay the 85 Wh bill): feas HOLDS (0 task
rows, 0 SHUTDOWN rows), bc tasks anyway at two seeds. The honest
answer to the brief's question is NO on this benchmark: the
learned path costs ~3.6 k s of wall per seed plus a guarded
observation channel, and buys a TIE with one line that READS the
same number.
(D) PRICE + TRAPS: the beacon channel costs +7513…+7571 bytes per
matched (arm,pair) row pair, ALL of it HELLO bytes, sends +0;
66 dead rows across the grids and 42 of them spent FEWER Wh than
succeeding rows at the same pair — NEVER is never a saving, and
HOLD (feas at (60,70)) != DIE (rule tasks-then-SHUTDOWN) reads in
the ledgers, not in prose.

### 12.3 Honesty rails that held
DRAW LAW re-verified from the committed episode CSVs over ALL
27,606 training episodes: every drawn pair equals the declared
list at ep % 12 — ZERO mismatches — and no held-out pair ever
appears in training. 576 grid rows (A 150×2, B 117×2, C 21×2): ALL
FIVE gates OK on EVERY row, ZERO authority failures, digest
identity per grid across each pair of runs (with the recorded note
that on a battery grid cross-pair digest IDENTITY would prove the
AIR never carried the pair — behavior rides CHOICES, not digests).
Two GRID count-label typos in the committed design (B: 7→9 arms =
117 rows; C: 18→21) ride §12.9.15b — the ENUMERATED arm sets are
what ran; SCENARIOS.md's e1 line got a CORRECTION (the uav never
re-consults a dispatched site: a doomed push ends in SILENCE).

### 12.4 Figures (figures/e37_*.png) + the honest limit
Seven figures: GRID-B choice-vs-pack (new families flip at the
committed bill line; entry-36 families gray-dashed from committed
sweeps), GRID-A choice and success cells (NEVER hatched AND
labeled), energy vs pair with dead rows hatched in BOTH panels,
comms bytes/sends e2-vs-e2h, training curves bc-vs-bh, and the
two-pair DECISION TIMELINE showing the legitimate task-allocation
change (rule vs feas vs ppo_bc from committed ledgers).
E37_FIGCHECK_OK (47 items) re-derives every expectation from
committed rows and caught its OWN bugs again (marker paths stored
at half canonical scale; a 6-vs-3 curve expectation; the placement
mirror replaced by CALLING the figure's own place_footer). HONEST
LIMIT UNCHANGED: no image encoder in this session either — the
EYEBALL PASS on all EIGHTEEN figures stays OWED to the author,
stated never glossed.

### 12.5 ERRATUM, recorded 2026-11-29 (entry 38 audit)
The ENTRY-37 WRITE of this file left THREE JUNK LINES at the tail —
`</parameter>`, `</</parameter>`, `</invoke>` — tool-tag residue from
the writing session, INSIDE the submitted document. The figure
auditors could never catch it (they audit PNG renders, not the
report text). Removed at entry 38 audit; the entry-37 MEASUREMENT
ABOVE is UNCHANGED. No other repo file carries the residue (repo-
wide tag scan, entry 38 audit).
