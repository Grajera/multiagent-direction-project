# Entry 45 deliverable checklist (class brief items, mapped to committed files)

| brief item | where |
|---|---|
| 1 mission briefing + scenario config | `BRIEFING.md` + `scenarios/rl_coord_e45{,_la,_lb}.yaml` (copies in `evidence/`) |
| 2 frozen-policy evaluation results | `RESULTS.md` §§1-2 + `tables.md` T3 + `evidence/results_run{1,2}.json` |
| 3 matched baseline comparisons | `RESULTS.md` + `tables.md` T1/T2 (same scenarios, same seeds, control arms) |
| 4 detailed PPO decision timeline | `timelines/` (6 rows: law, ppo speed, ppo death, feas crossover; ledgers only) |
| 5 explanation new vs training | `NEW_VS_TRAINED.md` (axis map grounded in the training yamls + `E2_DRAWS`) |
| 6 reproducible evaluation commands | `REPRODUCE.md` (every command executed once pre-commit, with its token) |
| 7 short demo + stills | `demo/` (2 replay clips + 8 stills + `manifest.json` + `README.md` incl. why Isaac 3-D is law-excluded here and the author-run procedure) |
| 8 honest conclusions | `CONCLUSIONS.md` |

Controls honored:
- Entry 44 data/submissions UNTOUCHED (git proves: `deliverables/final_20261207/` and `submission/` untouched by this commit; PPO checkpoints read-only — no training command exists in this entry).
- 80 Wh / 7200 W and 40 s dwell re-declared hypothetical wherever they bite (`BRIEFING.md`, scenario headers, `CONCLUSIONS.md`).
- New assumption declared: `confirm.need: two_agents` (shipped entry-26 law as config) — and WHY (the lone-walking-confirmer latch measured at the first smoke).
- Physical vs informational change stated explicitly (`BRIEFING.md`): stage changes both; twins flip only the physical.
- No statistical-significance claims (n=10 = deterministic census, said in those words); per-seed rows printed.
- No new LLM interfaces, no retraining, no new agents, no new src laws.

Gate battery (logs: `evidence/*.log` + DESIGN §12.13):
RL_EXPERIMENT_OK x2 (75 rows x2) | E45_TWIN_OK | E45_GRID_IDENTITY |
E45_CERT_OK + E45_CERT_SELFCHECK | RL_EXPERIMENT_CHECK_OK |
REPLAY_LAW_CHECK_OK | PPO_DEMO_OK x2 | E45_FIGURES_OK (sha-identical
re-render) | pytest full venv suite | bash -n tools/run_grids_e45.sh.

HUMAN VISUAL INSPECTION: PENDING — the two figures, two clips and
eight stills are the author's eyeball list; no visual claim is made
by any tool or document in this package.
