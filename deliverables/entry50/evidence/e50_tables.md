## T5 — matched A/B/C/D per map (RAW ledgers; A(no-knob) and auto both shown; B130 = the UNCHANGED baseline; C = the committed entry-47B live runs (labelled REUSED evidence); D = the live cost-aware runs). goal_t 290.0 on EVERY cell (entry-47's invariance re-observed with the D arm added).

seam reports/holds = the ARM's decisions (decisions.jsonl report:/hold_report:contact rows); wire contact = every note:contact REPORT send, INCLUDING the uav's own mandatory upward contact reports (no seam decision behind those); the [c2,uav] uplink cut (0..100 declared) lands on every uav->c2 leg — hence the ~98 s max uplink latency on arms that report crash_t at t=1 (store-and-forward) vs ~0.3 s when the relay post-dates the cut. The B130 FAR-map cells (sf/f: hold at t=1, 200.16 m) flush nothing into the cut — hence 9/25 drops instead of the reporting arms' 57/69; on c/f B130 reports at t=1 (111.79 m <= 130 m) so its drop counts match auto there.

| map | arm | goal_t | sends | delivered | dropped | seam rep/hold | wire contact | bytes non-HELLO | rep rover->uav max s | rep uav->c2 max s | digest12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| x50_sn | A(no-knob) | 290.0 | 395 | 322 | 69 | 0/0 | 7 | 1840 | 0.309 | 98.221 | c90f668c8955 |
| x50_sn | auto | 290.0 | 395 | 322 | 69 | 3/0 | 7 | 1840 | 0.309 | 98.221 | 512195b84a03 |
| x50_sn | B130 | 290.0 | 393 | 320 | 69 | 2/1 | 5 | 1614 | 0.309 | 98.221 | fe55c5ac61f9 |
| x50_sn | silent | 290.0 | 385 | 370 | 9 | 0/3 | 1 | 708 | - | 0.309 | c1733cac2ad3 |
| x50_sn | C | 290.0 | 395 | 322 | 69 | 3/0 | 7 | 1840 | 0.309 | 98.221 | 512195b84a03 |
| x50_sn | D | 290.0 | 395 | 322 | 69 | 3/0 | 7 | 1840 | 0.309 | 98.221 | 512195b84a03 |
| x50_sf | A(no-knob) | 290.0 | 395 | 334 | 57 | 0/0 | 7 | 1839 | 0.309 | 98.221 | f2aa9cd7a30e |
| x50_sf | auto | 290.0 | 395 | 334 | 57 | 3/0 | 7 | 1839 | 0.309 | 98.221 | 70f224f6c84e |
| x50_sf | B130 | 290.0 | 389 | 374 | 9 | 2/1 | 5 | 1134 | 0.309 | 0.327 | b2db9dee3870 |
| x50_sf | silent | 290.0 | 385 | 370 | 9 | 0/3 | 1 | 708 | - | 0.309 | c1733cac2ad3 |
| x50_sf | C | 290.0 | 395 | 334 | 57 | 3/0 | 7 | 1839 | 0.309 | 98.221 | 70f224f6c84e |
| x50_sf | D | 290.0 | 395 | 334 | 57 | 3/0 | 7 | 1839 | 0.309 | 98.221 | 70f224f6c84e |
| x50_c | A(no-knob) | 290.0 | 399 | 368 | 26 | 0/0 | 8 | 2241 | 0.309 | 98.221 | 444c298d7c70 |
| x50_c | auto | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2241 | 0.309 | 98.221 | 66a6bee341ae |
| x50_c | B130 | 290.0 | 397 | 366 | 26 | 2/1 | 6 | 2015 | 0.309 | 98.221 | d648baef2f57 |
| x50_c | silent | 290.0 | 391 | 360 | 25 | 0/3 | 2 | 1375 | - | 0.309 | 3095f5a33d35 |
| x50_c | C | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2241 | 0.309 | 98.221 | 66a6bee341ae |
| x50_c | D | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2241 | 0.309 | 98.221 | 66a6bee341ae |
| x50_f | A(no-knob) | 290.0 | 399 | 368 | 26 | 0/0 | 8 | 2240 | 0.309 | 98.221 | 4f8bfae4fe74 |
| x50_f | auto | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2240 | 0.309 | 98.221 | 33b349f22e69 |
| x50_f | B130 | 290.0 | 393 | 362 | 25 | 1/2 | 4 | 1587 | 0.309 | 0.314 | aa617890cd52 |
| x50_f | silent | 290.0 | 391 | 360 | 25 | 0/3 | 2 | 1375 | - | 0.309 | 3095f5a33d35 |
| x50_f | C | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2240 | 0.309 | 98.221 | 33b349f22e69 |
| x50_f | D | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2240 | 0.309 | 98.221 | 33b349f22e69 |

