# Research results, entries 30–40 — consolidated summary (entry 38, 2026-11-29; entry-40 addendum §8, 2026-12-01)

CONVENTION (unchanged from the paper draft): every number below
already lives in a committed `out/` run dir, a committed checkpoint
sidecar, or a DESIGN measured section — NOTHING here is regenerated
or re-narrated for this document. This is a CONSOLIDATION, not a
new measurement. Claims are sorted by how hard the evidence is, not
by how nice they read: ESTABLISHED (replicated, digest-pinned,
multi-arm), NEGATIVE (a clean null), LIMITED/SUGGESTIVE (n=3 or
one-stage or one-factor), UNRESOLVED, plus validity threats and the
evidence a venue would want. Nothing here overstates the paper
draft (§6–§7); where the two could disagree, the paper draft's
narrower wording wins.

## 1. ESTABLISHED (measured, replicated at digest level)

* **PPO closes the coordination benchmark and is faster at every
  stage.** 3 seeds, 20 arms × 5 stages (h1/h2 HELD-OUT) × 2 runs =
  200 rows, all five gates OK, digests identical across the pair:
  paired Δ vs rule_based = [−20,−20,−20,−20,−20] INCLUDING both
  held-outs; all seven PPO-family runs digest-IDENTICAL per stage.
  The hand-set parallel law's 270 s b-trap closes at 60 s at every
  trained seed. (entry 34)
* **Learning bought TIME, not feasibility.** ppo_init (same MLP
  class, ZERO episodes) is also 5/5 but +320 s and 269 hold rows;
  training success is SATURATED at 1.00 from episode 1 on train
  stages. (entry 34)
* **The −20 s is real work on the same objective.** Every
  successful arm latches EXACTLY ONE site-confirm by the same
  authority (c2); the energy invoice splits at the goal latch:
  stage a ΔWh +79.7 = −1.7 PRE-latch + 81.4 POST-latch (optional
  push work the clock bills, the objective does not); at stage b
  PPO is both faster AND −89 Wh. (entry 35 audit)
* **Q-learning's failure mode has a measured mechanism.** Stall
  (a stalling policy manufactures ~60× its own training data) ×
  off-policy max at γ=1: 5/6 training runs diverged (‖θ‖ to 1e21,
  40–47k updates/ep vs 3.6k stable); the SHUFFLED-terminal control
  diverged too, so the reward is not the culprit. (entry 31)
* **The SARSA target fixes divergence, not competence.** ONE
  variable (`td_target`): 5/6 → 0/6 diverged, 15/15 eval success,
  but b [+190,+190,0] — two seeds re-learned the hand-set law
  DIGEST-IDENTICALLY, its b-hole included. Stability ≠ superiority.
  (entry 32)
* **b's difficulty was localized by audit, not trained around
  blindly.** Armedness is invisible BY LAW pre-order (the suitable
  hand is strictly farther on every visible axis); the 190 s cliff
  is ONE fork (post-ban HOLD-vs-DIVERT) already covered by the
  observation; the 8-param class EXPRESSES the b-optimal answer —
  a committed θ (rl:2) executes it. (entry 33)
* **The transfer generalizes both ways.** g2 (two-factor, recorded):
  rule NEVER, all three PPO seeds close at 200 — the deliverable-
  chain choice the rule misses. g5: the wait-vs-divert POLARITY
  inversion transfers the failure — ppo seed 0 pays 270 s; the
  b-lesson carries no polarity metadata. −20 transfers where the
  rule pays (g3/g4); g1 ties. (entry 35)
* **Energy CAN gate the mandatory outcome, and every pre-existing
  policy is blind to it.** Stage e1 (armed 80 Wh push = the ONLY
  open; two hands EXACTLY 250 m): cliff 86 ok / 84 NEVER, three
  ledgers at once, dead runs CHEAPER Wh (NEVER is never a saving);
  rule/weights pick rover_a at EVERY pack, while random:0 AND all
  four PPO families INCLUDING ppo_init pick rover_b at every pack,
  DIGEST-IDENTICAL per pack — survival by CONSTANT. (entry 36)
