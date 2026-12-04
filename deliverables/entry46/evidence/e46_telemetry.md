# entry 46 telemetry (counted from ledgers, never estimated)

bytes = serialized PAYLOAD size the sim models; the sim defines no framing or protocol-overhead model, so NO on-wire byte estimate is claimed anywhere

never_sent rows (hold_report:*) are explicit not-send decisions; they are counted apart from dropped sends

battery Wh are SIMULATED draws; LLM inference energy is host-side, not in any battery; the 80 Wh/40 s debris-clearing cost is a DECLARED HYPOTHETICAL parameter

| cell | sends by kind (non-HELLO) | HELLO s/d/drop | bytes non-HELLO | never-sent (status/contact) | tasking-holds |
|---|---|---|---|---|---|
| x46/fixed_a | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/fixed_b | {'ORDER': '1/1', 'TASK': '1/1', 'ANSWER': '1/1', 'REPORT': '9/9'} | 285/266/11 | 1220 | {} | 91 |
| x46/inline | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '11/11'} | 285/264/14 | 1706 | {} | 0 |
| x46/ppo:0 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/ppo:1 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1339 | {} | 1 |
| x46/ppo:2 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/ppo:3 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1339 | {} | 1 |
| x46/ppo:4 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/ppo:5 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/ppo:6 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/ppo:7 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/ppo:8 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/ppo:9 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46/rule_based | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '11/11'} | 285/264/14 | 1706 | {} | 0 |
| x46_fa/fixed_a | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/fixed_b | {'ORDER': '1/1', 'TASK': '1/1', 'ANSWER': '1/1', 'REPORT': '9/9'} | 285/266/11 | 1220 | {} | 91 |
| x46_fa/inline | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '11/11'} | 285/264/14 | 1706 | {} | 0 |
| x46_fa/ppo:0 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/ppo:1 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1339 | {} | 1 |
| x46_fa/ppo:2 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/ppo:3 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1339 | {} | 1 |
| x46_fa/ppo:4 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/ppo:5 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/ppo:6 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/ppo:7 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/ppo:8 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/ppo:9 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_fa/rule_based | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '11/11'} | 285/264/14 | 1706 | {} | 0 |
| x46_la/fixed_a | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/fixed_b | {'ORDER': '1/1', 'TASK': '1/1', 'ANSWER': '1/1', 'REPORT': '9/9'} | 285/266/11 | 1220 | {} | 91 |
| x46_la/inline | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '11/11'} | 285/264/14 | 1706 | {} | 0 |
| x46_la/ppo:0 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/ppo:1 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 585 | {} | 1 |
| x46_la/ppo:2 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/ppo:3 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 585 | {} | 1 |
| x46_la/ppo:4 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/ppo:5 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/ppo:6 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/ppo:7 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/ppo:8 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/ppo:9 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '1/1'} | 228/215/9 | 602 | {} | 0 |
| x46_la/rule_based | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '11/11'} | 285/264/14 | 1706 | {} | 0 |
| x46_la_fa/fixed_a | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '5/5'} | 285/249/30 | 1115 | {} | 99 |
| x46_la_fa/fixed_b | {'ORDER': '1/1', 'TASK': '1/1', 'ANSWER': '1/1', 'REPORT': '9/9'} | 285/266/11 | 1220 | {} | 91 |
| x46_la_fa/inline | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '11/11'} | 285/264/14 | 1706 | {} | 0 |
| x46_la_fa/ppo:0 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:1 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:2 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:3 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:4 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:5 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:6 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:7 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:8 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/ppo:9 | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '11/11'} | 285/264/14 | 1954 | {} | 0 |
| x46_la_fa/rule_based | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '11/11'} | 285/264/14 | 1706 | {} | 0 |
| x46_lb/fixed_a | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/fixed_b | {'ORDER': '1/1', 'TASK': '1/1', 'ANSWER': '1/1', 'REPORT': '1/1'} | 234/221/9 | 359 | {} | 91 |
| x46_lb/inline | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '5/5'} | 234/219/12 | 1059 | {} | 0 |
| x46_lb/ppo:0 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/ppo:1 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1339 | {} | 1 |
| x46_lb/ppo:2 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/ppo:3 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1339 | {} | 1 |
| x46_lb/ppo:4 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/ppo:5 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/ppo:6 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/ppo:7 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/ppo:8 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/ppo:9 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb/rule_based | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '5/5'} | 234/219/12 | 1059 | {} | 0 |
| x46_lb_fa/fixed_a | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/fixed_b | {'ORDER': '1/1', 'TASK': '1/1', 'ANSWER': '1/1', 'REPORT': '1/1'} | 285/267/9 | 398 | {} | 190 |
| x46_lb_fa/inline | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '8/7'} | 285/232/47 | 1587 | {} | 0 |
| x46_lb_fa/ppo:0 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/ppo:1 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1339 | {} | 1 |
| x46_lb_fa/ppo:2 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/ppo:3 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1339 | {} | 1 |
| x46_lb_fa/ppo:4 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/ppo:5 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/ppo:6 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/ppo:7 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/ppo:8 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/ppo:9 | {'ORDER': '1/1', 'TASK': '2/2', 'ANSWER': '2/2', 'REPORT': '8/7'} | 285/230/49 | 1356 | {} | 0 |
| x46_lb_fa/rule_based | {'ORDER': '1/1', 'TASK': '3/3', 'ANSWER': '3/3', 'REPORT': '8/7'} | 285/232/47 | 1587 | {} | 0 |

