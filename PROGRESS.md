# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-29, closing entry 37: DOES PPO LEARN RESOURCE-AWARE
SELECTION? YES — IT READS THE HELD-OUT PACK AND FLIPS WITH IT — AND
IT TIES THE ONE-LINE RULE THAT READS THE SAME NUMBER. The pre-
declared §12.9.14b follow-up EXECUTED (DESIGN §12.9.15 committed
FIRST, §12.9.15b carries every measured number; the entry-36 line
finally converts BLIND into CAPABILITY — the first POSITIVE result
in the RL thread after the entry-35/36 nulls — WITH its honest
ceiling measured in the same entry).

THE DESIGN, one variable at a time: scenarios/rl_coord_e2.yaml is
e1's CERTIFIED mechanism (slab over the only site, armed 80 Wh push,
both hands 250.0 m, hello_battery ON) with rover_b's NOMINAL pack at
150 Wh — the unmutated (150,150) baseline is the BOTH-SUFFICIENT
control, and which hand is pack-RISKY FLIPS with the battery pair,
so every constant is right on exactly HALF the pairs; e2h is the
ONE-knob mirror (`hello_battery: false`, loader pairs battery_watch
OFF, no candidate ever carries battery_wh — pinned). TRAINING:
ppo_bc draws the pair per episode from a declared 12-pair list ON
e2 (battery channel via cand_extra; base REWARD — entry 35's
PRICING NOT moved); ppo_bh is the HIDDEN TWIN on e2h — ONE
observation key apart, same class/reward/seam, ALL six at the
matched 6144-decision budget. SIX pairs HELD-OUT (four crossovers
at unseen values + (150,150) + (60,70) both-insufficient), NEVER
drawn. Hand-set arms make the shortcuts MEASURABLE: fixed_a/
fixed_b constants and feas — a battery-FEASIBILITY heuristic that
READS the lawfully visible pack against the single-source 85.0 Wh
bill (rl_train.FEAS_BILL).

MEASURED (576 rows: A 25 arms x 6 pairs x2 + B 9 new arms x entry
36's UN-CHANGED 13-pack e1 grid x2 + C 7 arms x 3 pairs x2; ALL
FIVE gates OK EVERY ROW; digest identity 150/117/21 per pair-run
WITH the recorded honesty note that cross-pair digest IDENTITY
would prove the AIR never carried the pair — behavior rides
CHOICES; ZERO authority failures). DECISION PROTOCOL, in order:
(a) LEARNED — choice_tracks_pack: feas 4/4 and ppo_bc 4/4 AT EVERY
SEED on the held-out crossovers; the mirrored-exchange counter-
factual flips 2/2 for both; the ppo_bh BLIND TWIN sits at 2/4 and
0/2 exactly like every pre-existing family — and ppo_bh trains to
51.7/48.8/49.2% (a COIN FLIP) vs ppo_bc's 90.2/89.5/90.1% with
last-20 windows 20/20: the channel is CAUSALLY load-bearing.
Entry 35/36's SEEING-null stands BOUNDED: it held because no
objective ever forced the read. (b) SURVIVAL IS NOT CREDIT — on
GRID-B the new fixed_a arm reproduces the committed [86 ok .. 84
fail] cliff while feas/fixed_b/ppo_bc/ppo_bh ALL "never fail": the
discriminator is the CHOICE columns, never success (the design's
warned trap, caught by construction). (c) vs THE RULE THAT READS:
NO WIN — feas ties 4/4 + 2/2 + cliff behavior, 13/18 per-cell
agreement; bc's only systematic divergence is the REFUSE case
(60,70 — nobody can pay): feas HOLDS (0 task rows, 0 SHUTDOWN
rows — HOLD != DIE reads in the ledgers), bc tasks anyway at two
seeds. CHANNEL PRICE: +7513.3..+7570.7 bytes per matched row-pair,
ALL of it HELLO bytes, sends +0.0. TRAPS: 66 dead rows, 42 cheaper
than survivors (NEVER is never a saving). DRAW LAW re-verified
from the committed episodes.csv over ALL 27,606 episodes (0
mismatches; held-out never drawn).

CORRECTIONS recorded WITH the measurement, never silent: GRID-B's
design label said "7 arms/91 rows" but ENUMERATES 9 (117 ran);
GRID-C said 18 but 7x3 = 21 ran; SCENARIOS.md's e1 line said "the
retry to rover_b misses the clock" — the uav NEVER re-consults a
dispatched site, a doomed push ends in SILENCE (now pinned by
test). Figures: 7 new (E37_FIGURES_OK) audited by tools/
rl_e37_figcheck.py E37_FIGCHECK_OK (47 items) — every expectation
DERIVED from committed rows (117 markers vs 117 rows; hatches
1/1+30/30+12/12; timeline 6/6+1/1+5/5) — and the AUDITOR caught
its OWN bugs a third time: scatter stores marker paths at HALF
canonical scale (probed; exact comparison counted 0/6 on a RIGHT
figure), a 6-vs-3 curve expectation, and its mirror of the footer
placement drifted from the figure module — now the auditor CALLS
the figure's own place_footer (ONE source of truth). HONEST LIMIT
UNCHANGED: this session's Read has NO image encoder either — the
EYEBALL PASS on all EIGHTEEN figures stays OWED, restated never
glossed.

