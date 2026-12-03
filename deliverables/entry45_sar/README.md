# Entry 45 — PPO generalization in an unfamiliar SAR mission (commit-pinned)

One page to navigate the package; `CHECKLIST.md` maps it to the class
brief's eight items; `CHECKSUMS.sha256` pins every file below.

- `BRIEFING.md` — the mission, the decision the policies actually
  own (and the functions they do NOT own), the four requested
  decision elements with the shipped law each rides, and every
  hypothetical assumption declared (80 Wh/7200 W, 40 s dwell,
  two_agents; physical-vs-informational statement).
- `RESULTS.md` + `tables.md` — frozen-policy evaluation and matched
  baselines (T1 measured hand bills + ledgered deaths; T2 law arms;
  T3 seeds x twins with per-seed picks; T4 run-2 identity wording,
  verbatim honest).
- `NEW_VS_TRAINED.md` — the axis map against the actual training
  yamls: what a/b/c and e2 ever showed each family vs what is new
  here (the table that makes the headline claim precise).
- `timelines/` — six decision timelines built ONLY from ledgers:
  what each arm SAW at each consult (grade/age/dist/cap rows as the
  law saw them), what it chose, what the busy/ban laws answered,
  the ORDER queue-flush, SHUTDOWN rows, exact energy sums, and the
  battery levels the blind family's observation did not carry.
- `figures/` — E45-1 choice=consequence; E45-2 pick matrix.
- `demo/` — two LEVEL-2 ledger-playback clips + eight stills +
  `manifest.json` (hash-verified) + why Isaac 3-D is law-excluded
  here (and the author-run route).
- `evidence/` — both grid runs' rows + cert facts json + scan1 rows
  + the six cited run dirs + the four smoke dirs (including the
  superseded run whose t=210 lone-confirmer latch earned the
  two_agents knob) + tested yamls + logs (RL_EXPERIMENT_OK x2,
  E45_CERT_OK, gate battery, pytest).
- `REPRODUCE.md` — every command with its expected token and the
  pinned numbers a re-run must reproduce.
- `CONCLUSIONS.md` — the honest six-point close.

Read order for a reviewer: BRIEFING -> RESULTS -> timelines (ppo_0
on la: the failure, minute by minute) -> NEW_VS_TRAINED ->
CONCLUSIONS. The single most load-bearing artifact is
`out/e45_cert_facts.json` (via `evidence/`): every bill/death number
in prose must trace to it.

No visual claim in this package was made by the agent:
HUMAN VISUAL INSPECTION: PENDING (2 figures, 2 clips, 8 stills).
