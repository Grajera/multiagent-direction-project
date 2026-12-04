# Entry 48 — GENERATED results tables (tools/e48_tables.py)

Source: out/e48_cert_facts.json (cert, from the ledgers; the HELLO column and the T5 flush burst are raw-ledger computations labelled as such). 18 cells x 2 runs; run-2 rows are DIGEST-IDENTICAL to run-1 (E48_CERT_OK) — the instrument re-proving itself, NOT an independent sample. No significance statistics anywhere: the variation axis is the SCENARIO, and the arms are deterministic (no seed variance to census). UNMET = mission_s 400 elapsed with goal_met never stamped.

## T1 — mission outcome (goal_met t, seconds)

| arm | condition e | condition l | condition n |
|---|---|---|---|
| A | 200.0 | 270.0 | 200.0 |
| A0 | 200.0 | 270.0 | 200.0 |
| B | 290.0 | 270.0 | 200.0 |
| C | UNMET | 280.0 | 210.0 |
| D | 200.0 | 270.0 | 200.0 |
| D2 | 200.0 | 280.0 | 210.0 |

Every goal row above rode >=2 distinct confirmed:crash_n agents + accept2:crash_n (two_agents INVARIANT across arms — cert-checked per cell). ZERO shutdown rows anywhere (packs 150/150; energy is not this entry's axis).

## T2 — authority and decision acts per cell (ledger rows)

| cell | uav task acts (first t) | c2 task ts | ask | ans yes | ans no | refused at joule | revoked at seat flip | rover pursue |
|---|---|---|---|---|---|---|---|---|
| x48_e_A | 0 (—) | 10 | 22 | 1 | 21 | — | — | — |
| x48_e_A0 | 0 (—) | 10 | 0 | 0 | 0 | — | — | — |
| x48_e_B | 3 (102) | — | 0 | 0 | 0 | — | — | — |
| x48_e_C | 3 (102) | — | 0 | 0 | 0 | — | — | 1 |
| x48_e_D | 2 (102) | 110 | 0 | 0 | 0 | 1 | — | — |
| x48_e_D2 | 2 (102) | 110 | 0 | 0 | 0 | 0 | @105 | — |
| x48_l_A | 0 (—) | 10 | 20 | 0 | 20 | — | — | — |
| x48_l_A0 | 0 (—) | 10 | 0 | 0 | 0 | — | — | — |
| x48_l_B | 3 (12) | — | 0 | 0 | 0 | — | — | — |
| x48_l_C | 3 (12) | — | 0 | 0 | 0 | — | — | 1 |
| x48_l_D | 3 (12) | 110 | 0 | 0 | 0 | 0 | — | — |
| x48_l_D2 | 3 (12) | 110 | 0 | 0 | 0 | 0 | @105 | — |
| x48_n_A | 0 (—) | 10 | 22 | 0 | 22 | — | — | — |
| x48_n_A0 | 0 (—) | 10 | 0 | 0 | 0 | — | — | — |
| x48_n_B | 3 (12) | — | 0 | 0 | 0 | — | — | — |
| x48_n_C | 3 (12) | — | 0 | 0 | 0 | — | — | 1 |
| x48_n_D | 3 (12) | 110 | 0 | 0 | 0 | 0 | — | — |
| x48_n_D2 | 3 (12) | 110 | 0 | 0 | 0 | 0 | @105 | — |

Enforcement, not description: the uav emitted ZERO task/answer rows in EVERY A/A0 cell; check.py's AUTHORITY gate RE-SCORED every task:/answer:/revoke seat from the dump and passed all 36 runs — and a RELABELED row FAILS that gate (tests/test_x48.py tamper-proves it). A c2 task at t=110 in every D/D2 cell: the DECLARED window [0,105) flipping the seat back re-opened c2's own tasking law — no comms event involved (arms D/D2 vs B/C differ in the authority block only).

## T3 — protocol traffic per cell (send rows; HELLO from the comms ledger)

| cell | sends | HELLO | queued | drops | bytes total | bytes non-HELLO | decision rows inside the outage window |
|---|---|---|---|---|---|---|---|
| x48_e_A | 480 | 378 | 8 | 16 | 31169 | 7319 | 9 |
| x48_e_A0 | 393 | 378 | 3 | 16 | 25395 | 1545 | 8 |
| x48_e_B | 399 | 378 | 3 | 26 | 26343 | 2241 | 4 |
| x48_e_C | 393 | 378 | 2 | 278 | 26510 | 1610 | 5 |
| x48_e_D | 399 | 378 | 3 | 16 | 26372 | 2213 | 4 |
| x48_e_D2 | 395 | 378 | 3 | 28 | 26332 | 1735 | 4 |
| x48_l_A | 472 | 378 | 12 | 17 | 30499 | 6784 | 21 |
| x48_l_A0 | 393 | 378 | 6 | 17 | 25259 | 1544 | 11 |
| x48_l_B | 401 | 378 | 8 | 89 | 26215 | 2428 | 14 |
| x48_l_C | 399 | 378 | 7 | 90 | 26049 | 2202 | 12 |
| x48_l_D | 403 | 378 | 8 | 89 | 26407 | 2620 | 18 |
| x48_l_D2 | 401 | 378 | 7 | 90 | 26163 | 2394 | 17 |
| x48_n_A | 480 | 378 | 5 | 7 | 31033 | 7318 | n/a |
| x48_n_A0 | 393 | 378 | 1 | 7 | 25259 | 1544 | n/a |
| x48_n_B | 401 | 378 | 1 | 79 | 26215 | 2428 | n/a |
| x48_n_C | 399 | 378 | 1 | 79 | 26049 | 2202 | n/a |
| x48_n_D | 403 | 378 | 1 | 79 | 26407 | 2620 | n/a |
| x48_n_D2 | 401 | 378 | 1 | 79 | 26163 | 2394 | n/a |

- condition e: the ASK rung (A vs A0, identical physics and identical goal time 200.0) cost 5774 extra non-HELLO bytes and 22 request rows — the protocol cost of requesting permission, measured.
- condition l: the ASK rung (A vs A0, identical physics and identical goal time 270.0) cost 5240 extra non-HELLO bytes and 20 request rows — the protocol cost of requesting permission, measured.
- condition n: the ASK rung (A vs A0, identical physics and identical goal time 200.0) cost 5774 extra non-HELLO bytes and 22 request rows — the protocol cost of requesting permission, measured.
- condition n (no faults declared) still carries queued messages (A: 5, A0: 1, B: 1, C: 1, D: 1, D2: 1) — ALL of them sent at/after the goal tick (trace tool asserts per cell): the relay parks 837 m from c2 and its post-goal traffic queues behind the 450 m radio horizon. COMMS REACH and COMMS OUTAGE are distinct mechanisms in this stack; the no-outage counterpart needed ZERO queued messages to close.
- e_C carries 278 dropped rows vs ~16-28 in its e-family neighbours: the pursuing hand walked INTO the hangar's radio shadow (tools/e48_scan.py claim 5) and its beacon retries died there for the rest of the mission — the arm-C cost, measured.

## T4 — per-agent energy Wh by ledger MODE (run 1): rover drive / push_debris work / tx; uav hover / tx

**condition e — cut [0,100), over the tasking chain**

| agent | A | A0 | B | C | D | D2 |
|---|---|---|---|---|---|---|
| rover_a | d 0.00 / t 0.80 | d 0.00 / t 0.38 | d 6.63 / t 0.44 | d 6.65 / t 0.46 | d 0.35 / W 80.06 / t 0.44 | d 0.35 / W 80.06 / t 0.44 |
| rover_b | d 4.56 / W 80.48 / t 4.90 | d 4.56 / W 80.48 / t 4.88 | d 4.56 / W 80.48 / t 4.88 | d 1.89 / t 4.84 | d 4.60 / t 4.88 | d 0.09 / t 4.84 |
| uav | h 5.69 / t 8.55 | h 5.19 / t 6.40 | h 5.34 / t 6.60 | h 1.22 / t 6.35 | h 5.24 / t 6.55 | h 5.24 / t 6.45 |

**condition l — cut [100,220), over the walk/work/confirm chain**

| agent | A | A0 | B | C | D | D2 |
|---|---|---|---|---|---|---|
| rover_a | d 0.00 / t 0.76 | d 0.00 / t 0.38 | d 4.96 / t 0.46 | d 4.94 / t 0.44 | d 4.96 / t 0.46 | d 4.94 / t 0.44 |
| rover_b | d 4.56 / W 80.48 / t 4.90 | d 4.56 / W 80.48 / t 4.88 | d 4.56 / W 80.48 / t 4.88 | d 5.50 / W 80.48 / t 4.88 | d 4.58 / W 80.48 / t 4.90 | d 4.52 / W 80.48 / t 4.90 |
| uav | h 5.79 / t 8.35 | h 5.19 / t 6.40 | h 5.24 / t 6.65 | h 5.24 / t 6.60 | h 5.24 / t 6.65 | h 4.94 / t 6.60 |

**condition n — NO outage**

| agent | A | A0 | B | C | D | D2 |
|---|---|---|---|---|---|---|
| rover_a | d 0.00 / t 0.80 | d 0.00 / t 0.38 | d 4.96 / t 0.46 | d 4.94 / t 0.44 | d 4.96 / t 0.46 | d 4.94 / t 0.44 |
| rover_b | d 4.56 / W 80.48 / t 4.90 | d 4.56 / W 80.48 / t 4.88 | d 4.56 / W 80.48 / t 4.88 | d 5.50 / W 80.48 / t 4.88 | d 4.58 / W 80.48 / t 4.90 | d 4.52 / W 80.48 / t 4.90 |
| uav | h 5.69 / t 8.55 | h 5.19 / t 6.40 | h 5.24 / t 6.65 | h 5.24 / t 6.60 | h 5.24 / t 6.65 | h 4.94 / t 6.60 |

Every shove of the crash_n slab costs ~80 Wh of push_debris work joules (the stage's declared law, x46/e1 family) — that is why WHOLE-AGENT Wh, not drive Wh, is the honest cost column: the WORK follows the walk. idle rows (<=2.4 Wh per 400 s, arm-invariant) ride in the facts json. NO inference/hardware costs are claimed anywhere: ZERO model inferences ran in this entry (CPU-only deterministic arms; the entry-47 live-LLM arm stays an OPEN GAP) — modeled physical cost and measured inference cost are NOT mixed because only the former exists here.

- e-family WORK attribution (work_start rows, T4): A/A0 shoveled via rover_b at 112 (c2's DIRECT task at t=10 — the cut never touched c2's rover fixes); D/D2 via rover_a at 113 (c2's post-flip task at 110); B via rover_b at 204 (start starved to 102 by the queued ORDER); e_D's rover_b jouled at 204 and was REFUSED — an attempted DUPLICATE ~80 Wh shove that the authority law prevented; its 250 m drive (~4.6 Wh) is the wasted-leg cost of the mid-deployment seat flip; e_D2's revoke_at_105 stopped the same hand after ~1.7 Wh of drive (the measured D-vs-D2 cost pair).

## T5 — the l-family queue flush (RAW-LEDGER computation: comms.jsonl t_queued + positions.jsonl distance)

| cell | held uav->c2 REPORTs | sent during | released at | last delivered | uav 3D dist to c2 at release (horizon 450) |
|---|---|---|---|---|---|
| x48_l_A | 6 | 152.0..234.0 s | 263.30..263.39 | 263.60 | 448.4 m |
| x48_l_A0 | 6 | 152.0..234.0 s | 263.30..263.36 | 263.57 | 448.4 m |
| x48_l_B | 8 | 120.0..236.0 s | 265.30..265.39 | 265.60 | 448.4 m |
| x48_l_C | 7 | 120.0..244.0 s | 273.30..273.38 | 273.59 | 448.4 m |
| x48_l_D | 8 | 120.0..236.0 s | 265.30..265.39 | 265.60 | 448.4 m |
| x48_l_D2 | 7 | 120.0..242.0 s | 271.30..271.38 | 271.59 | 448.4 m |

The cut ENDS at 220, but by then the relay has hopped to the crash_s park — 837 m, OUT of c2's 450 m horizon (tools/e48_scan.py claim 7) — so the queue rides the AIRCRAFT: the burst starts when the uav re-enters the horizon (~263), and goal_met lands on the next c2 cycle (270.0 / 280.0). The late-window cost is RELAY GEOMETRY, not the fault calendar.

## Anchor (cert-printed)

x48_e_B differs from x47_c by the variant string ONLY (flat-diff law) and its digest ({b_digest[:16]}...) EQUALS the pinned entry-47 grid run's digest (E48_CERT_OK anchor row) — the entry-47 x47_c result IS entry-48's arm-B-at-e cell.
