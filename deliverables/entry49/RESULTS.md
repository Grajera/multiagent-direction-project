# RESULTS — Entry 49 (all numbers from `out/e49_cert_facts.json`,
the ONLY number source; tools/e49_audit.py re-derives every table
AND prose claim below from the RAW ledgers — E49_AUDIT_OK)

Grid: 12 cells x 2 runs, CPU-only, `.venv-rl` interpreter with
`CUDA_VISIBLE_DEVICES=""` (tools/run_grids_e49.sh; E49_GRID_OK 24
rows; manifest guard). ARMS on the x48 stage bytes: A = x48 A0
(centralized, roe 0), B = x48 B (uav-delegated TIER map, zero
records), C = B BYTE-IDENTICAL + THREE agent_grants records
(watch_n assignment rover_a crash_n; clear_n work_action rover_a
crash_n; watch_t assignment rover_b crash_t; windows [0,400));
roe 0 family-wide — A->B->C is a SINGLE-VARIABLE chain: only the
records move. Probes = x49_e_C + ONE knob each. Zero seeds;
deterministic arms; no significance statistics anywhere.

Nondelegation proof, three ways: (1) builder byte-identity — A/B
cells ARE their entry-48 twins plus the variant string; (2) the
cert anchors digest-EQUAL each A/B cell to the COMMITTED entry-48
facts (x49_e_B is also the pinned x47_c row, chain through
test_x48); (3) the row CENSUS below: delegated rows = 0 in all six
grant-free cells. The ADDITIVE law (holds() never reads grants,
map_at identical with/without records) is why these digests could
not move — and tests/test_x49.py re-runs the anchor pairs
in-process on every pytest.

## T1 — goal_met by cell (from goal_met rows only; the confirmers are the agents with a confirmed:crash_n row)

| cell | arm | comms | goal_met t | crash_n confirmers | digest (run1==run2) |
|---|---|---|---|---|---|
| x49_e_A | A | e | **200.0** | rover_b, uav | 66eb3ecb |
| x49_e_B | B | e | **290.0** | rover_b, uav | 444c298d |
| x49_e_C | C | e | **150.0** | rover_a, uav | a0230fd1 |
| x49_l_A | A | l | **270.0** | rover_b, uav | 695dfbe8 |
| x49_l_B | B | l | **270.0** | rover_b, uav | a18131ea |
| x49_l_C | C | l | **100.0** | rover_b, uav | a827510d |
| x49_n_A | A | n | **200.0** | rover_b, uav | 42e37c8d |
| x49_n_B | B | n | **200.0** | rover_b, uav | 25e4c07d |
| x49_n_C | C | n | **100.0** | rover_b, uav | b38b1d93 |
| x49_p_cap | probe | e | **150.0** | rover_a, uav | bb2470f0 |
| x49_p_exp | probe | e | NEVER | — | 34f87ff0 |
| x49_p_batt | probe | e | NEVER | — | 6e3256bc |

Run-2 digests are IDENTICAL to run-1 for every cell (12/12): the identity re-proves the INSTRUMENT (determinism), it is NOT an independent sample, and no significance statistics appear anywhere in this entry (zero seeds; deterministic arms).

## T2 — the delegated-row census (the row-level nondelegation proof)

| cell | self_task rows | grant-basis work rows | refusals | releases |
|---|---|---|---|---|
| x49_e_A | 0 | 0 | 0 | 0 |
| x49_e_B | 0 | 0 | 0 | 0 |
| x49_e_C | rover_a@1.0; rover_b@1.0 | 2 | 0 | rover_b@400.0 |
| x49_l_A | 0 | 0 | 0 | 0 |
| x49_l_B | 0 | 0 | 0 | 0 |
| x49_l_C | rover_a@1.0; rover_b@1.0 | 2 | 0 | 0 |
| x49_n_A | 0 | 0 | 0 | 0 |
| x49_n_B | 0 | 0 | 0 | 0 |
| x49_n_C | rover_a@1.0; rover_b@1.0 | 2 | 0 | 0 |
| x49_p_cap | rover_a@1.0; rover_b@1.0 | 2 | refused_delegated:crash_t | 0 |
| x49_p_exp | rover_a@1.0; rover_b@1.0 | 0 | refused_grant_expired:crash_n | rover_b@400.0 |
| x49_p_batt | rover_a@1.0; rover_b@1.0 | 0 | refused_delegated:crash_n | rover_b@400.0 |

