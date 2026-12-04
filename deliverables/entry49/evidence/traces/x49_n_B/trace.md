# trace x49_n_B — arm B, condition n

authority (resolved map in the dump): assignment:uav, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:uav
faults: NONE
goal_met: 200.0; confirmed:crash_n by ['rover_b', 'uav']
delegated-family rows: 0; basis=grant rows: 0

## B. wire timeline (non-HELLO comms rows, chronological)

| t_sent | ev | kind | frm->to | bytes | flags |
|---|---|---|---|---|---|
| 1.0 | deliver | REPORT | rover_b->uav | 86 |  |
| 1.0 | send | REPORT | rover_b->uav | 86 |  |
| 2.0 | deliver | REPORT | uav->c2 | 134 |  |
| 2.0 | send | REPORT | uav->c2 | 134 |  |
| 10.0 | deliver | ORDER | c2->uav | 81 |  |
| 10.0 | send | ORDER | c2->uav | 81 |  |
| 12.0 | deliver | TASK | uav->rover_b | 137 |  |
| 12.0 | send | TASK | uav->rover_b | 137 |  |
| 13.0 | deliver | ANSWER | rover_b->uav | 53 |  |
| 13.0 | send | ANSWER | rover_b->uav | 53 |  |
| 30.0 | deliver | REPORT | uav->c2 | 85 |  |
| 30.0 | send | REPORT | uav->c2 | 85 |  |
| 62.0 | deliver | TASK | uav->rover_a | 138 |  |
| 62.0 | deliver | TASK | uav->rover_a | 138 |  |
| 62.0 | send | TASK | uav->rover_a | 138 |  |
| 62.0 | send | TASK | uav->rover_a | 138 |  |
| 63.0 | deliver | ANSWER | rover_a->uav | 53 |  |
| 63.0 | deliver | ANSWER | rover_a->uav | 53 |  |
| 63.0 | send | ANSWER | rover_a->uav | 53 |  |
| 63.0 | send | ANSWER | rover_a->uav | 53 |  |
| 118.0 | deliver | REPORT | rover_a->uav | 89 |  |
| 118.0 | send | REPORT | rover_a->uav | 89 |  |
| 120.0 | deliver | REPORT | uav->c2 | 137 |  |
| 120.0 | send | REPORT | uav->c2 | 137 |  |
| 154.0 | deliver | REPORT | rover_b->uav | 82 |  |
| 154.0 | deliver | REPORT | uav->c2 | 83 |  |
| 154.0 | send | REPORT | rover_b->uav | 82 |  |
| 154.0 | send | REPORT | uav->c2 | 83 |  |
| 155.0 | deliver | REPORT | rover_a->uav | 89 |  |
| 155.0 | send | REPORT | rover_a->uav | 89 |  |
| 156.0 | deliver | REPORT | uav->c2 | 130 |  |
| 156.0 | deliver | REPORT | uav->c2 | 137 |  |
| 156.0 | send | REPORT | uav->c2 | 130 |  |
| 156.0 | send | REPORT | uav->c2 | 137 |  |
| 158.0 | deliver | REPORT | rover_a->uav | 108 |  |
| 158.0 | send | REPORT | rover_a->uav | 108 |  |
| 160.0 | deliver | REPORT | uav->c2 | 156 |  |
| 160.0 | send | REPORT | uav->c2 | 156 |  |
| 194.0 | deliver | REPORT | rover_b->uav | 101 |  |
| 194.0 | deliver | REPORT | uav->c2 | 102 |  |
| 194.0 | send | REPORT | rover_b->uav | 101 |  |
| 194.0 | send | REPORT | uav->c2 | 102 |  |
| 196.0 | deliver | REPORT | uav->c2 | 149 |  |
| 196.0 | send | REPORT | uav->c2 | 149 |  |
| 236.0 | deliver | REPORT | uav->c2 | 107 | BACKLOGGED (queued 265.30) |
| 236.0 | send | REPORT | uav->c2 | 107 | BACKLOGGED (see deliver row) |

backlog law (t_queued - t_sent > 1 s, t_queued read only on DELIVER rows): backlogged non-HELLO messages 1 (released 265.30..265.30); HELLO sends 378, HELLO drops 79; link/partition events 13

## C. decision timeline (every decisions.jsonl row)

| t | agent | klass | chosen | basis |
|---|---|---|---|---|
| 1.0 | rover_b | assignment | hold:orders_only | standing |
| 1.0 | rover_b | local_distinction | saw:crash_t | own |
| 2.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 10.0 | c2 | mission_goal | order:locate_and_confirm_crash | standing |
| 12.0 | uav | assignment | accept_order:locate_and_confirm_crash | order |
| 12.0 | uav | assignment | none_eligible:crash_t | order |
| 12.0 | uav | assignment | task:rover_b:crash_n | order |
| 13.0 | rover_b | assignment | accept_task:push_debris:crash_n | order |
| 13.0 | rover_b | assignment | comply:crash_n | order |
| 14.0 | uav | assignment | task_accepted:rover_b:crash_n | order |
| 30.0 | uav | assignment | none_eligible:crash_s | order |
| 30.0 | uav | local_distinction | saw:crash_s | own |
| 62.0 | uav | assignment | task:rover_a:crash_s | order |
| 62.0 | uav | assignment | task:rover_a:crash_t | order |
| 63.0 | rover_a | assignment | accept_task:survey:crash_s | order |
| 63.0 | rover_a | assignment | accept_task:survey:crash_t | order |
| 63.0 | rover_a | assignment | comply:crash_s | order |
| 63.0 | rover_a | assignment | comply:crash_t | order |
| 64.0 | uav | assignment | task_accepted:rover_a:crash_s | order |
| 64.0 | uav | assignment | task_accepted:rover_a:crash_t | order |
| 114.0 | rover_b | work | work_start:push_debris:crash_n | order |
| 118.0 | rover_a | local_distinction | saw:crash_t | own |
| 120.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 154.0 | rover_b | local_distinction | saw:crash_n | own |
| 154.0 | uav | local_distinction | saw:crash_n | own |
| 154.0 | rover_b | work | work_done:push_debris:crash_n | order |
| 155.0 | rover_a | local_distinction | saw:crash_n | own |
| 156.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 156.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 158.0 | rover_a | local_distinction | confirmed:crash_t | own |
| 160.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 194.0 | rover_b | local_distinction | confirmed:crash_n | own |
| 194.0 | uav | local_distinction | confirmed:crash_n | own |
| 196.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 200.0 | c2 | confirm_accept | accept2:crash_n | own |
| 200.0 | c2 | mission_goal | goal_met | standing |
| 236.0 | uav | local_distinction | confirmed:crash_s | own |

energy (wh_move summed by mode + final wh_left, from energy.jsonl):

| agent | mode sums (Wh) | tx (Wh) | wh_left (last) |
|---|---|---|---|
| rover_a | drive 4.737, idle 1.075 | 0.46 | 143.729 |
| rover_b | drive 3.337, idle 1.083, push_debris 80.000 | 4.88 | 60.700 |
| uav | hover 3.586, idle 1.710 | 6.65 | 488.054 |

## D. delegated story (rows only, no interpretation)

confirmed:crash_n rows: rover_b@194.0; uav@194.0; goal_met: 200.0; refusal rows: none; backlogged non-HELLO messages: 1.

