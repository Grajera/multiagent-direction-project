# trace — x50_f_llmD

* arm x50_f_llmD git 0038a3d1f1 host PhDMachine python 3.14.4
* report_prompt {'rover_a': 'cost_aware', 'rover_b': 'cost_aware'} — sysm sha cost_aware:b20f76b590c1
* digest (six ledgers, check.digest_from_rows): 33b349f22e6935a148ed24109466b55d2a583d800206375ec89f3d9b3f14ad3f
* goal_met 290.0

## seam decisions (report:/hold_report:contact rows)

- t=    1.0 rover_b  crash_t  report dist=200.16 m
- t=  205.0 rover_a  crash_s  report dist=218.57 m
- t=  244.0 rover_b  crash_n  report dist=1.40 m

reports=3 holds=0

## optional-voice wire (note:contact REPORT sends + relays)

- t_sent=    1.0 rover_b->uav    CONTACT crash_t mid=m000001 delivered=1.3089583333333334
- t_sent=    2.0     uav->c2     RELAY crash_t mid=m000002 delivered=100.220625
- t_sent=  120.0     uav->c2     CONTACT crash_s mid=m000122 delivered=120.30895833333335
- t_sent=  205.0 rover_a->uav    CONTACT crash_s mid=m000203 delivered=205.30916666666667
- t_sent=  206.0     uav->c2     RELAY crash_s mid=m000204 delivered=206.31416666666667
- t_sent=  244.0 rover_b->uav    CONTACT crash_n mid=m000241 delivered=244.30854166666668
- t_sent=  244.0     uav->c2     CONTACT crash_n mid=m000242 delivered=244.30864583333334
- t_sent=  246.0     uav->c2     RELAY crash_n mid=m000247 delivered=246.31354166666668

## knowledge chain (the hangar site crash_t)

- earliest c2-side landing of a crash_t relay: 100.220625
- FIRST task row naming crash_t: 102.0

