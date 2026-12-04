# trace x49_p_cap — arm probe, condition e

authority (resolved map in the dump): assignment:uav, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:uav
faults: [{'at_s': 0.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 100.0}]
goal_met: 150.0; confirmed:crash_n by ['rover_a', 'uav']
delegated-family rows: 3; basis=grant rows: 4

## A. grant table (dumped scenario.json records; windows half-open [t0,t1))

| id | agent | issuer | klass | sites | window |
|---|---|---|---|---|---|
| watch_n | rover_a | uav | assignment | crash_n | [0.0, 400.0) |
| clear_n | rover_a | uav | work_action | crash_n | [0.0, 400.0) |
| test_t | rover_b | uav | work_action | crash_t | [0.0, 400.0) |

decision rows inside each grant's window for that agent (labeled by basis; GRANT = basis=="grant"):

| grant | t | klass | chosen | basis |
|---|---|---|---|---|
| watch_n | 1.0 | assignment | self_task:crash_n:delegated | GRANT |
| watch_n | 9.0 | work | work_start:push_debris:crash_n | GRANT |
| watch_n | 49.0 | local_distinction | saw:crash_n | own |
| watch_n | 49.0 | work | work_done:push_debris:crash_n | GRANT |
| watch_n | 89.0 | local_distinction | confirmed:crash_n | own |
| watch_n | 103.0 | assignment | accept_task:push_debris:crash_n | order |
| watch_n | 103.0 | assignment | accept_task:survey:crash_t | order |
| watch_n | 103.0 | assignment | comply:crash_n | order |
| watch_n | 103.0 | assignment | comply:crash_t | order |
| watch_n | 121.0 | assignment | accept_task:survey:crash_s | order |
| watch_n | 121.0 | assignment | comply:crash_s | order |
| watch_n | 213.0 | local_distinction | saw:crash_s | own |
| watch_n | 253.0 | local_distinction | confirmed:crash_s | own |
| clear_n | 1.0 | assignment | self_task:crash_n:delegated | GRANT |
| clear_n | 9.0 | work | work_start:push_debris:crash_n | GRANT |
| clear_n | 49.0 | local_distinction | saw:crash_n | own |
| clear_n | 49.0 | work | work_done:push_debris:crash_n | GRANT |
| clear_n | 89.0 | local_distinction | confirmed:crash_n | own |
| clear_n | 103.0 | assignment | accept_task:push_debris:crash_n | order |
| clear_n | 103.0 | assignment | accept_task:survey:crash_t | order |
| clear_n | 103.0 | assignment | comply:crash_n | order |
| clear_n | 103.0 | assignment | comply:crash_t | order |
| clear_n | 121.0 | assignment | accept_task:survey:crash_s | order |
| clear_n | 121.0 | assignment | comply:crash_s | order |
| clear_n | 213.0 | local_distinction | saw:crash_s | own |
| clear_n | 253.0 | local_distinction | confirmed:crash_s | own |
| test_t | 1.0 | local_distinction | saw:crash_t | own |
| test_t | 1.0 | assignment | self_task:crash_t:delegated | GRANT |
| test_t | 41.0 | local_distinction | confirmed:crash_t | own |
| test_t | 46.0 | work | refused_delegated:crash_t | own |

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
| 41.0 | send | REPORT | rover_b->uav | 106 | IN-FAULT |
| 49.0 | deliver | REPORT | rover_a->uav | 81 | IN-FAULT |
| 49.0 | send | REPORT | rover_a->uav | 81 | IN-FAULT |
| 50.0 | deliver | REPORT | uav->c2 | 129 | BACKLOGGED (queued 100.02), IN-FAULT |
| 50.0 | deliver | REPORT | uav->c2 | 87 | BACKLOGGED (queued 100.03), IN-FAULT |
| 50.0 | send | REPORT | uav->c2 | 129 | BACKLOGGED (see deliver row), IN-FAULT |
| 50.0 | send | REPORT | uav->c2 | 87 | BACKLOGGED (see deliver row), IN-FAULT |
| 89.0 | deliver | REPORT | rover_a->uav | 100 | IN-FAULT |
| 89.0 | send | REPORT | rover_a->uav | 100 | IN-FAULT |
| 90.0 | deliver | REPORT | uav->c2 | 148 | BACKLOGGED (queued 100.04), IN-FAULT |
| 90.0 | send | REPORT | uav->c2 | 148 | BACKLOGGED (see deliver row), IN-FAULT |
| 102.0 | deliver | TASK | uav->rover_a | 155 |  |
| 102.0 | deliver | TASK | uav->rover_a | 156 |  |
| 102.0 | send | TASK | uav->rover_a | 155 |  |
| 102.0 | send | TASK | uav->rover_a | 156 |  |
| 103.0 | deliver | ANSWER | rover_a->uav | 54 |  |
| 103.0 | deliver | ANSWER | rover_a->uav | 54 |  |
| 103.0 | send | ANSWER | rover_a->uav | 54 |  |
| 103.0 | send | ANSWER | rover_a->uav | 54 |  |
| 120.0 | deliver | REPORT | uav->c2 | 86 |  |
| 120.0 | deliver | TASK | uav->rover_a | 156 |  |
| 120.0 | send | REPORT | uav->c2 | 86 |  |
| 120.0 | send | TASK | uav->rover_a | 156 |  |
| 121.0 | deliver | ANSWER | rover_a->uav | 54 |  |
| 121.0 | send | ANSWER | rover_a->uav | 54 |  |
| 142.0 | deliver | REPORT | uav->c2 | 102 |  |
| 142.0 | send | REPORT | uav->c2 | 102 |  |
| 184.0 | deliver | REPORT | uav->c2 | 107 | BACKLOGGED (queued 213.30) |
| 184.0 | send | REPORT | uav->c2 | 107 | BACKLOGGED (see deliver row) |
| 213.0 | deliver | REPORT | rover_a->uav | 89 |  |
| 213.0 | send | REPORT | rover_a->uav | 89 |  |
| 214.0 | deliver | REPORT | uav->c2 | 137 |  |
| 214.0 | send | REPORT | uav->c2 | 137 |  |
| 253.0 | send | REPORT | rover_a->uav | 108 |  |

