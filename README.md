# Multiagent Direction Project

A deterministic multi-agent UAV/UGV search-and-rescue simulator and
the experimental record built on it. The research program is
adaptive hierarchical autonomy under communication, resource, and
authority constraints: three robots and a commander, radios with
range, latency, bandwidth and scheduled failures, and a question a
typical coordination baseline never asks — who actually made each
decision, and was that agent allowed to make it?

The core is pure-Python, CPU-only, and carries zero RNG: the same
scenario run twice digests byte-identically, every mission dumps six
append-only ledgers (positions, energy, decisions, shutdowns, comms,
world edits) plus the resolved scenario, and an offline auditor
re-scores that dump alone — determinism, comms audit, authority,
confirmation law, energy accounting. Every figure, table and number
in this repository is re-derived from committed ledgers; nothing is
typed in by hand.

## 1. Research problem

Field robots rarely fail for lack of control authority — they fail
between an order and the robot that finally acts on it: a fix goes
stale, a report sits in a queue behind an outage, a robot acts on
something nobody tasked it with, or a legal order arrives after the
authority behind it has moved. This project studies that gap by
making every such event a ledger row that can be counted, and asks
what decision-makers — rules, reinforcement-learning nets, language
models, or explicit authority records — actually change about it.
The measurable variants: how much leeway an agent gets (a
rules-of-engagement ladder swept against identical worlds); whether
command judgment can be separated from local judgment (one order,
the confirmation call left to the robot, pinned by a 40 s
camera-lock law); how fleets should respond when a discovery might
be wrong and comms fail; and what happens when agents must act on
information that was lawful when sent and is not anymore.

## 2. What the simulator implements

- A fixed-order tick loop with no randomness in the world: terrain
  and occluders (heightfield + 778-box cache), camera-resolve and
  line-of-sight laws, world edits applied as decided actions.
- Radio comms as a model, not a flag: range, bitrate, latency,
  store-and-forward queues, scheduled cuts and reconnects, network
  partitions, fix age stamped at send time.
- Battery physics as declared accounting: per-mode draws (idle,
  drive, hover, transmit) and per-action bills in the scenario (a
  debris shove is 40 s and 80 Wh); an agent that cannot pay the
  next lawful act refuses at the joule and can shut down. Energy
  figures are simulated from declared draws — never presented as
  measured hardware energy.
- Information laws: beliefs carry their send time; fixes grade
  current / outdated / refused by age; confirmation only from the
  agent's own sensor pixels; dispatch requires a fresh fix.
- Authority as scenario data: a who-decides-what map with named
  policies (centralized / delegated), ROE ladders, and named
  grant records with six keys, half-open windows scoped by agent,
  klass and site. A forged record fails the auditor.
- Replaceable decision seams with a shipped legality mask: an
  action outside the mask is refused, not scored.
- Six ledgers, per-run digests, and `src/check.py`, an offline
  five-gate auditor that includes tamper self-tests.

