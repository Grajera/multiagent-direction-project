# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-29, closing entry 38: THE CLASS SUBMISSION IS
FINALIZED — the eight brief requirements AUDITED against the actual
deliverables (8/8 stand on COMMITTED evidence; deliverables/
submission_audit.md), the entries 30–37 results CONSOLIDATED
(deliverables/research_results.md), and the PhD next phase
PROPOSED, nothing built (deliverables/next_phase_proposal.md).
ZERO training, ZERO new scenarios, ZERO laws moved, ZERO code
paths any gate guards touched (the brief's law: no retraining
absent a submission-blocking problem — none was found).

THE AUDIT FOUND AND FIXED TWO REAL DEFECTS, both DOCUMENTS, both
recorded never silent: (1) class_rl_report.md carried THREE JUNK
TOOL-TAG LINES at its tail — entry-37 write residue INSIDE the
submitted report; every figure auditor passed because it measures
PNG RENDERS, never report TEXT; removed (byte-verified), ERRATUM
§12.5 added with the entry-37 numbers UNCHANGED; repo-wide tag
scan: no other file affected. (2) A reproduce-command family
defect: RUN.md and report §9 printed `python3 -I
tools/rl_energy_audit.py` / `...rl_budget_sweep.py` — BARE python
CANNOT replay the ppo arms (ImportError PROVEN this entry when the
first corrected-battery attempt copied exactly that line); both
tools' OWN docstrings always named the BARE .venv-rl python;
corrected in place (RUN.md ×2 with notes, §9 ×2,
tools/run_gates_e38.sh). Related: the committed gates_e37 log had
been running rl_energy_audit with a --self-check flag the tool
never had — the usage error rode TWO committed logs because the
verdict grep greps capital-E "Error". The audit's real gate — its
DEFAULT run under the bare venv — then executed clean:
RL_ENERGY_AUDIT_OK (5), entry 34's 100 rows BYTE-IDENTICAL a THIRD
time (out/rl_energy_audit_20261129_104849; the failed section
TRUNCATED at its header, re-executed ONCE, entry-37 precedent,
incident noted IN the log).

MEASURED THIS ENTRY (not re-narrated): requirement-by-requirement
evidence in submission_audit.md §1 — episode-reward + approx-KL +
clip-fraction + entropy-loss GRAPHS exist from the committed
.diagnostics.csv columns via viz/ppo_charts.py (NO retrain needed
or done); report §4 hyper == the committed sidecar hyper
(compared field-by-field); 29 checkpoint families committed (116
tracked files) with full-hyper sidecars and a load path that
REFUSES loudly before any torch import (§9 now spells the loading
instruction out); the demo mp4 FULL-DECODES CLEAN — H.264
1100x560@30fps, 20.03 s ≈ 601 frames, sampled frames NON-BLANK
(out/e38_video_check.log, out/e38_frames/) — MECHANICAL ONLY:
this session's image tool had NO encoder AGAIN, so the audit lists
EXACTLY what needs external eyes (24 figures + mp4 + report
render) with a per-item CHECKLIST and an author-verdict line to
sign — the eyeball pass, owed since entry 36, now has a
PROCEDURE. PAGE COUNT MEASURED: body §1–§9 = 2,029 words;
weasyprint sweep: 5 pages at ≤10pt/0.9in, 6 at ≥10.5pt/1.0in, 7 at
12pt — BORDERLINE vs the 3–5 bound; trim vs keep vs appendix-
counting is the AUTHOR'S call (the submitted body was not quietly
cut). RUN.md now PINS the versions that produced every committed
checkpoint: stable-baselines3/sb3-contrib 2.9.2, gymnasium 1.4.0,
numpy 2.5.3, matplotlib 3.11.2, imageio-ffmpeg 0.8.2, torch 2.14.0
(system site — the reason the venv runs BARE), Python 3.14.