## per-cell energy by mode (Wh, simulated)

- x46/fixed_a: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/fixed_b: rover_a=1.57 (), rover_b=87.66 (), uav=7.61 ()
- x46/inline: rover_a=6.32 (), rover_b=87.66 (), uav=7.71 ()
- x46/ppo:0: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:1: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:2: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:3: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:4: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:5: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:6: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:7: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:8: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/ppo:9: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46/rule_based: rover_a=6.32 (), rover_b=87.66 (), uav=7.71 ()
- x46_fa/fixed_a: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/fixed_b: rover_a=1.57 (), rover_b=87.66 (), uav=7.61 ()
- x46_fa/inline: rover_a=6.32 (), rover_b=87.66 (), uav=7.71 ()
- x46_fa/ppo:0: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:1: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:2: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:3: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:4: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:5: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:6: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:7: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:8: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/ppo:9: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_fa/rule_based: rover_a=6.32 (), rover_b=87.66 (), uav=7.71 ()
- x46_la/fixed_a: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/fixed_b: rover_a=1.57 (), rover_b=87.66 (), uav=7.61 ()
- x46_la/inline: rover_a=6.32 (), rover_b=87.66 (), uav=7.71 ()
- x46_la/ppo:0: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:1: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:2: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:3: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:4: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:5: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:6: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:7: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:8: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/ppo:9: rover_a=65.0 (), rover_b=4.21 (), uav=6.14 ()
- x46_la/rule_based: rover_a=6.32 (), rover_b=87.66 (), uav=7.71 ()
- x46_la_fa/fixed_a: rover_a=6.34 (), rover_b=4.85 (), uav=7.04 ()
- x46_la_fa/fixed_b: rover_a=1.57 (), rover_b=87.66 (), uav=7.61 ()
- x46_la_fa/inline: rover_a=6.32 (), rover_b=87.66 (), uav=7.71 ()
- x46_la_fa/ppo:0: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:1: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:2: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:3: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:4: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:5: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:6: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:7: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:8: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/ppo:9: rover_a=6.34 (), rover_b=87.66 (), uav=7.69 ()
- x46_la_fa/rule_based: rover_a=6.32 (), rover_b=87.66 (), uav=7.71 ()
- x46_lb/fixed_a: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/fixed_b: rover_a=1.51 (), rover_b=65.0 (), uav=6.54 ()
- x46_lb/inline: rover_a=6.28 (), rover_b=65.0 (), uav=6.69 ()
- x46_lb/ppo:0: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:1: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:2: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:3: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:4: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:5: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:6: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:7: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:8: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/ppo:9: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb/rule_based: rover_a=6.28 (), rover_b=65.0 (), uav=6.69 ()
- x46_lb_fa/fixed_a: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/fixed_b: rover_a=1.55 (), rover_b=4.87 (), uav=6.89 ()
- x46_lb_fa/inline: rover_a=81.7 (), rover_b=4.87 (), uav=8.17 ()
- x46_lb_fa/ppo:0: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:1: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:2: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:3: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:4: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:5: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:6: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:7: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:8: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/ppo:9: rover_a=81.7 (), rover_b=4.85 (), uav=8.12 ()
- x46_lb_fa/rule_based: rover_a=81.7 (), rover_b=4.87 (), uav=8.17 ()

## LLM inference per run (per seam: calls, tokens, latency)

