# Entry 42 — Distributed LLM Intelligence and Hybrid PPO (final report)

Date: 2026-12-02. Branch `research-improvements`. Full technical
record: DESIGN.md §12.10. Evidence files:
`deliverables/entry42_compare/compare_20261202_231039.{json,md}`,
`deliverables/entry42_hpc/` (bench.json, setup/arms/hold slurm logs).

## 1. Which models were deployed
- **Qwen3-4B-Instruct-2507**, GGUF **Q4_K_M** from
  `lmstudio-community/Qwen3-4B-Instruct-2507-GGUF` (the official Qwen
  GGUF repo is gated — its URL HEADed 401; the mirror is ungated and
  its file URL was verified `200` + 2,497,280,448 bytes BEFORE
  download). Model sha256 `8cdb57cbb880d313736a9bc4e3d3d2485f145b5e19cf33783746e753e82641fc`.
- Served by **llama.cpp** (master, built on the compute node with
  conda `cuda-toolkit=12.8` + `gxx=12`, `-DCMAKE_CUDA_ARCHITECTURES=120`
  for Blackwell) via `llama-server -c 8192 -ngl 99 -np 4`.
- One model weight file, **three independent server processes**
  (separate ports 8001/8002/8003, separate PIDs) — one per agent role.

## 2. Did three independent inference processes actually run?
Yes. `THREE_SERVERS_UP` (jobs 1800/1802/1803): three separate
`llama-server` processes on the compute node, each health-checked, and
the benchmark drove **1, then 2, then 3 concurrent instances** with
all three answering (zero errors). During the missions all three
endpoints were armed in the scenario (uav→8001, rover_a→8002,
rover_b→8003); the uav endpoint received real mission prompts; 8002/
8003 answered bench/health traffic — on this single-site map the
rover decision seam never faced a non-forced choice, so those arms
record 0 mission calls (honest limit, §6 below).

## 3. HPC nodes and SLURM job IDs (DIRECT Lab, `debug` partition)
- Nodes: **adrian** (RTX 5090 32 GB — used for setup/bench/serving;
  model ~12.5 GB GPU at 100% util) and **bowser** (RTX PRO 6000 96 GB
  — smoke). Driver 615.71.10. 9 idle GPU nodes; `MaxTime=UNLIMITED`.
- Jobs: **1781, 1783, 1790** smoke; **1787/1788** shared-FS probes;
  **1782/1785/1789/1791/1792/1793/1794/1795/1797/1798** setup
  failures, each read from its log (node-local `/scratch`, corrupt
  shared conda cache, `set -u` vs conda functions, no git on compute,
  phantom `-ngs` flag, wrong probe path) — the trail is the record;
  **1799 `E42_SETUP_OK`**; **1800, 1802** in-allocation bench
  (`BENCH_OK`, 3 servers up) — arms there died on the class terrain
  asset (absolute PhDMachine path); **1803 hold job** (three servers,
  adrian) serving the local sim through
  `ssh -J mgrajera@usu-hpc -L 800X:localhost:800X mgrajera@adrian`.
- Filesystem law (executed): `/scratch` is **node-local**; `/home` is
  NFS-shared (kenmasters) — all artifacts under `/home/mgrajera/e42`.

## 4. Resource usage and inference latency (measured, `bench.json`)
- 1 instance: p50 140 ms, 247 tok/s. 2 instances: p50 ~295 ms each.
  3 concurrent: p50 ~445 ms each, aggregate ~243 tok/s. GPU 12.5 GB,
  util 100%. Mission-call latencies (via SSH tunnel, PhDMachine→
  adrian): 425 ms (llm arm), 272–467 ms (hybrid advisor) — recorded
  per call in `llm_decisions.jsonl` with server-stated token usage.
- Sim itself: <3 s wall per 400 s mission; batteries per arm in the
  compare table (rule/ppo/hybrid 597.91/514.59/232.76 Wh; llm uav
  232.86 Wh — the 0.10 Wh difference is the model-tasked hand's
  different airtime, energy-gate-verified).