A/B census: delegated rows = 0 across 6 grant-free cells (ZERO — the rung is inert without a record).

## T3 — the duty law measured (work buys the shovel, assignment buys the eyes)

| cell | grant shove start | rover hand confirmers of crash_n | goal t |
|---|---|---|---|
| x49_e_A | — | rover_b | 200.0 |
| x49_e_B | — | rover_b | 290.0 |
| x49_e_C | 9.0 | rover_a | 150.0 |
| x49_l_A | — | rover_b | 270.0 |
| x49_l_B | — | rover_b | 270.0 |
| x49_l_C | 9.0 | rover_b | 100.0 |
| x49_n_A | — | rover_b | 200.0 |
| x49_n_B | — | rover_b | 200.0 |
| x49_n_C | 9.0 | rover_b | 100.0 |
| x49_p_cap | 9.0 | rover_a | 150.0 |
| x49_p_exp | — | — | NEVER |
| x49_p_batt | — | — | NEVER |

e_C: the rover that SHOVED under a grant is also the rover that CONFIRMED the site it shoved (dwell 49 -> 89): the assignment record kept the command alive after the act. l_C/n_C: the uav's EARLY dispatch (no tasking starvation) RE-TASKS rover_a off crash_n before its dwell closes — the pair law still lands via rover_b's eye from the hangar side + the uav (measured, not argued).

## T4 — protocol/comms accounting per cell

| cell | bytes total | bytes non-HELLO | sends | drops | backlog rows (>1 s queued) | decision rows inside the declared outage |
|---|---|---|---|---|---|---|
| x49_e_A | 25395 | 1545 | 393 | 16 | 3 | 8 |
| x49_e_B | 26343 | 2241 | 399 | 26 | 3 | 4 |
| x49_e_C | 27113 | 2210 | 399 | 306 | 6 | 13 |
| x49_l_A | 25259 | 1544 | 393 | 17 | 6 | 11 |
| x49_l_B | 26215 | 2428 | 401 | 89 | 8 | 14 |
| x49_l_C | 26421 | 2424 | 401 | 90 | 3 | 9 |
| x49_n_A | 25259 | 1544 | 393 | 7 | 1 | 0 |
| x49_n_B | 26215 | 2428 | 401 | 79 | 1 | 0 |
| x49_n_C | 26421 | 2424 | 401 | 85 | 3 | 0 |
| x49_p_cap | 27113 | 2210 | 399 | 306 | 6 | 14 |
| x49_p_exp | 26089 | 1612 | 393 | 278 | 2 | 7 |
| x49_p_batt | 26089 | 1612 | 393 | 278 | 2 | 7 |

Backlog law (entry-48 measured): a row is backlog-marked when t_queued - t_sent > 1 s, and t_queued rides the DELIVER rows. n cells show QUEUE ROWS > 0 with NO fault declared — REACH != OUTAGE (the radio-shadow law in the scan): a parked-at-hangar hand is radio-dark BY GEOMETRY, not by any injected fault. This is entry 48's honest n-law lesson, kept honest here too.

## T5 — robotic energy BY LEDGER MODE (sim-law Wh, MODELED)