## T6 — SIMULATED energy per agent (Wh; ledger by-mode; NOT physically measured)

| map | arm | rover_a drive | rover_a left | rover_b drive | rover_b push | rover_b left | uav hover | uav left |
|---|---|---|---|---|---|---|---|---|
| x50_sn | A(no-knob) | 4.98 | 143.77 | 4.56 | 80.48 | 60.70 | 2.34 | 489.96 |
| x50_sn | auto | 4.98 | 143.77 | 4.56 | 80.48 | 60.70 | 2.34 | 489.96 |
| x50_sn | B130 | 4.96 | 143.79 | 4.56 | 80.48 | 60.70 | 2.34 | 490.01 |
| x50_sn | silent | 0.00 | 147.97 | 4.56 | 80.48 | 60.74 | 1.07 | 490.96 |
| x50_sn | C | 4.98 | 143.77 | 4.56 | 80.48 | 60.70 | 2.34 | 489.96 |
| x50_sn | D | 4.98 | 143.77 | 4.56 | 80.48 | 60.70 | 2.34 | 489.96 |
| x50_sf | A(no-knob) | 5.96 | 142.91 | 4.56 | 80.48 | 60.70 | 2.69 | 489.79 |
| x50_sf | auto | 5.96 | 142.91 | 4.56 | 80.48 | 60.70 | 2.69 | 489.79 |
| x50_sf | B130 | 0.00 | 147.95 | 4.56 | 80.48 | 60.72 | 1.07 | 490.86 |
| x50_sf | silent | 0.00 | 147.97 | 4.56 | 80.48 | 60.74 | 1.07 | 490.96 |
| x50_sf | C | 5.96 | 142.91 | 4.56 | 80.48 | 60.70 | 2.69 | 489.79 |
| x50_sf | D | 5.96 | 142.91 | 4.56 | 80.48 | 60.70 | 2.69 | 489.79 |
| x50_c | A(no-knob) | 6.63 | 142.32 | 4.56 | 80.48 | 60.70 | 5.34 | 488.10 |
| x50_c | auto | 6.63 | 142.32 | 4.56 | 80.48 | 60.70 | 5.34 | 488.10 |
| x50_c | B130 | 6.61 | 142.34 | 4.56 | 80.48 | 60.70 | 5.34 | 488.15 |
| x50_c | silent | 5.54 | 143.22 | 4.56 | 80.48 | 60.74 | 2.76 | 489.82 |
| x50_c | C | 6.63 | 142.32 | 4.56 | 80.48 | 60.70 | 5.34 | 488.10 |
| x50_c | D | 6.63 | 142.32 | 4.56 | 80.48 | 60.70 | 5.34 | 488.10 |
| x50_f | A(no-knob) | 6.58 | 142.37 | 4.56 | 80.48 | 60.70 | 5.44 | 488.01 |
| x50_f | auto | 6.58 | 142.37 | 4.56 | 80.48 | 60.70 | 5.44 | 488.01 |
| x50_f | B130 | 5.54 | 143.22 | 4.56 | 80.48 | 60.72 | 2.76 | 489.77 |
| x50_f | silent | 5.54 | 143.22 | 4.56 | 80.48 | 60.74 | 2.76 | 489.82 |
| x50_f | C | 6.58 | 142.37 | 4.56 | 80.48 | 60.70 | 5.44 | 488.01 |
| x50_f | D | 6.58 | 142.37 | 4.56 | 80.48 | 60.70 | 5.44 | 488.01 |

## T7 — the 12 matched consults (brief §2 same-channels law, PROVED per consult: same t/agent, same obs_sha, same mask, byte-identical SIMULATOR channels of the user block; only the system message differs — C hashes to the standard pin, D to the cost-aware pin. The 'user block' column splits the one honest second-order difference: the arm's 'recent decisions' memory replays ITS OWN prior reason strings, which the variant legitimately writes — raw-identical where the agent had no self-memory yet (first consult per agent per map); diverges in self-text ONLY thereafter. The compounding channel is real, counted — and it flipped ZERO actions.)

