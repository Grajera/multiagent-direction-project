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
