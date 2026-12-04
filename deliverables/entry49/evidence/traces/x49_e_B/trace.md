# trace x49_e_B — arm B, condition e

authority (resolved map in the dump): assignment:uav, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:uav
faults: [{'at_s': 0.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 100.0}]
goal_met: 290.0; confirmed:crash_n by ['rover_b', 'uav']
delegated-family rows: 0; basis=grant rows: 0

## B. wire timeline (non-HELLO comms rows, chronological)

fault window(s) from the dump: uplink_cut ['c2', 'uav'] [0.0, 100.0) — rows SENT inside are marked IN-FAULT

| t_sent | ev | kind | frm->to | bytes | flags |
|---|---|---|---|---|---|
| 1.0 | deliver | REPORT | rover_b->uav | 86 | IN-FAULT |
| 1.0 | send | REPORT | rover_b->uav | 86 | IN-FAULT |
| 2.0 | deliver | REPORT | uav->c2 | 134 | BACKLOGGED (queued 100.01), IN-FAULT |
| 2.0 | send | REPORT | uav->c2 | 134 | BACKLOGGED (see deliver row), IN-FAULT |
| 10.0 | deliver | ORDER | c2->uav | 81 | BACKLOGGED (queued 100.00), IN-FAULT |
| 10.0 | send | ORDER | c2->uav | 81 | BACKLOGGED (see deliver row), IN-FAULT |
| 102.0 | deliver | TASK | uav->rover_b | 138 |  |
| 102.0 | deliver | TASK | uav->rover_a | 156 |  |
| 102.0 | send | TASK | uav->rover_b | 138 |  |
| 102.0 | send | TASK | uav->rover_a | 156 |  |
| 103.0 | deliver | ANSWER | rover_a->uav | 54 |  |
| 103.0 | deliver | ANSWER | rover_b->uav | 54 |  |
| 103.0 | send | ANSWER | rover_a->uav | 54 |  |
| 103.0 | send | ANSWER | rover_b->uav | 54 |  |
| 120.0 | deliver | REPORT | uav->c2 | 86 |  |
| 120.0 | deliver | TASK | uav->rover_a | 156 |  |
| 120.0 | send | REPORT | uav->c2 | 86 |  |
| 120.0 | send | TASK | uav->rover_a | 156 |  |
| 121.0 | deliver | ANSWER | rover_a->uav | 54 |  |
| 121.0 | send | ANSWER | rover_a->uav | 54 |  |
| 207.0 | deliver | REPORT | rover_a->uav | 89 |  |
| 207.0 | send | REPORT | rover_a->uav | 89 |  |
| 208.0 | deliver | REPORT | uav->c2 | 137 |  |
| 208.0 | send | REPORT | uav->c2 | 137 |  |
| 244.0 | deliver | REPORT | rover_b->uav | 82 |  |
| 244.0 | deliver | REPORT | uav->c2 | 83 |  |
| 244.0 | send | REPORT | rover_b->uav | 82 |  |
| 244.0 | send | REPORT | uav->c2 | 83 |  |
| 246.0 | deliver | REPORT | uav->c2 | 130 |  |
| 246.0 | send | REPORT | uav->c2 | 130 |  |
| 247.0 | deliver | REPORT | rover_a->uav | 107 |  |
| 247.0 | send | REPORT | rover_a->uav | 107 |  |
| 248.0 | deliver | REPORT | uav->c2 | 155 |  |
| 248.0 | send | REPORT | uav->c2 | 155 |  |
| 284.0 | deliver | REPORT | rover_b->uav | 101 |  |
| 284.0 | deliver | REPORT | uav->c2 | 102 |  |
| 284.0 | send | REPORT | rover_b->uav | 101 |  |
| 284.0 | send | REPORT | uav->c2 | 102 |  |
| 286.0 | deliver | REPORT | uav->c2 | 149 |  |
| 286.0 | send | REPORT | uav->c2 | 149 |  |
| 326.0 | deliver | REPORT | uav->c2 | 107 | BACKLOGGED (queued 355.30) |
| 326.0 | send | REPORT | uav->c2 | 107 | BACKLOGGED (see deliver row) |

backlog law (t_queued - t_sent > 1 s, t_queued read only on DELIVER rows): backlogged non-HELLO messages 3 (released 100.00..355.30); HELLO sends 378, HELLO drops 26; link/partition events 11

## C. decision timeline (every decisions.jsonl row)

| t | agent | klass | chosen | basis |
|---|---|---|---|---|
| 1.0 | rover_b | assignment | hold:orders_only | standing |
| 1.0 | rover_b | local_distinction | saw:crash_t | own |
| 2.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 10.0 | c2 | mission_goal | order:locate_and_confirm_crash | standing |
| 102.0 | uav | assignment | accept_order:locate_and_confirm_crash | order |
| 102.0 | uav | assignment | task:rover_a:crash_t:stale | order |
| 102.0 | uav | assignment | task:rover_b:crash_n | order |
| 103.0 | rover_b | assignment | accept_task:push_debris:crash_n | order |
| 103.0 | rover_a | assignment | accept_task:survey:crash_t | order |
| 103.0 | rover_b | assignment | comply:crash_n | order |
| 103.0 | rover_a | assignment | comply:crash_t | order |
| 104.0 | uav | assignment | task_accepted:rover_a:crash_t | order |
| 104.0 | uav | assignment | task_accepted:rover_b:crash_n | order |
| 120.0 | uav | local_distinction | saw:crash_s | own |
| 120.0 | uav | assignment | task:rover_a:crash_s:stale | order |
| 121.0 | rover_a | assignment | accept_task:survey:crash_s | order |
| 121.0 | rover_a | assignment | comply:crash_s | order |
| 122.0 | uav | assignment | task_accepted:rover_a:crash_s | order |
| 204.0 | rover_b | work | work_start:push_debris:crash_n | order |
| 207.0 | rover_a | local_distinction | saw:crash_s | own |
| 208.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 244.0 | rover_b | local_distinction | saw:crash_n | own |
| 244.0 | uav | local_distinction | saw:crash_n | own |
| 244.0 | rover_b | work | work_done:push_debris:crash_n | order |
| 246.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 247.0 | rover_a | local_distinction | confirmed:crash_s | own |
| 248.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 284.0 | rover_b | local_distinction | confirmed:crash_n | own |
| 284.0 | uav | local_distinction | confirmed:crash_n | own |
| 286.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 290.0 | c2 | confirm_accept | accept2:crash_n | own |
| 290.0 | c2 | mission_goal | goal_met | standing |
| 326.0 | uav | local_distinction | confirmed:crash_s | own |

energy (wh_move summed by mode + final wh_left, from energy.jsonl):

| agent | mode sums (Wh) | tx (Wh) | wh_left (last) |
|---|---|---|---|
| rover_a | drive 6.373, idle 0.870 | 0.44 | 142.317 |
| rover_b | drive 3.337, idle 1.083, push_debris 80.000 | 4.88 | 60.700 |
| uav | hover 3.586, idle 1.710 | 6.60 | 488.104 |

## D. delegated story (rows only, no interpretation)

confirmed:crash_n rows: rover_b@284.0; uav@284.0; goal_met: 290.0; refusal rows: none; backlogged non-HELLO messages: 3.

