# trace x48_e_C — arm C, condition e

authority (resolved at load): assignment:uav, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:uav
faults: [{'at_s': 0.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 100.0}]; roe rover_a=2 rover_b=2
goal_met: UNMET; confirmers crash_n: []

## wire + decisions (non-HELLO), interleaved

| t | kind/event | path | site/what |
|---|---|---|---|
| 1.0 | DEC rover_b | local_distinction | saw:crash_t |
| 1.0 | DEC rover_b | assignment | pursue:crash_t |
| 1.0 | SEND REPORT | rover_b->uav | crash_t deliver+0.31 |
| 2.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 2.0 | SEND REPORT | uav->c2 | crash_t |
| 10.0 | DEC c2 | mission_goal | order:locate_and_confirm_crash |
| 10.0 | SEND ORDER | c2->uav | locate_and_confirm_crash |
| 41.0 | DEC rover_b | local_distinction | confirmed:crash_t |
| 41.0 | SEND REPORT | rover_b->uav | crash_t |
| 102.0 | DEC uav | assignment | accept_order:locate_and_confirm_crash |
| 102.0 | DEC uav | assignment | task:rover_a:crash_n:stale |
| 102.0 | DEC uav | assignment | task:rover_a:crash_t:stale |
| 102.0 | SEND TASK | uav->rover_a | crash_n work_ok=True push_debris deliver+0.32 |
| 102.0 | SEND TASK | uav->rover_a | crash_t work_ok=False survey deliver+0.33 |
| 103.0 | DEC rover_a | assignment | comply:crash_n |
| 103.0 | DEC rover_a | assignment | accept_task:push_debris:crash_n |
| 103.0 | DEC rover_a | assignment | comply:crash_t |
| 103.0 | DEC rover_a | assignment | accept_task:survey:crash_t |
| 103.0 | SEND ANSWER | rover_a->uav |  yes=True deliver+0.31 |
| 103.0 | SEND ANSWER | rover_a->uav |  yes=True deliver+0.31 |
| 104.0 | DEC uav | assignment | task_accepted:rover_a:crash_n |
| 104.0 | DEC uav | assignment | task_accepted:rover_a:crash_t |
| 120.0 | DEC uav | local_distinction | saw:crash_s |
| 120.0 | DEC uav | assignment | task:rover_a:crash_s:stale |
| 120.0 | SEND REPORT | uav->c2 | crash_s deliver+0.31 |
| 120.0 | SEND TASK | uav->rover_a | crash_s work_ok=False survey deliver+0.32 |
| 121.0 | DEC rover_a | assignment | comply:crash_s |
| 121.0 | DEC rover_a | assignment | accept_task:survey:crash_s |
| 121.0 | SEND ANSWER | rover_a->uav |  yes=True deliver+0.31 |
| 122.0 | DEC uav | assignment | task_accepted:rover_a:crash_s |
| 207.0 | DEC rover_a | local_distinction | saw:crash_s |
| 207.0 | SEND REPORT | rover_a->uav | crash_s deliver+0.31 |
| 208.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 208.0 | SEND REPORT | uav->c2 | crash_s deliver+0.31 |
| 247.0 | DEC rover_a | local_distinction | confirmed:crash_s |
| 247.0 | SEND REPORT | rover_a->uav | crash_s deliver+0.31 |
| 248.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 248.0 | SEND REPORT | uav->c2 | crash_s deliver+0.32 |

comms background: HELLO sends 378, drops 278, backlogged messages 2 (released 100.00..100.01)
