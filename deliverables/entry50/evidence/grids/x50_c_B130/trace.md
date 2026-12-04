# trace — x50_c_B130

* digest (six ledgers, check.digest_from_rows): d648baef2f57677a168277a61255537752303aa2df3fe35441efb94e7b92f23c
* goal_met 290.0

## seam decisions (report:/hold_report:contact rows)

- t=    1.0 rover_b  crash_t  report
- t=  207.0 rover_a  crash_s  HOLD
- t=  244.0 rover_b  crash_n  report

reports=2 holds=1

## optional-voice wire (note:contact REPORT sends + relays)

- t_sent=    1.0 rover_b->uav    CONTACT crash_t mid=m000001 delivered=1.3089583333333334
- t_sent=    2.0     uav->c2     RELAY crash_t mid=m000002 delivered=100.220625
- t_sent=  120.0     uav->c2     CONTACT crash_s mid=m000122 delivered=120.30895833333335
- t_sent=  244.0 rover_b->uav    CONTACT crash_n mid=m000239 delivered=244.30854166666668
- t_sent=  244.0     uav->c2     CONTACT crash_n mid=m000240 delivered=244.30864583333334
- t_sent=  246.0     uav->c2     RELAY crash_n mid=m000244 delivered=246.31354166666668

## knowledge chain (the hangar site crash_t)

- earliest c2-side landing of a crash_t relay: 100.220625
- FIRST task row naming crash_t: 102.0