* **A battery-crossover training distribution produces genuine
  battery-conditioned selection, at held-out values.** ppo_bc names
  the pack-feasible hand on 4/4 held-out crossover pairs at EVERY
  seed and flips 2/2 on every mirrored exchange (12/12, 6/6); the
  channel-removed twin ppo_bh does NEITHER (6/12, 0/6) and trains
  to 51.7/48.8/49.2% (a coin flip) vs 90.2/89.5/90.1% — the channel
  is CAUSALLY load-bearing. DRAW LAW re-verified over ALL 27,606
  training episodes (0 mismatches; held-out pairs never drawn).
  (entry 37)
* **…and the same instrument refuses to over-credit it.** The
  one-line feasibility rule feas (reads the lawfully visible pack
  against the single-source 85.0 Wh bill) TIES ppo_bc on 4/4 + 2/2
  + cliff-grid behavior (13/18 per-cell agreement); bc's only
  systematic divergence is the REFUSE case (60,70): feas HOLDS
  (0 task / 0 SHUTDOWN rows), bc tasks anyway at two seeds. The
  entry-37 claim is resource awareness LEARNED, never learning-
  beats-reading. (entry 37)
* **The instrument's claims hold for learned arms**: digest-pinned
  determinism (norm stats as plain-JSON arithmetic + deterministic
  masked argmax — a trained policy replays byte-identically through
  the SHIPPED loader); the information law enforced at three points
  (construction, vectorizer hidden-key invariance, digest replay);
  five gates green on EVERY committed grid row across entries
  30–37 (200 + 392 + 88 + 214 + 576 rows at entries 34–37 alone,
  ZERO authority failures).

## 2. NEGATIVE (clean nulls, each with the design that killed it)

* γ/λ credit-HORIZON ablation: digest-IDENTICAL to γ=1/λ=.95 at
  every stage — episodes are 2.5–3.7 decisions; the linear failure
  was VALUE RESOLUTION at a 0.09-unit margin, not horizon. (34)
* ppo_ev — SEEING energy via hello-beacon (real byte cost): 18/18
  stage×seed pairs digest-IDENTICAL to the blind nets; and on e1
  (battery visible at a MANDATORY decision) ev_choice_tracks_pack
  == FALSE at every pack. Visibility without decision-dependence
  buys nothing — entry 37 then BOUNDED this null: it held for
  policies no objective ever forced to read. (35, 36)
* Budget-vs-selection: FLAT. {600..100} Wh: zero deaths; {80,60,40}:
  rover_b SHUTS DOWN mid-push AFTER the latch for every push-basin
  arm — success stays 1.0. Success-vs-budget cannot rank policies
  by resource reliability in that family; e1 changed only where
  the death lands. (35, 36)
* NO PPO win over the readable-number rule anywhere measured; no
  energy-efficiency claim survives the mandatory/optional split.
  (35, 37)
* qlearn: training was a VARIANCE source (paired vs own init:
  regress 5/5→1/5, regress 5/5→0/5, improve 0/5→5/5); rule_based
  remained the only 5/5 arm at entry 31. (31)
* The random-legal null still WINS individual stages (b at 60 s
  by one draw; entry-30 b as well) — "null hands still deal" is a
  standing control result, not an anecdote. (30, 34)

## 3. LIMITED / SUGGESTIVE (stated at their size)

* ppo_ra (energy PRICED −0.05/Wh): the ONLY outcome change is g5
  — 3/3 seeds divert vs ppo's 2/3. n=3: SUGGESTIVE, NOT
  ESTABLISHED. (35)
* The entry-37 capability result: n=3 seeds, TWO hand-built stage
  families (e2/e2h), 6 held-out pairs (4 crossovers). The parity
  with feas is the load-bearing half and is itself n=3. (37)
* e1's cliff bracket (predicted ~83.4, measured ~84.6) is a
  property of ONE deterministic stage's declared draw model. (36)
* g2 is a TWO-FACTOR stage (distance × resulting-reachability),
  recorded as such at certification. (35)
* Inference cost (select_ms 0.40–0.56 vs 0.002–0.014 linear) is
  measured for THESE nets only. (34)

## 4. UNRESOLVED (open questions, each with the experiment named)