## 3. Architecture and agent roles

    src/world.py       terrain, occluders, camera law, world edits
    src/comms.py       links, latency, bitrate, queues, cuts
    src/rollout.py     tick order, tempo clocks, energy accounting,
                       decision ledger, digests
    src/c2.py          commander brain
    src/uav.py         UAV brain: relay, dispatcher, aerial eye
    src/agent.py       rover brain
    src/authority.py   the who-decides-what map, as scenario data
    src/capability.py  capsets derived from declared work actions
    src/policy.py      the replaceable decision seams
    src/llm_client.py  the only network door in the core
    src/run_mission.py scenario loader and runner (scenarios/*.yaml)
    src/check.py       offline auditor, incl. tamper self-tests

Roles as the shipped scenarios declare them. C2 is the commander:
off the map, never sees anything directly; its knowledge is exactly
the radio traffic that has arrived, stamped when it was sent. The
UAV is the middle tier: it flies, relays, and tasks rovers — its
task-selection choice is the seam that learned and language-model
arms replace. Rovers are the hands: slow, battery-heavy, ground
cameras, with declared capabilities (survey look; armed push_debris
with a lane radius) deciding eligibility — not proximity — and an
unarmed rover refusing over the air with a named reason.

The `isaac/` track renders missions in Isaac Sim, audits the pixels
against the ledgers, and can feed recorded frames into a rover's
eyes. All footage is level-2: decisions were made headless before
rendering; it is a visualization and validation track, never
closed-loop control.

## 4. Decision policies and their scope

All arms plug into named seams in `src/policy.py`; a seam may
replace a choice, never the laws around it. The authority map still
decides who may choose, the comms model decides what anyone knows,
and the legality mask is the mask.

- **Rule-based** — the shipped law (capability-aware, fresh-fix
  grading, nearest first, honest waiting), plus hand-set control
  arms a learned arm must beat.
- **PPO** — SB3 MaskablePPO, MLP[64,64], 6,144 decisions per run.
  PPO controls task assignment only: which eligible rover is
  tasked, or to wait. Navigation is not learned — movement and the
  world stay the simulator's laws. The observation carries only
  facts the UAV already holds through lawful radio channels, so a
  learned net cannot out-know the rule with hidden simulator truth.
  Masked sampling at the sampler and the shipped mask law at
  execution enforce legality at both ends.
- **LLM** — a live Qwen3-4B (llama.cpp llama-server on the lab
  HPC, one server per agent) at the task-selection, task-answer
  and contact-report seams. Inference is real and recorded with
  raw text, token counts and latency; replay rows exist only so
  the determinism gate can re-score a live run offline.
- **Hybrid** — PPO and the LLM over the identical legal mask with
  an arbitration row (confidence, agreement, winner). Today a
  working pipeline and one measured n=1 pair, not a tuned result.

## 5. Resources, knowledge, comms, authority

Losing comms changes what an agent knows, never what it may
decide: no policy seam accepts comms state, and an authority grant
with a comms trigger key is refused at load by construction. Time,
energy (Wh moved + transmitted), radio bytes and — for the live
arms — inference tokens and latency are all carried per row, with
simulated and measured costs kept separate. The five scored gates
check exactly these laws against the dump alone.

## 6. Key findings (verified, with their limits)

Sample sizes are stated as the packages state them: most cells are
n=1 or n=10 deterministic seed censuses, not sampled distributions,
and no significance testing is implied. Full detail lives in
`deliverables/` packages, each with verbatim ledger tables, a
CHECKSUMS manifest and a REPRODUCE file.

**PPO vs rule-based task assignment**
(`deliverables/final_20261207/`, 31 pinned checkpoints):

| stage | rule-based (s) | PPO (s) |
|-------|---------------:|--------:|
| a / b / c | 80 / 80 / 140 | 60 / 60 / 120 |
| h1 / h2 (held out) | 80 / 80 | 60 / 60 |
| stage sum | 460 | 360 |

−20 s at every stage, held-outs included; 10 seeds per learned
cell, digest-identical across seeds. The win is time only: PPO
costs 82.4 Wh vs 36.4 and ~100x the inference time, and on a
polarity-flipped stage 4/10 seeds pay a trained habit (270 s vs
the rule's 80). No measured win over a readable-number hand-set
rule exists anywhere in the record.

**Battery and energy generalization** (`final_20261207/` e2v
stages, `deliverables/entry45_sar/`): the battery-visible PPO
family shifts its decision exactly with the declared bill in 3 of
4 held-out one-factor stages; in the fourth, 0/10 seeds transfer —
the bill was memorized, not read. On pack-twin maps the
pack-blind arm drives a rover into a depleted-pack shutdown in
10/10 seeds while its task decision never changes; the
battery-visible arm completes 10/10 — but it was trained on those
pack values, so that is transfer to a new map, not to unseen
battery levels.

**Transfer to realistic terrain** (`scenarios/rl_coord_b_w1.yaml`,
n=1 per arm): a flat-grid-trained checkpoint and the rule arm both
complete in 60.0 s on world_v1 terrain, but the PPO arm keeps both
rovers stationary (0.00 m) while the rule walks them 264.8 and
408.5 m; simulated mission energy 17.81 vs 105.65 Wh. A recorded
single-run observation, no statistical claim.

**LLM at three seams** (`deliverables/entry42_*`, `entry46/`,
`entry47/`, `entry47b/`, `entry50/`): at task selection, one live
recorded 4B call flipped the hand over PPO's choice (stated
confidence 0.85), 250 s vs 290 s — n=1, a pipeline proof, not a
superiority result. At the report seam, a deterministic selective
rule (report a firsthand sight within 130 m; author-calibrated
threshold, an open confound recorded as such) holds back at 6/12
of its events and wins the cost metric on both far maps, while
the live 4B model reported 12/12 and held 0/12 and is
digest-identical to a fixed always-report arm — model reasoning
contributed a measured zero of behavioral difference; a
cost-aware prompt variant changed 0/12 decisions at +56% prompt
tokens. At the task-answer seam (entry 46): 7 live missions, 21
calls, 0 fallbacks; in the matched grid a refusal converts a 10/10
battery-death census into a 10/10 completion census. One 4B model,
temperature 0.

**Bounded delegation under outages** (`deliverables/entry48/`,
`entry49/`): named grant records added to an otherwise
byte-identical scenario (A: centralized map; B: delegated map;
C: B plus three rover grants — a single-variable chain):

| arm | early uplink cut | late window | no fault |
|-----|-----------------:|------------:|---------:|
| A centralized | 200.0 | 270.0 | 200.0 |
| B delegated, no grants | 290.0 | 270.0 | 200.0 |
| C B + named rover grants | 150.0 | 100.0 | 100.0 |

Delegation wins the clock in every condition and is not cheaper:
the grant cell pays 306 comms drops and a duplicate ordered 80 Wh
shove, and the granted rover ends at 62.01 Wh where its grant-free
twin keeps 142.32. This measures paper-based delegation under a
hand-authored grant structure.

**Not demonstrated:** learned authority delegation (authority is
scenario-declared; no learned chooser over it exists); general
resource reasoning (PPO reads exactly the numbers its observation
carries); closed-loop Isaac Sim autonomy (all footage is
ledger-driven playback).

## 7. Installation

The core is stdlib-plus-PyYAML Python >= 3.10 (developed on 3.14).
Everything, including the RL chain, is CPU-only.

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    # on machines without a CUDA toolkit:
    #   .venv/bin/pip install torch==2.14.0 --index-url https://download.pytorch.org/whl/cpu

Two asset notes: scenario `world:` keys may reference the
world_v1 terrain/geometry maps; the repo ships byte-identical
copies under `data/` and `src/world.py` falls back to them when a
recorded absolute path does not exist (identical bytes, identical
digests). PPO arms reference checkpoints by path; `src/policy.py`
similarly falls back to `tools/checkpoints/` for a missing
basename, so replaying a committed run directory works from any
checkout location. Optional tracks: Isaac Sim rendering needs an
author-run GPU window (`isaac/`); live-LLM experiments run on the
lab cluster through `tools/hpc/`.

## 8. Run a simple example

    python3 src/run_mission.py --scenario s2_confirm40
    python3 -I src/check.py "$(ls -td out/*/ | head -1)"

