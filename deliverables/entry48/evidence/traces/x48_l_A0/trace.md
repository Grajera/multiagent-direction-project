# trace x48_l_A0 — arm A0, condition l

authority (resolved at load): assignment:c2, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:c2
faults: [{'at_s': 100.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 220.0}]; roe rover_a=0 rover_b=0
goal_met: 270.0; confirmers crash_n: ['rover_b', 'uav']

## wire + decisions (non-HELLO), interleaved

| t | kind/event | path | site/what |
|---|---|---|---|
| 1.0 | DEC rover_b | local_distinction | saw:crash_t |
| 1.0 | DEC rover_b | assignment | hold:orders_only |
| 1.0 | SEND REPORT | rover_b->uav | crash_t deliver+0.31 |
| 2.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 2.0 | SEND REPORT | uav->c2 | crash_t deliver+0.31 |
| 10.0 | DEC c2 | mission_goal | order:locate_and_confirm_crash |
| 10.0 | DEC c2 | assignment | task:rover_b:crash_n |
| 10.0 | SEND ORDER | c2->uav | locate_and_confirm_crash deliver+0.62 |
| 10.0 | SEND TASK | c2->rover_b | crash_n work_ok=True push_debris deliver+0.63 |
| 11.0 | DEC rover_b | assignment | comply:crash_n |
| 11.0 | DEC rover_b | assignment | accept_task:push_debris:crash_n |
| 11.0 | SEND ANSWER | rover_b->c2 |  yes=True deliver+0.31 |
| 12.0 | DEC uav | assignment | accept_order:locate_and_confirm_crash |
| 20.0 | DEC c2 | assignment | task_accepted:rover_b:crash_n |
| 30.0 | DEC uav | local_distinction | saw:crash_s |
| 30.0 | SEND REPORT | uav->c2 | crash_s deliver+0.31 |
| 112.0 | DEC rover_b | work | work_start:push_debris:crash_n |
| 152.0 | DEC rover_b | work | work_done:push_debris:crash_n |
| 152.0 | DEC rover_b | local_distinction | saw:crash_n |
| 152.0 | DEC uav | local_distinction | saw:crash_n |
| 152.0 | SEND REPORT | rover_b->uav | crash_n deliver+0.31 |
| 152.0 | SEND REPORT | uav->c2 | crash_n |
| 153.0 | DEC rover_a | local_distinction | saw:crash_n |
| 153.0 | DEC rover_a | assignment | hold:orders_only |
| 153.0 | SEND REPORT | rover_a->uav | crash_n deliver+0.31 |
| 154.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 154.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 154.0 | SEND REPORT | uav->c2 | crash_n |
| 154.0 | SEND REPORT | uav->c2 | crash_n |
| 192.0 | DEC rover_b | local_distinction | confirmed:crash_n |
| 192.0 | DEC uav | local_distinction | confirmed:crash_n |
| 192.0 | SEND REPORT | rover_b->uav | crash_n deliver+0.31 |
| 192.0 | SEND REPORT | uav->c2 | crash_n |
| 194.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 194.0 | SEND REPORT | uav->c2 | crash_n |
| 234.0 | DEC uav | local_distinction | confirmed:crash_s |
| 234.0 | SEND REPORT | uav->c2 | crash_s |
| 270.0 | DEC c2 | confirm_accept | accept2:crash_n |
| 270.0 | DEC c2 | mission_goal | goal_met |

comms background: HELLO sends 378, drops 17, backlogged messages 6 (released 263.30..263.36)
relay geometry: uav->c2 811 m at t=220 (OUTSIDE 450 m horizon: parked over crash_s), 448 m at release 263.30 — the queue rode the aircraft, not the fault calendar