| cell | agent | drive | push_debris | hover | idle | tx | wh_left |
|---|---|---|---|---|---|---|---|
| x49_e_A | rover_a | 0.00 | 0.00 | 0.00 | 1.67 | 0.38 | 147.95 |
| x49_e_A | rover_b | 3.34 | 80.00 | 0.00 | 1.08 | 4.88 | 60.70 |
| x49_e_A | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.40 | 488.30 |
| x49_e_B | rover_a | 6.37 | 0.00 | 0.00 | 0.87 | 0.44 | 142.32 |
| x49_e_B | rover_b | 3.34 | 80.00 | 0.00 | 1.08 | 4.88 | 60.70 |
| x49_e_B | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.60 | 488.10 |
| x49_e_C | rover_a | 6.85 | 80.00 | 0.00 | 0.64 | 0.50 | 62.01 |
| x49_e_C | rover_b | 1.49 | 0.00 | 0.00 | 1.48 | 4.84 | 142.19 |
| x49_e_C | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.55 | 488.15 |
| x49_l_A | rover_a | 0.00 | 0.00 | 0.00 | 1.67 | 0.38 | 147.95 |
| x49_l_A | rover_b | 3.34 | 80.00 | 0.00 | 1.08 | 4.88 | 60.70 |
| x49_l_A | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.40 | 488.30 |
| x49_l_B | rover_a | 4.74 | 0.00 | 0.00 | 1.08 | 0.46 | 143.73 |
| x49_l_B | rover_b | 3.34 | 80.00 | 0.00 | 1.08 | 4.88 | 60.70 |
| x49_l_B | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.65 | 488.05 |
| x49_l_C | rover_a | 4.74 | 80.00 | 0.00 | 0.91 | 0.46 | 63.89 |
| x49_l_C | rover_b | 4.02 | 80.00 | 0.00 | 1.00 | 4.88 | 60.11 |
| x49_l_C | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.65 | 488.05 |
| x49_n_A | rover_a | 0.00 | 0.00 | 0.00 | 1.67 | 0.38 | 147.95 |
| x49_n_A | rover_b | 3.34 | 80.00 | 0.00 | 1.08 | 4.88 | 60.70 |
| x49_n_A | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.40 | 488.30 |
| x49_n_B | rover_a | 4.74 | 0.00 | 0.00 | 1.08 | 0.46 | 143.73 |
| x49_n_B | rover_b | 3.34 | 80.00 | 0.00 | 1.08 | 4.88 | 60.70 |
| x49_n_B | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.65 | 488.05 |
| x49_n_C | rover_a | 4.74 | 80.00 | 0.00 | 0.91 | 0.46 | 63.89 |
| x49_n_C | rover_b | 4.02 | 80.00 | 0.00 | 1.00 | 4.88 | 60.11 |
| x49_n_C | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.65 | 488.05 |
| x49_p_cap | rover_a | 6.85 | 80.00 | 0.00 | 0.64 | 0.50 | 62.01 |
| x49_p_cap | rover_b | 1.49 | 0.00 | 0.00 | 1.48 | 4.84 | 142.19 |
| x49_p_cap | uav | 0.00 | 0.00 | 3.59 | 1.71 | 6.55 | 488.15 |
| x49_p_exp | rover_a | 6.85 | 0.00 | 0.00 | 0.81 | 0.46 | 141.88 |
| x49_p_exp | rover_b | 1.49 | 0.00 | 0.00 | 1.48 | 4.84 | 142.19 |
| x49_p_exp | uav | 0.00 | 0.00 | 0.72 | 2.12 | 6.35 | 490.81 |
| x49_p_batt | rover_a | 6.85 | 0.00 | 0.00 | 0.81 | 0.46 | 56.88 |
| x49_p_batt | rover_b | 1.49 | 0.00 | 0.00 | 1.48 | 4.84 | 142.19 |
| x49_p_batt | uav | 0.00 | 0.00 | 0.72 | 2.12 | 6.35 | 490.81 |

All energy above is the simulator's own draw-law Wh by mode (drive / push_debris / hover / idle / tx) — SIMULATED ROBOTIC energy, MODELED, never measured. COMPUTATIONAL energy: this entry ran ZERO model inferences (CPU deterministic policies; the entry-46/47 seams stay DARK), so ZERO computational-energy numbers are printed anywhere, and none may be mixed into these columns (brief §4).

E49_TABLES_OK (all numbers from out/e49_cert_facts.json; tools/e49_audit.py re-derives them from the raw ledgers)

## What the tables say (every sentence re-derived by the audit)

- BOUNDED DELEGATION WINS THE CLOCK IN EVERY CONDITION:
  goal_met e: C 150.0 vs A 200.0 vs B 290.0; l: C 100.0 vs
  270.0/270.0; n: C 100.0 vs 200.0/200.0. In e_C the delegated
  chain is short and fully on paper: rover_a self-tasks crash_n at
  t=1.0 (basis grant — the site is DECLARED but NOT resolvable
  from any spawn eye: scan claim 3, 20/250/289 m pre-edit),
  shovels 9.0->49.0 (basis grant), and — duty law — keeps the
  eyes: rover_a CONFIRMS the site it shoved at 89.0; the uav
  pairs it at 142.0; c2 latches at 150.0.
