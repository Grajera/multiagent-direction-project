# trace x49_e_A — arm A, condition e

authority (resolved map in the dump): assignment:c2, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:c2
faults: [{'at_s': 0.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 100.0}]
goal_met: 200.0; confirmed:crash_n by ['rover_b', 'uav']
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
| 10.0 | deliver | TASK | c2->rover_b | 137 | IN-FAULT |
| 10.0 | send | ORDER | c2->uav | 81 | BACKLOGGED (see deliver row), IN-FAULT |
| 10.0 | send | TASK | c2->rover_b | 137 | IN-FAULT |
| 11.0 | deliver | ANSWER | rover_b->c2 | 53 | IN-FAULT |
| 11.0 | send | ANSWER | rover_b->c2 | 53 | IN-FAULT |
| 120.0 | deliver | REPORT | uav->c2 | 86 |  |
| 120.0 | send | REPORT | uav->c2 | 86 |  |
| 152.0 | deliver | REPORT | rover_b->uav | 82 |  |
| 152.0 | deliver | REPORT | uav->c2 | 83 |  |
| 152.0 | send | REPORT | rover_b->uav | 82 |  |
| 152.0 | send | REPORT | uav->c2 | 83 |  |
| 153.0 | deliver | REPORT | rover_a->uav | 83 |  |
| 153.0 | send | REPORT | rover_a->uav | 83 |  |
| 154.0 | deliver | REPORT | uav->c2 | 130 |  |
| 154.0 | deliver | REPORT | uav->c2 | 131 |  |
| 154.0 | send | REPORT | uav->c2 | 130 |  |
| 154.0 | send | REPORT | uav->c2 | 131 |  |
| 192.0 | deliver | REPORT | rover_b->uav | 101 |  |
| 192.0 | deliver | REPORT | uav->c2 | 102 |  |
| 192.0 | send | REPORT | rover_b->uav | 101 |  |
| 192.0 | send | REPORT | uav->c2 | 102 |  |
| 194.0 | deliver | REPORT | uav->c2 | 149 |  |
| 194.0 | send | REPORT | uav->c2 | 149 |  |
| 234.0 | deliver | REPORT | uav->c2 | 107 | BACKLOGGED (queued 263.30) |
| 234.0 | send | REPORT | uav->c2 | 107 | BACKLOGGED (see deliver row) |

backlog law (t_queued - t_sent > 1 s, t_queued read only on DELIVER rows): backlogged non-HELLO messages 3 (released 100.00..263.30); HELLO sends 378, HELLO drops 16; link/partition events 9

## C. decision timeline (every decisions.jsonl row)

| t | agent | klass | chosen | basis |
|---|---|---|---|---|
| 1.0 | rover_b | assignment | hold:orders_only | standing |
| 1.0 | rover_b | local_distinction | saw:crash_t | own |
| 2.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 10.0 | c2 | mission_goal | order:locate_and_confirm_crash | standing |
| 10.0 | c2 | assignment | task:rover_b:crash_n | own |
| 11.0 | rover_b | assignment | accept_task:push_debris:crash_n | order |
| 11.0 | rover_b | assignment | comply:crash_n | order |
| 20.0 | c2 | assignment | task_accepted:rover_b:crash_n | own |
| 102.0 | uav | assignment | accept_order:locate_and_confirm_crash | order |
| 112.0 | rover_b | work | work_start:push_debris:crash_n | order |
| 120.0 | uav | local_distinction | saw:crash_s | own |
| 152.0 | rover_b | local_distinction | saw:crash_n | own |
| 152.0 | uav | local_distinction | saw:crash_n | own |
| 152.0 | rover_b | work | work_done:push_debris:crash_n | order |
| 153.0 | rover_a | assignment | hold:orders_only | standing |
| 153.0 | rover_a | local_distinction | saw:crash_n | own |
| 154.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 154.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 192.0 | rover_b | local_distinction | confirmed:crash_n | own |
| 192.0 | uav | local_distinction | confirmed:crash_n | own |
| 194.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 200.0 | c2 | confirm_accept | accept2:crash_n | own |
| 200.0 | c2 | mission_goal | goal_met | standing |
| 234.0 | uav | local_distinction | confirmed:crash_s | own |

energy (wh_move summed by mode + final wh_left, from energy.jsonl):

| agent | mode sums (Wh) | tx (Wh) | wh_left (last) |
|---|---|---|---|
| rover_a | idle 1.667 | 0.38 | 147.953 |
| rover_b | drive 3.337, idle 1.083, push_debris 80.000 | 4.88 | 60.700 |
| uav | hover 3.586, idle 1.710 | 6.40 | 488.304 |

## D. delegated story (rows only, no interpretation)

confirmed:crash_n rows: rover_b@192.0; uav@192.0; goal_met: 200.0; refusal rows: none; backlogged non-HELLO messages: 3.

