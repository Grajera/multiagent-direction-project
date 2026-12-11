# CLAUDE.md — working rules for this repository

Multiagent Direction Project (repo/dir name `multiagent-direction-project`, renamed from `direction-2-agent-sim` on 2026-12-10; historical evidence JSONs still record the old directory name — that is provenance, do not "fix" it):
a deterministic, CPU-only multi-agent mission simulator (`src/`)
plus the experiment record built on it (`deliverables/`, `out/`
dumps, `tools/checkpoints/`). Every mission writes six ledgers +
resolved scenario.json; `src/check.py` re-scores a run dir offline.
Design record: DESIGN.md (§12 = research map). Execution menu:
RUN.md. Scenario catalog: SCENARIOS.md.

## Environments (pinned, do not improvise)

- Core sim + gates: system `python3` (3.14) run as `python3 -I
  src/<module>.py` — stdlib + PyYAML only. One dependency manifest
  for the whole repo: `requirements.txt` (pins the research chain;
  clean checkouts install from it, and `data/` + the world.py and
  policy.py path fallbacks make maps and checkpoints resolve
  anywhere).
- RL arms: `.venv-rl/bin/python3` BARE (never `-I`: torch/sb3 come
  from system-site-packages). Always prefix
  `CUDA_VISIBLE_DEVICES=""` — the research chain is CPU-only.
  Versions: sb3/sb3-contrib 2.9.2, gymnasium 1.4.0, numpy 2.5.3,
  matplotlib 3.11.2, torch 2.14.0.
- Report renderer (`tools/e39_render_report.py`): system python
  WITHOUT `-I` (weasyprint is user-site). Deck tooling:
  `.venv-pptx`.
- Do not create new venvs or reinstall packages without asking.

## Testing and verification

- Every `src/*.py` and most `tools/eNN_*.py` self-check prints an
  `*_CHECK_OK` banner with an item count, or fails loudly. Report
  the banner and its count — never just "tests pass".
- Test batteries run on BOTH interpreters:
  `python3 -m pytest tests/` and `.venv-rl/bin/python3 -m pytest tests/`
  (a handful of encode/presentation probes skip by design).
- When piping, preserve the exit code (`"${PIPESTATUS[0]}"`) — a
  bare `| tail` has hidden failures here before.
- Run CPU-only checks for documentation/reference work; do not
  launch Isaac Sim, GPU jobs, or retraining for a docs change.

## Research reproducibility

- Numbers in prose must be re-derivable from committed ledgers or
  package facts files; state sample sizes and seeds exactly as the
  package states them (most cells are n=1 or n=10 deterministic
  censuses — never imply significance that was not run).
- Replay confirms, never authors: re-running a scenario.json must
  reproduce the pinned digests; if it does not, stop and report.
- Never modify experimental data (ledgers, grids, digests,
  checkpoints, figures) to make a test pass. Fix the test, the
  fixture, or the prose — or report the failure.

## Protected data

Do not edit, move, or delete without explicit instruction:
`src/`, `scenarios/`, `tests/`, `tools/`, `isaac/`, `submission/`,
`deliverables/final_20261207/`, all entry packages,
`tools/checkpoints/`, out-dir evidence copies, and any
`CHECKSUMS*.sha256` manifest. Verify packages with
`sha256sum -c CHECKSUMS.sha256` before and after touching their
tree. `docs/history/` is an archive — append-only in spirit.

## GPU / serving constraints

- Basalt (`~/Basalt/run-basalt.sh`, tmux session `basalt`, port
  8080) serves THIS model. Stopping or restarting it severs the
  session: probe and report only, never kill or restart it.
- Isaac Sim sessions are author-run GPU windows
  (`isaac/offline_batch.sh`, pinned offline command); the sim core
  must never wait on a GPU.
- LLM experiments run on the lab HPC through SLURM hold jobs with
  the llama.cpp route (`tools/hpc/`); probe the queue once,
  scancel + verify empty afterwards, keep tunnel ports pinned.

## Git

One descriptive commit per verified step; the message carries the
banners/counts actually observed. Do not push, merge, rebase,
squash, reset, force-push, or delete branches/tags without explicit
authorization. Never rewrite published history.