* THE REFUSE CASE: can any training condition teach "nobody can
  pay" (bc tasks at (60,70) where feas HOLDS)? — entry 37's named
  next fork.
* POLARITY: train-on-g5/test-on-b at 10+ seeds — the b-lesson-
  without-polarity failure has a named fix candidate (the g5
  polarity experiment, carried since entry 35).
* What does LEARNING buy over READING on any task in this family?
  Measured so far: on the read-the-number task, nothing. A win
  requires a task where the rule is not writable in one line —
  candidates: multi-agent verification (Part 3 proposal),
  capability-mismatched fleets (ROADMAP §3), mesh forwarding
  (ROADMAP §5).
* Seeds beyond n=3 with an intervals protocol (uncertainty.json
  format exists; paired deltas with NEVERs unaveraged).
* Energy-awareness beyond the single 85 Wh bill (varied bills,
  varied distance — the e2 family is one bill shape).
* Multi-agent credit (two learners, separate seeds, no
  centralized signal, named CTDE variant) — ROADMAP §7, gated on
  the single-learner result, which is now solid.

## 5. THREATS TO VALIDITY (what the manuscript must carry, in the
open — inherited verbatim from paper §7 plus entry 38's audit)

* THIRTEEN hand-built stage families (a–h2, g*, ra_*, e1/e2/e2h)
  are a BENCHMARK, not a distribution; every stage is
  DETERMINISTIC — "independent samples" means training seeds, not
  env stochasticity.
* NO tuning after results, selection rule NONE — no cherry-picking,
  but also: a tuned/searched PPO could behave differently; this
  thread compares what a fixed recipe does.
* ra_*/e2h stages differ from their parents by declared beacon
  bytes; blind-vs-visible comparisons ride the PAIRING law, never
  raw cross-family numbers. On a battery grid, cross-pair digest
  IDENTITY would prove the AIR never carried the pair — behavior
  rides CHOICES.
* Digest-proven "constant" results (pack-blindness) are statements
  about the six checkpoint families + seeded randoms, NOT theorems
  about learners — entry 37's treated family READ the pack, which
  is why both statements are carried.
* Corrections rode WITH the measurement, never silent: entry 36
  design errors + one loader law; entry 37 two grid-label count
  typos + one SCENARIOS.md wording error; entry 38 found THREE
  JUNK TAG LINES at the class report's tail (class_rl_report.md
  §12.5 erratum — an erratum INSIDE the submitted document, which
  no figure auditor could catch because it is report TEXT).
* Figures are GEOMETRY+honesty audited (51 + 47 items, expectations
  DERIVED from committed rows) but NO SESSION has had an image
  ENCODER — including entry 38 (re-confirmed). The author's EYEBALL
  PASS on all 24 deliverables figures + the demo video remains
  OWED; see deliverables/submission_audit.md for the external-
  inspection list and checklist.
* n=3 seeds per family everywhere; the paper leads with the g5
  limitation, not with the win.

## 6. EVIDENCE NEEDED FOR PUBLICATION

1. 10+ seeds on the load-bearing contrasts (PPO-vs-rule paired Δs;
   bc-vs-feas parity; the g5 fix candidates) with an intervals
   protocol the uncertainty.json format supports.
2. The g5 POLARITY experiment and the REFUSE-case experiment named
   in §4 (either answer is publishable; the protocol is designed).
3. A related-work pass (the outline's §2 is an outline, not done) —
   especially MARL-comms and authority/delegation literatures, to
   convert "defensible" novelty into CITED positioning.
4. One external MARL baseline OR an explicit benchmark-paper
   framing (the instrument IS the contribution — the draft already
   claims it that way).
5. The author eyeball pass (§5) + code/evidence availability: the
   out/ dirs are gitignored; a submission package needs them
   archived or mirrored, with the tool list from RUN.md.
6. Reproduction: RUN.md STAGE-C (now version-pinned) must run on a
   clean machine end-to-end — currently only ever run on this one.

## 7. THE TABLE (experiment | arms | baselines | eval | seeds |
supported conclusion — conclusions carry their size)

