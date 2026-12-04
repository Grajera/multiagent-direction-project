# trace — x50_f_B130

* digest (six ledgers, check.digest_from_rows): aa617890cd52488e0808de0eb57203a4fa6c2156023268e6217c15144f0a4653
* goal_met 290.0

## seam decisions (report:/hold_report:contact rows)

- t=    1.0 rover_b  crash_t  HOLD
- t=  195.0 rover_a  crash_s  HOLD
- t=  244.0 rover_b  crash_n  report

reports=1 holds=2

## optional-voice wire (note:contact REPORT sends + relays)

- t_sent=  120.0     uav->c2     CONTACT crash_s mid=m000118 delivered=120.30895833333335
- t_sent=  244.0 rover_b->uav    CONTACT crash_n mid=m000237 delivered=244.30854166666668
- t_sent=  244.0     uav->c2     CONTACT crash_n mid=m000238 delivered=244.30864583333334
- t_sent=  246.0     uav->c2     RELAY crash_n mid=m000242 delivered=246.31354166666668

## knowledge chain (the hangar site crash_t)

- earliest c2-side landing of a crash_t relay: None
- FIRST task row naming crash_t: None
- crash_t NEVER reached c2 on this arm (the voice stayed silent about it — see seam rows above)