- THE PAIR LAW SURVIVES THE FLEET'S OWN REPLACE LAW (measured,
  not designed): in l_C/n_C the uav tasks rover_b to crash_n at
  12.0 (basis order, cite m000012; accept 13.0) and re-tasks
  rover_a off crash_n at 62.0-63.0 BEFORE rover_a's dwell closes —
  rover_b confirms crash_n at 89.0 (walking sight AFTER rover_a's
  shove cleared the marker; 219.9 m eye), the uav at 90.0, and
  the goal latches at 100.0 — in l that is the FIRST TICK of the
  declared fault window [100,220): the pair closed before the
  uplink died at all.
  The ledger cost of that path is ON RECORD: rover_b's ordered
  shove at 122.0-162.0 (basis order) lands on an ALREADY-CLEARED
  site — 1 world edit total, but 80.00 Wh of push_debris charged
  to rover_b on top of rover_a's 80.00 (T5 l_C/n_C rows): the
  DISPATCH law does not retract a work order it no longer needs.
  C converts B's 270.0/200.0 into 100.0/100.0 and pays that +80
  Wh; the energy table keeps the two pushes separate BY BASIS in
  the decisions ledger and separate BY HAND in T5.
- THE WATCH COSTS DROPS, NOT BYTES: rover_b's watch_t walk parks
  it under the hangar roof (antenna z 3.5 INSIDE the planted roof
  band z[3,10] — scan claim 6): e_C shows 306 comms drops vs
  e_B's 26 and e_A's 16, backlog 6 vs 3, while non-HELLO bytes
  stay FLAT (2210 in e_C vs 2241 in e_B). Entry 48's radio-shadow
  law, inherited honestly by the delegated arm. rover_b's own
  reward: confirmed:crash_t at 41.0 from its stationary-side eye
  (111.8 m, margin 108.1 m — the watch moved WHO may act on the
  eye, never the eye).
- THE PROBES MEASURE AUTHORITY-vs-PHYSICS INDEPENDENCE, and one
  prediction DIED: p_exp refuses at 9.0 (`refused_grant_expired:
  crash_n` — the clear_n window closed at 6.0, shorter than the
  8 s walk: paper died before the leg ended); p_batt refuses at
  9.0 (`refused_delegated:crash_n` — gauge 65.0 Wh < bill 80.0,
  grant LIVE); p_cap refuses at 46.0 (`refused_delegated:crash_t`
  — task_cap survey says no_cap, grant LIVE) — and p_cap's
  mission outcome DOES NOT change (goal 150.0, confirmers
  rover_a+uav; rover_b's 41.0 walking confirm stands): the probe
  isolates the refusal row itself. p_exp/p_batt end NEVER with
  ZERO work_start rows of ANY basis, ZERO world edits, ZERO
  shutdowns — and the reason is the STACK, not the paper: the
  uav's order chain ACCEPTS a crash_n push for rover_a at 103.0
  (cite m000103) and the replace law re-tasks it to surveys at
  121.0, so no shove ever happens (starvation measured before the
  battery could matter — the probe header predicted an entry-45-
  style SHUTDOWN; the ledger says zero; headers rewritten to
  truth BEFORE commit; crash_s still confirms at 253.0 via the
  ordered chain).
- ENFORCEMENT CENSUS: the delegated row families appear in the 6
  record-carrying cells ONLY (T2); releases sit at the half-open
  window edge (t=400.0 mission end, klass assignment); refusal
  rows carry basis "own" and the NOTE carries the failing belt
  (physics/capset/armed/gauge_wh/bill_wh) — the WHY is a row, not
  an inference. In n cells (NO fault declared) 1/1/3 messages
  still queue — REACH != OUTAGE, entry 48's honest lesson kept
  (the parked hangar hand is radio-dark BY GEOMETRY), and
  decision-rows-inside-outage = 0 in every n cell because n
  declares no window (counted from the dumped faults).
- ANCHORS / APPARATUS: every run-2 digest == run-1 (12/12) — the
  identity re-proves the instrument, it is NOT an independent
  sample; A/B digests == committed entry-48 twins (stage physics
  never moved); x49_e_B inherits the pinned x47_c row. The trace
  tool's backlog and energy printout cross-checks against the
  cert facts EXACTLY in all 12 cells (HELLO beacons never queue).
- ZERO of these numbers come from an inference: ZERO model
  evaluations ran; no token/latency/computational-Wh row exists
  anywhere in this entry (T5's columns are the simulator's own
  draw law, MODELED).
