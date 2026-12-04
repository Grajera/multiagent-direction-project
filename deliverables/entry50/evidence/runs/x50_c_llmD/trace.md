# trace — x50_c_llmD

* arm x50_c_llmD git 0038a3d1f1 host PhDMachine python 3.14.4
* report_prompt {'rover_a': 'cost_aware', 'rover_b': 'cost_aware'} — sysm sha cost_aware:b20f76b590c1
* digest (six ledgers, check.digest_from_rows): 66a6bee341ae56a3dd4a40fe555fac7ba95883f08a389c5cf0dcb14047baff3e
* goal_met 290.0

## seam decisions (report:/hold_report:contact rows)

- t=    1.0 rover_b  crash_t  report dist=111.79 m
- t=  207.0 rover_a  crash_s  report dist=217.94 m
- t=  244.0 rover_b  crash_n  report dist=1.40 m

reports=3 holds=0

## optional-voice wire (note:contact REPORT sends + relays)

- t_sent=    1.0 rover_b->uav    CONTACT crash_t mid=m000001 delivered=1.3089583333333334
- t_sent=    2.0     uav->c2     RELAY crash_t mid=m000002 delivered=100.220625
- t_sent=  120.0     uav->c2     CONTACT crash_s mid=m000122 delivered=120.30895833333335
- t_sent=  207.0 rover_a->uav    CONTACT crash_s mid=m000203 delivered=207.30927083333336
- t_sent=  208.0     uav->c2     RELAY crash_s mid=m000204 delivered=208.31427083333335
- t_sent=  244.0 rover_b->uav    CONTACT crash_n mid=m000241 delivered=244.30854166666668
- t_sent=  244.0     uav->c2     CONTACT crash_n mid=m000242 delivered=244.30864583333334
- t_sent=  246.0     uav->c2     RELAY crash_n mid=m000246 delivered=246.31354166666668

## knowledge chain (the hangar site crash_t)

- earliest c2-side landing of a crash_t relay: 100.220625
- FIRST task row naming crash_t: 102.0