WHAT LANDED: deliverables/submission_audit.md; deliverables/
research_results.md (30–37 sorted ESTABLISHED / NEGATIVE /
LIMITED-SUGGESTIVE / UNRESOLVED / THREATS / EVIDENCE-FOR-
PUBLICATION, plus the experiment TABLE: arms, baselines, eval,
seeds, size-limited conclusions — n=3 stated everywhere, nothing
inflated); deliverables/next_phase_proposal.md (cooperative
discovery under centralized/delegated/adaptive authority: ONE
precise RQ + H1–H3; roles c2/uav/rover_v (+rover_w OUT for
MVA-1); the authority/comm model with the ALREADY-vs-OWED boundary
EXECUTED this entry — x1 authority block byte-diff-pinned by
tests/test_x1, ROE rungs + QUERY/ANSWER + answer-timeout mirror
law, need:two auto-PAIRS relay_provenance at the loader,
CONFIRM_LAW replays dwell from GEOMETRY, and the refusals pinned:
comms-triggered grant ("the comms law forbids the hook itself"),
mesh next-hop, VOTE, decoy — all author law-decisions; 3 maps ×
3 faults + controls ≈ 24 rows, five gates per row, CERTIFICATION
tests FIRST; metrics = ledger columns; MVA-1 makes NO learning
claim; figures + side-by-side demo + the eyeball-pass PROTOCOL);
class-report erratum §12.5 + §9 load-path + corrected audit/sweep
lines; RUN.md pins + e38 battery block; ROADMAP/README/
NEXT_SESSION/DESIGN §12.9.16 by role; tools/run_gates_e38.sh +
tools/fix_e38_battery.sh.

REGRESSIONS (close battery — a RE-PROOF, nothing moved): EVERY src
gate UNCHANGED (WORLD 17 / COMMS 14 / ROLLOUT 19 / CAPABILITY 11 /
AGENT 44 / UAV 57 / C2 27 / AUTHORITY 26 / RUN_MISSION 45 / POLICY
31 / OBSERVE 21 / CHECK 19); RL_EXPERIMENT 18 / RL_TRAIN 16 /
RL_BPROBE 7 + the CORRECTED RL_ENERGY_AUDIT_OK (5); EVERY isaac
CPU gate UNCHANGED with its documented honest states riding (the
cam2_blind_u unconverged capture still prints its honest
ISAAC_DETECTIONS/PIXEL_AUDIT FAILED lines + the render_unconverged
REFUSE row; batch_check still prints BATCH_CHECK FAILED — Stage-B
GPU debt NEVER hidden); PPO_TRAIN_CHECK_OK (20) — the class-
critical gate re-run. pytest: system suite 294 passed / 6 skipped
in 625.4 s (identical counts to entry 37); .venv-rl RL-thread
4-file pair 51 passed in 559.8 s. CHAIN INCIDENT recorded: TWO of
this entry's background command chains MISFIRED (one heredoc
without its terminator swallowed the chain; an && short-circuit
silently skipped the system-pytest step when the audit attempt
died) — NO reported result rides an interrupted run; everything
re-executed from SCRIPT files and only exit-0 completions quoted.

EVIDENCE (out/, gitignored, named): gates_e38_20261129.log (full
battery + the IN-LOG correction section + re-executed audit),
e38_gate_battery_summary.log, e38_pytest_system.log,
e38_pytest_rl.log, e38_video_check.log, e38_frames/frame_t*.png,
rl_energy_audit_20261129_104849/.

NEXT (the author's decision points — NOT pre-committed):
1. THE EYEBALL PASS via submission_audit.md §5 (24 PNGs +
   ppo_b_hold_divert.mp4 + the report render; sign the verdict
   line at the audit's bottom).
2. THE 3–5-PAGE CALL: the body renders 5–6 pp by settings — trim
   vs keep, and whether appendices §10–§12 count; then decide the
   SUBMISSION PACKAGING (out/ dirs are gitignored — what evidence
   archive accompanies the submission).
3. NEXT-PHASE GO/NO-GO (proposal §10): MVA-1 scope (~24 rows);
   rule on the FOUR owed law decisions (fault-reactive grant,
   mesh next-hop, VOTE, decoy); commit the proposal's DESIGN
   section BEFORE any run (entry-32 law). NO further rover-
   selection training — the RL thread is CLOSED as the paper
   foundation.
4. Carried research debts UNCHANGED: seeds beyond n=3 + intervals
   (the bc-vs-feas parity deserves more draws), the g5 POLARITY
   experiment, the REFUSE-case gap, the Stage-B GPU debt
   (cam2_blind_u ONE capture).
