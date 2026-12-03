# decision timeline — `rule_based` (rl_coord_e45_lb / rule_based), ledgers of ONE committed run row

- declared packs (yaml): {'rover_a': 150.0, 'rover_b': 65.0}; confirmation law (loader-normalized): c2.confirm_required=2 uav lock 40s 'continuous' relay_provenance=True; faults [('uplink_cut', 0.0, 100.0)]

## comms law at the cut (ledger rows)
- t=0.1: link_up ('c2', 'rover_a')
- t=0.1: link_up ('c2', 'rover_b')
- t=0.1: link_up ('rover_a', 'rover_b')
- t=0.1: link_up ('rover_a', 'uav')
- t=0.1: link_up ('rover_b', 'uav')
- t=10.0: ORDER send (c2->uav) t_queued=None t_delivered=None
- t=100.0: link_up ('c2', 'uav')
- t=100.6: ORDER deliver (c2->uav) t_queued=100.0 t_delivered=100.516875
- t=144.2: link_down ('c2', 'rover_a')
- t=233.4: link_down ('c2', 'rover_b')
- t=233.4: link_down ('rover_a', 'rover_b')
- t=233.4: link_down ('rover_b', 'uav')
- uav->c2 HELLO beacons dropped at the beacon instant (never queued): 9

## tasking consults (seventh ledger: what the LAW saw)
- t=102.0: site crash_n cap push_debris -> **task:rover_b:crash_n**
    cand rover_a: grade=outdated_ok fix_age=42.0s dist=288.44m cap_declared=True banned=False
    cand rover_b: grade=current fix_age=2.0s dist=247.98m cap_declared=True banned=False
- t=120.0: site crash_s cap survey -> **task:rover_a:crash_s:stale** (stale_ok 60.0s)
    cand rover_a: grade=outdated_ok fix_age=60.0s dist=24.9m cap_declared=True banned=False
    cand rover_b: grade=current fix_age=5.0s dist=215.69m cap_declared=False banned=False

## decision + mission events (decisions/shutdowns/world_edits)
- t=10.0: c2 order:locate_and_confirm_crash
- t=102.0: uav [assignment] accept_order:locate_and_confirm_crash
- t=102.0: uav [assignment] task:rover_b:crash_n
- t=103.0: rover_b accept_task:push_debris:crash_n
- t=103.0: rover_b comply:crash_n
- t=104.0: uav [assignment] task_accepted:rover_b:crash_n
- t=120.0: uav [assignment] task:rover_a:crash_s:stale
- t=121.0: rover_a accept_task:survey:crash_s
- t=121.0: rover_a comply:crash_s
- t=122.0: uav [assignment] task_accepted:rover_a:crash_s
- t=196.0: uav [assignment] forward:REPORT:rover_a
- t=204.0: rover_b work_start:push_debris:crash_n secs=None work_ok=None
- t=236.0: uav [assignment] forward:REPORT:rover_a
- t=233.2: SHUTDOWN rover_b (wh_capacity 65.0)

## energy (exact sums of energy.jsonl rows)
- rover_a: spent 6.28 Wh total drive:5.38, idle:0.58, tx:0.32; final left 143.72
- rover_b: spent 65.00 Wh total dead:0.00, drive:3.34, idle:0.43, push_debris:58.45, tx:2.78; final left 0.00
- uav: spent 6.69 Wh total hover:0.72, idle:1.56, tx:4.40; final left 493.31
- pack levels at the last ledger row <= the first crash_n consult t=102 (what the battery channel could lawfully report; the blind family's observation contained NONE of these numbers):
    rover_a: 149.51 Wh
    rover_b: 63.38 Wh
    uav: 497.88 Wh

(outcome rows are in results.json of the grid run; this tool reprints no claim it cannot point at a ledger row for.)
