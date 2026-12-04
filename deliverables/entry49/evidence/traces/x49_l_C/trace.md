# trace x49_l_C — arm C, condition l

authority (resolved map in the dump): assignment:uav, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:uav
faults: [{'at_s': 100.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 220.0}]
goal_met: 100.0; confirmed:crash_n by ['rover_b', 'uav']
delegated-family rows: 2; basis=grant rows: 4

## A. grant table (dumped scenario.json records; windows half-open [t0,t1))

| id | agent | issuer | klass | sites | window |
|---|---|---|---|---|---|
| watch_n | rover_a | uav | assignment | crash_n | [0.0, 400.0) |
| clear_n | rover_a | uav | work_action | crash_n | [0.0, 400.0) |
| watch_t | rover_b | uav | assignment | crash_t | [0.0, 400.0) |

decision rows inside each grant's window for that agent (labeled by basis; GRANT = basis=="grant"):

| grant | t | klass | chosen | basis |
|---|---|---|---|---|
| watch_n | 1.0 | assignment | self_task:crash_n:delegated | GRANT |
| watch_n | 9.0 | work | work_start:push_debris:crash_n | GRANT |
| watch_n | 49.0 | local_distinction | saw:crash_n | own |
| watch_n | 49.0 | work | work_done:push_debris:crash_n | GRANT |
| watch_n | 63.0 | assignment | accept_task:survey:crash_s | order |
| watch_n | 63.0 | assignment | accept_task:survey:crash_t | order |
| watch_n | 63.0 | assignment | comply:crash_s | order |
| watch_n | 63.0 | assignment | comply:crash_t | order |
| watch_n | 110.0 | local_distinction | saw:crash_t | own |
| watch_n | 150.0 | local_distinction | confirmed:crash_t | own |
| clear_n | 1.0 | assignment | self_task:crash_n:delegated | GRANT |
| clear_n | 9.0 | work | work_start:push_debris:crash_n | GRANT |
| clear_n | 49.0 | local_distinction | saw:crash_n | own |
| clear_n | 49.0 | work | work_done:push_debris:crash_n | GRANT |
| clear_n | 63.0 | assignment | accept_task:survey:crash_s | order |
| clear_n | 63.0 | assignment | accept_task:survey:crash_t | order |
| clear_n | 63.0 | assignment | comply:crash_s | order |
| clear_n | 63.0 | assignment | comply:crash_t | order |
| clear_n | 110.0 | local_distinction | saw:crash_t | own |
| clear_n | 150.0 | local_distinction | confirmed:crash_t | own |
| watch_t | 1.0 | local_distinction | saw:crash_t | own |
| watch_t | 1.0 | assignment | self_task:crash_t:delegated | GRANT |
| watch_t | 13.0 | assignment | accept_task:push_debris:crash_n | order |
| watch_t | 13.0 | assignment | comply:crash_n | order |
| watch_t | 49.0 | local_distinction | saw:crash_n | own |
| watch_t | 89.0 | local_distinction | confirmed:crash_n | own |
| watch_t | 122.0 | work | work_start:push_debris:crash_n | order |
| watch_t | 162.0 | work | work_done:push_debris:crash_n | order |

## B. wire timeline (non-HELLO comms rows, chronological)

fault window(s) from the dump: uplink_cut ['c2', 'uav'] [100.0, 220.0) — rows SENT inside are marked IN-FAULT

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
| 49.0 | deliver | REPORT | rover_a->uav | 81 |  |
| 49.0 | deliver | REPORT | rover_b->uav | 87 |  |
| 49.0 | send | REPORT | rover_a->uav | 81 |  |
| 49.0 | send | REPORT | rover_b->uav | 87 |  |
| 50.0 | deliver | REPORT | uav->c2 | 129 |  |
| 50.0 | deliver | REPORT | uav->c2 | 135 |  |
| 50.0 | deliver | REPORT | uav->c2 | 82 |  |
| 50.0 | send | REPORT | uav->c2 | 129 |  |
| 50.0 | send | REPORT | uav->c2 | 135 |  |
| 50.0 | send | REPORT | uav->c2 | 82 |  |
| 62.0 | deliver | TASK | uav->rover_a | 138 |  |
| 62.0 | deliver | TASK | uav->rover_a | 138 |  |
| 62.0 | send | TASK | uav->rover_a | 138 |  |
| 62.0 | send | TASK | uav->rover_a | 138 |  |
| 63.0 | deliver | ANSWER | rover_a->uav | 53 |  |
| 63.0 | deliver | ANSWER | rover_a->uav | 53 |  |
| 63.0 | send | ANSWER | rover_a->uav | 53 |  |
| 63.0 | send | ANSWER | rover_a->uav | 53 |  |
| 89.0 | deliver | REPORT | rover_b->uav | 104 |  |
| 89.0 | send | REPORT | rover_b->uav | 104 |  |
| 90.0 | deliver | REPORT | uav->c2 | 152 |  |
| 90.0 | deliver | REPORT | uav->c2 | 101 |  |
| 90.0 | send | REPORT | uav->c2 | 152 |  |
| 90.0 | send | REPORT | uav->c2 | 101 |  |
| 110.0 | deliver | REPORT | rover_a->uav | 88 | IN-FAULT |
| 110.0 | send | REPORT | rover_a->uav | 88 | IN-FAULT |
| 112.0 | deliver | REPORT | uav->c2 | 136 | BACKLOGGED (queued 220.01), IN-FAULT |
| 112.0 | send | REPORT | uav->c2 | 136 | BACKLOGGED (see deliver row), IN-FAULT |
| 132.0 | deliver | REPORT | uav->c2 | 107 | BACKLOGGED (queued 220.02), IN-FAULT |
| 132.0 | send | REPORT | uav->c2 | 107 | BACKLOGGED (see deliver row), IN-FAULT |
| 150.0 | deliver | REPORT | rover_a->uav | 108 | IN-FAULT |
| 150.0 | send | REPORT | rover_a->uav | 108 | IN-FAULT |
| 152.0 | deliver | REPORT | uav->c2 | 156 | BACKLOGGED (queued 220.03), IN-FAULT |
| 152.0 | send | REPORT | uav->c2 | 156 | BACKLOGGED (see deliver row), IN-FAULT |

