# Mission map — sources

Drawn from `scenarios/rl_coord_b.yaml` — `scenario: rl_coord`, `variant: b`, the stage used in the
verified PPO-vs-rule comparison (DESIGN §12.9). Positions cross-checked, identical, in the
committed run dumps, e.g. `out/rl_experiment_20261127_ppo_eval1/runs/rl_coord_b/*/scenario.json`
and the first recorded `positions.jsonl` rows (t = 0.1 s).

Initial positions (x, y in meters; UAV z 80 m): UAV (−200, 150) · Rover A (−100, 120) · Rover B (−150, 380).
Candidate sites: crash_w (0, 0; task_cap: push_debris) · crash_y (−150, 380; task_cap: survey).
Rover B and crash_y share the coordinate (−150, 380): one location on the map, two labels joined by leader lines.
Wreck slab (only world feature drawn, from `world.boxes`): 20 × 20 × 3 m at the origin.
Declared specializations (fleet `work`): Rover A declares push_debris but has no work lane → unarmed;
Rover B has a 12 m push_debris lane → armed; both rovers carry survey cameras.

Distance labels are 2-D Euclidean from the recorded coordinates, rounded (straight lines, not trajectories):
104 m (104.4) UAV–Rover A · 235 m (235.4) UAV–Rover B = UAV–crash_y · 265 m (264.8) Rover A–crash_y.
The right panel restates those same three numbers; “survey site” = crash_y, and the camera/work wording
matches the declared capabilities above. Not drawn: c2 station (−400, 150), radio-range circles
(UAV 450 m, rovers 500 m, declared), any movement paths. Simulated research scenario, not real terrain or hardware.
