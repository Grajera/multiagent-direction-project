# Entry 47 — RESULTS

All numbers are GENERATED (tools/e47_tables.py from the ledgers via
tools/e47_cert.py facts; tables.md is committed verbatim in
evidence/). 16 matched cells x 2 runs. Run-2 is the DIGEST-IDENTITY
apparatus proof (every cell identical run-for-run — E47_CERT_OK),
NOT an independent sample. No significance statistics anywhere: the
variation axis is the SCENARIO (4 independent maps), and the
deterministic report arms have no seed variance to census.

## Headline physics invariants (measured, not assumed)

- `goal_met` at EXACTLY 290.0 s in ALL 16 cells and every arm:
  selective communication moved the OPTIONAL channel only — the
  mandatory push->confirm->two_agents chain is byte-for-byte the
  x46 chain (cert asserts accept2:crash_n + >=2 distinct confirmers
  per cell).
- ZERO shutdowns anywhere (packs 150/150; energy is not this axis).
- ZERO answer-seam artifacts (no reject rows; ANSWER rows only as
  the shipped TASK-accept ACK).
- Hold cells carry ZERO comms rows mentioning crash_t — the withheld
  report exists ONLY as a decision row (+ the select-note with the
  arm's own reason and obs_sha).
- Knowledge propagation, per reporting cell (audited relay scan):
  the coordinator knows the hangar site from t~2 (its own inbox);
  c2 learns the SPAWN-EYE contact at t=100.220625 (the uav's upward
  relay queued through the whole uplink cut — the store-and-forward
  law measured again); on SOLO maps c2 additionally receives the
  walking reporter's contact at 160.3 (near) / 188.3 (far) and its
  CONFIRM report at 200.3 / 228.3 — and still never latches crash_t:
  c2 holds the single-reporter truth the two_agents law will never
  let latch. Grid-wide the report seam emitted 19 report rows and
  17 hold rows across the 12 knobbed cells — the interface went
  genuinely selective in BOTH directions (the entry-46 defect
  "0 withholds, all REPORT" is closed on this stage).

## What the arms did (per map; full 16-row table in
## evidence/e47_results_tables.md, T1)

SOLO maps (one claimant — the report's value is pure coverage):
- A/auto/B130(near only): the report seeds the coordinator's belief
  at t~2, TASK `task:rover_a:crash_t:stale` dispatches at 102
  (the HELLO-fix age law: 42 s -> the age rides the air,
  stale_s=42.0), the hand walks, resolves on the way
  (saw@158 near / @188 far), and the commanded dwell CREDITS WHILE
  WALKING: confirmed:crash_t at 198.0 (near) / 227.0 (far) — before
  arrival; walking-dwell law, inherited and re-observed.
- silent / B130(far): crash_t NEVER located: 0 wire rows, 0 tasks,
  0 confirmations — while rover_b's own eye had it all along
  (200.2 m on far maps; B130's 130 m criterion withheld it).
- price of reporting on solo: +4.97/+5.96 Wh rover_a drive, +1057/
  +918 non-HELLO bytes, +10..11 msgs attempted. Goal: unchanged.

CONTESTED maps (crash_s claims the hands at t=120 by the uav's own
eye — the shipped replace law pre-empts the mid-walk crash_t task):
- A/auto/B130(near): crash_t accepted at 103, walked ~45 m, then
  crash_s (dispatched 120, :stale 60.0) REPLACES it at 121-122 —
  rover_a NEVER saw crash_t (its resolve would come at ~158/~188),
  and NOBODY ever confirms crash_t there: the premature report's
  observable consequence is a TASK on the wire that gets
  overridden — misdirection with a ledger, not silence.
- the cost lands on the survey site: crash_s first-confirm 247.0
  (report cells) vs 235.0 (hold cells) = +12.0 s near / +10.0 s far,
  plus +1.08/+1.03 Wh wasted leg and ~+800 bytes.
- B130 on the far contested map holds (200.2 > 130) and scores the
  BEST cell of the family: 235.0 s survey closure, lowest drive,
  lowest bytes, and it is a REAL criterion (the same arm reported at
  111.8 and 1.4 m on the near map).

## A vs auto (the "does the knob itself cost anything" control)

Identical wire everywhere (bytes 26343/26343 etc.), identical
physics; the auto arm adds only decision rows (its report rows re-
confirm the shipped default's behavior). The wire cannot tell an
always-report policy from the shipped default — by law (check.py's
pair gate) and by measurement.

## The criterion is exercised BOTH directions

x47_c_B130 consults (from the notes ledger): rover_b crash_t
111.8 m -> REPORT; rover_a crash_s 217.9 m -> HOLD (consequence-free
here: the coordinator already holds crash_s from its own eye — the
withheld relay is redundant, labelled, and costs the cell 226 fewer
bytes); rover_b crash_n 1.4 m -> REPORT. x47_f_B130/x47_sf_B130:
200.2 m -> HOLD. A criterion that only ever fires one way is not a
criterion; here it flips at the planted decision boundary with 58 m
of margin.

## Negative results (loud, per the brief)

1. On x47_c (near contested), A, auto AND B130 behave IDENTICALLY:
   the only hangar consult sits at 111.8 m, always under the 130 m
   knob. On that cell the selective policy buys NOTHING over
   automatic reporting — reported as a result, not hidden.
2. On contested maps NO arm ever gets crash_t confirmed: the report
   "worked" (belief + task + walk) and the coordination timing
   destroyed the follow-through anyway. Blame attribution: the
   pre-emption is the uav's sorted-belief + replace law, not the
   rover's communication choice — the same law that made entry-43's
   eviction trap. A communication advantage cannot survive a
   coordinator that re-plans by name-order; that is a finding about
   the stack, not about the arms.
3. The two_agents confirmation law structurally cannot fire for
   crash_t (one lawful ground eye per hangar site by construction);
   no cell ever latched crash_t — a stated limitation of the stage,
   not an outcome to compare.

## Apparatus honesty (what my own gates caught before any claim)

- run_grids first pass silently covered 24/32 cells (word-splitting
  ate the empty A-arm suffix) — caught by the manifest row-count
  guard; the whole grid was RE-RUN (32 cells x 2), old dirs replaced;
- the cert's own --self-check first failed on the flat-key leading
  dot (entry-45 fixture lesson, third time this repo has been
  bitten) — fixed and re-passed;
- my first scan used `World()` instead of `World.empty()` and
  "discovered" phantom LOS failures from the REAL terrain; the fix
  (mirror rollout.py:312) is now also a LOADER fix (run_mission
  gate pair: honest hangar passes, lie refused);
- my first cert gates wrongly failed the shipped TASK-accept ACK as
  an answer seam, and the reporting hand's spawn-eye `saw:crash_t`
  (the stage's PREMISE) as a contradiction — both laws re-stated
  agent-scoped and re-certified; no run data changed for either fix
  (the runs predate and postdate the gate fixes identically:
  digest-identity row-for-row).

## Live LLM arm (condition C) — NOT RUN; blocker, not a choice

Status at commit (2026-12-04): ZERO live LLM evaluations exist. The
four `x47_*_llmC` SCENARIOS are built and cert-guarded, the runner
(tools/e47_run.py: participation law + isolation law + replay-swap)
and the self-cleaning HPC route (tools/e47_hpc_llm.sh — entry-42/46
serve_hold route, scripts UNCHANGED) are READY, and the T3/T4
(inference-cost table + fixed-pattern ablation) are already wired
into tools/e47_tables.py via `--llmrun`. The cluster login host was
unreachable from the workstation for >30 consecutive minutes
(TCP 22/4242 "Network is unreachable", 100% packet loss — probes
spaced over the outage window; watcher then stopped per the author's
close-out instruction). No model substitution was performed and none
will be mixed in: NO INFERENCE CALL, NO TOKEN COUNT, NO T3/T4 ROW
APPEARS IN THIS PACKAGE. What deterministic A/B cells demonstrate
about communication choices stands on its own; the C arm's number is
an OPEN GAP, resumable with one command (REPRODUCE.md §3).
