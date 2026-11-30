# PPO for hierarchical task coordination under fixed information laws
### class RL report — FINAL body §1–§9 (the 3–5 pp submission) — repo: direction-2-agent-sim
The entry-35/36/37 research appendices (§10–§12) live in
`deliverables/class_rl_report_appendices.md` — the entry-38 audit
measured this body at the 3–5 pp boundary and left the trim/
appendix call to the author; entry 39 packages body = submission,
appendices = research record. Rendered PDF + measured page count:
`submission/class_rl_report.pdf` (render tool + settings recorded
in `submission/CHECKLIST.md`).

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
| qlearn:0 | NEVER | 260 | NEVER | NEVER | NEVER | 1/5 | 260 |
| qlearn:1 | NEVER | NEVER | NEVER | NEVER | NEVER | 0/5 | — |
| qlearn:2 | 60 | 60 | 120 | 60 | 60 | 5/5 | 360 |
| rl_sarsa:0/1/2 | 60/60/80 | 270/270/80 | 120/120/230 | 60/60/80 | 60/60/80 | 5/5 | 570/570/550 |
| **ppo_init (0 learning)** | 190 | 80 | 140 | 80 | 190 | 5/5 | 680 (+269 holds) |
| **ppo:0/1/2** | 60 | 60 | 120 | 60 | 60 | 5/5 ×3 | 360 ×3 |
| **ppo_g99:0/1** | 60 | 60 | 120 | 60 | 60 | 5/5 ×2 | 360 ×2 |
| **ppo_l100:0/1** | 60 | 60 | 120 | 60 | 60 | 5/5 ×2 | 360 ×2 |

Erratum (entry 39): the three qlearn rows rendered MALFORMED from
entry-34 authoring (a "NEVER×…" shorthand plus two label-less
continuation rows). The rows above are the COMMITTED evaluation
summary's per-seed numbers restated VERBATIM (verified against it
before this edit); nothing else in this table or section changed.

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
* vs Q-LEARNING (same reward law, same mask): the linear family is
  BIMODAL — seed 0 1/5 (stage b only, 260 s), seed 1 0/5, seed 2
  5/5 at EXACTLY PPO's 360 s stage-sum. The honest PPO advantage
  over this baseline is CROSS-SEED CONSISTENCY (3/3 at 360,
  digest-stable), never the PEAK — qlearn:2 already reaches the
  peak once, and the random bullet above makes the same point about
  60 s at b. A single linear-learner run would tell you NOTHING:
  the family spans 0/5 to 5/5 at n=3.
* honesty costs: energy mean 82.4 Wh (PPO) vs 36.4 (rule) — the
  faster missions PUSH the buried crash chain (world_edits 1 at c)
  the rule skips; select_ms 0.40–0.56 vs 0.004 (linear) — the MLP
  costs ~100× inference, reported not hidden; comms sends ≈434 for
  every arm (HELLO duty cycle constant).

Stress tests in entries 35–37 (full detail in the appendices file):
on FIVE new one-factor stages the −20 s win transfers to 4 of 5
factors — including g2, where rule_based NEVER closes and every
PPO seed closes at 200 s — and the FAILURE transfers too (g5
inverts hold-vs-divert polarity; one seed pays the b-trained
habit's 270 s). On a battery-flipped stage trained to READ the
pack, PPO reads it at held-out pairs never drawn (4/4 crossovers
at every seed; mirror-pair flips 2/2) — but TIES the one-line rule
that reads the same number, while the observation-blind trained
twin coin-flips (≈49% success): a resource enters a policy only
when the OBJECTIVE depends on reading it — visibility alone
changed behavior ZERO times on the earlier stages.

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
tested on these five stages only (entries 35–37 add ten more
stage families, never a distribution); the qlearn family's full
spread (1/5, 0/5, 5/5 — one seed TIES PPO's 360 s stage-sum)
remains in the grid as committed evidence — PPO's comparison
stands next to it, not over an edited baseline, and its honest
advantage over that baseline is CONSISTENCY, not the peak.

## 9. Reproduce
```
$ .venv-rl/bin/python3 tools/rl_ppo.py --self-check          # PPO_TRAIN_CHECK_OK (20 items since entry 37)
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
# THE BARE-VENV LAW (entry-38 audit): EVERY ppo-arm replay needs
# .venv-rl/bin/python3 WITHOUT -I — -I kills --system-site-packages
# and torch/sb3 vanish (ImportError proven mid-replay); CUDA_
# VISIBLE_DEVICES="" before torch; CPU-only. Library versions are
# PINNED in RUN.md STAGE-C (sb3/sb3-contrib 2.9.2, gymnasium 1.4.0,
# numpy 2.5.3, matplotlib 3.11.2, imageio-ffmpeg 0.8.2, torch 2.14.0
# system-site, Python 3.14).
# Entries 35–37 (the research appendices): their reproduce menus
# live in deliverables/class_rl_report_appendices.md §9A and in
# RUN.md's STAGE-C block.
```
Full law/gate inventory: RUN.md STAGE-C block.
