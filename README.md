# Multiagent Direction Project

A deterministic multi-agent UAV/UGV mission simulator and the
experimental record built on it. The research program is adaptive
hierarchical multi-agent autonomy under communication constraints:
three robots and a commander, radios with range, latency, bandwidth
and scheduled failures, and a question a typical coordination
baseline never asks — who actually made each decision, and was that
agent allowed to make it? The GitHub repository is still
`Grajera/direction-2-agent-sim`; the project name is as above.

The simulator core is pure Python and CPU-only. Every mission run
dumps six append-only ledgers (positions, energy, decisions,
shutdowns, comms, world edits) plus the resolved scenario, and an
offline auditor re-scores that dump alone: determinism, comms
audit, authority, confirmation law, energy accounting. Figures,
tables and reports in this repository are re-derived from the
committed ledgers, never typed in by hand.

## Research motivation

Field robots rarely fail for lack of control authority — they fail
between an order and the robot that finally acts on it: a fix goes
stale, a report sits in a link queue behind an outage, a robot acts
on something nobody tasked it with, or a legal order arrives after
the authority behind it has moved. The project studies that gap by
making every one of those events a ledger row that can be counted.

The starting questions, modeled as measurable scenario variants:

- Leeway: when may an agent act on its own versus serve as an
  extension of the higher level? A per-agent rules-of-engagement
  ladder (extension / ask / act), swept against identical worlds.
- Command versus local judgment: one common order, but the
  judgment (is this the crash site, is it confirmed, when do I
  break off) stays the robot's own, pinned by a 40 s camera-lock
  confirm law.
- Outages: if a robot thinks it found something, should every
  system respond? All-respond, nearest-N and authority-variant
  scenarios scored on time-to-correct-confirm and Wh, with a
  second, possibly wrong site in play.
- Discovery under stale information: a robot with no fresh fix is
  a robot that cannot lawfully be tasked; time-to-first-command is
  the metric.

