# decision trace — x47_sf

| t | actor | kind | decision | on-wire | why / knowledge |
|---|---|---|---|---|---|
| 1.0 | rover_b | own eye | saw:crash_t |  |  |
| 1.0 | uav | coordinator | hold:orders_only |  |  |
| 2.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 2.0 | uav→c2 | relay upward | site crash_t | m000002 delivered 100.220625 | c2 LEARNS crash_t at 100.220625 |
| 10.0 | c2 | goal/confirm | order:locate_and_confirm_crash |  | {} |
| 102.0 | uav | coordinator | accept_order:locate_and_confirm_crash |  |  |
| 102.0 | uav | coordinator | task:rover_b:crash_n |  |  |
| 102.0 | uav | coordinator | task:rover_a:crash_t:stale |  |  |
| 187.0 | rover_a | own eye | saw:crash_t |  |  |
| 188.0 | uav | coordinator | forward:REPORT:rover_a |  |  |
| 188.0 | uav→c2 | relay upward | site crash_t | m000183 delivered 190.206875 | c2 LEARNS crash_t at 190.206875 |
| 227.0 | rover_a | own eye | confirmed:crash_t |  |  |
| 228.0 | uav | coordinator | forward:REPORT:rover_a |  |  |
| 228.0 | uav→c2 | relay upward | site crash_t | m000221 delivered 230.20645833333333 | c2 LEARNS crash_t at 230.20645833333333 |
| 244.0 | rover_b | own eye | saw:crash_n |  |  |
| 244.0 | uav | own eye | saw:crash_n |  |  |
| 246.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 246.0 | uav→c2 | relay upward | site crash_n | m000245 delivered 250.20645833333333 | c2 LEARNS crash_n at 250.20645833333333 |
| 284.0 | rover_b | own eye | confirmed:crash_n |  |  |
| 284.0 | uav | own eye | confirmed:crash_n |  |  |
| 286.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 286.0 | uav→c2 | relay upward | site crash_n | m000284 delivered 290.20645833333333 | c2 LEARNS crash_n at 290.20645833333333 |
| 290.0 | c2 | goal/confirm | accept2:crash_n |  | {} |
| 290.0 | c2 | goal/confirm | goal_met |  | {} |
