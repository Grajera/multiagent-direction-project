# BRIEFING — Entry 49: genuine bounded delegation (DESIGN §12.17)

## What the brief asked

Close the capability gap entry 48 DOCUMENTED and did not fake
(`authority.py` ALLOWED_OWNERS refuses "agent" as an owner of
assignment/work_action — a rover-delegation MAP is unbuildable)
with the SMALLEST backward-compatible extension, make the camera
rover and work rover exercise BOUNDED local decisions whose every
action has a verified sim effect and a traceable authority basis,
keep physical-capability and battery law INDEPENDENT of authority,
and run a controlled SAR experiment where only authority/delegation
moves. Contribution sought: "a real, enforceable distinction
between following orders and exercising delegated autonomy."

## What shipped (src/, additive by construction)

- `authority.agent_grants`: named RECORDS, exactly six keys
  `{id, agent, issuer, klass, sites, window_s}`. No permission
  framework, no graph, no inference: windows are scenario DATA, so
  a seventh key (a comms trigger, say) is refused as UNBUILDABLE —
  entry 48's "comms can never open a grant" law stated in the
  schema itself.
- LAWS, not conventions: grantee = NAMED agent of kind rover
  (tiers refused); klass in DELEGABLE = {assignment, work_action}
  ONLY (mission_goal / confirm_accept / route / discrimination can
  never be delegated — the confirm chain stays c2's, measured in
  every cell); issuer must be SEATED for that klass at the window
  open — A GRANT CANNOT EXCEED ITS ISSUER'S OWN SEAT — and a rover
  can never issue (self-grants refused); sites non-empty and
  declared; windows half-open [t0,t1), never reversed, never
  OVERLAPPING per (agent,klass); ids unique (decision rows CITE
  ids — two live records under one (hand,class) make a citation
  mean nothing).
- ADDITIVE law, the backward-compatibility guarantee:
  `Policy.holds()` never consults grants and `map_at` is
  byte-identical with or without records. Delegation is a SEPARATE
  capability checked at the ACT point, not a seat transfer — which
  is why ALLOWED_OWNERS never moved and every A/B digest stays
  byte-equal to its entry-48 twin (three independent proofs below).
- agent.py delegated rung: `self_task:<site>:delegated` (basis
  GRANT, cites the record, never a mid); the joule belt RE-SCORED
  at the joule INSTANT (window live? capability YES? own gauge >
  own datasheet bill — a spec `work:` sheet or the rover REFUSES,
  "a claim without a mechanism is never a GO"); refusal rows
  `refused_delegated` (physics/pack NO with paper LIVE) vs
  `refused_grant_expired` (paper dead), latched once;
  `release_grant` at the first act no live record covers; DUTY LAW
  at work completion: self_task clears UNLESS an assignment-class
  grant still covers the site — WORK BUYS THE SHOVEL, ASSIGNMENT
  BUYS THE EYES (keeps_eye_on is a COMMAND law, so a work-only
  grant shovels and never confirms — pinned in agent.py's own
  gate).
- The FLAT-map authority form (entry 48 B's shape) carries records
  too; resolve() seats the issuer law on the flat map itself.
  (x49 arm C IS that shape + three records.)

## Enforcement is three layers, each proven to BITE

1. RUNTIME: the sim refuses out-of-authority actions at the act
   (the joule belt; the rung never opens without a live record).
2. DUMP-SIDE: `check.check_authority` re-scores the records
   (structure, issuer seats, from scenario.json) AND every
   delegated row AND the joule's PAYABILITY from the fleet data
   and the energy ledger's own wh_left. tests/test_x49.py FORGES
   five things into REAL dumps (delete the record behind a real
   grant-basis work_start; relabel an issuer to the grantee; forge
   a self_task into the GRANT-FREE B twin; forge a release_grant;
   dress a grant basis with a message cite) — the gate REFUSES all
   five and PASSES both clean dumps. check.py's own gate:
   CHECK_CHECK_OK (26 checks, 23 tamper catches).
3. PARSE-SIDE: illegal records are refused BEFORE the mission
   starts (the 9-case refusal matrix runs in pytest AND four
   forgeries re-run per cell inside every grid cert).

## What this entry deliberately does NOT do

- It does NOT seat agents in the control map: ALLOWED_OWNERS is
  UNCHANGED, and the entry-48 shape (assignment owner = an agent)
  remains UNBUILDABLE. Delegation rides a SECOND capability the
  act point consults, so shipped authority digests cannot move —
  that choice IS the backward compatibility, not a dodge.
- Capability/energy law NEVER consults authority (the capability
  gate proves no signature even names it), and the authority belt
  RE-RUNS capability + energy at the joule instant: the two are
  independent in BOTH directions, and the probes measure it (a
  live grant cannot buy capability; a 65 Wh pack refuses an 80 Wh
  bill with the grant live).
- No LLM/RL-directed delegation was BUILT (the brief asked only
  that the architecture stay compatible): records are six-key
  config data — an LLM or RL chooser could EMIT them and every
  law above still binds whatever it emits. Zero inferences ran
  here; ZERO computational-energy rows exist.
- The report/answer seams (entry 46/47) stay DARK in this family;
  the ask rung (entry 48) is not exercised in x49.

## Known limits, stated not hidden

- The delegation RUNG matches agent+site+window with NO klass
  filter (a work_action grant licenses the WALK to its site; the
  klass licenses the ACT — joule belt and the confirm-chain duty
  law). This surfaced in the p_cap trace and is documented as law,
  asserted in the trace tool (every grant-basis row re-checked
  against the dumped records).
- One hand can hold BOTH regimes: in x49_e_C rover_a self-tasks
  under a grant at t=1 AND obeys ordered tasks at 103/121 — the
  distinction is enforced per ROW by its basis, which is exactly
  what the forgeries attack.
- Deterministic arms, zero seeds: run-2 digests are an APPARATUS
  proof (determinism), never an independent sample, and no
  significance statistics appear anywhere in this entry.
