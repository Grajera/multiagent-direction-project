# trace x48_l_D — arm D, condition l

authority (resolved at load): assignment:c2, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:c2
DECLARED grant window declared_bounded_delegation: 0.0..105.0 s -> seat uav inside, c2 outside (base centralized); NO comms trigger exists or fires for this flip (the dump's RESOLVED map is the base map; the window replays at every act)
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
| 10.0 | SEND ORDER | c2->uav | locate_and_confirm_crash deliver+0.62 |
| 12.0 | DEC uav | assignment | accept_order:locate_and_confirm_crash |
| 12.0 | DEC uav | assignment | task:rover_b:crash_n |
| 12.0 | DEC uav | assignment | none_eligible:crash_t |
| 12.0 | SEND TASK | uav->rover_b | crash_n work_ok=True push_debris deliver+0.31 |
| 13.0 | DEC rover_b | assignment | comply:crash_n |
| 13.0 | DEC rover_b | assignment | accept_task:push_debris:crash_n |
| 13.0 | SEND ANSWER | rover_b->uav |  yes=True deliver+0.31 |
| 14.0 | DEC uav | assignment | task_accepted:rover_b:crash_n |
| 30.0 | DEC uav | local_distinction | saw:crash_s |
| 30.0 | DEC uav | assignment | none_eligible:crash_s |
| 30.0 | SEND REPORT | uav->c2 | crash_s deliver+0.31 |
| 62.0 | DEC uav | assignment | task:rover_a:crash_s |
| 62.0 | DEC uav | assignment | task:rover_a:crash_t |
| 62.0 | SEND TASK | uav->rover_a | crash_s work_ok=False survey deliver+0.31 |
| 62.0 | SEND TASK | uav->rover_a | crash_t work_ok=False survey deliver+0.33 |
| 63.0 | DEC rover_a | assignment | comply:crash_s |
| 63.0 | DEC rover_a | assignment | accept_task:survey:crash_s |
| 63.0 | DEC rover_a | assignment | comply:crash_t |
| 63.0 | DEC rover_a | assignment | accept_task:survey:crash_t |
| 63.0 | SEND ANSWER | rover_a->uav |  yes=True deliver+0.31 |
| 63.0 | SEND ANSWER | rover_a->uav |  yes=True deliver+0.31 |
| 64.0 | DEC uav | assignment | task_accepted:rover_a:crash_s |
| 64.0 | DEC uav | assignment | task_accepted:rover_a:crash_t |
| 110.0 | DEC c2 | assignment | task:rover_b:crash_n |
| 110.0 | SEND TASK | c2->rover_b | crash_n work_ok=True push_debris deliver+0.63 |
| 111.0 | DEC rover_b | assignment | comply:crash_n |
| 111.0 | DEC rover_b | assignment | accept_task:push_debris:crash_n |
| 111.0 | SEND ANSWER | rover_b->c2 |  yes=True deliver+0.31 |
| 114.0 | DEC rover_b | work | work_start:push_debris:crash_n |
| 118.0 | DEC rover_a | local_distinction | saw:crash_t |
| 118.0 | SEND REPORT | rover_a->uav | crash_t deliver+0.31 |
| 120.0 | DEC c2 | assignment | task_accepted:rover_b:crash_n |
| 120.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 120.0 | SEND REPORT | uav->c2 | crash_t |
| 154.0 | DEC rover_b | work | work_done:push_debris:crash_n |
| 154.0 | DEC rover_b | local_distinction | saw:crash_n |
| 154.0 | DEC uav | local_distinction | saw:crash_n |
| 154.0 | SEND REPORT | rover_b->uav | crash_n deliver+0.31 |
| 154.0 | SEND REPORT | uav->c2 | crash_n |
| 155.0 | DEC rover_a | local_distinction | saw:crash_n |
| 155.0 | SEND REPORT | rover_a->uav | crash_n deliver+0.31 |
| 156.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 156.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 156.0 | SEND REPORT | uav->c2 | crash_n |
| 156.0 | SEND REPORT | uav->c2 | crash_n |
| 158.0 | DEC rover_a | local_distinction | confirmed:crash_t |
| 158.0 | SEND REPORT | rover_a->uav | crash_t deliver+0.31 |
| 160.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 160.0 | SEND REPORT | uav->c2 | crash_t |
| 194.0 | DEC rover_b | local_distinction | confirmed:crash_n |
| 194.0 | DEC uav | local_distinction | confirmed:crash_n |
| 194.0 | SEND REPORT | rover_b->uav | crash_n deliver+0.31 |
| 194.0 | SEND REPORT | uav->c2 | crash_n |
| 196.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 196.0 | SEND REPORT | uav->c2 | crash_n |
| 236.0 | DEC uav | local_distinction | confirmed:crash_s |
| 236.0 | SEND REPORT | uav->c2 | crash_s |
| 270.0 | DEC c2 | confirm_accept | accept2:crash_n |
| 270.0 | DEC c2 | mission_goal | goal_met |

comms background: HELLO sends 378, drops 89, backlogged messages 8 (released 265.30..265.39)
relay geometry: uav->c2 781 m at t=220 (OUTSIDE 450 m horizon: parked over crash_s), 448 m at release 265.30 — the queue rode the aircraft, not the fault calendar