### out/e46run_x46_lb_llmB digest=88d05f78ee7959ad423b5f61610afd302ec94cb72f4f3d901038732899525618 goal={'at_s': 200.0, 'by': 'c2'} host=PhDMachine
- rover_a.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=807 tok_completion=69 ms_mean=403.0 ms_max=403.0 fallback=0
- rover_b.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=761 tok_completion=22 ms_mean=462.1 ms_max=462.1 fallback=0
- participation: {'rover_a.task_answer_policy': {'selects': 1}, 'rover_b.task_answer_policy': {'selects': 1}}
### out/e46run_x46_lb_llmC digest=838bf77b0d9308d17ba21b9ca6de0ca855f56fb0634c32d580c229371c010c27 goal={'at_s': 200.0, 'by': 'c2'} host=PhDMachine
- rover_a.report_policy: calls=1 roles={'contact_report': 1} tok_prompt=499 tok_completion=61 ms_mean=332.2 ms_max=332.2 fallback=0
- rover_a.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=807 tok_completion=84 ms_mean=345.3 ms_max=345.3 fallback=0
- rover_b.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=761 tok_completion=22 ms_mean=279.9 ms_max=279.9 fallback=0
- participation: {'rover_a.report_policy': {'selects': 1}, 'rover_a.task_answer_policy': {'selects': 1}, 'rover_b.report_policy': {'selects': 0}, 'rover_b.task_answer_policy': {'selects': 1}}
### out/e46run_x46_llmB digest=caad44836b5e1792649e2e624386224d90859210d2f4344bdb1bfd1f3836a57e goal={'at_s': 290.0, 'by': 'c2'} host=PhDMachine
- rover_a.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=809 tok_completion=85 ms_mean=675.2 ms_max=675.2 fallback=0
- rover_b.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=762 tok_completion=98 ms_mean=522.2 ms_max=522.2 fallback=0
- participation: {'rover_a.task_answer_policy': {'selects': 1}, 'rover_b.task_answer_policy': {'selects': 1}}
### out/e46run_x46_llmC digest=7afbfc4c1e17300c0667473f0d3b0f3d8c3d4b95e4fb885598e8940d124bc319 goal={'at_s': 290.0, 'by': 'c2'} host=PhDMachine
- rover_a.report_policy: calls=1 roles={'contact_report': 1} tok_prompt=502 tok_completion=65 ms_mean=324.1 ms_max=324.1 fallback=0
- rover_a.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=809 tok_completion=85 ms_mean=464.0 ms_max=464.0 fallback=0
- rover_b.report_policy: calls=1 roles={'contact_report': 1} tok_prompt=497 tok_completion=61 ms_mean=384.9 ms_max=384.9 fallback=0
- rover_b.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=762 tok_completion=98 ms_mean=441.2 ms_max=441.2 fallback=0
- participation: {'rover_a.report_policy': {'selects': 1}, 'rover_a.task_answer_policy': {'selects': 1}, 'rover_b.report_policy': {'selects': 1}, 'rover_b.task_answer_policy': {'selects': 1}}
### out/e46run_x46_la_llmB digest=d855b1fd473ee606fce6512f4991c0fe3d9fcf911a628394d72b53a4da0729a7 goal={'at_s': 290.0, 'by': 'c2'} host=PhDMachine
- rover_a.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=808 tok_completion=89 ms_mean=461.8 ms_max=461.8 fallback=0
- rover_b.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=762 tok_completion=98 ms_mean=472.7 ms_max=472.7 fallback=0
- participation: {'rover_a.task_answer_policy': {'selects': 1}, 'rover_b.task_answer_policy': {'selects': 1}}
### out/e46run_x46_la_llmC digest=54c6b0527c1b42c264e5b9c62f65984ac63b6e7a21d2e3b9828b6bbeec67f766 goal={'at_s': 290.0, 'by': 'c2'} host=PhDMachine
- rover_a.report_policy: calls=1 roles={'contact_report': 1} tok_prompt=501 tok_completion=66 ms_mean=326.5 ms_max=326.5 fallback=0
- rover_a.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=808 tok_completion=89 ms_mean=433.6 ms_max=433.6 fallback=0
- rover_b.report_policy: calls=1 roles={'contact_report': 1} tok_prompt=497 tok_completion=63 ms_mean=284.2 ms_max=284.2 fallback=0
- rover_b.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=762 tok_completion=98 ms_mean=407.3 ms_max=407.3 fallback=0
- participation: {'rover_a.report_policy': {'selects': 1}, 'rover_a.task_answer_policy': {'selects': 1}, 'rover_b.report_policy': {'selects': 1}, 'rover_b.task_answer_policy': {'selects': 1}}
### out/e46run_x46_lb_llmBt digest=88d05f78ee7959ad423b5f61610afd302ec94cb72f4f3d901038732899525618 goal={'at_s': 200.0, 'by': 'c2'} host=PhDMachine
- rover_a.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=807 tok_completion=84 ms_mean=514.5 ms_max=514.5 fallback=0
- rover_b.task_answer_policy: calls=1 roles={'task_answer': 1} tok_prompt=761 tok_completion=22 ms_mean=217.7 ms_max=217.7 fallback=0
- uav.task_policy: calls=3 roles={'tasker': 3} tok_prompt=1190 tok_completion=201 ms_mean=388.6 ms_max=466.4 fallback=0
- participation: {'rover_a.task_answer_policy': {'selects': 1}, 'rover_b.task_answer_policy': {'selects': 1}, 'uav.task_policy': {'selects': 3}}