| # | experiment | treated arm(s) | baseline(s) | eval condition | seeds | supported conclusion |
|---|---|---|---|---|---|---|
| 30 | benchmark certification (NO learner) | inline, rule_based, hand-set weights, random | — | 5 rl_coord stages × 6 arms × 5 gates, 30 rows; §12.9.8 training gate | det. + random draws | stages DISCRIMINATE before any training (weights beats rule 4/5, dies at b; random beats both at b); training LICENSED |
| 31 | masked Q (linear, γ=1) | qlearn:0/1/2 | rule, weights, random, untrained init | 5 stages × 14 arms × 2 runs = 150 rows, 75 digests | 3 + 3 shuffled controls | trained arm 5/15; 5/6 runs DIVERGED via stall×max; one seed beats rule; training = variance source |
| 32 | SARSA (target ONLY changed) | sarsa ×6 | same + qlearn | 240 eval rows, 120 digests; e31 digests re-verified | 3 + controls | divergence 5/6→0/6; 15/15 success; NO superiority (b +190,+190,0); 2 seeds re-learn the hand-set law digest-identically |
| 33 | b-stage OBSERVATION-vs-REPRESENTATION audit (read-only) | none (obs-spy + θ replay) | committed 24-arm B grid | digest-identical replay; per-decision θ scores reproduce every recorded choice | n/a | armedness UNOBSERVABLE by law pre-order; the cliff is ONE visible fork; 1/6 θ acts on it; class CAN express b-optimal |
| 34 | PPO (first MLP) | ppo ×3 | rule, weights, random ×3, qlearn ×3, sarsa ×3, ppo_init | 5 stages (h1/h2 HELD-OUT) × 20 arms × 2 = 200 rows, digest-identical pairs | 3 | 5/5 + [−20]×5 vs rule; family digest-identical; b-trap closed every seed; TIME-only win (Wh + inference cost worse) |
| 34b | γ/λ ablation + init control | ppo_g99 ×2, ppo_l100 ×2, ppo_init | same grid | same grid | 2, 2, 1 | NULL: digest-identical; linear failure = value RESOLUTION (0.09), not horizon |
| 35 | energy AUDIT of the win | none (read-only) | entry-34's 100 rows | re-run BYTE-IDENTICAL + ledger decomposition | n/a | objective identity holds; ΔWh splits at latch — the gap is OPTIONAL work |
| 35 | generalization g1–g5 | ppo ×3 | rule, weights, random, init | 10 stages × 13 arms × 2 = 392 rows, digests identical | 3 | −20 transfers where rule pays; g2 rule-NEVER vs PPO 3/3 (strongest positive); g5 polarity FAILURE transfers |
| 35 | resource PRICING | ppo_ra ×3 (−0.05/Wh) | committed ppo_v1 family | same grid family; pairing law vs parents | 3 | g5-only outcome change 3/3 vs 2/3 — SUGGESTIVE at n=3 |
| 35 | resource VISIBILITY | ppo_ev ×3 (hello-beacon) | committed ppo_v1 on ra_* mirrors | 18 stage×seed pairs | 3 | NEGATIVE: 18/18 digest-IDENTICAL — seeing ≠ using |
| 35 | budget sweep | (arms unchanged; battery the ONLY mutated field) | — | 55+33 rows, {600..40} Wh | det. | success-vs-budget FLAT; deaths land on OPTIONAL post-latch work |
| 36 | mandatory-leg energy crossover (e1) | 16-arm baseline + 7-arm × 13-pack sweep | all existing families incl. ppo_ev, ppo_init | 32 + 182 rows, five gates, NEW ledger-arithmetic gate | 3 (nets) | cliff 86 ok/84 NEVER; EVERY pre-existing family a digest-proven CONSTANT at the cliff |
| 37 | battery-CROSSOVER training (e2/e2h) | ppo_bc ×3; ppo_bh (blind twin) ×3 | feas (reads the 85 bill), fixed_a/fixed_b, every existing family; e1 unchanged cliff grid | grids A 150×2 + B 117×2 + C 21×2 = 576 rows; 6 HELD-OUT pairs never drawn | 3 + 3 | bc 4/4×3 + flips 2/2×3 (LEARNED); bh 2/4+0/2, trains 49% (channel load-bearing); feas TIES bc on every axis; bc misses the REFUSE case |
| 38 | class-submission finalization AUDIT (no experiment) | — | the 8 brief requirements | deliverables + gates + video decode + render sweep | n/a | audit in submission_audit.md; report-tail defect FOUND+FILLED (erratum §12.5); body page-count borderline at standard render settings |