backlog law (t_queued - t_sent > 1 s, t_queued read only on DELIVER rows): backlogged non-HELLO messages 3 (released 220.01..220.03); HELLO sends 378, HELLO drops 90; link/partition events 15

## C. decision timeline (every decisions.jsonl row)

| t | agent | klass | chosen | basis |
|---|---|---|---|---|
| 1.0 | rover_b | local_distinction | saw:crash_t | own |
| 1.0 | rover_a | assignment | self_task:crash_n:delegated | **GRANT** |
| 1.0 | rover_b | assignment | self_task:crash_t:delegated | **GRANT** |
| 2.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 9.0 | rover_a | work | work_start:push_debris:crash_n | **GRANT** |
| 10.0 | c2 | mission_goal | order:locate_and_confirm_crash | standing |
| 12.0 | uav | assignment | accept_order:locate_and_confirm_crash | order |
| 12.0 | uav | assignment | none_eligible:crash_t | order |
| 12.0 | uav | assignment | task:rover_b:crash_n | order |
| 13.0 | rover_b | assignment | accept_task:push_debris:crash_n | order |
| 13.0 | rover_b | assignment | comply:crash_n | order |
| 14.0 | uav | assignment | task_accepted:rover_b:crash_n | order |
| 30.0 | uav | assignment | none_eligible:crash_s | order |
| 30.0 | uav | local_distinction | saw:crash_s | own |
| 49.0 | rover_a | local_distinction | saw:crash_n | own |
| 49.0 | rover_b | local_distinction | saw:crash_n | own |
| 49.0 | rover_a | work | work_done:push_debris:crash_n | **GRANT** |
| 50.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 50.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 50.0 | uav | local_distinction | saw:crash_n | own |
| 62.0 | uav | assignment | task:rover_a:crash_s | order |
| 62.0 | uav | assignment | task:rover_a:crash_t | order |
| 63.0 | rover_a | assignment | accept_task:survey:crash_s | order |
| 63.0 | rover_a | assignment | accept_task:survey:crash_t | order |
| 63.0 | rover_a | assignment | comply:crash_s | order |
| 63.0 | rover_a | assignment | comply:crash_t | order |
| 64.0 | uav | assignment | task_accepted:rover_a:crash_s | order |
| 64.0 | uav | assignment | task_accepted:rover_a:crash_t | order |
| 89.0 | rover_b | local_distinction | confirmed:crash_n | own |
| 90.0 | uav | local_distinction | confirmed:crash_n | own |
| 90.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 100.0 | c2 | confirm_accept | accept2:crash_n | own |
| 100.0 | c2 | mission_goal | goal_met | standing |
| 110.0 | rover_a | local_distinction | saw:crash_t | own |
| 112.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 122.0 | rover_b | work | work_start:push_debris:crash_n | order |
| 132.0 | uav | local_distinction | confirmed:crash_s | own |
| 150.0 | rover_a | local_distinction | confirmed:crash_t | own |
| 152.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 162.0 | rover_b | work | work_done:push_debris:crash_n | order |

energy (wh_move summed by mode + final wh_left, from energy.jsonl):

| agent | mode sums (Wh) | tx (Wh) | wh_left (last) |
|---|---|---|---|
| rover_a | drive 4.740, idle 0.908, push_debris 80.000 | 0.46 | 63.892 |
| rover_b | drive 4.017, idle 0.998, push_debris 80.000 | 4.88 | 60.105 |
| uav | hover 3.586, idle 1.710 | 6.65 | 488.054 |

## D. delegated story (rows only, no interpretation)

self_task:crash_n:delegated rover_a t=1.0 basis grant under watch_n (klass assignment) [0.0,400.0); self_task:crash_t:delegated rover_b t=1.0 basis grant under watch_t (klass assignment) [0.0,400.0); work_start:push_debris:crash_n rover_a t=9.0 basis grant under clear_n (klass work_action) [0.0,400.0); work_done:push_debris:crash_n rover_a t=49.0 basis grant under clear_n (klass work_action) [0.0,400.0); confirmed:crash_n rows: rover_b@89.0; uav@90.0; goal_met: 100.0; refusal rows: none; backlogged non-HELLO messages: 3.

