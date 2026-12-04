# decision trace — x47_c_B130

| t | actor | kind | decision | on-wire | why / knowledge |
|---|---|---|---|---|---|
| 1.0 | rover_b | own eye | saw:crash_t |  |  |
| 1.0 | rover_b | communication choice | report:contact:crash_t | REPORT m000001 delivered 1.3089583333333334 | selective_report: sight 111.8 m <= select_dist_m 130.0 -> report |
| 1.0 | uav | coordinator | hold:orders_only |  |  |
| 2.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 2.0 | uav→c2 | relay upward | site crash_t | m000002 delivered 100.220625 | c2 LEARNS crash_t at 100.220625 |
| 10.0 | c2 | goal/confirm | order:locate_and_confirm_crash |  | {} |
| 102.0 | uav | coordinator | accept_order:locate_and_confirm_crash |  |  |
| 102.0 | uav | coordinator | task:rover_b:crash_n |  |  |
| 102.0 | uav | coordinator | task:rover_a:crash_t:stale |  |  |
| 120.0 | uav | own eye | saw:crash_s |  |  |
| 120.0 | uav | coordinator | task:rover_a:crash_s:stale |  |  |
| 207.0 | rover_a | own eye | saw:crash_s |  |  |
| 207.0 | rover_a | communication choice | hold_report:contact:crash_s | NO CONTACT WIRE (withheld — decision only; confirm REPORT stays mandatory: yes) | selective_report: sight 217.9 m > select_dist_m 130.0 -> hold |
| 244.0 | rover_b | own eye | saw:crash_n |  |  |
| 244.0 | rover_b | communication choice | report:contact:crash_n | REPORT m000239 delivered 244.30854166666668 | selective_report: sight 1.4 m <= select_dist_m 130.0 -> report |
| 244.0 | uav | own eye | saw:crash_n |  |  |
| 246.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 246.0 | uav→c2 | relay upward | site crash_n | m000244 delivered 246.31354166666668 | c2 LEARNS crash_n at 246.31354166666668 |
| 247.0 | rover_a | own eye | confirmed:crash_s |  |  |
| 248.0 | uav | coordinator | forward:REPORT:rover_a |  |  |
| 248.0 | uav→c2 | relay upward | site crash_s | m000246 delivered 250.20645833333333 | c2 LEARNS crash_s at 250.20645833333333 |
| 284.0 | rover_b | own eye | confirmed:crash_n |  |  |
| 284.0 | uav | own eye | confirmed:crash_n |  |  |
| 286.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 286.0 | uav→c2 | relay upward | site crash_n | m000285 delivered 290.20645833333333 | c2 LEARNS crash_n at 290.20645833333333 |
| 290.0 | c2 | goal/confirm | accept2:crash_n |  | {} |
| 290.0 | c2 | goal/confirm | goal_met |  | {} |
| 326.0 | uav | own eye | confirmed:crash_s |  |  |
