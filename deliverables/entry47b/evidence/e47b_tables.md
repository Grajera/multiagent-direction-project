## T5 — matched A/B/C per map (RAW ledgers; A=auto, B=B130, C=live llmC)

seam reports/holds = the ARM's decisions (decisions.jsonl report:/hold_report:contact rows); wire contact = every note:contact REPORT send, INCLUDING the uav's own mandatory upward contact reports (no seam decision behind those); the [c2,uav] uplink cut (0..100 declared) lands on every uav->c2 leg — hence the ~98 s max uplink latency on reporting arms (store-and-forward) vs ~0.3 s post-cut.

| map | arm | goal_t | sends | delivered | dropped | seam rep/hold | wire contact | bytes non-HELLO | rep rover->uav max s | rep uav->c2 max s | digest12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| x47_sn | auto | 290.0 | 395 | 322 | 69 | 3/0 | 7 | 1840 | 0.309 | 98.221 | 512195b84a03 |
| x47_sn | B130 | 290.0 | 393 | 320 | 69 | 2/1 | 5 | 1614 | 0.309 | 98.221 | fe55c5ac61f9 |
| x47_sn | silent | 290.0 | 385 | 370 | 9 | 0/3 | 1 | 708 | - | 0.309 | c1733cac2ad3 |
| x47_sn | llmC | 290.0 | 395 | 322 | 69 | 3/0 | 7 | 1840 | 0.309 | 98.221 | 512195b84a03 |
| x47_sf | auto | 290.0 | 395 | 334 | 57 | 3/0 | 7 | 1839 | 0.309 | 98.221 | 70f224f6c84e |
| x47_sf | B130 | 290.0 | 389 | 374 | 9 | 2/1 | 5 | 1134 | 0.309 | 0.327 | b2db9dee3870 |
| x47_sf | silent | 290.0 | 385 | 370 | 9 | 0/3 | 1 | 708 | - | 0.309 | c1733cac2ad3 |
| x47_sf | llmC | 290.0 | 395 | 334 | 57 | 3/0 | 7 | 1839 | 0.309 | 98.221 | 70f224f6c84e |
| x47_c | auto | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2241 | 0.309 | 98.221 | 66a6bee341ae |
| x47_c | B130 | 290.0 | 397 | 366 | 26 | 2/1 | 6 | 2015 | 0.309 | 98.221 | d648baef2f57 |
| x47_c | silent | 290.0 | 391 | 360 | 25 | 0/3 | 2 | 1375 | - | 0.309 | 3095f5a33d35 |
| x47_c | llmC | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2241 | 0.309 | 98.221 | 66a6bee341ae |
| x47_f | auto | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2240 | 0.309 | 98.221 | 33b349f22e69 |
| x47_f | B130 | 290.0 | 393 | 362 | 25 | 1/2 | 4 | 1587 | 0.309 | 0.314 | aa617890cd52 |
| x47_f | silent | 290.0 | 391 | 360 | 25 | 0/3 | 2 | 1375 | - | 0.309 | 3095f5a33d35 |
| x47_f | llmC | 290.0 | 399 | 368 | 26 | 3/0 | 8 | 2240 | 0.309 | 98.221 | 33b349f22e69 |

## T6 — SIMULATED energy per agent (Wh; ledger by-mode; NOT physically measured)

| map | arm | rover_a drive | rover_a left | rover_b drive | rover_b push | rover_b left | uav hover | uav left |
|---|---|---|---|---|---|---|---|---|
| x47_sn | auto | 4.98 | 143.77 | 4.56 | 80.48 | 60.70 | 2.34 | 489.96 |
| x47_sn | B130 | 4.96 | 143.79 | 4.56 | 80.48 | 60.70 | 2.34 | 490.01 |
| x47_sn | silent | 0.00 | 147.97 | 4.56 | 80.48 | 60.74 | 1.07 | 490.96 |
| x47_sn | llmC | 4.98 | 143.77 | 4.56 | 80.48 | 60.70 | 2.34 | 489.96 |
| x47_sf | auto | 5.96 | 142.91 | 4.56 | 80.48 | 60.70 | 2.69 | 489.79 |
| x47_sf | B130 | 0.00 | 147.95 | 4.56 | 80.48 | 60.72 | 1.07 | 490.86 |
| x47_sf | silent | 0.00 | 147.97 | 4.56 | 80.48 | 60.74 | 1.07 | 490.96 |
| x47_sf | llmC | 5.96 | 142.91 | 4.56 | 80.48 | 60.70 | 2.69 | 489.79 |
| x47_c | auto | 6.63 | 142.32 | 4.56 | 80.48 | 60.70 | 5.34 | 488.10 |
| x47_c | B130 | 6.61 | 142.34 | 4.56 | 80.48 | 60.70 | 5.34 | 488.15 |
| x47_c | silent | 5.54 | 143.22 | 4.56 | 80.48 | 60.74 | 2.76 | 489.82 |
| x47_c | llmC | 6.63 | 142.32 | 4.56 | 80.48 | 60.70 | 5.34 | 488.10 |
| x47_f | auto | 6.58 | 142.37 | 4.56 | 80.48 | 60.70 | 5.44 | 488.01 |
| x47_f | B130 | 5.54 | 143.22 | 4.56 | 80.48 | 60.72 | 2.76 | 489.77 |
| x47_f | silent | 5.54 | 143.22 | 4.56 | 80.48 | 60.74 | 2.76 | 489.82 |
| x47_f | llmC | 6.58 | 142.37 | 4.56 | 80.48 | 60.70 | 5.44 | 488.01 |

## T7 — LLM inference telemetry (C runs; measured at the server; separate from simulated energy)

| run | calls | fallback | tok in/out | ms mean/min/max | confidence min-max |
|---|---|---|---|---|---|
| x47_sn_llmC | 3 | 0 | 1310/186 | 417.9/405.372/430.255 | 0.98-0.99 |
| x47_sf_llmC | 3 | 0 | 1311/185 | 397.8/339.605/429.72 | 0.95-0.98 |
| x47_c_llmC | 3 | 0 | 1313/175 | 271.5/252.445/306.604 | 0.98-0.99 |
| x47_f_llmC | 3 | 0 | 1312/186 | 308.5/282.602/331.078 | 0.95-0.98 |
