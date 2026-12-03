# PPO for hierarchical task coordination under fixed information laws
### final class RL report — 3–5 pp submission (2026-12-07) — repo: direction-2-agent-sim
Application framing (hypothetical, stated up front): a downed-aircraft
search-and-rescue (SAR) coordination problem posed inside a research
simulator. One UAV scouts from the air and is the only agent allowed
to issue tasking orders; two ground robots carry the specialist
capabilities the airframe does not — one surveys (opens buried
evidence), one pushes debris (a 7200 W-class actuation). The
coordinator's problem is WHICH hand to task at each decision, under
communication cuts, stale information, and battery limits. The
scenario, terrain and robot parameters are synthetic: this study does
NOT model a real accident, does not validate real robotics hardware,
and every number refers to simulator laws AS DECLARED in the scenario
files. The package REPRODUCE.md + CITED_ARTIFACTS.md carry commands
and sources.

## 1. Question
Can PPO — using ONLY the information the simulated UAV is lawfully
allowed to have and the SAME action authority as every other policy —
learn task-coordination decisions more reliably (and sometimes
faster) than rule-based, hand-set, random-legal, Q-learning and
SARSA baselines, especially for the delayed consequences of hold-vs-
divert decisions? PPO's advantage is the hypothesis, not a premise;
the evaluation rejects parts of it (§4, §6, §8).

## 2. Environment (the simulator itself, paused — not a wrapper)
One episode = one full 300 s mission. The sim runs on a worker
thread and BLOCKS at every policy consult; reset/step hand the next
legal action across. Anti-wrapper proof pinned: replaying a scripted
sequence through the env yields a six-ledger digest BYTE-IDENTICAL
to the synchronous run; consult times match one-for-one; step
rewards sum to the ledger return to 1e-6.
* **terminated**: goal latch (+10) or mission clock (−10); NEVER
  missions end on the clock as a real terminal.
* **Observation** = the lawful field-exact set (t, site, beliefs,
  dispatched, ineligible, candidates with grade/fix_age/distances/
  cap/banned/already_tasked). Rover battery internals are ABSENT BY
  CONSTRUCTION (a hidden key changes zero vector entries); the
  energy-visible condition (hello-beacon battery, §4d) is a
  scenario knob, never a free feature.
* **Actions**: 1 + CAND_SLOTS(2); 0 = wait, 1+i = task candidate i.
  The legal mask is enforced at SAMPLING (action_masks) and at
  EXECUTION (choose() raises). All-wait FAILS at the clock and
  scores strictly worse (−16.1 vs +8.1, pinned).
