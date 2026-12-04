# decision trace — x47_sn_silent

| t | actor | kind | decision | on-wire | why / knowledge |
|---|---|---|---|---|---|
| 1.0 | rover_b | own eye | saw:crash_t |  |  |
| 1.0 | rover_b | communication choice | hold_report:contact:crash_t | NO CONTACT WIRE (withheld — decision only; confirm REPORT stays mandatory: n/a) | silent_report: negative control — this contact stays home by arm law (the wire stays silent; the hold row is the record) |
| 1.0 | uav | coordinator | hold:orders_only |  |  |
| 10.0 | c2 | goal/confirm | order:locate_and_confirm_crash |  | {} |
| 102.0 | uav | coordinator | accept_order:locate_and_confirm_crash |  |  |
| 102.0 | uav | coordinator | task:rover_b:crash_n |  |  |
| 244.0 | rover_b | own eye | saw:crash_n |  |  |
| 244.0 | rover_b | communication choice | hold_report:contact:crash_n | NO CONTACT WIRE (withheld — decision only; confirm REPORT stays mandatory: yes) | silent_report: negative control — this contact stays home by arm law (the wire stays silent; the hold row is the record) |
| 244.0 | uav | own eye | saw:crash_n |  |  |
| 245.0 | rover_a | own eye | saw:crash_n |  |  |
| 245.0 | rover_a | communication choice | hold_report:contact:crash_n | NO CONTACT WIRE (withheld — decision only; confirm REPORT stays mandatory: n/a) | silent_report: negative control — this contact stays home by arm law (the wire stays silent; the hold row is the record) |
| 245.0 | uav | coordinator | hold:orders_only |  |  |
| 284.0 | rover_b | own eye | confirmed:crash_n |  |  |
| 284.0 | uav | own eye | confirmed:crash_n |  |  |
| 286.0 | uav | coordinator | forward:REPORT:rover_b |  |  |
| 286.0 | uav→c2 | relay upward | site crash_n | m000274 delivered 290.20645833333333 | c2 LEARNS crash_n at 290.20645833333333 |
| 290.0 | c2 | goal/confirm | accept2:crash_n |  | {} |
| 290.0 | c2 | goal/confirm | goal_met |  | {} |
