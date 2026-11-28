# Research-paper foundation (NOT the class report)
entry 34, DESIGN §12.9.12. This is a DRAFT + OUTLINE for the real
manuscript; it makes no claim the committed evidence does not
already support, and its honesty section is load-bearing, not
decorative.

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
success, b-trap persistence). NO claim of a new algorithm.

## 7. What is still owed before submission
held-out transfer across MORE than five stage families; seeds
beyond n=3 per family; a statistical protocol (uncertainty.json
today carries paired deltas with NEVERs unaveraged — a venue will
want more); comparison against one external MARL baseline if the
multi-agent extension (ROADMAP §7) ships; GPU-pixel evidence stays
Stage-B's separate axis, never mixed into Stage-C claims.

## 8. Manuscript outline (target: an ICRA/IROS-style 6-pager)
1 intro (coordination under hard information laws; the benchmark
gap) — 2 related work (task allocation; MARL benchmarks
(Grand Theft Auto/MARL-in-the-wild caveats re: sim-truth leakage);
verification-aware planning) — 3 the sim as a measurement device
(laws, ledgers, five gates, digest pinning) — 4 the learning
seam (env, mask law, reward partition, normalization as
deterministic arithmetic) — 5 results: training behavior (31/32/34
family table incl. divergences), eval grid, ablations, controls —
6 failure analysis + threats — 7 what the benchmark lets others
test; code/evidence availability (every artifact named).