## 8. ENTRY 40 ADDENDUM (2026-12-01) — ten seeds + the first
## held-out generalization family (pre-registered DESIGN §12.9.18;
## measured §12.9.18b; NOTHING above retracted — statuses UPGRADE)

ESTABLISHED (added): (E40-a) PPO stage-b reliability at TEN seeds:
all paired deltas ppo-rule_based IDENTICAL at -20.0 s (exact Wilcoxon/
sign p=0.00195, HL -20.0, frac-neg CI(0.692,1.0)) — the n=3 result
replicates without ONE seed breaking step. (E40-b) battery-crossover
capability at n=10: 10/10 ppo_bc seeds 4/4 (CI 0.692-1.0); pack-blind
ppo 2/4 on ALL ten seeds (the RELATION is what training added, not
the stage knowledge). (E40-c) GENERALIZATION SPLITS BY FACTOR on four
NEW certified stages (energy-factor e60/e100 move the mandatory-push
bill ±20 Wh; geometry-factor d180/d300 move the legs): trap-clean
per stage e60 10/10, e100 0/10, d180 10/10, d300 8/10; d-family
RELATIONAL (8/10); e-family MEMORIZED per the frozen rule — BUT the
decomposition is the finding: EVERY sign-flip crossover trap (the
pairs built so a memorized threshold MUST flip sign) is clean at
EVERY seed; the only failure anywhere is the BOTH-INFEASIBLE REFUSE
cell (85,90) where bc tasks and dies and the pure-relational R fails
by law — the training draw never shows a pair nobody can pay. So:
relational pack-reading TRANSFERS to unseen bills/geometry; DECLINING
does not (never trained). (E40-d) the frozen-85.0 heuristic fails
e2v in the pre-declared SIGN-FLIPPED direction — lost work at the
low-bill stage, DEATH at the high-bill stage; the bill was never
re-fit (freeze law); a memorized threshold cannot know which error
it is making.

LIMITED (updated): g5 polarity pricing — ppo_ra still n=3 (NOT
re-trained this entry); the ppo SIDE is now n=10 and 4/10 still
finish the inverted stage at 270 s: the habit at ten seeds.

UNRESOLVED (updated): the REFUSE-case gap is re-measured at n=10
(0/10 HOLD at (60,70); every seed tasks at e100's (85,90) and dies)
— it is now the NAMED BLOCKER for the energy factor, with its next
experiment named and certified-ready (draws CONTAINING both-
infeasible pairs, truth licensed per numeral by the committed cert
brackets). qlearn/sarsa seeds 3..9: NOT RUN (author scope), cost
recorded (~9,600 s).

TABLE row for entry 40:

| # | experiment | treated arm(s) | baseline(s) | eval condition | seeds | supported conclusion |
|---|---|---|---|---|---|---|
| 40 | ten-seed replication + held-out e2v generalization (PRE-REGISTERED) | ppo x7 NEW, ppo_bc x7 NEW (frozen 6144-dec budget) | rule, feas (frozen 85.0 bill), fixed_a/b, random, ppo_init, bh(n=3), all committed families | 8 grids x2 = 2,716 rows/run, five gates every row, digest identity row-for-row; 4 NEW certified stages; 118 cert rows; exact stats SELF-VERIFIED before results | 10 (ppo, ppo_bc); others as declared | H1 ESTABLISHED (-20.0 s x10); H2 LEARNED-at-n=10 (10/10); H3 factor-conditional (relational transfer 10/10/10/8; REFUSE gap = the only generalization failure); H4 frozen-bill sign-flipped failure = the measurement |

THREATS (added): factor-conditional verdicts must be worded as such
(MEMORIZED/RELATIONAL are NOT global learner labels on this bench-
mark); n=10 = ten points, not a distribution (CIs printed with
every k/10); the e2v stages are FOUR hand-set-arms-certified maps —
the benchmark is now 17 stage-families, still not a distribution;
the 7 new figures join the EYEBALL PASS debt (25-figure corpus).
