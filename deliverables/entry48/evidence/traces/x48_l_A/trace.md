# trace x48_l_A — arm A, condition l

authority (resolved at load): assignment:c2, confirm_accept:c2, discrimination:agent, mission_goal:c2, route:agent, work_action:c2
faults: [{'at_s': 100.0, 'kind': 'uplink_cut', 'pair': ['c2', 'uav'], 'until_s': 220.0}]; roe rover_a=1 rover_b=1
goal_met: 270.0; confirmers crash_n: ['rover_b', 'uav']

## wire + decisions (non-HELLO), interleaved

| t | kind/event | path | site/what |
|---|---|---|---|
| 1.0 | DEC rover_b | local_distinction | saw:crash_t |
| 1.0 | DEC rover_b | assignment | ask:crash_t |
| 1.0 | SEND QUERY | rover_b->uav | crash_t deliver+0.31 |
| 1.0 | SEND REPORT | rover_b->uav | crash_t deliver+0.31 |
| 2.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 2.0 | DEC uav | assignment | forward:QUERY:rover_b |
| 2.0 | SEND QUERY | uav->c2 | crash_t deliver+0.32 |
| 2.0 | SEND REPORT | uav->c2 | crash_t deliver+0.31 |
| 10.0 | DEC c2 | assignment | answer_no:crash_t |
| 10.0 | DEC c2 | mission_goal | order:locate_and_confirm_crash |
| 10.0 | DEC c2 | assignment | task:rover_b:crash_n |
| 10.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 10.0 | SEND ORDER | c2->uav | locate_and_confirm_crash deliver+0.63 |
| 10.0 | SEND TASK | c2->rover_b | crash_n work_ok=True push_debris deliver+0.63 |
| 11.0 | DEC rover_b | assignment | comply:crash_n |
| 11.0 | DEC rover_b | assignment | accept_task:push_debris:crash_n |
| 11.0 | SEND ANSWER | rover_b->c2 |  yes=True deliver+0.31 |
| 12.0 | DEC uav | assignment | forward:ANSWER:rover_b |
| 12.0 | DEC uav | assignment | accept_order:locate_and_confirm_crash |
| 12.0 | SEND ANSWER | uav->rover_b |  yes=False deliver+0.31 |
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
| 153.0 | DEC rover_a | assignment | ask:crash_n |
| 153.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.31 |
| 153.0 | SEND REPORT | rover_a->uav | crash_n deliver+0.31 |
| 154.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 154.0 | DEC uav | assignment | forward:REPORT:rover_a |
| 154.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 154.0 | SEND QUERY | uav->c2 | crash_n |
| 154.0 | SEND REPORT | uav->c2 | crash_n |
| 154.0 | SEND REPORT | uav->c2 | crash_n |
| 173.0 | DEC rover_a | assignment | hold:crash_n:asked |
| 174.0 | DEC rover_a | assignment | ask:crash_n |
| 174.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 176.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 176.0 | SEND QUERY | uav->c2 | crash_n |
| 192.0 | DEC rover_b | local_distinction | confirmed:crash_n |
| 192.0 | DEC uav | local_distinction | confirmed:crash_n |
| 192.0 | SEND REPORT | rover_b->uav | crash_n deliver+0.31 |
| 192.0 | SEND REPORT | uav->c2 | crash_n |
| 194.0 | DEC rover_a | assignment | hold:crash_n:asked |
| 194.0 | DEC uav | assignment | forward:REPORT:rover_b |
| 194.0 | SEND REPORT | uav->c2 | crash_n |
| 195.0 | DEC rover_a | assignment | ask:crash_n |
| 195.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 196.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 196.0 | SEND QUERY | uav->c2 | crash_n |
| 215.0 | DEC rover_a | assignment | hold:crash_n:asked |
| 216.0 | DEC rover_a | assignment | ask:crash_n |
| 216.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 218.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 218.0 | SEND QUERY | uav->c2 | crash_n |
| 234.0 | DEC uav | local_distinction | confirmed:crash_s |
| 234.0 | SEND REPORT | uav->c2 | crash_s |
| 236.0 | DEC rover_a | assignment | hold:crash_n:asked |
| 237.0 | DEC rover_a | assignment | ask:crash_n |
| 237.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 238.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 238.0 | SEND QUERY | uav->c2 | crash_n |
| 257.0 | DEC rover_a | assignment | hold:crash_n:asked |
| 258.0 | DEC rover_a | assignment | ask:crash_n |
| 258.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 260.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 260.0 | SEND QUERY | uav->c2 | crash_n |
| 270.0 | DEC c2 | assignment | answer_no:crash_n |
| 270.0 | DEC c2 | assignment | answer_no:crash_n |
| 270.0 | DEC c2 | confirm_accept | accept2:crash_n |
| 270.0 | DEC c2 | assignment | answer_no:crash_n |
| 270.0 | DEC c2 | assignment | answer_no:crash_n |
| 270.0 | DEC c2 | assignment | answer_no:crash_n |
| 270.0 | DEC c2 | assignment | answer_no:crash_n |
| 270.0 | DEC c2 | mission_goal | goal_met |
| 270.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 270.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.63 |
| 270.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.65 |
| 270.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.66 |
| 270.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.68 |
| 270.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.69 |
| 272.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 272.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 272.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 272.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 272.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 272.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 272.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 272.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.32 |
| 272.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.33 |
| 272.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.34 |
| 272.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.35 |
| 272.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.36 |
| 273.0 | DEC rover_a | assignment | stand_down:crash_n |
| 273.0 | DEC rover_a | assignment | ask:crash_n |
| 273.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 274.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 274.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 280.0 | DEC c2 | assignment | answer_no:crash_n |
| 280.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 282.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 282.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 283.0 | DEC rover_a | assignment | stand_down:crash_n |
| 283.0 | DEC rover_a | assignment | ask:crash_n |
| 283.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 284.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 284.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 290.0 | DEC c2 | assignment | answer_no:crash_n |
| 290.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 292.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 292.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 293.0 | DEC rover_a | assignment | stand_down:crash_n |
| 293.0 | DEC rover_a | assignment | ask:crash_n |
| 293.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 294.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 294.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 300.0 | DEC c2 | assignment | answer_no:crash_n |
| 300.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 302.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 302.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 303.0 | DEC rover_a | assignment | stand_down:crash_n |
| 303.0 | DEC rover_a | assignment | ask:crash_n |
| 303.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 304.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 304.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 310.0 | DEC c2 | assignment | answer_no:crash_n |
| 310.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 312.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 312.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 313.0 | DEC rover_a | assignment | stand_down:crash_n |
| 313.0 | DEC rover_a | assignment | ask:crash_n |
| 313.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 314.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 314.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 320.0 | DEC c2 | assignment | answer_no:crash_n |
| 320.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 322.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 322.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 323.0 | DEC rover_a | assignment | stand_down:crash_n |
| 323.0 | DEC rover_a | assignment | ask:crash_n |
| 323.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 324.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 324.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 330.0 | DEC c2 | assignment | answer_no:crash_n |
| 330.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 332.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 332.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 333.0 | DEC rover_a | assignment | stand_down:crash_n |
| 333.0 | DEC rover_a | assignment | ask:crash_n |
| 333.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 334.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 334.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 340.0 | DEC c2 | assignment | answer_no:crash_n |
| 340.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 342.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 342.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 343.0 | DEC rover_a | assignment | stand_down:crash_n |
| 343.0 | DEC rover_a | assignment | ask:crash_n |
| 343.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 344.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 344.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 350.0 | DEC c2 | assignment | answer_no:crash_n |
| 350.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 352.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 352.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 353.0 | DEC rover_a | assignment | stand_down:crash_n |
| 353.0 | DEC rover_a | assignment | ask:crash_n |
| 353.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 354.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 354.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 360.0 | DEC c2 | assignment | answer_no:crash_n |
| 360.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 362.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 362.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 363.0 | DEC rover_a | assignment | stand_down:crash_n |
| 363.0 | DEC rover_a | assignment | ask:crash_n |
| 363.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 364.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 364.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 370.0 | DEC c2 | assignment | answer_no:crash_n |
| 370.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 372.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 372.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 373.0 | DEC rover_a | assignment | stand_down:crash_n |
| 373.0 | DEC rover_a | assignment | ask:crash_n |
| 373.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 374.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 374.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 380.0 | DEC c2 | assignment | answer_no:crash_n |
| 380.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 382.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 382.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 383.0 | DEC rover_a | assignment | stand_down:crash_n |
| 383.0 | DEC rover_a | assignment | ask:crash_n |
| 383.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 384.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 384.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 390.0 | DEC c2 | assignment | answer_no:crash_n |
| 390.0 | SEND ANSWER | c2->uav |  yes=False deliver+0.62 |
| 392.0 | DEC uav | assignment | forward:ANSWER:rover_a |
| 392.0 | SEND ANSWER | uav->rover_a |  yes=False deliver+0.31 |
| 393.0 | DEC rover_a | assignment | stand_down:crash_n |
| 393.0 | DEC rover_a | assignment | ask:crash_n |
| 393.0 | SEND QUERY | rover_a->uav | crash_n deliver+0.30 |
| 394.0 | DEC uav | assignment | forward:QUERY:rover_a |
| 394.0 | SEND QUERY | uav->c2 | crash_n deliver+0.31 |
| 400.0 | DEC c2 | assignment | answer_no:crash_n |
| 400.0 | SEND ANSWER | c2->uav |  yes=False |

comms background: HELLO sends 378, drops 17, backlogged messages 12 (released 263.30..263.40)
relay geometry: uav->c2 811 m at t=220 (OUTSIDE 450 m horizon: parked over crash_s), 448 m at release 263.30 — the queue rode the aircraft, not the fault calendar
