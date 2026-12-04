# trace — x50_sn_B130

* digest (six ledgers, check.digest_from_rows): fe55c5ac61f9838b011bf48626f544d07ba1d987ce7c6f1ce1412ff2841f8f41
* goal_met 290.0

## seam decisions (report:/hold_report:contact rows)

- t=    1.0 rover_b  crash_t  report
- t=  158.0 rover_a  crash_t  HOLD
- t=  244.0 rover_b  crash_n  report

reports=2 holds=1

## optional-voice wire (note:contact REPORT sends + relays)

- t_sent=    1.0 rover_b->uav    CONTACT crash_t mid=m000001 delivered=1.3089583333333334
- t_sent=    2.0     uav->c2     RELAY crash_t mid=m000002 delivered=100.220625
- t_sent=  244.0 rover_b->uav    CONTACT crash_n mid=m000238 delivered=244.30854166666668
- t_sent=  244.0     uav->c2     CONTACT crash_n mid=m000239 delivered=244.30864583333334
- t_sent=  246.0     uav->c2     RELAY crash_n mid=m000243 delivered=246.31354166666668

## knowledge chain (the hangar site crash_t)

- earliest c2-side landing of a crash_t relay: 100.220625
- FIRST task row naming crash_t: 102.0

