# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-28, closing entry 36: THE FIGURES WERE REVIEWED
WITHOUT EYES, AND THE LINE GOT ITS FIRST MANDATORY-LEG ENERGY
CROSSOVER — AT WHICH EVERY EXISTING POLICY IS PACK-BLIND. Two
halves, both pre-committed BEFORE any row (DESIGN §12.9.14, law
design committed FIRST; §12.9.14b carries every measured number).
(1) FIGURE REVIEW: `tools/rl_e36_figcheck.py` REBUILDS all eleven
figures (six e35 + five new e36) from their COMMITTED inputs
(save() redirected — no PNG rewritten, no value touched) and
MEASURES THE RENDER: text collisions, off-figure text, legend/
marker/color distinctness, unit labels, and honesty invariants
DERIVED FROM THE COMMITTED ROWS (NEVER sets, SHUTDOWN marker
counts, pre/post-latch splits recomputed, never hand-counted). It
caught 16 real e35 defects + 5 e36 defects — all fixed
PRESENTATION-ONLY — and ONE BUG IN ITSELF (it demanded the no-
saving text in a subtitle; the figure carries it in a panel title:
the audit followed the figure). E36_FIGCHECK_OK (51 items),
exit-gated. HONEST LIMIT: no image encoder this session — the
audit is GEOMETRIC; the AUTHOR EYEBALL PASS IS OWED.
(2) THE EXPERIMENT: `scenarios/rl_coord_e1.yaml` — a wreck slab
over the ONLY site blocks the UAV's eye; the ONLY way to open it
is an ARMED push (`push_debris {secs:40, wh:80, lane_r_m:12}`), so
the MANDATORY leg itself bills ~85 Wh; TWO lawful hands sit EXACTLY
250.0 m from the site (the cost of a choice is the rover's PACK,
not the map); rover_a's `battery_wh` is the ONE swept knob;
hello_battery is ON, so the pack is LAWFULLY visible.
CERTIFICATION killed TWO design errors (a lane-less survey is
UNARMED and REJECTS; an unoccluded site closes on the UAV'S OWN
eye) AND the loader refused the corrected spawn — its shoveled-
plane law checks ARMED rovers against the REAL terrain map even
for empty-world scenarios (run_mission.py:163 vs rollout.py:289;
stage a passes only because its armed rover spawns on a bump) —
rover_b moved to (-249.392, 17.445), STILL 250.0 m (CORRECTIONS
#1/#2, recorded with the design, not after it).

MEASURED (GRID-4 16 arms × 2 runs + SWEEP-e1 13 packs × 7 arms ×
2 = 182 rows; ALL five gates OK EVERY ROW; PAIRS DIGEST-IDENTICAL;
ZERO authority failures): at the baseline pack 150 NOTHING
discriminates — every arm closes 200.0 s; the ONE decision splits
two digest groups (rover_a-pickers 53b3b5e59a69 vs rover_b-pickers
e81753a05798; the 408-byte delta rides HELLO battery NUMERALS —
non-HELLO bytes identical at 864), and the paired TIME delta
[0,0,0] must NOT be read as behavior-identity. BELOW THE CLIFF:
rule/weights pick rover_a at EVERY pack and NEVER at ≤84
(certification scan: 86 ok / 85 fail; at 86 the pack drains to
0.00 EXACTLY at the goal tick) — the death IS the objective in
THREE ledgers at once (goal None; world_edits 0, the slab STAYS;
SHUTDOWN rover_a mid-PUSH carrying wh_capacity in its row), the
retry misses the 300 s clock, AND the doomed run spends FEWER Wh
(94.17 at 84 vs 96.82 at 86) — failure UN-mistakable for saving,
pinned by test AND figure. THE HEADLINE NULL: random:0 AND ALL
FOUR PPO families pick rover_b at EVERY pack 150→40, DIGEST-
IDENTICAL per pack across families INCLUDING untrained ppo_init —
survival by CONSTANT, not awareness; ppo_ev (battery-VISIBLE on a
MANDATORY decision, first time) is digest-identical to blind ppo
at EVERY pack: ev_choice_tracks_pack == FALSE. SEEING a resource
that GATES the objective changed behavior ZERO times — entry 35's
null, now decisive. DECISION PROTOCOL answered IN ORDER (brief
§5): (a) the crossover EXISTS; (b) NO existing policy conditions
on the pack; (c) documented LIMITATION + a PRE-DECLARED pack-
AUGMENTED training proposal (§12.9.14b — per-episode pack draws
{40..150}, same class/reward/seam, evaluated on THIS committed
grid, measured brackets as target) — NOT run this entry; NO
tuning.

WHAT LANDED (all CPU-only; no src/ file moved — every gate count
UNCHANGED):
* NEW unpinned stage scenarios/rl_coord_e1.yaml + tests/
  test_rl_e1.py (6 pins: loader pairing, the CHOICE law (the rule
  must pick the pack-risky hand at EVERY pack or the stage
  measures nothing), the CROSSOVER law from the COMMITTED draw
  model, NEVER≠saving, remaining battery == capacity − ledger
  spend (1e-4 band, stated), and the DEAD DRAFT rebuilt in memory
  so it stays dead).
* tools/rl_budget_sweep.py: --stages/--agent/--arms + per-row
  energy_pre_latch_wh (None for NEVER, documented), per-agent
  pre-latch + battery_left_at_latch/end, chosen_rover, shutdown_t,
  bytes/sends (+non-HELLO); RL_BUDGET_SWEEP_OK 3→4 (NEW "REMAINING
  BATTERY IS LEDGER ARITHMETIC").
* tools/rl_e36_report.py (E36_REPORT_OK, READ-ONLY roll-up:
  brackets, flip-families, rover_a fractions,
  ev_choice_tracks_pack FALSE) + out/e36_numbers_20261128.txt
  (every quoted number in one file).
* tools/rl_e36_figures.py (E36_FIGURES_OK, 5 figures →
  deliverables/figures/e36_*.png: success-vs-pack with MEASURED
  bracket spans, completion with hatched LABELED NEVER stubs,
  MANDATORY pre-latch energy + REMAINING pack (0.00-survivor
  annotated; dead rows hatched in BOTH panels), comms sends AND
  bytes, the rule-at-two-packs FAILURE TIMELINE in ledger events)
  + tools/rl_e36_figcheck.py (E36_FIGCHECK_OK 51 over ELEVEN
  figures; 21 presentation defects + 1 auditor bug; inputs PINNED
  to the committed dirs; palette carried unchanged from entry 35's
  validated five hues).
* docs: DESIGN §12.9.14 pre-declaration + CORRECTIONS #1/#2 +
  §12.9.14b MEASURED; SCENARIOS.md e1 with its FACTOR +
  certification + measured cliff; RUN.md entry-36 block + the
  sweep gate 3→4; README/NEXT_SESSION/PROGRESS; deliverables
  UPDATED WITHOUT TOUCHING THE SUBMITTED BODY (class report §11
  appendix + §9 reproduce; paper draft §5c + novelty/owed/threats
  updates: ELEVEN stages, still not a distribution).

REGRESSIONS (close battery, same day): all src gates UNCHANGED —
WORLD 17 / COMMS 14 / ROLLOUT 19 / CAPABILITY 11 / AGENT 44 / UAV
57 / C2 27 / AUTHORITY 26 / RUN_MISSION 45 / POLICY 25 / OBSERVE
21 / CHECK 19; RL tools RL_EXPERIMENT 15 / RL_TRAIN 16 / RL_BPROBE
7 / PPO_TRAIN 16 (venv); EVERY isaac CPU gate UNCHANGED (MANIFEST
15 / PIXEL 18 / DETECTIONS 25 / OFFLINE 9 / BATCH_CHECK 11 /
REPLAY 30 / ENCODE 13 / PRESENT 10 / LIVE_SEAM 29 / VP 48 /
STREAM 16 / UI 20 / LAW 16 / GFX 10 — every isaac digest
provably byte-identical: no isaac file touched). system pytest:
286 collected, 280 PASSED, 6 skipped (5 ffmpeg + the sb3-module
honest skip) — +6 vs entry 35 IS test_rl_e1; .venv-rl RL pair
RE-RUN AT CLOSE: 25 passed in 136 s. NOTHING historical moved:
entry-35 rows/figures/checkpoints ride VERBATIM (the sweep and
figure tools READ them); no pinned scenario/digest/threshold/
evidence-check touched; CPU-only, GPU NEVER touched, Strata
untouched.

EVIDENCE DIRS (out/, gitignored, named in DESIGN): e36_grid4_run1
/_run2 (logs e36_grid4_run1.log/_run2.log), rl_budget_sweep_
b150_..._20261128_181319 + _181556 (logs e36_sweep_run1.log/
_run2.log), ...181319/e36_report.json, rl_e36_figs/ (5 PNGs),
e36_figcheck_20261128.log, e36_numbers_20261128.txt, gates_e36
_*.log (the close battery).

NEXT (the author's decision points — NOT pre-committed):
1. LOOK AT ALL ELEVEN FIGURES (the mechanical audit is green at
   51 items but this session could not render images) and report
   any collision the geometry audit could not see.
2. THE PACK-AUGMENTED TRAINING PROPOSAL (§12.9.14b — PRE-DECLARED,
   not run): per-episode pack draws {40..150} on e1-family stages,
   same class/reward/seam, eval on the COMMITTED e1 grid; the
   measured brackets are the target. This is the ONLY experiment
   that converts "every existing policy is BLIND at the cliff"
   into a CAPABILITY claim (or into a second clean null).
3. The g5 POLARITY experiment (entry 35, still open): 10+ seeds,
   train-on-g5-test-on-b — pricing at n=3 stays SUGGESTIVE until
   then.
4. Seeds beyond n=3 + an intervals protocol for the paper
   (uncertainty.json keeps NEVERs unaveraged).
5. The Stage-B GPU debt (cam2_blind_u ONE capture) stays owed to
   an author window; the renderer stays DONE.