## System architecture

    src/world.py       terrain, occluders, camera-resolve law,
                       world edits applied as decided actions
    src/comms.py       links, latency, bitrate, store-and-forward,
                       scheduled cuts/reconnects, partitions, fix age
    src/rollout.py     fixed tick order, tempo clocks, capped energy
                       accounting, decision ledger + audit, digests
    src/c2.py          the commander brain
    src/uav.py         the UAV brain (relay, dispatcher, aerial eye)
    src/agent.py       the rover brain
    src/authority.py   the who-decides-what map, as scenario data
    src/capability.py  capsets derived from declared work actions
    src/policy.py      the replaceable decision seams (task
                       selection, task answer, contact report)
    src/llm_client.py  the only network door in the core
    src/run_mission.py scenario loader and runner (scenarios/*.yaml)
    src/check.py       offline auditor, incl. tamper self-tests

Roles as the shipped scenarios declare them:

- C2 — the commander. Off the map, never sees anything directly;
  its knowledge is exactly the radio traffic that has arrived,
  stamped when it was sent. It places one order per site, accepts
  confirmations, and holds the mission-goal authority.
- UAV — the middle tier: relay, dispatcher, and the fleet's eye.
  It flies, retransmits, and tasks rovers. Its task-selection
  choice (which hand takes which site) is the seam that the
  learned and language-model arms replace.
- Rovers — the hands: slow, battery-heavy, ground-level cameras.
  What each rover may do is declared, not hard-coded: a camera
  rover declares only the survey look; a work rover additionally
  declares an armed push_debris action with a lane radius. Sites
  declare the capability they need, so declared capability — not
  proximity — decides eligibility, and an unarmed rover refuses
  over the air with a named reason.

A run is self-contained evidence, and the sim carries zero RNG:
the same scenario run twice digests byte-identically (a stochastic
policy owns its own seeded stream), and replaying the dumped
scenario.json reproduces every decision.

## Decision policies

All arms plug into named seams in `src/policy.py`. A seam may
replace a choice; it may not move the laws around it. The
authority map still decides who may choose, the comms model still
decides what anyone knows, and the shipped legality mask is the
mask — an action outside it is refused at load, not scored.

- Rule-based: the shipped law itself (capability-aware, fresh-fix
  grading, nearest first, honest waiting), plus hand-set control
  arms (weighted score, fixed rules) that a learned arm must beat.
- PPO: Stable-Baselines3 MaskablePPO, MLP[64,64], one run ~6,144
  decisions. PPO currently controls task assignment only — which
  eligible rover is tasked, or to wait. Robot navigation is not
  learned: movement and the world stay the simulator's laws. The
  observation carries only facts the UAV already holds through
  lawful radio channels, so a learned net cannot out-know the
  rule with hidden simulator truth.
- LLM: a live 4B model (Qwen3-4B-Instruct-2507-Q4 served by
  llama.cpp llama-server on the lab HPC, one server per agent) at
  the task-selection, task-answer and contact-report seams.
  Inference is real and recorded with raw text, token counts and
  latency; replay rows exist only so the determinism gate can
  re-score a live run offline — replay confirms, never invents.
- Hybrid: PPO and the LLM over the identical legal mask with an
  arbitration row (confidence, agreement, winner). Today that is
  a working pipeline and one measured n=1 pair, not a tuned
  result.

## Models: resources, information, comms, authority

- Resource: battery packs with per-mode draws (idle, drive, hover,
  transmit) and per-action bills declared in the scenario (a
  shove is 40 s and 80 Wh); an agent that cannot pay the bill for
  its next lawful act refuses at the joule and can shut down.
  Energy figures are simulated from these declared draws and are
  never presented as measured hardware energy.
- Information: beliefs stamped at send time, fix-age grading
  (current / outdated / refused, age carried in the row), an
  own-pixels law (confirmation only from the agent's own sensor
  plane), and a fresh-fix dispatch law.
- Comms: range, bitrate, latency, store-and-forward queues,
  scheduled uplink cuts and reconnects, partitions. Losing comms
  changes what an agent knows, never what it may decide: no policy
  seam accepts comms state, and an authority grant with a comms
  trigger key is refused at load by construction.
- Authority: the who-decides-what map is scenario data with named
  policies (control / delegated / centralized), ROE ladders, and
  named six-key grant records — half-open windows scoped by agent,
  klass and site, issued only by a tier seated for that klass at
  the window's open. Records are additive; a forged grant fails
  the auditor.

## Key experiments and findings

Packages live under `deliverables/`; entry 45+ packages carry
verbatim ledger tables, a CHECKSUMS manifest and a REPRODUCE file.
Sample sizes below are stated as the packages state them — most
cells are n=1 or n=10 deterministic censuses, not sampled
distributions.

### PPO versus rule-based task assignment
Package: `deliverables/final_20261207/` (class report, 31 pinned
checkpoints, eval grids).

| stage | rule-based (s) | PPO (s) |
|-------|---------------:|--------:|
| a | 80 | 60 |
| b | 80 | 60 |
| c | 140 | 120 |
| h1 (held-out) | 80 | 60 |
| h2 (held-out) | 80 | 60 |
| stage sum | 460 | 360 |

PPO is −20 s at every stage, held-outs included. Sample: 10 seeds
per learned cell in the certification grids (the headline table
used 3), rule arm n=1, ~17 stage families — explicitly not a
distribution. The win is time only: PPO costs 82.4 Wh vs 36.4 and
~100× the inference time, and on a polarity-flipped stage 4 of 10
seeds pay a trained habit (270 s vs the rule's 80). No measured
win over a readable-number hand-set rule exists anywhere in the
record.

### Battery and energy generalization
Packages: `deliverables/final_20261207/` (e2v stages),
`deliverables/entry45_sar/` (pack twins).

On held-out one-factor stages never trained on, the
battery-visible PPO family shifts its decision exactly with the
declared bill in three of four stages (with a 60 Wh shove bill the
feasible-pack cliff moves 85.5 → 65.5 Wh); on one stage 0/10 seeds
transfer — the bill was memorized, not read. On pack-twin maps the
pack-blind arm drives a rover into a depleted-pack shutdown in
10/10 seeds while its task decision never changes at all; the
battery-visible arm completes 10/10 — but it was trained on those
pack values, so that is transfer of the lesson to a new map, not
to unseen battery levels. n=10 deterministic seed censuses.

### Transfer to realistic terrain (world_v1)
Scenario: `scenarios/rl_coord_b_w1.yaml` — a planar-identical copy
of stage b moved onto the shipped world_v1 terrain and 778-box
occluder cache; sources:
`deliverables/presentation_assets/video/ppo_world_v1_comparison_sources.md`.

A flat-grid-trained checkpoint (never retrained) and the rule arm
both complete in 60.0 s, but the PPO arm's tasking keeps both
rovers stationary (0.00 m travel) while the rule arm walks them
264.8 and 408.5 m; simulated mission energy is 17.81 Wh vs 105.65
Wh. n=1 per arm, one scenario — a recorded single-run observation,
no statistical claim.

### LLM task assignment and reporting
Packages: `deliverables/entry42_hpc/`, `deliverables/entry42_compare/`,
`deliverables/entry46/`, `deliverables/entry47/`,
`deliverables/entry47b/`, `deliverables/entry50/`.

- Task selection (entry 42): one live recorded Qwen3-4B call
  flipped the tasking hand over the PPO choice on stated
  confidence 0.85 (fresher fix), closing a mission at 250 s vs
  290 s. n=1 per arm — a pipeline and arbitration proof, not a
  superiority result.
- Reporting seam (entries 47, 47B, 50): the deterministic
  selective rule (report a firsthand sight within 130 m) holds
  back at 6 of its own 12 consult events and wins the cost metric
  on both far maps; its threshold was author-calibrated against
  the planted distances, an open confound recorded as such. The
  live 4B model, 12 consults over 4 maps at temperature 0 with 0
  fallbacks, reported 12/12 and held 0/12, including every consult
  beyond 130 m; its missions are digest-identical to a fixed
  always-report arm on all four maps — model reasoning added a
  measured zero of behavioral difference. A cost-aware prompt
  variant changed 0 of 12 decisions as well, at +56% prompt
  tokens. n=1 per map, zero seeds, one 4B model.
- Task-answer seam (entry 46): 7 live missions, 21 model calls, 0
  fallbacks; in the matched deterministic grid a refusal at the
  seam converts a 10/10 battery-death census into a 10/10
  completion census.

### Bounded delegation during communication outages
Packages: `deliverables/entry48/`, `deliverables/entry49/`.

Named grant records added to an otherwise byte-identical scenario
(A: map; B: delegated map; C: B + three rover grants — a
single-variable chain) give these goal times (s):

| arm | early uplink cut | late window | no fault |
|-----|-----------------:|------------:|---------:|
| A centralized | 200.0 | 270.0 | 200.0 |
| B delegated, no grants | 290.0 | 270.0 | 200.0 |
| C B + named rover grants | 150.0 | 100.0 | 100.0 |

Delegation wins the clock in every condition and is not cheaper:
the grant cell pays 306 comms drops and a duplicate ordered 80 Wh
shove the dispatch law never retracts, and the granted rover
finishes with 62.01 Wh where its grant-free twin keeps 142.32.
Zero seeds, deterministic arms, no significance statistics; forged
grant records are refused by the auditor and pinned in pytest.
This measures paper-based delegation under a hand-authored grant
structure — a learned or LLM grant-chooser has not been built.

## What has not been demonstrated

- Learned authority delegation: authority so far is scenario-
  declared maps and records; no learned chooser over them.
- General resource reasoning: PPO reads exactly the numbers its
  observation carries; per the entry-45 package it learned "task
  the hand nearest the site," which transfers exactly as far as
  its observation reaches.
- Closed-loop Isaac Sim autonomy: all footage is level-2,
  ledger-driven playback — decisions were made headless before
  rendering. The `isaac/` track renders, audits pixels against
  ledgers, and can feed recorded frames into a rover's eyes; it is
  a validation and visualization track, never closed-loop control.

## Installation

Requirements: Python 3.14 and git. The core sim has zero
third-party dependencies (its network module is stdlib urllib).

    python3 -m venv --system-site-packages .venv-rl
    .venv-rl/bin/pip install "stable-baselines3[sb3-contrib]==2.9.2" \
        "gymnasium==1.4.0" "numpy==2.5.3" "matplotlib==3.11.2" \
        "imageio-ffmpeg==0.8.2"

torch 2.14.0 comes from system site-packages: create the venv with
--system-site-packages and run RL commands on the venv interpreter
bare (`python3 -I` strips system site-packages and torch vanishes
mid-run). Prefix training/eval with `CUDA_VISIBLE_DEVICES=""`:
the research chain is CPU-only. Separate optional environments:
`.venv-pptx` (deck tooling); the report renderer
(`tools/e39_render_report.py`) runs on system python without `-I`.
Isaac Sim work needs an author-run GPU window; LLM experiments
need the llama.cpp serving route under `tools/hpc/` (SLURM on the
lab cluster).

## Reproducing results

These are live entry points (all re-run at the time of writing);
each package's `REPRODUCE.md` is the authority for its full
battery.

    # per-module law gates: each prints *_CHECK_OK or fails loudly
    for m in world comms rollout authority capability policy \
             run_mission check; do python3 -I src/$m.py; done

    # one mission, then audit the dump offline (five gates)
    python3 src/run_mission.py --scenario s2_confirm40
    python3 -I src/check.py "$(ls -td out/*/ | head -1)"

    # test batteries, both interpreters
    python3 -m pytest tests/
    CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -m pytest tests/

    # RL: training self-check, then pinned-checkpoint evaluation
    .venv-rl/bin/python3 tools/rl_ppo.py --self-check
    CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_experiment.py \
        --arms rule_based,ppo:0 --seeds 0 --out out/<tag>

    # protected packages must verify clean
    (cd deliverables/final_20261207 && sha256sum -c CHECKSUMS.sha256)
    (cd submission && sha256sum -c CHECKSUMS.sha256)