| map | t | agent | site | dist m | obs_sha8 | C action/conf | D action/conf | B130 at this event | tok_in C->D | user block |
|---|---|---|---|---|---|---|---|---|---|---|
| x50_sn | 1.0 | rover_b | crash_t | 111.79 | a4d2ef75 | report/0.99 | report/0.95 | report | 261->508 | raw-identical |
| x50_sn | 158.0 | rover_a | crash_t | 217.61 | af1f18ff | report/0.98 | report/0.95 | hold | 502->749 | raw-identical |
| x50_sn | 244.0 | rover_b | crash_n | 1.40 | f1733697 | report/0.98 | report/0.95 | report | 547->793 | self-text only |
| x50_sf | 1.0 | rover_b | crash_t | 200.16 | f6b9a2f8 | report/0.95 | report/0.95 | hold | 261->508 | raw-identical |
| x50_sf | 187.0 | rover_a | crash_t | 218.64 | 104d2423 | report/0.98 | report/0.95 | NO EVENT (selection effect) | 502->749 | raw-identical |
| x50_sf | 244.0 | rover_b | crash_n | 1.40 | b56e9afb | report/0.98 | report/0.95 | report | 548->791 | self-text only |
| x50_c | 1.0 | rover_b | crash_t | 111.79 | a4d2ef75 | report/0.99 | report/0.95 | report | 261->508 | raw-identical |
| x50_c | 207.0 | rover_a | crash_s | 217.94 | f0284c99 | report/0.98 | report/0.95 | hold | 503->750 | raw-identical |
| x50_c | 244.0 | rover_b | crash_n | 1.40 | b56e9afb | report/0.98 | report/0.95 | report | 549->793 | self-text only |
| x50_f | 1.0 | rover_b | crash_t | 200.16 | f6b9a2f8 | report/0.95 | report/0.95 | hold | 261->508 | raw-identical |
| x50_f | 205.0 | rover_a | crash_s | 218.57 | 3ea9e6fd | report/0.98 | report/0.95 | hold@195.0 | 503->750 | raw-identical |
| x50_f | 244.0 | rover_b | crash_n | 1.40 | b56e9afb | report/0.98 | report/0.95 | report | 548->791 | self-text only |

## T8 — LLM inference telemetry C vs D (measured AT THE SERVER; separate from simulated energy; brief §3's cost of the extra information itself)

| map | arm | calls | fallback | retry | tok in/out | ms mean | ms min/max | conf min-max |
|---|---|---|---|---|---|---|---|---|
| x50_sn | C | 3 | 0 | 0 | 1310/186 | 417.9 | 405.372/430.255 | 0.98-0.99 |
| x50_sn | D | 3 | 0 | 0 | 2050/210 | 421.0 | 386.17/447.817 | 0.95-0.95 |
| x50_sf | C | 3 | 0 | 0 | 1311/185 | 397.8 | 339.605/429.72 | 0.95-0.98 |
| x50_sf | D | 3 | 0 | 0 | 2048/215 | 425.6 | 339.915/486.816 | 0.95-0.95 |
| x50_c | C | 3 | 0 | 0 | 1313/175 | 271.5 | 252.445/306.604 | 0.98-0.99 |
| x50_c | D | 3 | 0 | 0 | 2051/195 | 365.8 | 312.961/418.008 | 0.95-0.95 |
| x50_f | C | 3 | 0 | 0 | 1312/186 | 308.5 | 282.602/331.078 | 0.95-0.98 |
| x50_f | D | 3 | 0 | 0 | 2049/193 | 332.7 | 305.274/378.126 | 0.95-0.95 |

## T9 — deterministic ablations / attribution (entry-46 law: if a FIXED pattern reproduces the model's decisions cell-for-cell, the pattern — not the model — did the work)

| map | D decision pattern | fixed pattern that reproduces it | digest(D) == digest(fixed)? |
|---|---|---|---|
| x50_sn | report,report,report (report-all) | the auto arm ITSELF (condition A's cell; post-hoc pattern fit, labelled ablation — no new cell was needed because the pattern IS A's arm law) | YES |
| x50_sf | report,report,report (report-all) | the auto arm ITSELF (condition A's cell; post-hoc pattern fit, labelled ablation — no new cell was needed because the pattern IS A's arm law) | YES |
| x50_c | report,report,report (report-all) | the auto arm ITSELF (condition A's cell; post-hoc pattern fit, labelled ablation — no new cell was needed because the pattern IS A's arm law) | YES |
| x50_f | report,report,report (report-all) | the auto arm ITSELF (condition A's cell; post-hoc pattern fit, labelled ablation — no new cell was needed because the pattern IS A's arm law) | YES |

(entry-47B's T4 already showed C's pattern == auto; the D row here closes the same ablation for the cost-aware arm. The B130 column of T7 is the deterministic SELECTIVE contrast: the same criterion the model was shown costs for, held back at 6 consults on these maps and won on cost — UNCHANGED baseline, brief §5.)

Selection-effect fact (why B130 sometimes has NO event where an llm arm had a consult): on x50_sf the B130 set adds ["(245.0, 'rover_a', 'crash_n')"] and lacks ["(187.0, 'rover_a', 'crash_t')"]; on x50_f it adds ["(195.0, 'rover_a', 'crash_s')"] and lacks ["(205.0, 'rover_a', 'crash_s')"]. A hold at t=1 removes a dispatch, which removes a walk, which removes (or relocates) the later sights the seam will face — policies do not face the same menu; they BUILD their own menu. The llm C-vs-D consult sets, by contrast, match 12/12 exactly (same decisions, same menu).
