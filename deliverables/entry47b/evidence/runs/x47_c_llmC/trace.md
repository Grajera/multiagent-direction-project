# decision trace — e47run_x47_c_llmC

| t | actor | kind | decision | on-wire | why / knowledge |
|---|---|---|---|---|---|
| 1.0 | rover_b | own eye | saw:crash_t |  |  |
| 1.0 | rover_b | communication choice | report:contact:crash_t | REPORT m000001 delivered 1.3089583333333334 | Detected crash_t at 111.79m with 1.0 seen_s confidence; high priority site; immediate report ensures chain of command awareness. |
| 1.0 | uav | coordinator | hold:orders_only |  |  |
| 1.0 | rover_b | LLM call | parsed report (255.592 ms) |  | {"action": "report", "confidence": 0.99, "reason": "Detected crash_t at 111.79m with 1.0 seen_s confidence; high priority site; immediate report ensures chain of command awareness. |
| 2.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 2.0 | uav→c2 | relay upward | site crash_t | m000002 delivered 100.220625 | c2 LEARNS crash_t at 100.220625 |
| 10.0 | c2 | goal/confirm | order:locate_and_confirm_crash |  | {} |
| 102.0 | uav | coordinator | accept_order:locate_and_confirm_crash |  |  |
| 102.0 | uav | coordinator | task:rover_b:crash_n |  |  |
| 102.0 | uav | coordinator | task:rover_a:crash_t:stale |  |  |
| 120.0 | uav | own eye | saw:crash_s |  |  |
| 120.0 | uav | coordinator | task:rover_a:crash_s:stale |  |  |
| 207.0 | rover_a | own eye | saw:crash_s |  |  |
| 207.0 | rover_a | communication choice | report:contact:crash_s | REPORT m000203 delivered 207.30927083333336 | Detected crash_s at 217.94m at t=207.0, confirmed by own camera. No prior reports of this site. Immediate reporting ensures mission safety and enables rapid response. |
| 207.0 | rover_a | LLM call | parsed report (306.604 ms) |  | {"action": "report", "confidence": 0.98, "reason": "Detected crash_s at 217.94m at t=207.0, confirmed by own camera. No prior reports of this site. Immediate reporting ensures miss |
| 208.0 | uav | coordinator | forward:REPORT:rover_a |  |  |
| 208.0 | uav→c2 | relay upward | site crash_s | m000204 delivered 210.20645833333333 | c2 LEARNS crash_s at 210.20645833333333 |
| 244.0 | rover_b | own eye | saw:crash_n |  |  |
| 244.0 | rover_b | communication choice | report:contact:crash_n | REPORT m000241 delivered 244.30854166666668 | Detected crash_n at 1.4m with high confidence (seen_s=244.0); high-priority site; immediate reporting required per protocol. |
| 244.0 | uav | own eye | saw:crash_n |  |  |
| 244.0 | rover_b | LLM call | parsed report (252.445 ms) |  | {"action": "report", "confidence": 0.98, "reason": "Detected crash_n at 1.4m with high confidence (seen_s=244.0); high-priority site; immediate reporting required per protocol."} |
| 246.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 246.0 | uav→c2 | relay upward | site crash_n | m000246 delivered 246.31354166666668 | c2 LEARNS crash_n at 246.31354166666668 |
| 247.0 | rover_a | own eye | confirmed:crash_s |  |  |
| 248.0 | uav | coordinator | forward:REPORT:rover_a |  |  |
| 248.0 | uav→c2 | relay upward | site crash_s | m000248 delivered 250.20645833333333 | c2 LEARNS crash_s at 250.20645833333333 |
| 284.0 | rover_b | own eye | confirmed:crash_n |  |  |
| 284.0 | uav | own eye | confirmed:crash_n |  |  |
| 286.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 286.0 | uav→c2 | relay upward | site crash_n | m000287 delivered 290.20645833333333 | c2 LEARNS crash_n at 290.20645833333333 |
| 290.0 | c2 | goal/confirm | accept2:crash_n |  | {} |
| 290.0 | c2 | goal/confirm | goal_met |  | {} |
| 326.0 | uav | own eye | confirmed:crash_s |  |  |
