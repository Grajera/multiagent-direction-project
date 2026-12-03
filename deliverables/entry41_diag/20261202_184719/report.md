# entry 41c — diagnostic stills: mechanical verification

- run: `x1_adaptive_live_v2_cut`  manifest digest `414f5168b91ec8ec…`  clean_exit: `True`
- engine: Rule-Based Baseline (deterministic python — no LLM, no RL)
- lighting: raw — the map's OWN lighting (sun 4000 lux + dome sky 1000 lux); the lighting the evidence frames were measured under
- laws: isaac/diag_law.py, isaac/cine_law.py, isaac/replay_law.py, isaac/visual_playback.py --diag  |  era tag: `2026-12-02 ROUND FOUR`  |  subject BAND: 0.3..0.62 of the matched frame axis (width vs width, height vs height) (close-ups place toward 0.35, the wide fits <= 0.92)  |  center band: ±0.3  |  lens clearance: >= 6.0 m over terrain under it  |  follow elevation: 30.0 deg, site 28.0 deg  |  sun-side bearings tried first (map sun az 45.0 deg elev 35.0 deg)  |  cameras PLACED by a deterministic candidate ladder (aperture-solved distance x bearing ladder) — the chosen candidate index + every failed check ride report.json, and the CPU recheck REPLAYS the same ladder from the stored scan set (round three: fixed standoffs measured 13-15% subjects at green checks; the ladder replaces them. Round four: framing is PER-AXIS — the 15:51 crash still ran 894 px of subject through a 720 px frame while a long-side division printed 71.8%)
- column meanings (the reader is a human/LLM with no repo access): px WxH = projected subject bbox (share of the LARGER axis share: width/frame width vs height/frame height · share of that box sitting inside the frame); clip = every corner's depth inside the camera's near/far; frustum = EVERY bbox corner IN FRONT of the camera (renderable) — NOT 'fits inside the frame': a multi-object subject is a UNION AABB whose corners are empty space, so a correct wide shot can legitimately overrun; occlusion = rays to the subject center + all 8 bbox corners (corners under the ground field are EXCLUDED and COUNTED as buried — a ray to a buried corner is a ray underground) vs the STAGE-SCANNED visible prims — scenery the geom_npz never measured (trees/houses/benches) is tested too, the subject's own box is excluded as content, and the terrain height field is SAMPLED at 2 m along the ray BETWEEN cam and subject (src/world.py's LOS law), so relief is no longer a stated-only limit and the ground a subject stands in never convicts its own shot; luma mean = pixel brightness, NO verdict attached — dark-but-watchable is a human call, this row is why PENDING below is honest.

| shot | author label | subject | t (s) | png | px WxH (max axis % · on-frame) | clip | frustum | occlusion | assoc | framing | centered | luma mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| overview | full-scene overview | None | 310 | `01_overview.png` | 477x661 (91.8% · on-frame 100%) | OK | OK | FAIL | OK | OK | — | 84.0 |
| uav | UAV close-up | uav | 42.55 | `02_uav.png` | 544x376 (52.3% · on-frame 100%) | OK | OK | OK | OK | OK | OK | 102.0 |
| camera_rover | camera rover close-up | rover_b | 83.55 | `03_camera_rover.png` | 364x407 (56.5% · on-frame 100%) | OK | OK | OK | OK | OK | OK | 45.2 |
| push_rover | push/pull rover close-up | rover_a | 112 | `04_push_rover.png` | 522x408 (56.7% · on-frame 100%) | OK | OK | OK | OK | OK | OK | 70.1 |
| crash_site | crash-site close-up | crash_w | 205 | `05_crash_site.png` | 386x421 (58.4% · on-frame 100%) | OK | OK | OK | OK | OK | OK | 88.3 |

refusals (ledger-backed, never an invented shot):
- none — all five requested views are ledger-backed on this run

**HUMAN VISUAL INSPECTION: PENDING** — this session has no image encoder; no claim here says any still LOOKS acceptable. The author uploads the PNGs + this table to ChatGPT; the final video waits for that feedback (brief item 8: no final-video render in entry 41c).
