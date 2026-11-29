# ROADMAP — the PhD arc this simulator serves

DOCUMENT ONLY. Nothing here is implemented; every entry names what
ALREADY EXISTS as evidence and what question the next thesis step
asks. Where a direction would need a new law, a new scenario, or a
new learner, that is stated as owed work, never as a result. The
honesty laws of the repo (pinned digests, engine labels that never
lie, selection rule NONE, uncertainty carried not averaged) apply
to every step below exactly as they apply to what is committed.

## 1. Where the thesis stands (evidence anchors)

* **Stage B (coordinated mission baseline, ISAAC-verified pixels):**
  ten live render dirs, per-arm manifests, the Adaptive Authority
  axis measured SEPARATELY from the decision-engine axis; every
  decision-engine row labeled "Rule-Based Baseline"; the
  verification-policy failure rows (one-blind-sensor missions that
  NEVER complete) stand as baseline facts. The one GPU debt
  (cam2_blind_u, ONE capture) is documented, owed to an author
  window.
* **Stage C (coordination LEARNING, CPU-only, entries 30–37 —
  CLOSED as the paper foundation by entry 38):**
  five unpinned rl_coord stages (a/b/c train, h1/h2 held-out); one
  policy seam (src/policy.py) with the mask enforced at the seam;
  the §12.9.3 observation (field-exact, lawful-channels-only —
  armedness, battery internals and future comms events are ABSENT
  by construction); three learner families so far — masked
  Q-learning (31), SARSA (32), and the PPO family (34, an MLP:
  learner AND representation move together); the entry-33 audit
  that separates OBSERVATION from REPRESENTATION from CREDIT
  ASSIGNMENT before any new machinery is built; the energy audit +
  generalization grids + the PRICING-vs-SEEING pair (35); the
  first MANDATORY-LEG energy cliff, with EVERY existing policy
  digest-proven BLIND at it (36); and the first POSITIVE
  resource-awareness result — a battery-crossover distribution
  makes the learned net READ the held-out pack (4/4 × 3 seeds,
  flips 6/6) while a one-line rule that READS the same number
  TIES it (37). The consolidated read, sorted by evidence
  strength, is deliverables/research_results.md; the class
  submission's final audit is deliverables/submission_audit.md.
* **The findings that shape what comes next:** the off-policy max
  at gamma=1 was the divergence amplifier (32); a stalling policy
  manufactures its own training data (31); stability does not buy
  competence (32); b's fork is covered by the observation, not by
  hidden truth, yet the linear class lands in the trap anyway (33).

## 2. Hierarchical authority (the spine)

ALREADY: authority grants/ladder in the sim (AUTHORITY_OK 26;
authority rows in every ledger; the adaptive-authority axis with
Rule-Based Baseline decision engines measured against it).
THESIS QUESTION: when does delegating task selection UP or DOWN
the authority graph change mission outcomes — not as a knob
setting, but as a learned or law-stated POLICY under comms fault?
NEXT STEP (documented, not built): scenarios where the authority
LADDER itself is the treatment (same fleet, same faults, grant
structure varied), scored by the same five gates. The RL arm never
moves the engine label; an authority-treatment arm must name its
ladder in every row the way the policy arms name their checkpoint.
NOW WITH A NAMED PROPOSAL (entry 38, deliverables/
next_phase_proposal.md): the cooperative-VERIFICATION matrix reuses
the x1 authority block VERBATIM (zero new laws for MVA-1); fault-
reactive delegation stays an author-law decision — the AUTHORITY
gate EXECUTES "grant with a comms/fault TRIGGER key ->
NotImplementedError (the comms law forbids the hook itself)".

## 3. Specialized units

ALREADY: task_cap per site (survey vs push_debris), cap_declared
visible in the candidate observation; h1 holds out a
capability-trimmed rover and every arm's MASK reflects it
lawfully. THESIS QUESTION: heterogeneous teams where capability
CONTRACTS (not hidden state) are the only coupling — can a learned
scheduler beat a rule when the fleet is deliberately mismatched to
the task mix? NEXT: one new stage family with a declared-capability
matrix; the observation law is unchanged (cap_declared already
rides it), so this is scenario work, not sim-law work.

## 4. Cooperative verification (the 40 s rule)