WHAT LANDED: scenarios/rl_coord_e2.yaml + e2h (mirror-pinned by
direct loaded-scenario comparison); tests/test_rl_e2.py (CERTIFI-
CATION five facts as tests + mirror law); tools/rl_experiment.py
arms ppo_bc/ppo_bh/fixed_a/fixed_b/feas + pairing-guard refusal
(ppo_bc on e2h RAISES naming battery_wh BEFORE rollout); policy.py
FixedPolicy/FeasPolicy (POLICY gate 25->31 — fixed names ONLY its
rover, waits when illegal, never falls back; feas READS the bill,
WAITs when nobody can pay, RAISES without the number);
rl_budget_sweep.py PAIR mode (--pairs "a_b",... mutates BOTH packs
as ONE grid value; RL_BUDGET_SWEEP_OK 4->5: PAIR MUTATION REAL AND
RECORDED + BATTERY FIELDS OUTSIDE THE GRID EQUAL THE YAML; single-
mode re-proven BYTE-IDENTICAL to entry 36's committed rows);
rl_ppo.py families ppo_bc/ppo_bh + E2_DRAWS (PPO_TRAIN 16->20);
tools/rl_e37_report.py (E37_REPORT_OK 7) + rl_e37_figures.py +
rl_e37_figcheck.py + run_grids/run_figs/run_gates_e37.sh; six
COMMITTED checkpoints ppo_{bc,bh}_v1_s{0,1,2}.*; docs by role +
deliverables (class report §12 appendix + §9 reproduce; paper
draft §5d + novelty/owed/threats updated to the POSITIVE-AND-
TIED answer); 6 new figures in deliverables/figures (18 total).

REGRESSIONS (close battery): all src gates UNCHANGED — WORLD 17 /
COMMS 14 / ROLLOUT 19 / CAPABILITY 11 / AGENT 44 / UAV 57 / C2 27 /
AUTHORITY 26 / RUN_MISSION 45 / OBSERVE 21 / CHECK 19 — POLICY 31
(only moved arm: the hand-set classes); RL_EXPERIMENT 15->18 /
RL_TRAIN 16 / RL_BPROBE 7; EVERY isaac CPU gate UNCHANGED
(MANIFEST 15 / PIXEL 18 / DETECTIONS 25 / OFFLINE 9 / BATCH_CHECK
11 / REPLAY 30 / ENCODE 13 / PRESENT 10 / LIVE_SEAM 29 / VP 48 /
STREAM 16 / UI 20 / LAW 16 / GFX 10 — the battery now runs
--gfx-check with the pxr-only venv python: bare python HAS NO pxr
and the gate's OWN refusal was the first battery's FAIL line;
script fixed, VIEW_GFX_CHECK_OK this run). system pytest 300
collected: 294 PASSED, 6 skipped (5 ffmpeg + the honest sb3
importorskip) — +14 vs entry 36; .venv-rl RL-thread tests (ppo +
experiment + e2 + train — superset of entry 36's 2-file pair):
51 passed. GATE-LOG INCIDENT recorded IN the log itself: the
battery's venv PPO section and a mistakenly-launched DUPLICATE of
the same cmd wrote out/gates_e37_20261129.log CONCURRENTLY and
interleaved (two verdict lines); the log was truncated at the
section header and the section re-executed ONCE cleanly — no other
gate affected. NOTHING historical moved: entry-34/35/36 rows,
checkpoints, figures ride VERBATIM (the new tools READ them); e1's
committed grid UN-CHANGED as the evaluation target; no pinned
scenario/digest/threshold/evidence-check touched; CPU-only, GPU
NEVER touched, Strata untouched.

EVIDENCE (out/, gitignored, named in DESIGN §12.9.15b): e37_grid_
dirs.txt pins the six run dirs (A1/A2 ..._024322/_024651, B1/B2
..._025024/_025318, C1/C2 ..._025609/_025637) + e37_grid_*.log per
run; e37_report_run.log + e37_report.json (inside A1);
e37_train_ppo_{bc,bh}_v1_s{0,1,2}.log; e37_ppo_selfcheck.log +
the appended clean section in gates_e37_20261129.log; rl_e37_figs/
(7 PNGs, copies in deliverables/figures); e37_certify_20261128.log;
gates_e37_20261129.log.

NEXT (the author's decision points — NOT pre-committed):
1. LOOK AT ALL EIGHTEEN FIGURES (the audits are green — 51 items
   over the e35/e36 set, 47 over the e37 set — but sessions keep
   lacking an image encoder) and report anything geometry missed.
2. SEEDS BEYOND n=3 + an intervals protocol — entry 37's (a)
   verdict is 12/12+6/6 at 3 seeds and the feas PARITY is the
   load-bearing negative half; both deserve more draws before
   they harden into a law.
3. THE REFUSE-CASE GAP is the natural next fork: ppo_bc tasks at
   (60,70) where feas HOLDS — can any training condition teach
   "nobody can pay" without pricing (which entry 35 showed does
   little)?
4. The g5 POLARITY experiment (entry 35, still open): 10+ seeds,
   train-on-g5-test-on-b.
5. The Stage-B GPU debt (cam2_blind_u ONE capture) stays owed to
   an author window; the renderer stays DONE.
