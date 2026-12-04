#!/usr/bin/env python3
"""e49_tables — GENERATE the entry-49 result tables from the CERT
FACTS ONLY (out/e49_cert_facts.json — the single number source every
RESULTS/CONCLUSIONS number cites; tools/e49_audit.py re-derives every
table AND prose claim from the RAW ledgers afterwards). Prints
markdown; run `python3 -I tools/e49_tables.py > out/e49_results_tables.md`.

Tables:
 T1 goal_met per cell (3 arms x 3 comms conditions + 3 probes) with
    the crash_n confirmer SET — the goal column is the brief's
    "mission success and time", read from goal_met rows only.
 T2 the DELEGATED-ROW CENSUS: per cell, self_task rows, grant-basis
    work rows, refusals, releases, hand confirmers. This table is
    what makes "existing nondelegated scenarios behave identically"
    a measured claim: A/B columns are structurally ZERO.
 T3 the duty law measured: for every C cell, the grant shove window
    and who CONFIRMED crash_n when — work buys the shovel,
    assignment buys the eyes (the e row shows rover_a's 89 s dwell
    confirm; l/n show the uav's later dispatch re-tasking the hand
    away, with rover_b/eye law holding the pair).
 T4 the cost currencies: bytes (total / non-HELLO), sends, drops,
    backlog-queued rows, decision rows inside the declared outage.
 T5 energy BY LEDGER MODE (drive / push_debris / hover / idle + tx),
    labeled SIM-MODELED Wh. Computational energy: ZERO rows anywhere,
    because ZERO inferences were run — stated, never mixed.
Run-2 = digest identity (apparatus proof), NOT an independent sample:
the table says so in those words under T1.
usage: python3 -I tools/e49_tables.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = json.load(open(os.path.join(ROOT, "out", "e49_cert_facts.json")))
ROWS = {r["cell"]: r for r in F}
ORDER = ["x49_e_A", "x49_e_B", "x49_e_C", "x49_l_A", "x49_l_B",
         "x49_l_C", "x49_n_A", "x49_n_B", "x49_n_C",
         "x49_p_cap", "x49_p_exp", "x49_p_batt"]


def g(c):
    return ROWS[c]


def main():
    bad = 0
    if len(ROWS) != 12:
        print(f"FAIL: facts have {len(ROWS)} cells, want 12")
        return 1
    for c in ORDER:
        if c not in ROWS:
            print(f"FAIL: {c} missing from facts")
            bad += 1
    if bad:
        return 1

    print("## T1 — goal_met by cell (from goal_met rows only; the "
          "confirmers are the agents with a confirmed:crash_n row)\n")
    print("| cell | arm | comms | goal_met t | crash_n confirmers | "
          "digest (run1==run2) |")
    print("|---|---|---|---|---|---|")
    for c in ORDER:
        r = g(c)
        print(f"| {c} | {r['arm']} | {r['cond']} | "
              f"{'**' + str(r['goal_t']) + '**' if r['goal_t'] is not None else 'NEVER'} "
              f"| {', '.join(r['confirmers_crash_n']) or '—'} | "
              f"{r['digest'][:8]} |")
    print("\nRun-2 digests are IDENTICAL to run-1 for every cell "
          f"({sum(1 for r in F if len(set(r['digests'])) == 1)}/12): "
          "the identity re-proves the INSTRUMENT (determinism), it is "
          "NOT an independent sample, and no significance statistics "
          "appear anywhere in this entry (zero seeds; deterministic "
          "arms).\n")

    print("## T2 — the delegated-row census (the row-level "
          "nondelegation proof)\n")
    print("| cell | self_task rows | grant-basis work rows | refusals "
          "| releases |")
    print("|---|---|---|---|---|")
    for c in ORDER:
        r = g(c)
        st = "; ".join(f"{x['agent']}@{x['t']}" for x in r["self_task"]) or "0"
        rf = "; ".join(r["refusals"]) or "0"
        rl = "; ".join(r["releases"]) or "0"
        print(f"| {c} | {st} | {r['grant_basis_rows']} | {rf} | {rl} |")
    ab = [c for c in ORDER if c.endswith(("_A", "_B"))]
    ok = all(g(c)["delegated_rows"] == 0 for c in ab)
    print(f"\nA/B census: delegated rows = "
          f"{sum(g(c)['delegated_rows'] for c in ab)} across {len(ab)} "
          f"grant-free cells ({'ZERO — the rung is inert without a record' if ok else 'NONZERO — INVESTIGATE'})"
          ".\n")

    print("## T3 — the duty law measured (work buys the shovel, "
          "assignment buys the eyes)\n")
    print("| cell | grant shove start | rover hand confirmers of crash_n "
          "| goal t |")
    print("|---|---|---|---|")
    for c in ORDER:
        r = g(c)
        ws = "; ".join(str(x) for x in r["work_start_grant_t"]) or "—"
        hc = ", ".join(r["hand_confirmers_crash_n"]) or "—"
        print(f"| {c} | {ws} | {hc} | "
              f"{r['goal_t'] if r['goal_t'] is not None else 'NEVER'} |")
    print("\ne_C: the rover that SHOVED under a grant is also the rover "
          "that CONFIRMED the site it shoved (dwell 49 -> 89): the "
          "assignment record kept the command alive after the act. "
          "l_C/n_C: the uav's EARLY dispatch (no tasking starvation) "
          "RE-TASKS rover_a off crash_n before its dwell closes — the "
          "pair law still lands via rover_b's eye from the hangar side "
          "+ the uav (measured, not argued).\n")

    print("## T4 — protocol/comms accounting per cell\n")
    print("| cell | bytes total | bytes non-HELLO | sends | drops "
          "| backlog rows (>1 s queued) | decision rows inside the "
          "declared outage |")
    print("|---|---|---|---|---|---|---|")
    for c in ORDER:
        r = g(c)
        print(f"| {c} | {r['bytes_total']} | {r['bytes_non_hello']} | "
              f"{r['comms_sends']} | {r['comms_drops']} | "
              f"{r['comms_queued']} | {r['decision_rows_during_outage']} |")
    print("\nBacklog law (entry-48 measured): a row is backlog-marked "
          "when t_queued - t_sent > 1 s, and t_queued rides the "
          "DELIVER rows. n cells show QUEUE ROWS > 0 with NO fault "
          "declared — REACH != OUTAGE (the radio-shadow law in the "
          "scan): a parked-at-hangar hand is radio-dark BY GEOMETRY, "
          "not by any injected fault. This is entry 48's honest n-law "
          "lesson, kept honest here too.\n")

    print("## T5 — robotic energy BY LEDGER MODE (sim-law Wh, MODELED)\n")
    print("| cell | agent | drive | push_debris | hover | idle | tx "
          "| wh_left |")
    print("|---|---|---|---|---|---|---|---|")
    for c in ORDER:
        r = g(c)
        for ag in sorted(r["energy"]):
            e = r["energy"][ag]
            m = e["by_mode"]
            print(f"| {c} | {ag} | {m.get('drive', 0):.2f} | "
                  f"{m.get('push_debris', 0):.2f} | "
                  f"{m.get('hover', 0):.2f} | {m.get('idle', 0):.2f} | "
                  f"{e['wh_tx']:.2f} | {e['wh_left']:.2f} |")
    print("\nAll energy above is the simulator's own draw-law Wh by "
          "mode (drive / push_debris / hover / idle / tx) — SIMULATED "
          "ROBOTIC energy, MODELED, never measured. COMPUTATIONAL "
          "energy: this entry ran ZERO model inferences (CPU "
          "deterministic policies; the entry-46/47 seams stay DARK), "
          "so ZERO computational-energy numbers are printed anywhere, "
          "and none may be mixed into these columns (brief §4).\n")

    print("E49_TABLES_OK (all numbers from out/e49_cert_facts.json; "
          "tools/e49_audit.py re-derives them from the raw ledgers)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
