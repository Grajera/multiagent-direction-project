# Entry 50 — RESULTS: the cost-aware prompt changed ZERO decisions (measured), and cost 56% more model tokens to say so

Every number below is re-derived from the committed ledgers by
tools/e50_cert.py, tools/e50_compare.py and tools/e50_audit.py;
tables verbatim in evidence/e50_tables.md, machine facts in
evidence/e50_cert_facts.json + e50_compare_facts.json +
e50_prompts_facts.json. Census law: n=1 per map, temperature 0.0
(llm_client default, no spec override), deterministic arms — NO
significance statistics anywhere.

## §0 — APPARATUS (what ran, once, and its receipts)

* stage: x50 family = the committed x47 maps/roles/laws; 24 yamls
  under configs/; E50_BUILD_OK self-guard; E50_GRID_OK "32 rows
  (16 cells x 2 runs)" (run-2 = digest-identity APPARATUS proof, the
  tables say so); every deterministic cell digest-equals the
  committed entry-47 fact (16 anchors, E50_CERT_OK) — the stage
  never moved;
* HPC (entry-42/47B route AS-IS, never rebuilt): ONE bounded
  connectivity posture (queue probed once, empty), hold job 1889 on
  adrian (RTX 5090) via tools/hpc/serve_hold.slurm UNMODIFIED,
  THREE llama-servers UP (THREE_SERVERS_UP; :8002 rover_a, :8003
  rover_b exercised; :8001 UP but NOT_EXERCISED — no uav seam in
  this family, labelled never counted); model identity printed
  BEFORE sbatch: /home/mgrajera/e42/model/
  Qwen3-4B-Instruct-2507-Q4_K_M.gguf, 2497280448 bytes, Dec 2 —
  the SAME file as entries 42/46/47B, NO substitution; local
  receipt "PORTS :8001-8003 free locally; Strata :8080 untouched";
  after the runs: scancel, squeue empty, tunnel closed —
  E50_HPC_LLM_OK "4 missions, queue verified empty, tunnel closed";
* participation law: selects == calls, fallback 0, retry 0 on all
  8 rover-lines of the census (12/12 consults EXERCISED,
  temperature 0.0); 4 x E50_RUN_OK goal_met=('c2', 290.0);
* prompt preservation (proof, not courtesy): per-call ledger
  equality + digest equality of the reconstructed mission vs the
  live dump — PROMPTS_OK x4 + E50_PROMPTS_OK "12 prompts preserved
  verbatim"; every preserved system message hashes to the pinned
  cost-aware sha256 (b20f76b590c1…04fb737), every C-arm prompt to
  ca8aca851a18…b84b5947 — one-shot law machine-checked, no re-tune
  could hide;
* live runs RE-SCORED offline, no network: SCORE_OK x4 (live D) +
  SCORE_OK x4 (the reused 47B live C dirs) —
  evidence/e50_rescore_all.log; offline replay from each committed
  dump's OWN scenario.json reproduces the digest (tests, per map);
* enforcement: per-cell forgeries REFUSED x4 (a report decision
  flipped to hold while the wire keeps its send — check.score
  REJECTS), cert self-check green (E50_CERT_SELFCHECK_OK — a battery
  150->140 knob surfaces as an undeclared change);
* model config (from the yamls + serve script): model
  Qwen3-4B-Instruct-2507-Q4 (Q4_K_M gguf above), endpoint
  127.0.0.1:8002/8003 through the tunnel, timeout_s 60, max_tokens
  120, temperature 0.0 (client default), llama-server
  --ctx-size 8192 --n-gpu-layers 99 -np 4.

## §1 — THE HEADLINE: the cost-aware prompt moved ZERO decisions

D made 12 consults (same 3 per map as C). Result: 12/12 reports,
0/12 holds — EXACTLY like entry-47B's C arm with the prompt that
spelled only the holding cost. The (t, agent, site) menu matched
C's 12/12 with identical obs_sha and identical legal mask, and the
SIMULATOR channels of the user block were byte-identical at every
consult (one honest second-order difference counted, not hidden:
the "your recent decisions" block replays the arm's OWN prior
reason strings — raw-identical at 8/12 first-consults, self-text
only at 4/12; that compounding channel flipped ZERO actions).

T7 (verbatim in the tables) is the matched-consult table: every one
of the 12 rows shows C action == D action == report; B130 at those
same events: report at 6, hold at 5 — one of those holds is
"hold@195.0" on f (B130 faced that site at t=195.0 and held; the
llm arms faced it at 205.0) — and NO EVENT at 1 (selection effect,
§5).

## §2 — NOTHING DOWNSTREAM MOVED: digest identity

