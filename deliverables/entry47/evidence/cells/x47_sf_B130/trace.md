# decision trace — x47_sf_B130

| t | actor | kind | decision | on-wire | why / knowledge |
|---|---|---|---|---|---|
| 1.0 | rover_b | own eye | saw:crash_t |  |  |
| 1.0 | rover_b | communication choice | hold_report:contact:crash_t | NO CONTACT WIRE (withheld — decision only; confirm REPORT stays mandatory: n/a) | selective_report: sight 200.2 m > select_dist_m 130.0 -> hold |
| 1.0 | uav | coordinator | hold:orders_only |  |  |
| 10.0 | c2 | goal/confirm | order:locate_and_confirm_crash |  | {} |
| 102.0 | uav | coordinator | accept_order:locate_and_confirm_crash |  |  |
| 102.0 | uav | coordinator | task:rover_b:crash_n |  |  |
| 244.0 | rover_b | own eye | saw:crash_n |  |  |
| 244.0 | rover_b | communication choice | report:contact:crash_n | REPORT m000232 delivered 244.30854166666668 | selective_report: sight 1.4 m <= select_dist_m 130.0 -> report |
| 244.0 | uav | own eye | saw:crash_n |  |  |
| 245.0 | rover_a | own eye | saw:crash_n |  |  |
| 245.0 | rover_a | communication choice | report:contact:crash_n | REPORT m000237 delivered 245.30864583333334 | selective_report: sight 20.1 m <= select_dist_m 130.0 -> report |
| 245.0 | uav | coordinator | hold:orders_only |  |  |
| 246.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 246.0 | uav | coordinator | forward:REPORT:rover_a |  |  |
| 246.0 | uav→c2 | relay upward | site crash_n | m000238 delivered 246.31354166666668 | c2 LEARNS crash_n at 246.31354166666668 |
| 246.0 | uav→c2 | relay upward | site crash_n | m000239 delivered 250.20645833333333 | c2 LEARNS crash_n at 250.20645833333333 |
| 284.0 | rover_b | own eye | confirmed:crash_n |  |  |
| 284.0 | uav | own eye | confirmed:crash_n |  |  |
| 286.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 286.0 | uav→c2 | relay upward | site crash_n | m000278 delivered 290.20645833333333 | c2 LEARNS crash_n at 290.20645833333333 |
| 290.0 | c2 | goal/confirm | accept2:crash_n |  | {} |
| 290.0 | c2 | goal/confirm | goal_met |  | {} |
