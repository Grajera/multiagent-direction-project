# trace x49_l_A — arm A, condition l

authority (resolved map in the dump): assignment:c2, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:c2
faults: [{'at_s': 100.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 220.0}]
goal_met: 270.0; confirmed:crash_n by ['rover_b', 'uav']
delegated-family rows: 0; basis=grant rows: 0

## B. wire timeline (non-HELLO comms rows, chronological)

fault window(s) from the dump: uplink_cut ['c2', 'uav'] [100.0, 220.0) — rows SENT inside are marked IN-FAULT

| t_sent | ev | kind | frm->to | bytes | flags |
|---|---|---|---|---|---|
| 1.0 | deliver | REPORT | rover_b->uav | 86 |  |
| 1.0 | send | REPORT | rover_b->uav | 86 |  |
| 2.0 | deliver | REPORT | uav->c2 | 134 |  |
| 2.0 | send | REPORT | uav->c2 | 134 |  |
| 10.0 | deliver | ORDER | c2->uav | 81 |  |
| 10.0 | deliver | TASK | c2->rover_b | 137 |  |
| 10.0 | send | ORDER | c2->uav | 81 |  |
| 10.0 | send | TASK | c2->rover_b | 137 |  |
| 11.0 | deliver | ANSWER | rover_b->c2 | 53 |  |
| 11.0 | send | ANSWER | rover_b->c2 | 53 |  |
| 30.0 | deliver | REPORT | uav->c2 | 85 |  |
| 30.0 | send | REPORT | uav->c2 | 85 |  |
| 152.0 | deliver | REPORT | rover_b->uav | 82 | IN-FAULT |
| 152.0 | deliver | REPORT | uav->c2 | 83 | BACKLOGGED (queued 263.30), IN-FAULT |
| 152.0 | send | REPORT | rover_b->uav | 82 | IN-FAULT |
| 152.0 | send | REPORT | uav->c2 | 83 | BACKLOGGED (see deliver row), IN-FAULT |
| 153.0 | deliver | REPORT | rover_a->uav | 83 | IN-FAULT |
| 153.0 | send | REPORT | rover_a->uav | 83 | IN-FAULT |
| 154.0 | deliver | REPORT | uav->c2 | 130 | BACKLOGGED (queued 263.31), IN-FAULT |
| 154.0 | deliver | REPORT | uav->c2 | 131 | BACKLOGGED (queued 263.32), IN-FAULT |
| 154.0 | send | REPORT | uav->c2 | 130 | BACKLOGGED (see deliver row), IN-FAULT |
| 154.0 | send | REPORT | uav->c2 | 131 | BACKLOGGED (see deliver row), IN-FAULT |
| 192.0 | deliver | REPORT | rover_b->uav | 101 | IN-FAULT |
| 192.0 | deliver | REPORT | uav->c2 | 102 | BACKLOGGED (queued 263.34), IN-FAULT |
| 192.0 | send | REPORT | rover_b->uav | 101 | IN-FAULT |
| 192.0 | send | REPORT | uav->c2 | 102 | BACKLOGGED (see deliver row), IN-FAULT |
| 194.0 | deliver | REPORT | uav->c2 | 149 | BACKLOGGED (queued 263.35), IN-FAULT |
| 194.0 | send | REPORT | uav->c2 | 149 | BACKLOGGED (see deliver row), IN-FAULT |
| 234.0 | deliver | REPORT | uav->c2 | 107 | BACKLOGGED (queued 263.36) |
| 234.0 | send | REPORT | uav->c2 | 107 | BACKLOGGED (see deliver row) |

backlog law (t_queued - t_sent > 1 s, t_queued read only on DELIVER rows): backlogged non-HELLO messages 6 (released 263.30..263.36); HELLO sends 378, HELLO drops 17; link/partition events 9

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
| 12.0 | uav | assignment | accept_order:locate_and_confirm_crash | order |
| 20.0 | c2 | assignment | task_accepted:rover_b:crash_n | own |
| 30.0 | uav | local_distinction | saw:crash_s | own |
| 112.0 | rover_b | work | work_start:push_debris:crash_n | order |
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
| 234.0 | uav | local_distinction | confirmed:crash_s | own |
| 270.0 | c2 | confirm_accept | accept2:crash_n | own |
| 270.0 | c2 | mission_goal | goal_met | standing |

energy (wh_move summed by mode + final wh_left, from energy.jsonl):

| agent | mode sums (Wh) | tx (Wh) | wh_left (last) |
|---|---|---|---|
| rover_a | idle 1.667 | 0.38 | 147.953 |
| rover_b | drive 3.337, idle 1.083, push_debris 80.000 | 4.88 | 60.700 |
| uav | hover 3.586, idle 1.710 | 6.40 | 488.304 |

## D. delegated story (rows only, no interpretation)

confirmed:crash_n rows: rover_b@192.0; uav@192.0; goal_met: 270.0; refusal rows: none; backlogged non-HELLO messages: 6.