digest(D) == digest(C) == digest(auto) on ALL FOUR maps —
512195b84a03 / 70f224f6c84e / 66a6bee341ae / 33b349f22e69 — and all
three are DISTINCT from B130 (fe55c5ac61f9/b2db9dee3870/d648baef2f57/
aa617890cd52), silent (c1733cac2ad3/c1733cac2ad3/3095f5a33d35/
3095f5a33d35) and the no-knob base A (c90f668c8955/f2aa9cd7a30e/
444c298d7c70/4f8bfae4fe74). goal_t 290.0 in every one of the 24
T5 cells (the entry-47 invariance, re-observed with the D arm
added). So: no knowledge-coverage change, no clock change, no
energy change attributable to the prompt. The cost deltas vs the
UNCHANGED B130 baseline are IDENTICAL for D and for C (asserted
equal exactly, per map, in e50_compare):

| map | non-HELLO bytes D vs B130 | drops D vs B130 | rover_a drive Wh D vs B130 |
|---|---|---|---|
| sn | 1840 vs 1614 (+226) | 69 vs 69 | 4.98 vs 4.96 |
| sf | 1839 vs 1134 (+705) | 57 vs 9 | 5.96 vs 0.00 |
| c  | 2241 vs 2015 (+226) | 26 vs 26 | 6.63 vs 6.61 |
| f  | 2240 vs 1587 (+653) | 26 vs 25 | 6.58 vs 5.54 |

## §3 — WHAT THE PROMPT DID CHANGE: the text, the confidence, and its own price

* reason strings adopted the cost vocabulary the prompt taught —
  e.g. sn t=244.0 rover_b D: "…battery sufficient; report ensures
  command learns and may dispatch hand; no prior belief of crash_n;
  avoids duplication risk; mission requires action on new contact."
  vs the C-arm prior at the same event: "…no prior reports of this
  site; immediate reporting ensures cha[in of command]…". The model
  USES the new cost words to justify the same action;
* confidence FLATTENED: C ranged 0.95–0.99; D printed 0.95 at all
  12 consults (uniform, every map 0.95-0.95) — more words about
  costs, LESS spread in the stated certainty;
* the prompt's own price, measured at the server (T8): prompt
  tokens 5246 (C) -> 8198 (D), +2952 = +56.3%; per-run
  +740/+737/+738/+737; per first consult 261 -> 508 tokens;
  completion 732 -> 813 tokens; latency range C 252.445–430.255 ms
  -> D 305.274–486.816 ms. The consequence information was not
  free: it bought a vocabulary, zero decisions, and a wider latency
  band.

## §4 — A PROMPT FLAW, KEPT ON RECORD (belief contamination)

The D prompt invites a duplication check ("if this site already
appears in your own beliefs…"). The shipped observation channel
ALREADY puts the just-sighted site into beliefs with seen_s == t at
EVERY consult (12/12, asserted in cert + tests): the cue is
UNACTIONABLE as written, and the model demonstrably tripped on it —
D reasons claim "no prior belief of crash_n" at t=244.0 while the
SAME prompt's beliefs line shows crash_n: 244.0. (The C arm's "no
prior reports of this site" is the same contamination.) Per the
brief §5 no-re-tune law this was NOT fixed by editing the prompt
and re-running: the flaw ships as a measured limitation; a usable
duplication signal needs an OBSERVATION change (e.g. who reported
what), not a prompt word — see CONCLUSIONS.

## §5 — SELECTION EFFECT: the arms do not face the same menu

Policies BUILD their own event menu. On sf the B130 event set adds
(245.0, rover_a, crash_n) and lacks (187.0, rover_a, crash_t); on f
it adds (195.0, rover_a, crash_s) and lacks (205.0, rover_a,
crash_s): a t=1 hold removes a dispatch, which removes a walk,
which relocates the later sights. B130 held back at 6 of its own
12 events (2/1, 2/1, 2/1, 1/2) and WON the cost comparison on both
far maps; the llm arms' C-vs-D sets match 12/12 (same decisions,
same menu). Any future seam experiment must report menus per arm —
"same situation" across POLICIES is not a given.

## §6 — DETERMINISTIC ABLATION (brief §5 control)

D's observed pattern is report,report,report per map = report-all,
which IS condition A's arm law. The fixed pattern that reproduces
D cell-for-cell is therefore the auto arm's own committed cell
(post-hoc pattern fit, labelled; no new cell needed). T9:
digest(D) == digest(auto) YES on 4/4. Together with 47B's C-row:
BOTH prompts produce the auto arm; the seam + local observation do
the work, model reasoning contributes a measured ZERO — now shown
to be prompt-INVARIANT.

## §7 — what did NOT get claimed

No significance statistics (n=1 cells). No "reasoning improved" —
the text changed, the decisions did not. Hardware energy never
measured (the hold-job nvidia-smi trail is a server trail, not a
per-call joule; simulated Wh stay labelled SIMULATED). C was never
re-run this entry (labelled REUSED evidence; configs parsed-identical
+ digests re-scored). No claim that these 4 maps are "held out"
for any future prompt: they are the fixed family, each seen once
by D, no unused same-family condition remains.
