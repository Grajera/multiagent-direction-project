# trace — x50_sf_B130

* digest (six ledgers, check.digest_from_rows): b2db9dee3870db4cb752677646112249788bf44bf5d20bc2d4fb61c37f4c00ff
* goal_met 290.0

## seam decisions (report:/hold_report:contact rows)

- t=    1.0 rover_b  crash_t  HOLD
- t=  244.0 rover_b  crash_n  report
- t=  245.0 rover_a  crash_n  report

reports=2 holds=1

## optional-voice wire (note:contact REPORT sends + relays)

- t_sent=  244.0 rover_b->uav    CONTACT crash_n mid=m000232 delivered=244.30854166666668
- t_sent=  244.0     uav->c2     CONTACT crash_n mid=m000233 delivered=244.30864583333334
- t_sent=  245.0 rover_a->uav    CONTACT crash_n mid=m000237 delivered=245.30864583333334
- t_sent=  246.0     uav->c2     RELAY crash_n mid=m000238 delivered=246.31354166666668
- t_sent=  246.0     uav->c2     RELAY crash_n mid=m000239 delivered=246.3271875

## knowledge chain (the hangar site crash_t)

- earliest c2-side landing of a crash_t relay: None
- FIRST task row naming crash_t: None
- crash_t NEVER reached c2 on this arm (the voice stayed silent about it — see seam rows above)