backlog law (t_queued - t_sent > 1 s, t_queued read only on DELIVER rows): backlogged non-HELLO messages 6 (released 100.00..213.30); HELLO sends 378, HELLO drops 306; link/partition events 18

## C. decision timeline (every decisions.jsonl row)

| t | agent | klass | chosen | basis |
|---|---|---|---|---|
| 1.0 | rover_b | local_distinction | saw:crash_t | own |
| 1.0 | rover_a | assignment | self_task:crash_n:delegated | **GRANT** |
| 1.0 | rover_b | assignment | self_task:crash_t:delegated | **GRANT** |
| 2.0 | uav | assignment | forward:REPORT:rover_b | standing |
| 9.0 | rover_a | work | work_start:push_debris:crash_n | **GRANT** |
| 10.0 | c2 | mission_goal | order:locate_and_confirm_crash | standing |
| 41.0 | rover_b | local_distinction | confirmed:crash_t | own |
| 46.0 | rover_b | work | refused_delegated:crash_t | own |
| 49.0 | rover_a | local_distinction | saw:crash_n | own |
| 49.0 | rover_a | work | work_done:push_debris:crash_n | **GRANT** |
| 50.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 50.0 | uav | local_distinction | saw:crash_n | own |
| 89.0 | rover_a | local_distinction | confirmed:crash_n | own |
| 90.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 102.0 | uav | assignment | accept_order:locate_and_confirm_crash | order |
| 102.0 | uav | assignment | task:rover_a:crash_n:stale | order |
| 102.0 | uav | assignment | task:rover_a:crash_t:stale | order |
| 103.0 | rover_a | assignment | accept_task:push_debris:crash_n | order |
| 103.0 | rover_a | assignment | accept_task:survey:crash_t | order |
| 103.0 | rover_a | assignment | comply:crash_n | order |
| 103.0 | rover_a | assignment | comply:crash_t | order |
| 104.0 | uav | assignment | task_accepted:rover_a:crash_n | order |
| 104.0 | uav | assignment | task_accepted:rover_a:crash_t | order |
| 120.0 | uav | local_distinction | saw:crash_s | own |
| 120.0 | uav | assignment | task:rover_a:crash_s:stale | order |
| 121.0 | rover_a | assignment | accept_task:survey:crash_s | order |
| 121.0 | rover_a | assignment | comply:crash_s | order |
| 122.0 | uav | assignment | task_accepted:rover_a:crash_s | order |
| 142.0 | uav | local_distinction | confirmed:crash_n | own |
| 150.0 | c2 | confirm_accept | accept2:crash_n | own |
| 150.0 | c2 | mission_goal | goal_met | standing |
| 184.0 | uav | local_distinction | confirmed:crash_s | own |
| 213.0 | rover_a | local_distinction | saw:crash_s | own |
| 214.0 | uav | assignment | forward:REPORT:rover_a | standing |
| 253.0 | rover_a | local_distinction | confirmed:crash_s | own |

energy (wh_move summed by mode + final wh_left, from energy.jsonl):

| agent | mode sums (Wh) | tx (Wh) | wh_left (last) |
|---|---|---|---|
| rover_a | drive 6.850, idle 0.644, push_debris 80.000 | 0.50 | 62.006 |
| rover_b | drive 1.493, idle 1.480 | 4.84 | 142.187 |
| uav | hover 3.586, idle 1.710 | 6.55 | 488.154 |

## D. delegated story (rows only, no interpretation)

self_task:crash_n:delegated rover_a t=1.0 basis grant under watch_n (klass assignment) [0.0,400.0); self_task:crash_t:delegated rover_b t=1.0 basis=grant; NO dumped assignment grant names rover_b+crash_t; records naming agent+site of another klass: test_t (klass work_action) [0.0,400.0); window contains t=1.0: True; work_start:push_debris:crash_n rover_a t=9.0 basis grant under clear_n (klass work_action) [0.0,400.0); refused_delegated:crash_t rover_b t=46.0 basis=own; work_action grant(s) naming rover_b+crash_t: test_t (klass work_action) [0.0,400.0); window contains t=46.0: True; work_done:push_debris:crash_n rover_a t=49.0 basis grant under clear_n (klass work_action) [0.0,400.0); confirmed:crash_n rows: rover_a@89.0; uav@142.0; goal_met: 150.0; refusal rows: refused_delegated:crash_t rover_b@46.0; backlogged non-HELLO messages: 6.