* **Declared physics the report must disclose**: debris-clearing is
  ONE declared parameter — 80 Wh billed over a 40 s push, an ASSUMED
  7200 W actuation (the sim's 80 Wh/40 s -> 7200 W conversion is
  exact; entry 43's probe measured 80.00 Wh billed). The objective
  additionally requires a
  confirmation held for a CONTINUOUS 40 s (confirm.lock_secs: 40) —
  a simulated requirement, declared not measured. §6d probes the
  dwell; §6c probes the work-cost assumption.

## 3. PPO implementation and training (CPU-only)
SB3 2.9.2 MaskablePPO (the mask is dynamic; plain PPO would need
rejection sampling that changes the effective distribution),
MLP[64,64] tanh; n_steps 256, batch 64, 4 epochs, clip 0.2,
ent_coef 0, lr 3e-4, **γ = 1.0** (metric is undiscounted), λ = 0.95,
budget 6144 decisions, VecNormalize obs ON (stats exported as plain
JSON, re-applied arithmetically at eval — determinism-replayable),
reward norm OFF. Families: ppo (seeds 0–9), ppo_bc (battery-visible
obs, seeds 0–9), ppo_ra/ppo_g99/ppo_l100 ablations (2–3 seeds),
ppo_init (zero learning). Entry-34 seeds: wall 1343–1677 s (solo
≈22 min; contended 3-at-once runs ≈27–28 min, reported not hidden);
entry-40 added 17 trainings, 34,996 s total wall (contention moves
COST, never results — determinism pins). Measured (ppo seeds 0/1/2):
ep_rew 7.1→8.7; approx KL ≤ 7.8e-3; entropy_loss −1.01→−0.30
(uniform→sharp); value loss 45→0.3–2.6; explained variance ENDS
NEGATIVE (late train returns near-deterministic → the ratio is
numerically unstable; value-loss residual is the honest signal).
Train SUCCESS saturates by episode ~50 (even ppo_init closes the
train stages): what learning buys on train stages is TIME.
figures: ppo_training_reward.png, ppo_training_diagnostics.png.

## 4. Reward design and the reward experiments
One reward law — −0.02/s time, −0.02/Wh energy, −0.05 per non-HELLO
send, ±10 terminal — PINNED EQUAL across qlearn/SARSA/PPO (constants
asserted in tests), so baseline comparisons never re-price the task.
Four experiments moved ONE knob each:
**(a) γ = 1 vs 0.99, λ = 0.95 vs 1.00** (stage-b fork: HOLD closes
at ~60 s, DIVERT at 270 s — consequence ~150 s late). Result:
digest-IDENTICAL to the γ1/λ0.95 family on every stage — a pre-
declared honest NULL: episodes hold only 2.5–3.7 decisions, the
late consequence rides inside the episode, and the linear class's
failure was VALUE RESOLUTION (its 0.09-unit margin at the fork),
not horizon. figure: ppo_ablation_delayed_credit.png.
**(b) Energy priced harder: ppo_ra (−0.02 → −0.05 /Wh, nothing
else moved; sizing pre-declared so success still ranks first by
6+ units).** Training behavior visibly cheapens (last-10 Wh
49.6–74.4 vs ~101 start). Eval on the original stages: 7 of 10
stages digest-identical; the one OUTCOME split is g5 (hold-vs-
divert polarity INVERTED): ppo {60, 60, 270 s} vs ppo_ra
{60, 60, 60 s} — the fork shifted 3/3 vs 2/3 seeds, AT n=3
SUGGESTIVE, NOT ESTABLISHED; 15/15 successes, no abandonment.
figure: e44_reward_ablation.png.
**(c) Battery made LAWFULLY VISIBLE but objective blind (ppo_ev,
hello-beacon Wh):** ALL 18 stage×seed eval pairs digest-IDENTICAL
to the blind nets — the channel was delivered and paid real
airtime, yet changed BEHAVIOR ZERO times: no consult on those
stages needs battery knowledge.
**(d) Battery visible AND the objective depends on it (ppo_bc,
trained on e2 with a counter-cycled battery-pair draw):** behavior
changes exactly where feasibility bites (§6b). Together (c)+(d):
a resource enters a policy only when the OBJECTIVE depends on
reading it — visibility alone changed nothing.

## 5. Evaluation grid (five check.py gates on every row)
Arms: inline, rule_based, hand-set weights, random×3, qlearn×3,
SARSA×3, ppo_init, ppo×3, ablations — 20 arms × 5 stages (a/b/c
train; h1/h2 HELD-OUT) × 2 identical runs (digest-identity law:
re-runs are SAME-condition re-verifications, not extra samples).
completion_s per stage (NEVER = no goal latch in 300 s):

| arm | a | b | c | h1 | h2 | succ | stage-sum |
|---|---|---|---|---|---|---|---|
| rule_based (=inline) | 80 | 80 | 140 | 80 | 80 | 5/5 | 460 |
| weights (hand-set) | 60 | **270** | 120 | 60 | 60 | 5/5 | 570 |
| random:0/1/2 | 80/80/60 | 60/60/80 | 140/140/120 | 170/60/60 | 80/80/60 | 5/5 | 530/420/380 |
| qlearn:0 | NEVER | 260 | NEVER | NEVER | NEVER | 1/5 | 260 |
| qlearn:1 | NEVER | NEVER | NEVER | NEVER | NEVER | 0/5 | — |
| qlearn:2 | 60 | 60 | 120 | 60 | 60 | 5/5 | 360 |
| rl_sarsa:0/1/2 | 60/60/80 | 270/270/80 | 120/120/230 | 60/60/80 | 60/60/80 | 5/5 | 570/570/550 |
| ppo_init (0 learning) | 190 | 80 | 140 | 80 | 190 | 5/5 | 680 (+269 holds) |
| **ppo:0/1/2** | 60 | 60 | 120 | 60 | 60 | 5/5 ×3 | 360 ×3 |
| ppo_g99 / ppo_l100 (2 seeds ea) | 60 | 60 | 120 | 60 | 60 | 5/5 | 360 |

* paired PPO-vs-rule deltas: **−20 s at EVERY stage, held-outs
  included** (stage sums 360 vs 460); all seven PPO-family runs
  digest-identical per stage (zero eval variance across the family).
* vs the hand-set parallel law: identical everywhere EXCEPT stage
  b, where the human law falls into the 270 s trap while PPO
  tasks the FARTHER but already-armed hand at t=12.0 (no reject
  round-trip) and closes at 60.
* vs ppo_init: learning buys −320 s stage-sum and 269→0 hold rows;
  success was never the MLP's gift (init is 5/5 too). TIME is.
* vs the linear class: qlearn is BIMODAL (1/5, 0/5, 5/5 — one seed
  TIES 360 s). The honest PPO advantage over it is cross-seed
  CONSISTENCY, never the peak; at n=3 a single linear run tells
  you nothing.
* honesty costs: energy 82.4 Wh (PPO) vs 36.4 (rule) — the faster
  missions push the buried chain the rule skips; select_ms 0.40–
  0.56 vs 0.004 (~100× inference), reported not hidden.
figures: ppo_eval_completion.png (NEVER as labeled hatched stubs),
ppo_hold_divert_b.png, ppo_resources.png.

## 6. Robustness: comms, staleness, battery, changed work-cost
Entry-40 CERTIFIED these grids (n=10 PPO seeds per cell, rule =
1 row; every grid run twice, digests identical; statistics pre-
declared; the full table with per-seed rows: RESULTS_TABLES.md).
**a. Communication loss and stale information.** Stages declare
the ground truth (uplink_cut windows, hello-interval staleness):
g1 (fix ~50 s old at dispatch) rule 60 / PPO 60 (10/10);
g3 (late cut 100–170 s + stale fix) rule 140 / PPO 120 (10/10);
c (uplink_cut 0–75 s) rule 140 / PPO 120 (10/10); g2 (confirm
inaudible at 583 m: rings 500 m, radio 450 m) rule NEVER /
PPO 200 s 10/10 — PPO picks chains whose RESULT can reach the
authority. The battery-visible twins of c and g4 (ra_c, g4b —
where the hand-set feasibility and battery-trained arms are
lawfully eligible) complete 10/10 as well, but ra_c exposes the
MECHANISM of delay: at the one mixed-freshness consult after the
cut lifts (an ORDER can only reach the UAV at t=76: a stale
rover_a fix at the survey site vs a fresh rover_b fix at the
shovel spot), ppo_bc varies which rover gets the survey task —
10/10 succeed but 5/10 pay +20 s (seeds 2/3/5, riding the rule
arm's own digest) or +110 s (seeds 6/9 at 230 s), while blind PPO
and the law-pinned arms choose identically on all ten seeds.
Staleness cost is therefore POLICY-DEPENDENT, not stage-forced.
And the certified polarity stage g5 (wait-vs-divert INVERTED vs
b): rule and hand-set both take 80 s; PPO splits — 6/10 seeds
close at 60 s, 4/10 (seeds 0/5/6/7) pay the b-trained habit's
270 s. The failure transfers too, and it is seed-dependent; the
family claim remains CONSISTENCY-with-spread, never invincibility.
**b. Battery and task feasibility in assignment.** On e1 (the
mandatory-leg cliff stage; 13 pack pairs) both learned families
DIED ZERO times across all 10 seeds, tracking the truth-feasible
pick on 8/13 pairs. On e2's HELD-OUT battery-pair crossover cells:
ppo_bc picks the correct hand on 4/4 pairs at 10/10 seeds (exact
sign test, LEARNED-at-n=10); blind ppo 2/4 at every seed (its
constant pick survives by luck of the pair); the hand-set
feasibility heuristic (bill 85 Wh) agrees 4–5/6. Known GAP,
carried not hidden: at the both-infeasible (60,70) pair, 0/10
ppo_bc seeds HOLD as truth says — they task the 70 Wh hand and
kill it mid-push (demo clip D3).
**c. When the task-energy assumption changes (80→100 Wh).** The
e2v family moves ONE factor while the observation language stays
"battery_wh": push cost 80→60 or →100 Wh, or travel 250→180/300 m.
CERT scan first: the measured feasibility cliff moves BY EXACTLY
the declared Δ (85.5→105.5 Wh at the 100 Wh push; →65.5 at 60;
83.5/86.5 for the travel stages — brackets 105 fail/106 ok etc.).
Verdict, pre-declared design: ppo_bc falls into the energy-factor
trap cells (built so a MEMORIZED ~85 Wh threshold picks the
wrong hand when the bill moves) at BOTH energy stages — 0/10
trap-clean seeds (MEMORIZED); on the geometry stages it stays
clean 10/10 and 8/10 (RELATIONAL). The frozen-bill heuristic
mirrors the failure in the opposite sign: 6/6 correct on e2, but
on e100 it tasks infeasible hands and DIES (3 cells), on e60 it
HOLDS while work is payable (2 cells). Read honestly: the 80→100
result localizes ONE failure mode — a threshold MEMORIZED at the
training bill instead of a rule COMPUTED from it — on a stage
family built to detect exactly that; the same nets pick 4/4 held-
out crossover pairs on e2's own (constant-bill) held-out pairs and
close 10/10 on every comms stage. It does NOT show PPO
universally unreliable; it shows a resource-READING net inherits
its training bill unless the environment forces otherwise.
**d. The simulated 40 s confirmation dwell.** Probe (NOT a
benchmark): e2 with lock_secs 40→20/60, baseline pair (150,150):
every arm closes 180/200/220 s at 99.4 Wh — the clock shifts
±20 s identically, choices never move (0 holds, 0 rejects, both-
feasible cell): dwell-invariant on this structure. The 40 s law
becomes load-bearing only where a world edit must first reopen
the confirming line of sight (entry-26 wreck stage).
**Statistics law:** paired deterministic re-evals — intervals are
OVER SEEDS, never inflated by the identity re-runs; H1 stage-b
paired delta −20 s at 10/10 seeds (exact sign/Wilcoxon p = 0.00195);
verdicts carry their pre-declared rules (H2 ≥9/10 = LEARNED; H3
≥8/10 = RELATIONAL, 0/10 = MEMORIZED).

## 7. Demonstration (ledger-driven playback, not robotics control)
combined_demo.mp4 (~2–3 min, package demo/): D1 rule (80 s) vs
PPO (60 s) on stage b — one pair of the n=10 H1 set; D3 the
ppo_bc REFUSE gap at (60,70) (tasks, LOSES the hand — death row
on panel; the 85 Wh heuristic holds); D3b one frozen 85 Wh bill,
two unseen stages (DEATH at e100, LOST payable work at e60); D2
a declared comms cut and the mission's response (x1 family);
then the Isaac Sim clip: real 3-D playback of the x1_adaptive
BASE mission — discovery t=245.0, debris cleared (goal-opening
world edit) t=245.0, confirmation t=285.0, mission complete
t=290.0 — with a HUD panel RE-DERIVED per frame from the ledgers
(366 caption rows audit clean against the replay law). Every clip
is LEVEL-2 PLAYBACK: decisions were made headless before
rendering; closed-loop Isaac control is NOT BUILT and no artifact
claims it. demo/source_manifest.md pins each clip's sha256 and
exact ledger run dir — every event shown exists in the ledgers.

## 8. Limitations (no dramatizing)
~17 stage families total — still NOT a distribution; n=10 seeds
per learned cell (n=1 for rule/feas rows; n=2–3 for ablations);
the PPO win on train stages is TIME-only (energy 82.4 vs 36.4 Wh,
inference ~100×); battery-conditioned success at e2's held-out
pairs coexists with a memorized training-bill cliff (the §6c
failure) and a refuse gap (0/10 at (60,70)); g5's 4/10
trap path is ledger-attributed (the b-trained habit), not
ablation-separated; the dwell probe covers ONE stage;
explanation variance is numerically unstable on near-deterministic
train stages (reported, §3); the 7200 W/40 s push cost and the
40 s dwell are ASSUMED declared parameters, probed not validated.
**Entry-42 extension (preliminary, n=1 per arm — future work, NO
superiority claim):** on the x1 base mission, rule and PPO close
c2 at 290 s (digest byte-equal the pinned baseline); an all-LLM
arm and a hybrid PPO+LLM arm close at 250 s; ONE recorded model
call flipped the tasking hand on stated confidence 0.85 (hybrid
arbitration row: PPO chose rover_a, the LLM chose rover_b —
"fresher fix, 2.0 s vs 22.0 s"). Three independent llama-server
processes ran real Qwen3-4B inference on the lab HPC (p50
140/295/445 ms for 1/2/3 concurrent servers on one RTX 5090).
This is a pipeline + arbitration PROOF (architecture and raw
model text on disk), not a statistical result.

## 9. Reproduce (see REPRODUCE.md in the package for the full menu)
```
$ .venv-rl/bin/python3 tools/rl_ppo.py --self-check     # PPO_TRAIN_CHECK_OK
$ .venv-rl/bin/python3 tools/rl_experiment.py --scenarios rl_coord_a,… \
    --arms rule_based,feas,ppo:0,…,ppo_bc:9 --seeds 0 --out out/<tag>
$ .venv-rl/bin/python3 tools/e44_report.py              # RESULTS_TABLES.md
$ CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e44_figures.py
# (render tool + settings: REPRODUCE.md §4 — asserts the 3–5 bound)
```
THE BARE-VENV LAW: ppo-arm replays need .venv-rl python WITHOUT -I
(−I kills system-site torch); CUDA_VISIBLE_DEVICES="" before torch.
Pinned (RUN.md STAGE-C): sb3/sb3-contrib 2.9.2, gymnasium 1.4.0,
numpy 2.5.3, matplotlib 3.11.2, torch 2.14.0, Python 3.14. The
package checkpoints/ ARE what ppo:/ppo_bc:/ppo_ra: arms load
(refuse-loudly on mismatch); grids re-run TWICE, digests compared.