## 5. Agent-to-agent communications
All LLM actions flow through the **existing radio/authority/capability
laws** — nothing new was wired: TASK/ORDER/REPORT/QUERY/ANSWER over
comms.py with bytes/bitrate/latency physics, the uplink-cut +
node_down faults, the 40-s confirm dwell, and the authority window
are byte-identical across arms. Every mission decision cites the
message that authorized it (AUTHORITY gate: "every order cites a
msg"); the LLM's own memory is lawful (own radio tail in its rover
prompt, own past decisions in the tasker prompt — never sim truth).
Compare table: 166 delivered / 206–208 sends / 36 dropped per arm.

## 6. Actual mission results, PPO vs all-LLM, hybrid (same map, same faults)
| arm | architecture | goal | digest | model behavior |
|---|---|---|---|---|
| x42_rule | rule baseline (preserved) | c2@290 s | `cf50e659` (== pinned base, 6 ledgers cmp-identical) | — |
| x42_ppo | A: PPO + deterministic rovers | c2@290 s | `cf50e659` | consulted 2×, picks == the law on this map (measured) |
| x42_llm | B: all-LLM (3 independent instances) | **c2@250 s** | `f0ec22ae` | 1 call, 425 ms, 0 fallbacks |
| x42_hybrid | C: PPO + LLM advisor + arbitration | **c2@250 s** | `f0ec22ae` | 1 arbitration: `llm_override`, stated conf 0.85 |

Mechanism of the 40-s difference, from the ledgers (not narrated): at
the t=92 tasking, rule and PPO pick the **nearest** hand (rover_a,
42.7 m, fix age 22 s); the LLM picks the **fresher-fix** hand
(rover_b) — its recorded reason names fix freshness and reliability —
a lawful mask choice that avoids the hand whose radio dies at t=75.
Nothing was tuned to produce this: the arms are the same scenario +
policy knobs (parsed-identity pinned by test).
Hybrid: PPO proposes, the advisor proposes rover_b with confidence
0.85 ≥ conf_min 0.8 → override; the row names the verdict; replay
re-runs the whole mission offline (`DETERMINISM_OK` on replay rows,
no network).
Honest limits: 1–2 model calls per mission (this map's only open
decision is the tasking seam); **n=1 per arm** — this entry proves
the architecture and pipeline, not a statistical claim.

## 7. No mock inference (brief's prohibition, enforced structurally)
No scripted conversations exist in the repo. Stub transports live
only in module gates and pytest, labeled. Every mission row carries
the model's raw output; replays (used solely by the determinism
re-run) RAISE if the sim asks a question the live run never asked —
replay can confirm a run, never author one.

## 8. Remaining work (candidates for Entry 43 — NOT started, per order)
1. A map with a genuinely open rover decision (multi-site / battery
   trade-off) so the rover LLM seams get exercised in-mission, not
   just law-tested; then 8002/8003 carry real mission traffic.
2. Repeated seeds/maps to make the 290-vs-250 finding statistical
   (currently n=1 per arm); also arms where the LLM's freshness
   preference LOSES, to bound selection effects.
3. Advisor-call budgeting (mission-timeouts inside comms outages,
   endpoint-failure policy mid-mission — the transport-down law now
   makes the mission SURVIVE a hiccup; measure how often it fires).
4. Optional: move the sim body into the allocation by shipping the
   terrain snapshot to `/home/mgrajera` (asset copy, zero scenario
   change) — the in-allocation run then differs only by placement.
5. Larger model / two-model mix study (uav on a bigger checkpoint,
   rovers stay 4B) once (2) makes comparisons meaningful.
6. Isaac replay of the LLM decisions (the saved ledgers +
   llm_decisions.jsonl already carry everything the replay seam
   needs; the visual layer stays frozen per Entry 41's close).