ALREADY: CONFIRM_LAW_OK (19 after the planted-box fix) — every
CONFIRMED backed by 40 s of geometrically valid dwell from
confirm_required=2 independent sensors (a rover AND the uav); the
x1 policy arms already show verification POLICY failures (one
blind sensor -> mission NEVER). THESIS QUESTION: verification as a
RESOURCE — dwell time competes with tasking time; does a
coordinating scheduler that knows the 40 s law close missions
faster at equal CONFIRMED count? NEXT: a stage where two beliefs
compete for the same verifier; the 40 s law itself is PINNED and
never tuned per-arm.

## 5. Peer comms R during C2 outages

ALREADY: c/h2 stages cut the uplink (DECLARED faults, never
silent geometry); the uav is the relay (forward:REPORT rows,
relay_provenance); HELLO beacons are a constant duty-cycle knob.
THESIS QUESTION: multi-hop PEER routing (rover<->rover through
other rovers, relay CHAINS) as a decision surface — today the uav
relays; the graph is a scenario property, not a policy choice.
NEXT: a stage family with a rover-radio mesh and a policy axis over
FORWARDING choices; forwarding rows already exist in the comms
ledger, so measurement is cheap once a law for who-may-forward is
declared. This is SIM-LAW work: it needs the author's approval, and
every pinned digest that touches comms re-verifies with it.
(Entry 38's proposal DEFERS mesh next-hop routing to MVA-2 — named
OWED there; MVA-1 runs on static relay_to wiring only.)

## 6. Resource-aware decisions

ALREADY: energy ledger per agent with Wh move/tx terms; the reward
already pays −0.02/Wh (one shared objective across qlearn/sarsa/
ppo — RL_TRAIN/RL_PPO gate pins); energy honesty rule: NEVER arms
may spend LESS, and energy stays a TIEBREAKER, never a goal.
THESIS QUESTION: under a battery POOL law (a rover that works too
much dies mid-mission — currently wh_left never gates legally),
does the hold-vs-divert fork change character? NEXT: declare the
battery-failure law ONCE (never per-arm), re-derive every pinned
digest that touches it, and re-run the three learner families under
the unchanged budget law.

## 7. MARL / LLM hierarchies (furthest out)

MARL: the uav is one learning hand today; the rovers run fixed
brains. Honest position: multi-agent credit assignment in this sim
is only defensible AFTER the single-learner result is solid (the
31–34 thread is exactly that work). First honest step: two uavs
with SEPARATE policy specs and SEPARATE seeds, shared mask law,
no centralized training signal (or a named, labeled
centralized-training/decentralized-execution variant — named, never
smuggled).
LLM hierarchies: an LLM planner ABOVE the seam (it would issue
ORDERS through the existing authority law, never touch candidate
selection) would be a fourth engine label — "LLM Planner (model,
version)" — scored by the same five gates, with the honesty law
that no inference cost or capability claim is ever fabricated.
Documented, not started: the sim's zero-RNG law and the six-ledger
digest force ANY stochastic planner to carry its OWN seeded stream,
like the random and PPO arms do; without that, replay determinism
dies and no LLM result is checkable at all.

## 8. Publication path

The research-paper foundation lives in deliverables/ (hypothesis,
design, baselines, figures, failure analysis, honest novelty
assessment). The honest novelty claim so far is METHODOLOGICAL,
not algorithmic: a fully auditable, digest-pinned multi-robot
coordination benchmark in which the OBSERVATION law, the AUTHORITY
law and the VERIFICATION law are first-class experimental
treatments — plus the finding that a stable learner still
faithfully re-lears the hand-written law's holes. What is still
owed before "coordination learning improves missions" can be
claimed: held-out generalization across MORE stage families than
these five (the count is THIRTEEN hand-built families now — still
not a distribution), seeds beyond n=3 per family, and a statistical
protocol the uncertainty.json format can actually support.
PAID by entry 38 (finalization, NOT research): the class submission
AUDITED against the brief — 8/8 requirements met on committed
evidence, TWO real defects found and RECORDED (three junk tag
lines inside the submitted report; the gate battery invoking
rl_energy_audit with a flag it never had, the usage error riding
TWO committed logs unnoticed); the CONSOLIDATED results + the
experiment TABLE (deliverables/research_results.md); the NEXT-PHASE
PROPOSAL (deliverables/next_phase_proposal.md). A proposal is a
PROPOSAL: nothing in it is built until a future entry commits its
DESIGN section FIRST (entry-32 law) and the author rules on its
named law decisions.