Reproduction may retrain; the reported numbers come from the
committed checkpoints under `tools/checkpoints/` and committed
grid rows, never from a fresh retrain.

## Repository structure

    src/                the simulator core, one module per concern
    scenarios/          one YAML per scenario/family (130 files)
    tests/              pytest battery, incl. authority/comms audits
    tools/              experiment drivers, certifiers, figures;
                        tools/checkpoints/ holds pinned RL weights
    out/                run dumps (gitignored)
    isaac/              Isaac Sim rendering, pixel audit, playback
    viz/                chart scripts (one per chart family)
    deliverables/       experiment packages + the class submission;
                        deliverables/final_20261207/ is the
                        consolidated class package
    submission/         the hand-in fallback package
    docs/history/       archived session journals and proposals
    DESIGN.md           design record and research map (DESIGN §12)
    RUN.md              every execution mode, kept honest by the code
    SCENARIOS.md        scenario catalog and the x1 comparison
    ROADMAP.md          the research arc; PROGRESS.md the close state
    CLAUDE.md           working rules for AI-assisted sessions

## Current limitations and research direction

Limits of the record, stated as the packages state them: headline
cells are n=1 or n=10 deterministic censuses; rule baselines are
n=1 and one report threshold is author-calibrated; energy is
simulated from declared draws, and declared mechanism costs (the
80 Wh / 40 s shove, the 40 s dwell) are assumed parameters, probed
not validated; the live-LLM evidence covers one 4B model at
temperature 0.

The open question, narrowed by recent entries: a useful autonomous
reporter or delegate needs a usable local consequence signal —
who reported what, and whether command already knows this very
site — which is an observation-side change, not a prompt; telling
the model about costs was tried and measured zero. Next:
consequence channels at the report seam, replacing the
author-calibrated threshold with a law-stated criterion, a chooser
(learned or LLM) over the grant structure entry 49 shipped, and
authority ladders as the treatment variable rather than a knob.
`ROADMAP.md` tracks these against existing evidence; superseded
proposals live in `docs/history/`.
