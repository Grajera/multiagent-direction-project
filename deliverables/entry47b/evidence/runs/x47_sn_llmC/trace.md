# decision trace — e47run_x47_sn_llmC

| t | actor | kind | decision | on-wire | why / knowledge |
|---|---|---|---|---|---|
| 1.0 | rover_b | own eye | saw:crash_t |  |  |
| 1.0 | rover_b | communication choice | report:contact:crash_t | REPORT m000001 delivered 1.3089583333333334 | Detected crash_t at 111.79m with 1.0 seen_s confidence; high priority anomaly requiring immediate reporting to chain of command. |
| 1.0 | uav | coordinator | hold:orders_only |  |  |
| 1.0 | rover_b | LLM call | parsed report (405.372 ms) |  | {"action": "report", "confidence": 0.99, "reason": "Detected crash_t at 111.79m with 1.0 seen_s confidence; high priority anomaly requiring immediate reporting to chain of command. |
| 2.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 2.0 | uav→c2 | relay upward | site crash_t | m000002 delivered 100.220625 | c2 LEARNS crash_t at 100.220625 |
| 10.0 | c2 | goal/confirm | order:locate_and_confirm_crash |  | {} |
| 102.0 | uav | coordinator | accept_order:locate_and_confirm_crash |  |  |
| 102.0 | uav | coordinator | task:rover_b:crash_n |  |  |
| 102.0 | uav | coordinator | task:rover_a:crash_t:stale |  |  |
| 158.0 | rover_a | own eye | saw:crash_t |  |  |
| 158.0 | rover_a | communication choice | report:contact:crash_t | REPORT m000152 delivered 160.206875 | Detected crash_t at 217.61m at t=158.0, confirmed by own camera and gauge. No prior reports of this site. Immediate reporting ensures mission safety and enables rapid response. |
| 158.0 | rover_a | LLM call | parsed report (430.255 ms) |  | {"action": "report", "confidence": 0.98, "reason": "Detected crash_t at 217.61m at t=158.0, confirmed by own camera and gauge. No prior reports of this site. Immediate reporting en |
| 160.0 | uav | coordinator | forward:REPORT:rover_a |  |  |
| 160.0 | uav→c2 | relay upward | site crash_t | m000159 delivered 165.206875 | c2 LEARNS crash_t at 165.206875 |
| 198.0 | rover_a | own eye | confirmed:crash_t |  |  |
| 200.0 | uav | coordinator | forward:REPORT:rover_a |  |  |
| 200.0 | uav→c2 | relay upward | site crash_t | m000200 delivered 205.20645833333333 | c2 LEARNS crash_t at 205.20645833333333 |
| 244.0 | rover_b | own eye | saw:crash_n |  |  |
| 244.0 | rover_b | communication choice | report:contact:crash_n | REPORT m000240 delivered 244.30854166666668 | Detected crash_n at 1.4m with 244.0 seen_s confidence; high-priority anomaly; battery sufficient; no prior reports of this site; immediate reporting ensures chain of command awareness. |
| 244.0 | uav | own eye | saw:crash_n |  |  |
| 244.0 | rover_b | LLM call | parsed report (418.182 ms) |  | {"action": "report", "confidence": 0.98, "reason": "Detected crash_n at 1.4m with 244.0 seen_s confidence; high-priority anomaly; battery sufficient; no prior reports of this site; |
| 246.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 246.0 | uav→c2 | relay upward | site crash_n | m000245 delivered 250.20645833333333 | c2 LEARNS crash_n at 250.20645833333333 |
| 284.0 | rover_b | own eye | confirmed:crash_n |  |  |
| 284.0 | uav | own eye | confirmed:crash_n |  |  |
| 286.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 286.0 | uav→c2 | relay upward | site crash_n | m000284 delivered 290.20645833333333 | c2 LEARNS crash_n at 290.20645833333333 |
| 290.0 | c2 | goal/confirm | accept2:crash_n |  | {} |
| 290.0 | c2 | goal/confirm | goal_met |  | {} |
