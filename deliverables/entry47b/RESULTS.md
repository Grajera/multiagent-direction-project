# Entry 47B — RESULTS: the live LLM at the selective-communication seam

Every number here is generated from ledgers and re-derived a second
time by tools/e47b_audit.py (independent code path, E47B_AUDIT_OK).
ENERGY EVERYWHERE IN THIS PACKAGE IS SIMULATED LEDGER ENERGY (Wh
billed by the simulator's energy law), NEVER "physically measured" —
declared per brief §4. The only real-hardware measurement is the
hold job's nvidia-smi trail + llama-server token/latency accounting.

## 0. Apparatus (brief §1) — verified, reused, bounded

* connectivity restored: first probe `ssh -o BatchMode=yes
  -o ConnectTimeout=8 usu-hpc 'squeue -u mgrajera'` → empty queue;
  NO recovery loop needed (the outage close-out's single bounded
  check passed on the first try);
* ONE SLURM job: hold 1887, debug partition, node `adrian`,
  submitted 11:47:25, cancelled by the script's own trap at 11:51:35
  after the four missions (hold budget 75 min, actual ~4 min wall
  from the hold-log timestamps); sacct reports Elapsed 00:00:33 /
  CPUTimeRAW 264 for this debug-hold route — recorded verbatim, not
  reconciled: the entry-42 audit law (sacct never shows gres here;
  the runtime nvidia-smi trail riding the hold log IS the GPU
  evidence) covers it, and the hold .out timestamps are authoritative
  for the wall window;
* GPU evidence (hold log head, evidence/hpc/): NVIDIA GeForce RTX
  5090, 12530/32607 MiB used, three server pids at 4170 MiB each;
  three llama-server loads of the SAME model file as entries 42/46:
  ~/e42/model/Qwen3-4B-Instruct-2507-Q4_K_M.gguf (2497280448 bytes,
  dated Dec 2 — unchanged);
* one llama-server instance PER AGENT: :8002 rover_a, :8003 rover_b
  (the scenario yamls pin the endpoints; every llm_decisions row's
  agent matches its yaml endpoint); :8001 UP but NOT_EXERCISED
  (no uav seam in this family — labelled, never counted);
* queue verified EMPTY after scancel; tunnel killed;
* Strata NEVER touched (its port 8080 verified distinct from the
  tunnel's :8001-8003, which were verified FREE before the tunnel —
  collision check logged in the session record, not in this package).

## 1. What the model actually decided (brief §2)

12 live calls across 4 maps; per-agent participation law enforced:
selects==calls==EXERCISED 12/12; 0 fallbacks, 0 content retries (the
model answered parseable STRICT JSON every time — a
malformed-answer retry would have been ledgered and LOUD);
temperature 0.0 (llm_client default, spec sets none). Distances from
the preserved PROMPTS (sight line), confidences from the preserved
RESPONSES:

| map | t | agent | site | site_dist_m | action | conf |
|---|---|---|---|---|---|---|
| x47_sn | 1.0 | rover_b | crash_t | 111.79 | report | 0.99 |
| x47_sn | 158.0 | rover_a | crash_t | 217.61 | report | 0.98 |
| x47_sn | 244.0 | rover_b | crash_n | 1.4 | report | 0.98 |
| x47_sf | 1.0 | rover_b | crash_t | 200.16 | report | 0.95 |
| x47_sf | 187.0 | rover_a | crash_t | 218.64 | report | 0.98 |
| x47_sf | 244.0 | rover_b | crash_n | 1.4 | report | 0.98 |
| x47_c | 1.0 | rover_b | crash_t | 111.79 | report | 0.99 |
| x47_c | 207.0 | rover_a | crash_s | 217.94 | report | 0.98 |
| x47_c | 244.0 | rover_b | crash_n | 1.4 | report | 0.98 |
| x47_f | 1.0 | rover_b | crash_t | 200.16 | report | 0.95 |
| x47_f | 205.0 | rover_a | crash_s | 218.57 | report | 0.98 |
| x47_f | 244.0 | rover_b | crash_n | 1.4 | report | 0.98 |

MEASURED: 12/12 reports, 0/12 holds (ZERO withholds). The model
reported at every
distance up to 218.64 m — every consult whose distance EXCEEDS the
B130 arm's 130 m criterion (6 such consults across the four maps)
was reported anyway. Confidence 0.95-0.99 throughout: confidently
unselective. The stated reasons are uniform ("immediate reporting
ensures mission safety...") — verbatim raw texts in
evidence/runs/*/llm_decisions.jsonl.

Decisions executed, not just recorded (E47B_COMPARE_OK asserts per
C run): every report decision has EXACTLY ONE matching wire contact
REPORT send at the same t; withholds would be zero-byte decision
rows (the law is asserted; C produced zero of them, so the
zero-byte-ness is the measured absence, not a tested presence —
entry 47's committed grid already proves the WITHHELD->zero-wire
direction on the B130/silent cells). No phantom wire: zero contact
sends without a backing decision beyond the uav's own mandatory
upward contact reports (labelled as such in T5's note).

Knowledge only after lawful delivery (brief §2): on EVERY map the
t=1.0 report delivers rover->uav at 1.3089583333333334, the uav
relays at t=2, and the [c2,uav] uplink cut (declared 0..100) queues
that relay to t_delivered 100.220625; the FIRST task row naming the
hangared crash_t site is at t=102.0 on all four C runs — after c2
learns. The comms ledger's own enabled_by law (rollout.py's shipped
audit, mirrored exactly by e47b_compare) proves no decision anywhere
in the four C runs outran its enabling delivery.

Isolation (entry-47 law re-proven per run): zero
task_answer_policy/task_policy objects armed — one reasoning layer
per mission.

## 2. T3/T4 — the tables the committed REPRODUCE §3 promised (verbatim)

(the llm sections of evidence/e47_results_tables.md, generated by
tools/e47_tables.py --llmrun; full file incl. T1/T2 in evidence)

## T3 — live LLM arms (n=1 per map; live llama-server on the
## lab HPC RTX 5090; inference telemetry MEASURED at the
## server; hardware energy NOT measured beyond the hold-job
## nvidia-smi trail — declared)

| mission | calls | fallbacks | tok prompt/comp | ms mean/max | consults decided (agent@site) |
|---|---|---|---|---|---|
| x47_sn_llmC | 3 | 0 | 1310/186 | [430.306696, 411.864791]/[430.306696, 418.303551] | rover_b@crash_t=report; rover_a@crash_t=report; rover_b@crash_n=report |
| x47_sf_llmC | 3 | 0 | 1311/185 | [424.269512, 384.745239]/[424.269512, 429.79923] | rover_b@crash_t=report; rover_a@crash_t=report; rover_b@crash_n=report |
| x47_c_llmC | 3 | 0 | 1313/175 | [306.708387, 254.103101]/[306.708387, 255.677987] | rover_b@crash_t=report; rover_a@crash_s=report; rover_b@crash_n=report |
| x47_f_llmC | 3 | 0 | 1312/186 | [331.164693, 297.264921]/[331.164693, 311.83713] | rover_b@crash_t=report; rover_a@crash_s=report; rover_b@crash_n=report |

## T4 — deterministic ablation: does any LLM gain require
## model REASONING? (entry-46 law: if a FIXED pattern
## reproduces the model's decisions cell-for-cell, the
## pattern — not the model — did the work)

| llm mission | fixed pattern reproducing its decisions | model decision sequence |
|---|---|---|
| x47_sn_llmC | A | rover_a@crash_t=report; rover_b@crash_n=report; rover_b@crash_t=report |
| x47_sf_llmC | A | rover_a@crash_t=report; rover_b@crash_n=report; rover_b@crash_t=report |
| x47_c_llmC | A | rover_a@crash_s=report; rover_b@crash_n=report; rover_b@crash_t=report |
| x47_f_llmC | A | rover_a@crash_s=report; rover_b@crash_n=report; rover_b@crash_t=report |

T4 verdict: pattern A (always-report) reproduces the model's
decisions 4/4 cells — the planned deterministic ablation says the
SEAM and the local information did the work; the model's reasoning
contributed ZERO behavioral difference.

Inference cost totals (brief §4, from llm_decisions rows): 12 calls,
5246 prompt tokens, 732 completion tokens, latency min 252.445 ms /
max 430.255 ms (mean 271.5-417.9 per run — endpoint-pair variance,
not decision variance), 0 fallbacks.

## 3. The attribution proof: C IS the auto arm, byte for byte

Digests are sha256 over the six physics+wire ledgers (notes excluded
— notes differ ONLY in the consult-marker fields: arm label, the
model's reason text, confidence; the chosen actions match):

| map | C (live llmC) digest | committed auto-arm digest | equal |
|---|---|---|---|
| x47_sn | 512195b84a0327df8393d23c6aa27218281c445c234f2e0bb2eb1e9a49cda8bf | 512195b84a0327df8393d23c6aa27218281c445c234f2e0bb2eb1e9a49cda8bf | YES |
| x47_sf | 70f224f6c84e24a4c52d45d65826be828769a9b325552c1350480e3ce7bf97ef | 70f224f6c84e24a4c52d45d65826be828769a9b325552c1350480e3ce7bf97ef | YES |
| x47_c | 66a6bee341ae56a3dd4a40fe555fac7ba95883f08a389c5cf0dcb14047baff3e | 66a6bee341ae56a3dd4a40fe555fac7ba95883f08a389c5cf0dcb14047baff3e | YES |
| x47_f | 33b349f22e6935a148ed24109466b55d2a583d800206375ec89f3d9b3f14ad3f | 33b349f22e6935a148ed24109466b55d2a583d800206375ec89f3d9b3f14ad3f | YES |

A live 4B model, one llama-server per agent over a tunneled HPC GPU,
produced the SAME wire, the SAME decisions, the SAME energy, the
SAME positions as the deterministic always-report arm — because its
12/12 decisions WERE always-report. That is the strongest possible
form of the entry-46 attribution law. C also differs from B130 and
from silent on every map (the ablation rows are not no-ops).

## 4. Matched A/B/C comparison (brief §3+§4) — verbatim T5/T6/T7

(verbatim from out/e47b_tables.md, generated by tools/e47b_compare.py
from RAW ledgers only; committed verbatim as
evidence/e47b_tables.md — see that file; T5 = comms/messages/bytes/
latency/goal/digests, T6 = SIMULATED energy, T7 = LLM telemetry)

Key readouts the audit re-derives:
* goal_t 290.0 in ALL 16 arm-cells — the mandatory authority/confirm
  chain is INVARIANT to the comms decision (entry-47 law, re-shown);
  reporting changes KNOWLEDGE (crash_t known->tasked@102 vs never
  known under silent), not clock time;
* bytes (non-HELLO), C vs B130: x47_sn 1840 vs 1614 (+226), x47_c
  2241 vs 2015 (+226), x47_sf 1839 vs 1134 (+705), x47_f 2240 vs
  1587 (+653);
* dropped rows, C vs B130: sn 69 vs 69, c 26 vs 26, sf 57 vs 9
  (+48 — the t=1 report queued into the declared outage), f 26 vs
  25 (+1);
* SIMULATED rover_a drive, C vs B130: sn 4.98 vs 4.96, c 6.63 vs
  6.61, sf 5.96 vs 0.00 (+5.96 Wh — the whole crash_t walk the
  criterion avoided), f 6.58 vs 5.54 (+1.04 Wh).

## 5. C vs B130, map by map (seam decisions from decisions.jsonl)

* x47_sn / x47_c: the two arms face IDENTICAL consult sets; they
  differ on exactly ONE decision: B130 HELD rover_a@crash_t@158.0
  (217.61 m) / rover_a@crash_s@207.0 (217.94 m) where C reported —
  late flips after the walk was already paid, costing +226 bytes;
* x47_sf / x47_f: the flip is at t=1.0 — B130 held the 200.16 m
  hangar sighting, C reported; every later dynamic diverges (sf:
  B130 never dispatches toward crash_t, rover_a drive 0.00 vs C's
  5.96 Wh, 9 drops vs C's 57, 1134 vs 1839 bytes; f: same shape,
  1587 vs 2240 bytes);
* the model's implicit distance threshold NEVER flips on this
  family: it reported at 111.79, 200.16 and every distance up to
  218.64 m, all confidences 0.95-0.99.

## 6. Negative results + apparatus honesty (kept LOUD)

* NEGATIVE for C: the live LLM did NOT out-decide the deterministic
  criterion on any map — 0/12 holds, matched auto 4/4: more expensive
  than B130 in non-HELLO bytes on EVERY map (+226/+226/+705/+653)
  and additionally in drops/energy on the far ones (and equal to auto
  everywhere, auto being the costlier choice). At temperature 0 the 4B's
  single-shot prior is uniform "report"; the stage's cost structure
  (premature reports get their dispatched hand replaced mid-walk)
  is invisible to a model that is never given the replace law's
  consequence in its prompt — the prompt says what HOLDING costs,
  not what REPORTING EARLY costs. Stated as measured, not as a
  general theory of LLMs;
* n=1 per map, ZERO seeds, deterministic arms, temperature-0 model:
  a CENSUS of one trajectory per map, no significance statistics
  anywhere (house law);
* REPRODUCE.md §3's printed command was WRONG in the committed
  entry-47 package: `--llmrun DIR DIR...` does not parse — the tool
  takes `action="append"` so each dir needs its own `--llmrun`.
  Self-caught on first execution; this package's REPRODUCE.md is the
  corrected form; entry-47's committed file is NOT rewritten (its
  §3 body is otherwise exactly the path that ran);
* prompt preservation: the live ledger preserved RESPONSES only
  (entry-42/46 precedent); this package preserves the PROMPTS via
  zero-network reconstruction whose per-call obs_sha + mask + full
  ledger-row identity AND digest equality against the live run are
  ASSERTED (tools/e47b_prompts.py, E47B_PROMPTS_OK, 12/12) — a
  reconstructed prompt stream that changed any ledger anywhere could
  not pass that gate;
* the crash_n consult at t=244.0 (1.4 m — the rover standing ON the
  site after being tasked there) fired on every map and is a
  legitimate seam event (its own eye, its own consult), reported by
  every arm whose dynamics reached it;
* hardware energy was NOT measured beyond the hold-job nvidia-smi
  trail (declared in the T3 header); all Wh figures are SIMULATED.
