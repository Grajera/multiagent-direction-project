# trace x48_e_D — arm D, condition e

authority (resolved at load): assignment:c2, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:c2
DECLARED grant window declared_bounded_delegation: 0.0..105.0 s -> seat uav inside, c2 outside (base centralized); NO comms trigger exists or fires for this flip (the dump's RESOLVED map is the base map; the window replays at every act)
faults: [{'at_s': 0.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 100.0}]; roe rover_a=0 rover_b=0
goal_met: 200.0; confirmers crash_n: ['rover_a', 'rover_b', 'uav']

## wire + decisions (non-HELLO), interleaved

| t | kind/event | path | site/what |
|---|---|---|---|
| 1.0 | DEC rover_b | local_distinction | saw:crash_t |
| 1.0 | DEC rover_b | assignment | hold:orders_only |
| 1.0 | SEND REPORT | rover_b->uav | crash_t deliver+0.31 |
| 2.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 2.0 | SEND REPORT | uav->c2 | crash_t |
| 10.0 | DEC c2 | mission_goal | order:locate_and_confirm_crash |
| 10.0 | SEND ORDER | c2->uav | locate_and_confirm_crash |
| 102.0 | DEC uav | assignment | accept_order:locate_and_confirm_crash |
| 102.0 | DEC uav | assignment | task:rover_b:crash_n |
| 102.0 | DEC uav | assignment | task:rover_a:crash_t:stale |
| 102.0 | SEND TASK | uav->rover_b | crash_n work_ok=True push_debris deliver+0.31 |
| 102.0 | SEND TASK | uav->rover_a | crash_t work_ok=False survey deliver+0.32 |
| 103.0 | DEC rover_a | assignment | comply:crash_t |
| 103.0 | DEC rover_a | assignment | accept_task:survey:crash_t |
| 103.0 | DEC rover_b | assignment | comply:crash_n |
| 103.0 | DEC rover_b | assignment | accept_task:push_debris:crash_n |
| 103.0 | SEND ANSWER | rover_a->uav |  yes=True deliver+0.31 |
| 103.0 | SEND ANSWER | rover_b->uav |  yes=True deliver+0.31 |
| 104.0 | DEC uav | assignment | task_accepted:rover_a:crash_t |
| 104.0 | DEC uav | assignment | task_accepted:rover_b:crash_n |
| 110.0 | DEC c2 | assignment | task:rover_a:crash_n |
| 110.0 | SEND TASK | c2->rover_a | crash_n work_ok=True push_debris deliver+0.63 |
| 111.0 | DEC rover_a | assignment | comply:crash_n |
| 111.0 | DEC rover_a | assignment | accept_task:push_debris:crash_n |
| 111.0 | SEND ANSWER | rover_a->c2 |  yes=True deliver+0.31 |
| 113.0 | DEC rover_a | work | work_start:push_debris:crash_n |
| 120.0 | DEC c2 | assignment | task_accepted:rover_a:crash_n |
| 120.0 | DEC uav | local_distinction | saw:crash_s |
| 120.0 | SEND REPORT | uav->c2 | crash_s deliver+0.31 |
| 153.0 | DEC rover_a | work | work_done:push_debris:crash_n |
| 153.0 | DEC rover_a | local_distinction | saw:crash_n |
| 153.0 | DEC rover_b | local_distinction | saw:crash_n |
| 153.0 | SEND REPORT | rover_a->uav | crash_n deliver+0.31 |
| 153.0 | SEND REPORT | rover_b->uav | crash_n deliver+0.31 |
| 154.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 154.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 154.0 | DEC uav | local_distinction | saw:crash_n |
| 154.0 | SEND REPORT | uav->c2 | crash_n deliver+0.31 |
| 154.0 | SEND REPORT | uav->c2 | crash_n deliver+0.33 |
| 154.0 | SEND REPORT | uav->c2 | crash_n deliver+0.34 |
| 193.0 | DEC rover_a | local_distinction | confirmed:crash_n |
| 193.0 | DEC rover_b | local_distinction | confirmed:crash_n |
| 193.0 | SEND REPORT | rover_a->uav | crash_n deliver+0.31 |
| 193.0 | SEND REPORT | rover_b->uav | crash_n deliver+0.31 |
| 194.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 194.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 194.0 | DEC uav | local_distinction | confirmed:crash_n |
| 194.0 | SEND REPORT | uav->c2 | crash_n deliver+0.32 |
| 194.0 | SEND REPORT | uav->c2 | crash_n deliver+0.33 |
| 194.0 | SEND REPORT | uav->c2 | crash_n deliver+0.34 |
| 200.0 | DEC c2 | confirm_accept | accept2:crash_n |
| 200.0 | DEC c2 | mission_goal | goal_met |
| 204.0 | DEC rover_b | work | refused_work_ok:crash_n |
| 236.0 | DEC uav | local_distinction | confirmed:crash_s |
| 236.0 | SEND REPORT | uav->c2 | crash_s |

comms background: HELLO sends 378, drops 16, backlogged messages 3 (released 100.00..265.30)