The run prints its digest and writes six ledgers + `scenario.json`
under `out/`; the auditor then re-runs the mission from the dump
alone and prints the five gates (`DETERMINISM_OK`,
`COMMS_AUDIT_OK`, `AUTHORITY_OK`, `CONFIRM_LAW_OK`, `ENERGY_OK`)
or fails loudly.

## 9. Reproducing representative experiments

Every module in `src/` and most tools self-test with a `*_CHECK_OK`
banner; package `REPRODUCE.md` files are the authority for full
batteries.

    # per-module law gates
    for m in world comms rollout authority capability policy \
             run_mission check; do python3 -I src/$m.py; done

    # test batteries (the RL tests skip cleanly without sb3)
    python3 -m pytest tests/
    CUDA_VISIBLE_DEVICES="" .venv/bin/python3 -m pytest tests/

    # RL: environment self-check, then evaluate the PINNED checkpoints
    CUDA_VISIBLE_DEVICES="" .venv/bin/python3 tools/rl_ppo.py --self-check
    CUDA_VISIBLE_DEVICES="" .venv/bin/python3 tools/rl_experiment.py \
        --arms rule_based,ppo:0 --seeds 0 --out out/<tag>

    # protected evidence packages must verify clean
    (cd deliverables/final_20261207 && sha256sum -c CHECKSUMS.sha256)
    (cd submission && sha256sum -c CHECKSUMS.sha256)

Reported numbers come from committed checkpoints and committed grid
rows, never from a fresh retrain; retraining is welcome but is a
new experiment. Live-LLM entries additionally require the HPC
serving route (`tools/hpc/`, SLURM hold jobs) — see each entry's
REPRODUCE file.

## 10. Repository structure and future research

    src/                simulator core, one module per concern
    scenarios/          one YAML per scenario/family (130 files)
    tests/              pytest battery
    tools/              experiment drivers, certifiers, figures;
                        tools/checkpoints/ pinned RL weights
    data/               world_v1 terrain/geometry asset copies
    isaac/              Isaac Sim rendering + pixel-vs-ledger audit
    viz/                chart scripts (one per chart family)
    deliverables/       experiment packages (entry NN dirs with
                        CHECKSUMS + REPRODUCE); final_20261207/ is
                        the consolidated class submission;
                        ece5510_implementation/ the implementation
                        package for the same course
    submission/         hand-in fallback package
    docs/history/       archived session notes and proposals
    DESIGN.md           design record and research map (DESIGN §12
                        is the entry-by-entry research map)
    RUN.md              every execution mode, kept honest by the code
    SCENARIOS.md        scenario catalog and the x1 comparison
    CLAUDE.md           working rules for AI-assisted sessions

The open question, narrowed by recent entries: a useful autonomous
reporter or delegate needs a usable local consequence signal — who
reported what, and whether command already knows this very site —
which is an observation-side change, not a prompt (telling the
model about costs was tried and measured zero). Next steps, as
proposals rather than results: consequence channels at the report
seam; replacing the author-calibrated report threshold with a
law-stated criterion; a chooser (learned or LLM) over the grant
structure entry 49 shipped; authority ladders as the treatment
variable rather than a knob. `DESIGN.md` §12 tracks these against
existing evidence.
