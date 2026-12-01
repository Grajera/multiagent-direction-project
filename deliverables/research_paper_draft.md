# Research-paper foundation (NOT the class report)
entry 34, DESIGN §12.9.12; UPDATED BY ENTRY 35, DESIGN §12.9.13
(the audit, the generalization grids, the two resource-aware
conditions, the budget sweep, the e35 figures) AND BY ENTRY 36,
DESIGN §12.9.14 (the figure-review gate, the e1 MANDATORY-leg
crossover, the pack-blindness of every existing policy — every
number below is already in a committed out/ dir). This is a DRAFT
+ OUTLINE for the real manuscript; it makes no claim the committed
evidence does not already support, and its honesty section is
load-bearing, not decorative. ELEVEN stages is still a small fixed
benchmark, not a distribution — the manuscript says so, never a
publication-readiness claim from n=5 families grown to n=11.

## Working title
"A digest-pinned, law-bounded benchmark for learning task
coordination in multi-robot missions: what three RL learners do
when the observation is fixed by construction"

## 1. Hypothesis (the ONE the entry-34 experiment tests)
H: PPO over the SAME legally-available observation and the SAME
action mask, with the authority/comms/verification laws unchanged,
learns task-selection policies that are at least as RELIABLE and
sometimes FASTER than rule-based, hand-set-heuristic, random-legal,
Q-learning and SARSA baselines — measured on held-out stages,
across independent training seeds.
NULL (accepted if the data says so): the linear-class findings of
entries 31–33 carry over — reliability may improve while stage-b
competence does not, because b's difficulty is a CREDIT-ASSIGNMENT
problem (the fork's consequence lands ~150 s late) that PPO shares
with TD learners unless its credit horizon (γ, λ) reaches it.
PPO's performance is an empirical question, NOT assumed.
ENTRY 35 EXTENDS THE QUESTION (pre-declared DESIGN §12.9.13): does
PPO achieve RELIABLE, RESOURCE-EFFICIENT coordination, or merely
faster coordination on a small fixed benchmark? Three measurements
answer it — an audit of the entry-34 win, five NEW factor-isolated
stages, and two resource-aware conditions (PRICING energy vs
SEEING it), one variable apiece — and the entry's own results
sharpen the claim rather than inflate it (see 5b).

## 2. Design
* Env: the simulator PAUSED at every policy consult (worker thread
  + queue rendezvous), one episode = one full mission; five-tuple
  (s,a,r,s',done) with r a documented partition of the committed
  entry-31/32 reward decomposition over the interval the action
  OPENED (time predicate; terminal interval owns the end tick);
  terminated = goal latch or mission clock; truncated NEVER.
  The sequential-equivalence pin (byte-identical digest under a
  scripted replay; Σr == the raw-ledger re-derivation) refutes the
  "superficial wrapper" failure mode by construction.
* Observation: field-exact §12.9.3 lawful-channels set; armedness,
  battery internals, future comms events ABSENT by construction;
  entry-34 vectorizer is a PURE function of those fields with a
  hidden-key invariance pin.
* Actions: the shipped legal mask ONLY, enforced at sampling
  (action_masks) AND execution (Policy.choose raises); index law =
  survey order; out-of-mask step RAISES.
* Learners (identical objective everywhere): masked Q-learning
  (31), SARSA (32), MaskablePPO MLP[64,64] (34) + γ/λ ablations +
  a no-learning random-MLP control. Rule-based / hand-set / random
  arms answer the SAME five check.py gates.
* Stages: a/b/c train-only; h1/h2 held-out (capability trim;
  x-mirror incl. C2). Seeds 0/1/2; selection rule NONE.

## 3. Baselines (all through the same seam + same five gates)
inline rule / rule_based arm / hand-set weights (label: "NOT RL —
no learning produced THIS weight vector") / random legal ×3 /
qlearn ×3 / SARSA ×3 / ppo_init control / ppo ×3 / ppo_g99 ×2 /
ppo_l100 ×2. Engine label "Rule-Based Baseline" never moves onto a
learned arm; learned arms stamp checkpoint sha + origin VERBATIM.

## 4. Figures (from committed data only; viz/ppo_charts.py)
* training reward + training-success vs timesteps (3 seeds);
* PPO diagnostics (KL, clip, entropy, value/policy loss, explained
  variance — with the honest note that returns on train stages are
  nearly deterministic, so explained variance is NUMERICALLY
  UNSTABLE here and ends NEGATIVE on all three seeds — value
  residuals matter more than the ratio);
* eval completion grid (NEVER drawn as hatched stubs);
* stage-b hold-vs-completion (the delayed-credit diagnostic);
* ablation panels (γ/λ, one knob each);
* energy + comms resource panels.
Plus the demo video (tools/ppo_demo.py) — replayed ledgers,
labeled as such on every frame.

## 5. Failure analysis (already evidenced, entries 30–34)
* the stalling policy MANUFACTURES ~60× its training data; the
  off-policy max at γ=1 amplifies it into divergence (31; 5/6 runs);
  moving ONLY the target's action source fixes divergence but NOT
  competence (32);
* b's fork is fully covered by the observation (audit 33) yet 1/6
  linear thetas act on it — the gap is credit assignment;
* TRAINING SUCCESS IS SATURATED from episode 1 on train stages
  (entry-34 committed episodes.csv): a random MLP already closes
  a/b/c — success is NOT the discriminative axis; TIME/return and
  HELD-OUT stages are;
* ppo_init (random MLP, zero learning) measures what the
  REPRESENTATION alone achieves — it is part of the evidence, not
  an embarrassment.

## 5b ENTRY 35 — WHAT THE AUDIT, THE NEW STAGES AND THE TWO
## RESOURCE CONDITIONS MEASURED (all committed; DESIGN §12.9.13b)
* AUDIT (mandatory vs optional): every successful arm latches
  exactly ONE site-confirm by the same authority (c2) — completion
  is comparable — and the entry-34 energy gap DECOMPOSES: stage a
  ΔWh +79.7 = −1.7 BEFORE the goal latch + 81.4 AFTER it (optional
  push work billed by the mission clock); stage b PPO is BOTH
  faster AND −89 Wh. The paper's resource table carries the
  pre/post-latch split, never a fleet total alone. A fleet-Wh
  benchmark whose axis mostly bills OPTIONAL work cannot rank
  policies on resource efficiency by success rate — it ranks them
  by how much optional work they buy.
* GENERALIZATION (GRID-1: 5 new stages g1-g5, one recorded factor
  each, 130 rows × 2 identical runs; a-h2 re-run for continuity):
  the −20 s transfers where the rule pays a cost (g3 120v140, g4
  60v80); g2 is the strongest positive — the rule NEVER closes
  (its parking leaves the confirm out of every radio: distance ×
  resulting reachability, TWO factors, recorded as such) while ALL
  THREE ppo seeds close at 200; g1 ties. THE FAILURE ALSO
  GENERALIZES: g5 INVERTS b's wait-vs-divert polarity and ppo seed
  0 pays 270 s — the b lesson arrives WITHOUT polarity metadata.
  ppo_init stays slow everywhere (the representation is not the
  explanation); random still wins individual stages.
* RESOURCE-PRICING (ppo_ra: reward −0.02→−0.05/Wh, nothing else):
  identical digests on 7/10 stages; the ONE outcome-level
  difference is g5 — 3/3 seeds divert at 60 s/16.8 Wh vs ppo's
  2/3 — AT n=3 SUGGESTIVE, NOT ESTABLISHED; no abandonment (15/15
  success; the pre-declared sizing keeps success first by 6+
  units); training energy visibly falls (last-10 ~50-74 Wh).
* RESOURCE-VISIBILITY (ppo_ev: hello-beacon battery channel — the
  MINIMUM lawful resource observation, at real beacon-byte cost;
  half-knob states REFUSE; reward VERBATIM): NEGATIVE in its
  strongest form — 18/18 stage×seed pairs digest-IDENTICAL to the
  blind nets. The channel was delivered and legal and changed
  behavior ZERO times: no consult on these stages needs it.
  SEEING energy is not USING energy; with only this observation
  vocabulary, PRICING moved behavior where SEEING did not.
* BUDGET AXIS (battery the ONLY mutated field; 55+33 rows):
  {600..100 Wh} zero deaths (push bill 86.6 Wh); {80,60,40} kills
  rover_b mid-push AFTER the latch for every push-basin arm — yet
  success stays 1.0 at 60 s. Success-vs-budget is FLAT: the
  SHUTDOWN law degrades optional work, never the one-confirm
  objective. Resource pressure in THIS family cannot select for
  efficiency through failure.
* FIGURES: tools/rl_e35_figures.py (E35_FIGURES_OK, 6): time-vs-
  energy by stage×family with min-max over training seeds, the
  generalization cell grid, success/energy vs budget with
  SHUTDOWN markers, per-agent energy SPLIT AT THE LATCH, comms
  messages AND bytes (battery beacons ≈+12% airtime bytes —
  measured, not asserted), and the g5 decision timelines (rule 80
  / ppo-hold 270 / ppo_ra-divert 60 from the decisions ledgers).
  Every mark traces to a committed row; NEVER arms hatched.

## 5c ENTRY 36 — THE MANDATORY-LEG CROSSOVER AND THE PACK-BLIND
## CHOICE (all committed; DESIGN §12.9.14b)
* THE STAGE e1 closes §7's owed item "resource pressure is NOT
  flat": a wreck slab over the ONLY site blocks the UAV's eye, and
  the ONLY open is an ARMED 80 Wh push — the MANDATORY leg itself
  costs ~85 Wh (push 80 + drive 3.33 + idle/tx). TWO lawful hands
  sit EXACTLY 250 m from the site: the cost of a choice is the
  rover's PACK, not the map; rover_a's `battery_wh` is the ONE
  swept knob; the pack is LAWFULLY visible (hello_battery ON).
  Certification found TWO design errors AND one sim law the draft
  violated (the loader checks armed rovers' sensor planes against
  the REAL terrain map even for empty-world scenarios — the spawn
  moved, still 250.0 m); all recorded in DESIGN, 6 pytest pins on
  the corrected stage.
* MEASURED (16-arm baseline × 2 runs + 7-arm × 13-pack sweep × 2,
  every row five gates OK, pairs digest-identical, new gate "RE-
  MAINING BATTERY IS LEDGER ARITHMETIC"): the rule/weights arms
  pick rover_a at EVERY pack and NEVER at ≤ 84 — goal None,
  world_edits 0 (the slab STAYS), SHUTDOWN mid-push carrying the
  pack in its ledger row; the cliff 86 ok / 85 fail lands WHERE
  the declared draw model puts it — hand arithmetic said ~83.4
  Wh, the effective leg measures ~84.6 (dispatch delay, idle and
  beacon tx, capped-draw rounding; the grid declared BEFORE the
  run brackets both, so no post-results tuning). The death IS the objective, in three ledgers at once,
  and the dead run spends FEWER Wh (94.17 vs 96.82) — failure and
  savings are UN-mistakable by construction.
* THE NULL THE PAPER MUST CARRY NEXT TO THE CLIFF: random:0 and
  ALL FOUR PPO families pick rover_b at EVERY pack 150→40 with
  DIGEST-IDENTICAL behavior per pack across families INCLUDING the
  untrained ppo_init — the survival is a CONSTANT, not resource
  awareness; ppo_ev, battery-visible for the first time on a
  mandatory decision, is digest-identical to blind ppo everywhere
  (ev_choice_tracks_pack FALSE). SEEING a resource that GATES the
  objective changed behavior ZERO times. Combined with entry 35
  (pricing moved one fork 3/3 vs 2/3, n=3) the dissociation
  STANDS in its strongest form: visibility without a policy that
  was ever forced to use it buys nothing — and NO existing
  checkpoint has ever TRAINED with a varying pack. The pre-declared
  follow-up (§12.9.14b, NOT run): pack-AUGMENTED episodes, same
  class/reward/seam, evaluated on this EXACT committed grid — the
  measured brackets are the target.
* FIGURE REVIEW: tools/rl_e36_figcheck.py rebuilds all ELEVEN
  figures from committed inputs and measures render geometry plus
  honesty invariants DERIVED FROM THE DATA (NEVER sets, SHUTDOWN
  marker counts, latch splits recomputed from committed rows). 21
  real presentation defects caught and fixed across two generations
  of figures (zero committed values touched) + one AUDITOR bug
  (honesty text in a panel title, not the subtitle — the audit
  followed the figure): E36_FIGCHECK_OK (51 items). HONEST LIMIT:
  geometric audit only — no image encoder in the session; the
  author eyeball pass is OWED.

## 5d ENTRY 37 — PPO LEARNED TO READ THE BATTERY — AND TIES THE
## RULE THAT READS IT (all committed; DESIGN §12.9.15b)
* The §12.9.14b pre-declared follow-up EXECUTED: a battery-
CROSSOVER training distribution. Stage e2 is e1's CERTIFIED
mechanism with rover_b's nominal pack at 150 Wh — which hand is
pack-RISKY FLIPS with the battery pair, so a constant is right on
exactly HALF the pairs; e2h is the ONE-knob mirror
(`hello_battery: false`). ppo_bc trains ON e2 drawing the pair per
episode from a declared 12-pair list; SIX pairs are HELD-OUT and
NEVER drawn (four crossovers with unseen values, the both-
sufficient (150,150), the both-insufficient (60,70)); ppo_bh is the
SAME distribution trained on e2h — the families are ONE observation
key apart on the same class/reward/seam/6144-decision budget.
Hand-set controls make the shortcuts measurable: fixed_a/fixed_b
constants and feas, a battery-FEASIBILITY heuristic that READS the
lawfully visible pack against the single-source 85.0 Wh bill.
* MEASURED, in the pre-declared order. (a) LEARNED: the first task
names the hand whose stated pack clears the bill on EVERY held-out
crossover pair at EVERY seed (12/12), and FLIPS on every mirrored
exchange (6/6); ppo_bh does NEITHER (6/12, 0/6) and trains to
51.7/48.8/49.2% — a coin flip on which hand to name — against
ppo_bc's 90.2/89.5/90.1% (last-20 windows 20/20): the battery
channel is CAUSALLY load-bearing for the learner. §5b/5c's SEEING-
null STANDS, now BOUNDED rather than open: it held for policies no
objective ever FORCED to read; make the battery decisive in
training and the number is read AT VALUES NEVER TRAINED ON.
(b) THE BENCHMARK CREDITS WITHOUT OVER-CREDITING: on entry 36's
UNCHANGED committed e1 cliff grid the hand-set fixed_a arm
reproduces [86 ok .. 84 fail] while feas, fixed_b, ppo_bc AND the
blind ppo_bh all never-fail — survival by CONSTANT again; the
CHOICE columns discriminate, the success count does not.
(c) vs THE READABLE RULE: NO WIN. feas ties ppo_bc on 4/4, 2/2 and
the cliff grid; per-cell agreement 13/18; bc's only systematic
divergence is the REFUSE case (60,70 — nobody can pay): feas HOLDS
(0 task rows, 0 SHUTDOWN rows), bc tasks anyway at two seeds. The
brief's own question — does PPO beat a straightforward rule that
reads the number? — answers NO on this benchmark, at ~3.6 k s
wall/seed.
* HONEST RAILS: DRAW LAW re-verified over ALL 27,606 committed
episodes (0 mismatches; held-out pairs never drawn); 576 grid rows
ALL five gates, ZERO authority failures, digest identity per grid-
pair — WITH the recorded note that cross-pair digest identity would
prove the AIR never carried the pair, so behavior rides CHOICES,
never digests; channel price +7513.3..+7570.7 bytes per matched
row-pair, ALL HELLO bytes, sends +0.0; 66 dead rows, 42 of them
CHEAPER than survivors (NEVER is never a saving; HOLD != DIE reads
in the ledgers); two GRID count-label typos and one SCENARIOS.md
e1 wording error CORRECTED WITH the measurement, never silently;
seven new figures, E37_FIGCHECK_OK (47) rebuilding every expectation
from committed rows — and catching the auditor's OWN bugs again
(marker paths at half canonical scale; a 6-vs-3 curve count).

## 5e ENTRY 40 — TEN SEEDS AND THE FIRST HELD-OUT GENERALIZATION
## FAMILY (all committed; DESIGN §12.9.18/18b; pre-registered BEFORE
## any training row existed)

(a) REPLICATION AT n=10 (H1): every new ppo seed trained at the
frozen 6144-decision budget; stage-b paired deltas ppo-rule_based
are IDENTICAL at -20.0 s across ALL TEN seeds (60 vs 80 s): exact
sign test p=0.00195, exact Wilcoxon p=0.00195, HL -20.0, frac-
negative CI(0.692, 1.0). "Consistent at n=3" UPGRADES to ESTA-
BLISHED at n=10 — cross-seed consistency stated as magnitude-and-
spread (zero spread), never as a distribution claim.
(b) CAPABILITY AT n=10 (H2): 10/10 ppo_bc seeds score 4/4 on the
crossover pairs (CI 0.692-1.0) -> LEARNED-at-n=10; the pack-blind
ppo family is stuck at 2/4 on ALL ten seeds; the blind twin stays
2/4 (n STAYS 3 BY DECLARATION). The REFUSE gap RE-MEASURED: 0/10
bc seeds HOLD the truth-HOLD (60,70) — carried, not quietly fixed.
Parity vs the readable rule STANDS (4-5/6 per seed; disagreements
live ONLY at the REFUSE cells; feas-vs-ppo 2/6 x10 = entry-37's
6/18 re-measured).
(c) GENERALIZATION TO UNSEEN ENERGY COSTS (H3, the entry's primary
question, four NEW certified stages rl_coord_e2v_{e60,e100,d180,
d300} — energy-factor maps move the mandatory-push bill ±20 Wh;
geometry-factor maps move the legs; traps constructed so a memo-
rized threshold MUST flip sign between e60 and e100): the verdict
SPLITS BY FACTOR. Trap-clean per stage: e60 10/10, e100 0/10,
d180 10/10, d300 8/10. e-family (energy, PRIMARY) 0/10 clean-across-
all-traps -> MEMORIZED per the frozen rule; d-family (geometry)
8/10 -> RELATIONAL. DECOMPOSITION (descriptive, printed WITH the
verdict): the nets were clean on EVERY sign-flip crossover trap of
e100 — relational pack-reading TRANSFERS to unseen bills and un-
seen geometry; the ONLY e-family failure at EVERY seed is the BOTH-
INFEASIBLE (85,90) REFUSE cell, where bc tasks the larger hand and
dies mid-push — and the pure-relational R fails the SAME cell (R
can never refuse). The training draw never contains a both-in-
feasible pair: what the nets failed to generalize is NOT reading
the relation, it is DECLINING. MEMORIZED and RELATIONAL are thus
NOT global labels for this learner — they are FACTOR-conditional,
and the decomposition is the paper's generalization claim.
(d) THE READABLE RULE AT UNSEEN BILLS (H4, the frozen bill stays
85.0 — NEVER re-fit; its failure IS the measurement): e2 6/6
correct; e60 refuses payable work (2 cells LOST WORK, 0 deaths);
e100 tasks and DIES (3 cells — incl. 85_90: it sent its believed-
safer 90-Wh hand and that hand died at the true ~106 bill); d180
0/6; d300 1/6 death. A memorized threshold cannot know whether
its error costs a LIFE or costs NOTHING — the two e-stages differ
in the SIGN of the same mistake. The heuristic-vs-learned contrast
now has its exact shape: they FAIL DIFFERENTLY, and only at the
cells the training distribution never showed.
(e) APPARATUS THE VENUE WILL CHECK: training seeds are the repli-
cation unit; deterministic re-evals of one checkpoint are never
pooled; exact Clopper-Pearson/sign/Wilcoxon (2^10 enumeration,
self-verified against their DEFINING identities BEFORE any result
existed — E40_REPORT_SELFCHECK_OK 18); 2,716 rows x 2 runs, five
gates every row, digest identity row-for-row; the NEVER-TRAINED-ON-
EVAL-STAGES law PROVEN STRUCTURALLY from 20 checkpoint sidecars;
cross-era digest identity vs entry-36/37 rows; corrections carried
WITH measurements (sidecar two-era hyper law; an ls-exit-status
re-join bug that re-queued completed jobs — incident lines KEPT in
the log, not deleted). Cost: 34,996 s contended wall for 14 runs;
serving impact measured (Strata tok/s before/during/after).

## 6. Honest novelty assessment
NOT novel: PPO, masks, GAE, potential-based-style shaping, the
"same-sim-different-learner" comparison. NOVEL (and defensible):
(a) a coordination benchmark where the INFORMATION LAW is an
experimental constant enforced at three points (observation
construction, vectorizer hidden-key invariance, digest-level
replay), so no arm can out-know the rule with hidden truth;
(b) digest-pinned determinism for LEARNED arms too (norm stats as
plain JSON arithmetic + deterministic masked argmax -> the
DETERMINISM gate replays a trained policy byte-identically);
(c) the negative/edge results reported at ledger granularity
(divergence, stall-vs-divergence counters, saturated training
success, b-trap persistence, the entry-35 SEEING-energy zero-
effect at 18/18 digest identity, and the entry-36 PACK-BLINDNESS
result: every existing policy — trained, resource-priced,
battery-seeing AND untrained — makes a CONSTANT pick at a
mandatory cliff it could have seen, digest-proven per pack), and
its entry-37 POSITIVE CONTROL: a battery-crossover training
distribution makes a trained family name the pack-feasible hand at
UNSEEN pairs (12/12, flips 6/6) while its blind twin coin-flips
(49%) — the same instrument that measured the blindness can now
CREDIT resource awareness, and refuses to over-credit it: a
one-line rule that READS the same number TIES the learned net on
every outcome-relevant axis (13/18 per-cell agreement, identical
cliff-bracket behavior);
(d) the entry-35 PAIRING DESIGN as a method: the objective (a
reward constant) and the observation (a lawful beacon channel) are
moved SEPARATELY against the SAME committed family, each with a
structural guard (dual-reward replay gate; battery-checkpoint-on-
blind-stage REFUSAL), so a null is attributable to ONE knob — the
PRICING/SEEING dissociation is the paper's methodological result,
and the mandatory-vs-optional energy decomposition is its
measurement result. NO claim of a new algorithm.

## 7. What is still owed before submission
PAID by entry 35: more held-out families (g1-g5 + ra_*/g4b — ten
stage families total, all gate-certified, grid pairs digest-
identical); a named resource axis (two conditions + the budget
sweep); the energy decomposition behind every Wh claim.
PAID by entry 36: stage families where resource pressure is NOT
flat — e1's MANDATORY cliff (86 ok / 84-85 NEVER, three-ledger
failure, dead-runs-cheaper pinned by test AND figure); a figure-
review gate that audits presentation WITHOUT touching values
(21 defects caught across 11 figures); the pack-blindness
measurement that makes the SEEING-null decisive (a constant pick
at a cliff every existing policy could have seen).
PAID by entry 37: the pack-AUGMENTED training experiment §12.9.14b
pre-declared — the capability claim LANDED (ppo_bc names the pack-
feasible hand on every held-out crossover pair at every seed,
12/12, flips 6/6; the blind twin does neither and trains to a coin
flip) — together with its CEILING measured in the same entry (the
one-line readable rule ties on every outcome-relevant axis; the
trained nets miss the REFUSE case).
PAID by entry 40 (2026-12-01, PRE-REGISTERED): seeds beyond n=3
for the TWO PRIMARY families — ppo and ppo_bc at TEN seeds, exact
statistics, and the first HELD-OUT generalization family (four
certified e2v stages); the capability and replication claims now
carry n=10 CIs, and the generalization verdict is FACTOR-CONDITION-
AL (relational transfer 10/10/10/8/10 trap-clean; the energy-
family MEMORIZED label fires ONLY on the both-infeasible REFUSE
cell; see §5e). STILL OWED: bh/qlearn/sarsa stay at n=3 BY DECLARA-
TION (entry-37's separation settled; the qlearn/sarsa 3..9 block
was NOT RUN this entry — ~9,600 s contended wall if ever, recorded
in DESIGN §12.9.18b), and ppo_ra stays at n=3, so THE g5 POLARITY
RESULT (ppo 2/3 divert vs ppo_ra 3/3) REMAINS THE LIMITATION THE
PAPER MUST LEAD WITH: at n=3 the pricing fix is SUGGESTIVE, NOT
ESTABLISHED — entry 40's ten ppo seeds show 4/10 still finishing
the inverted stage at 270 s (the habit at n=10 on the ppo SIDE),
and the honest next experiment is still the same fork with 10+
ppo_ra seeds and polarity swapped IN TRAINING (train on g5, test
on b); a statistical protocol (uncertainty.json carries paired
deltas with NEVERs unaveraged — entry 40's exact CI/Wilcoxon law
is now the house protocol, and the per-seed spread inside PPO's
own g5 row still shows why); THE REFUSE-CASE GAP — RE-MEASURED AT
n=10 (0/10 bc seeds HOLD the truth-HOLD (60,70); at e100's (85,90)
every bc seed tasks and dies; R fails the same cell by law) — the
honest next experiment is a draw CONTAINING both-infeasible pairs
(the cert brackets already license truth per numeral) — can a
training condition teach "nobody can pay" without pricing, which
entry 35 showed does little?; the author eyeball pass on all 25
figures (the mechanical audits are green — 51 items over the
e35/e36 set, 47 over the e37 set, 20 over the e40 set — but no
session to date has had an image encoder);
comparison against one external MARL
baseline if the multi-agent extension (ROADMAP §7) ships;
GPU-pixel evidence stays Stage-B's separate axis, never mixed
into Stage-C claims. THREATS TO VALIDITY the manuscript must
carry: a five-then-ten-then-thirteen-then-seventeen-point bench-
mark (the four e2v stages are certified, hand-set-arms-validated)
is still a
benchmark, not a distribution; every stage is deterministic, so
"independent samples" means training seeds, not env stochasticity;
the ra_* stages differ from their parents by beacon bytes
(declared), so blind-vs-energy-visible comparisons ride the pairing
law, never raw cross-family numbers; g2 is a two-factor stage
(recorded); e1's cliff is ONE deterministic stage — the bracket is
a property of the declared draw model (predicted ~83.4, measured
~84.6, reported not smoothed), and entry 36's "pack-blind" was a
statement about the SIX checkpoint families plus the seeded
randoms (digest-proven constants), NOT a theorem about learners —
entry 37 then trained a family on a crossover distribution and it
READ the held-out pack (12/12 choices, 6/6 flips), so the honesty
now runs BOTH ways: the blindness finding was a claim about
UNTREATED families, and the capability finding is n=3 seeds on the
TWO new hand-built stage families with the readable-rule TIE as
its ceiling; the e37 REFUSE-case miss ((60,70) — bc tasks where
feas HOLDS) is a named defect, not a footnote; and PPO's headline
gains are TIME + one transferred choice + the crossover CHOICE —
never energy, whose honest story is optional-work accounting
(entry 35).

## 8. Manuscript outline (target: an ICRA/IROS-style 6-pager)
1 intro (coordination under hard information laws; the benchmark
gap) — 2 related work (task allocation; MARL benchmarks
(Grand Theft Auto/MARL-in-the-wild caveats re: sim-truth leakage);
verification-aware planning) — 3 the sim as a measurement device
(laws, ledgers, five gates, digest pinning) — 4 the learning
seam (env, mask law, reward partition, normalization as
deterministic arithmetic) — 5 results: training behavior (31/32/34
family table incl. divergences), eval grid, ablations, controls;
5b GENERALIZATION (the g-grid table incl. g2 rule-NEVER vs PPO
200, the g5 polarity inversion) + RESOURCE-AWARENESS (ppo_ra vs
ppo paired objective; ppo_ev 18/18 digest-identity null; budget
sweep incl. the addendum) + the mandatory/optional ENERGY
DECOMPOSITION (the audit table: pre-latch vs post-latch Wh per
agent); 5c the MANDATORY-CLIFF stage + the pack-blindness grid
(every family a digest-proven constant at the cliff); 5d the
CROSSOVER TRAINING result (choice_tracks_pack + swap-flip table:
bc/feas vs the constants and the bh twin; the cliff-grid survival-
is-not-credit panel; the readable-rule TIE; the DRAW-LAW rail over
27,606 episodes) — 6 failure analysis + threats — 7 what the benchmark lets
others test; code/evidence availability (every artifact named).
HONEST CONTRIBUTION STATEMENT (draft, one paragraph, no more):
we contribute a MEASUREMENT INSTRUMENT — a simulator whose
information, authority and energy laws are enforced in ledgers and
digest-pinned for learned and hand-written arms alike — plus, on
that instrument, (i) evidence that an MLP with the SAME features
and mask as a linear learner resolves a 0.09-unit decision margin
and closes a 270 s trap, transferring to new stage factors and
FAILING to transfer polarity (g5), (ii) an energy audit showing
that the fleet-Wh gap between fast and slow policies in this
family is OPTIONAL post-goal work, and (iii) a paired
objective-vs-observation resource experiment where PRICING energy
moved a wait-vs-divert fork (3/3 vs 2/3, n=3 — suggestive) while
legally SEEING energy changed nothing (18/18 digest identity), and
(iv) the entry-37 resource-awareness result: on a battery-
CROSSOVER training distribution the SAME instrument that proved
every pre-existing policy pack-BLIND measures a trained family
READING the pack at held-out pairs (4/4 x 3 seeds, flips 6/6 on
mirrored exchanges) while its channel-removed twin coin-flips
(51.7/48.8/49.2% training success) — and the same entry shows a
one-line rule that READS the same number TIES the learned net on
every outcome-relevant axis (4/4, 2/2, identical cliff behavior,
13/18 agreement), so the claim is "resource awareness is LEARNED
on this instrument", NOT "learning beats reading".
We do NOT claim: resource-efficient coordination established,
generalization beyond THIRTEEN hand-built stage families (entry 37
adds e2/e2h — still a benchmark, not a distribution), any
efficiency gain in energy on this benchmark, or any edge over a
straightforward readable-number rule.
