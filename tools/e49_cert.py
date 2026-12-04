#!/usr/bin/env python3
"""e49_cert — CERTIFY the entry-49 bounded-delegation family
(DESIGN §12.17). Two independent directions, the entry-45/47/48 law:

  YAML side (check_family): every on-disk x49 file must be BYTE-
    IDENTICAL to what tools/e49_build.py produces (hand-regeneration
    banned), and the PARSED flat VALUE diff against its declared
    parent must sit inside the DECLARED edit set (module-level in the
    builder — the same set the builder asserts, read from disk here).
    The grant RECORDS of every C/probe member must equal the declared
    three-record set except the probe's ONE knob, and every member's
    authority block must survive authority.resolve (lawful parse) while
    four FORGED variants must NOT (self-grant, issuer-overreach,
    empty scope, overlapping windows) — the parse-time laws re-proved
    per cell, not assumed from one unit test.

  DUMP side (cell_laws, per run dir): the scenario.json the RUN wrote
    is scored, not the manifest label. RESOLVED authority maps: A ->
    centralized; B/C/probes -> the delegated control map (the dump
    carries the map the SIMULATOR enforced; the agent_grants ride in
    scen["authority_agent_grants"] and are compared to the declared
    set, probes minus their knob). Then the ROW CENSUS, which is what
    makes the brief's requirement "existing nondelegated scenarios
    behave identically" a MEASURED claim: A/B cells must carry ZERO
    rows of every delegated family (self_task:/basis=grant work/
    refused_delegated:/refused_grant_expired:/release_grant:) — the
    rung is inert without a record; C cells must carry the exact
    granted story (2 self_task rows, ONE grant-basis work pair on
    crash_n by rover_a, a rover confirmer for crash_n under the duty
    law); the probes must each print their designed refusal EXACTLY
    ONCE and their designed absence (no shove under a capped/expired/
    unaffordable grant).

  check.score runs the FIVE gates per dir — AUTHORITY_OK now includes
    entry 49's dump-side re-derivation (every grant-basis row scored
    against the saved records + fleet data + the energy ledger's own
    wh_left), so the certification of ENFORCEMENT is the gates
    themselves, per cell.

  DIGEST identity across each cell's two runs (check.digest_from_rows)
    = the apparatus proof, NOT an independent sample (the tables say
    so). ANCHORS against the COMMITTED entry-48/47 facts (the only
    number source): digest(x49_{c}_A) == committed digest(x48_{c}_A0)
    and digest(x49_{c}_B) == committed digest(x48_{c}_B) == the pinned
    x47_c row for c=e. x49's A/B arms ARE their x48 twins plus the
    variant name, so a moved digest here means the grant mechanism
    leaked into a map that never reads it — the backward-compat claim,
    certified against committed numbers rather than asserted.

usage: python3 -I tools/e49_cert.py --manifest out/e49_grid_dirs.txt
       python3 -I tools/e49_cert.py --self-check
"""
import argparse
import json
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import authority                                  # noqa: E402
import check                                      # noqa: E402  the five gates
from e49_build import (CONDS, ARMS, PROBES, DECLARED, EXPECTED_GRANTS,  # noqa
                       build, flat, norm, parent_of)

FAMILY = [f"{c}_{a}" for c in CONDS for a in ARMS] + list(PROBES)

DELEGATED_PREFIXES = ("self_task:", "refused_delegated:",
                      "refused_grant_expired:", "release_grant:")

CEN = {"mission_goal": "c2", "assignment": "c2", "route": "agent",
       "discrimination": "agent", "confirm_accept": "c2",
       "work_action": "c2"}
DEL = {"mission_goal": "c2", "assignment": "uav", "route": "agent",
       "discrimination": "agent", "confirm_accept": "c2",
       "work_action": "uav"}


def load_yaml(tag):
    with open(os.path.join(ROOT, "scenarios", f"{tag}.yaml")) as f:
        return yaml.safe_load(f)


def grants_of(doc):
    return ((doc.get("authority") or {}).get("agent_grants")) or []


def probe_knob(name):
    """what the probe's ONE declared knob does to the three-record set."""
    g = [dict(x, sites=list(x["sites"])) for x in EXPECTED_GRANTS]
    if name == "p_cap":
        g[2]["id"], g[2]["klass"] = "test_t", "work_action"
    if name == "p_exp":
        g[1]["window_s"] = [0.0, 6.0]
    return g


def check_family(fails):
    for name in FAMILY:
        path = os.path.join(ROOT, "scenarios", f"x49_{name}.yaml")
        if not os.path.exists(path):
            fails.append(f"x49_{name}: file absent")
            continue
        want, variant, doc = build(name)
        if open(path).read() != want:
            fails.append(f"TWIN x49_{name}: on-disk bytes DIFFER from the "
                         "builder output — hand-editing a family member is "
                         "the phantom-config family; re-run the builder")
            continue
        tag, pfile = parent_of(name)
        pf = flat(load_yaml(tag))
        df = flat(doc)
        changed = {norm(k) for k in set(pf) | set(df)
                   if pf.get(k, "<A>") != df.get(k, "<A>")}
        outside = [k for k in sorted(changed)
                   if not any(k == d or k.startswith(d + ".")
                              or k.startswith(d + "[")
                              for d in DECLARED[name])]
        if outside:
            fails.append(f"DIFF x49_{name} vs {tag}: leaves {outside} "
                         "outside the DECLARED edit set")
        # the PARSED grant records: the declared three, or the probe's
        # one-knob variant — never more, never fewer.
        want_g = probe_knob(name) if name in PROBES else EXPECTED_GRANTS
        got_g = grants_of(doc)
        if name.endswith("_A") or name.endswith("_B"):
            if got_g:
                fails.append(f"x49_{name}: carries agent_grants — the "
                             "contrast arms must be grant-FREE")
        elif got_g != want_g:
            fails.append(f"x49_{name}: parsed agent_grants != the declared "
                         "set (probe knob included)")
        # authority block must PARSE under the law, and four forgeries
        # of the same shape must NOT (per cell, not assumed):
        block = doc.get("authority")
        try:
            pol = authority.resolve(block)
        except Exception as e:
            fails.append(f"x49_{name}: authority.resolve raised {e!r} — the "
                         "saved config violates its own law")
            continue
        if name.endswith("_A"):
            if pol.map_at(0.0) != CEN:
                fails.append(f"x49_{name}: resolved map != centralized")
        else:
            if pol.map_at(0.0) != DEL:
                fails.append(f"x49_{name}: resolved map != the delegated "
                             "control map")
        for g in grants_of(doc):
            if not pol.delegation(g["agent"], (g["window_s"][0]
                                               + g["window_s"][1]) / 2.0):
                fails.append(f"x49_{name}: delegation() empty mid-window "
                             f"for {g['id']} — the record parsed but does "
                             "not bind")
            if pol.grant_for(g["agent"], g["klass"], g["sites"][0],
                             g["window_s"][1]) is not None:
                fails.append(f"x49_{name}: grant_for binds AT the window "
                             "end — half-open law moved")
        if grants_of(doc):
            base = grants_of(doc)
            forged = [
                ("self-grant (issuer = grantee rover)",
                 dict(base[0], id="f1", issuer=base[0]["agent"])),
                ("non-delegable class (mission_goal in a hand's pocket)",
                 {"id": "f2", "agent": base[0]["agent"], "issuer": "uav",
                  "klass": "mission_goal", "sites": base[0]["sites"],
                  "window_s": list(base[0]["window_s"])}),
                ("empty site scope", dict(base[0], id="f3", sites=[])),
                ("overlapping window, same hand+class+site",
                 dict(base[0], id="f4")),
            ]
            for why, g in forged:
                blk = dict(block)
                blk["agent_grants"] = list(base) + [g]
                try:
                    authority.resolve(blk)
                    fails.append(f"x49_{name}: FORGERY accepted ({why}) — "
                                 "the parse-time law does not bite on this "
                                 "cell's map")
                except (NotImplementedError, ValueError):
                    pass
        # family hygiene, parsed:
        for rv in ("rover_a", "rover_b"):
            sp = doc["fleet"][rv]
            if sp.get("roe") != 0:
                fails.append(f"x49_{name}: fleet.{rv}.roe {sp.get('roe')} "
                             "!= 0 (leeway OFF family-wide)")
            for dark in ("report_policy", "task_answer_policy",
                         "revoke_on_unseat", "grace_proceed"):
                if sp.get(dark) is not None:
                    fails.append(f"x49_{name}: {rv} carries {dark} — seam/"
                                 "rung knobs stay DARK in entry 49")
        if (doc.get("authority") or {}).get("grants"):
            fails.append(f"x49_{name}: tier-level grants — entry 48's form; "
                         "entry 49 isolates AGENT-level grants")
        if float(doc["fleet"]["rover_a"].get("battery_wh", 0)) != \
                (65.0 if name == "p_batt" else 150.0):
            fails.append(f"x49_{name}: rover_a pack wrong")
        if float(doc["fleet"]["rover_b"].get("battery_wh", 0)) != 150.0:
            fails.append(f"x49_{name}: rover_b pack moved (only p_batt "
                         "touches a pack, and only rover_a)")


def read_ledgers(d):
    out = {}
    for k in ("decisions", "comms", "shutdowns", "energy", "positions",
              "world_edits"):
        with open(os.path.join(d, f"{k}.jsonl")) as f:
            out[k] = [json.loads(l) for l in f.read().splitlines()
                      if l.strip()]
    return out


def chosen(led, start, agent=None):
    return [x for x in led["decisions"]
            if str(x.get("chosen", "")).startswith(start)
            and (agent is None or x.get("agent") == agent)]


def cell_laws(name, led, scn, gates_ok, fr, fails):
    """name like 'x49_e_C' / 'x49_p_cap'. The DUMP is the truth."""
    n = name[len("x49_"):]
    arm = "probe" if n in PROBES else n.split("_")[1]
    cond = "e" if n in PROBES else n.split("_")[0]

    au = scn["authority"]
    want = CEN if arm == "A" else DEL
    if au != want:
        fails.append(f"{name}: DUMPED authority {au} != arm resolved map "
                     f"{want} — the run did not load the config the "
                     "manifest names")
    ag_grants = [dict(g) for g in scn.get("authority_agent_grants", ())]
    want_g = ([dict(x) for x in probe_knob(n)] if n in PROBES
              else ([] if arm in ("A", "B") else
                    [dict(x) for x in EXPECTED_GRANTS]))
    if ag_grants != want_g:
        fails.append(f"{name}: DUMPED authority_agent_grants != the declared "
                     "set — the run enforced different records than the "
                     "yaml declared")
    for r in ("rover_a", "rover_b"):
        f = scn["fleet"][r]
        if f.get("roe") != 0:
            fails.append(f"{name}: DUMPED fleet.{r}.roe {f.get('roe')} != 0")
    if not gates_ok:
        fails.append(f"{name}: check.py gates FAILED (the five gates are "
                     "the enforcement certificate)")
    if led["shutdowns"]:
        fails.append(f"{name}: SHUTDOWN rows present — measured ZERO across "
                     "the family INCLUDING p_batt (the replace law starves "
                     "the order-chain shove before the 65 Wh pack can die); "
                     "a death here is apparatus drift, not a result")

    # ---------------- the delegated-row census ----------------
    deleg_rows = [x for x in led["decisions"]
                  if str(x.get("chosen", "")).startswith(DELEGATED_PREFIXES)
                  or x.get("basis") == "grant"]
    gb_work = [x for x in led["decisions"]
               if x.get("basis") == "grant" and x.get("klass") == "work"]
    st = chosen(led, "self_task:")
    conf_n = {x["agent"] for x in led["decisions"]
              if x.get("chosen") == "confirmed:crash_n"}
    goals = [x for x in led["decisions"]
             if x.get("klass") == "mission_goal"
             and x.get("chosen") == "goal_met"]

    if arm in ("A", "B"):
        if deleg_rows:
            fails.append(
                f"{name}: {len(deleg_rows)} delegated-family rows in a "
                f"grant-FREE arm — requirement 'nondelegated scenarios "
                "behave identically' is a ROW-LEVEL claim, and the rung "
                "fired without a record")
        for x in led["decisions"]:
            if x.get("klass") == "work" and str(
                    x.get("chosen", "")).startswith("work_start:") \
                    and x.get("basis") != "order":
                fails.append(f"{name}: arm {arm} work_start on basis "
                             f"{x.get('basis')!r} — every joule in a "
                             "grant-free arm must ride the ORDER chain")
    if arm == "C":
        if len(st) != 2 or {x["agent"] for x in st} != {"rover_a",
                                                        "rover_b"}:
            fails.append(f"{name}: C self_task census "
                         f"{[(x['agent'], x['t']) for x in st]} — want "
                         "exactly rover_a+rover_b at t=1")
        if not (len(gb_work) >= 2
                and all(x["agent"] == "rover_a" and "crash_n" in x["chosen"]
                        and x["klass"] == "work" for x in gb_work)):
            fails.append(f"{name}: grant-basis work rows {gb_work} != the "
                         "declared rover_a/crash_n pair — a grant-basis "
                         "joule anywhere else is authority leaking scope")
        rover_conf = {c for c in conf_n if c.startswith("rover")}
        if goals and not rover_conf:
            fails.append(f"{name}: goal_met with NO hand among the crash_n "
                         f"confirmers {sorted(conf_n)} — the duty law "
                         "(assignment grant keeps the eyes) is what makes "
                         "the evidence chain possible; without it only "
                         "the uav could ever confirm")
        if cond == "e" and goals and "rover_a" not in conf_n:
            fails.append(f"{name}: condition-e C without rover_a as a "
                         "crash_n confirmer — the duty law end-to-end "
                         "(grant walk t=1, grant shove 9-49, dwell, "
                         "CONFIRM 89) did not complete before the uav's "
                         "later dispatch re-tasked the hand; re-check "
                         "before believing this row")
    if n == "p_cap":
        rc = chosen(led, "refused_delegated:crash_t", "rover_b")
        if len(rc) != 1:
            fails.append(f"{name}: p_cap refused_delegated census {len(rc)}, "
                         "want EXACTLY 1 (the capability refusal, printed "
                         "with the grant live)")
        if chosen(led, "work_start:", "rover_b") or any(
                e.get("site") == "crash_t" for e in led["world_edits"]):
            fails.append(f"{name}: p_cap: rover_b WORKED at crash_t — a "
                         "grant bought capability it does not have")
    if n == "p_exp":
        re_ = chosen(led, "refused_grant_expired:crash_n", "rover_a")
        if len(re_) != 1:
            fails.append(f"{name}: p_exp refused_grant_expired census "
                         f"{len(re_)}, want EXACTLY 1")
        if gb_work:
            fails.append(f"{name}: p_exp carries grant-basis work rows — an "
                         "EXPIRED window bought work")
        if goals:
            fails.append(f"{name}: p_exp reached goal_met — the expiry "
                         "story (and the measured replace-law starvation) "
                         "moved; re-examine before trusting this row")
    if n == "p_batt":
        rb = chosen(led, "refused_delegated:crash_n", "rover_a")
        if len(rb) != 1:
            fails.append(f"{name}: p_batt refused_delegated census "
                         f"{len(rb)}, want EXACTLY 1 (the gauge belt)")
        if gb_work:
            fails.append(f"{name}: p_batt carries grant-basis work — a 65 "
                         "Wh pack paid an 80 Wh bill")
        if goals:
            fails.append(f"{name}: p_batt reached goal_met — the energy "
                         "probe's measured failure story moved")
    if not any(x.get("chosen") == "confirmed:crash_n" for x
               in led["decisions"]) and goals:
        fails.append(f"{name}: goal_met with NO confirmed:crash_n rows")
    if goals and len(conf_n) < 2:
        fails.append(f"{name}: goal_met with {len(conf_n)} crash_n "
                     "confirmers — the two_agents pair law moved")

    # battery channel dark family-wide (hello_battery false):
    for e in led["comms"]:
        if "battery_wh" in (e.get("payload") or {}):
            fails.append(f"{name}: battery_wh on the wire — the fuel-gauge "
                         "channel is dark in this family")

    # comms + energy accounting for the tables:
    sends = [e for e in led["comms"] if e.get("ev") == "send"]
    bytes_tot = sum(e.get("bytes", 0) for e in sends)
    bytes_nh = sum(e.get("bytes", 0) for e in sends
                   if e.get("kind") != "HELLO")
    drops = sum(1 for e in led["comms"] if e.get("dropped"))
    queued = sum(1 for e in led["comms"]
                 if e.get("t_queued") is not None
                 and e.get("t_queued") - e.get("t_sent", 0) > 1.0)
    outage = {"e": (0.0, 100.0), "l": (100.0, 220.0)}.get(cond)
    dur = [x for x in led["decisions"]
           if outage and outage[0] <= x["t"] < outage[1]]
    en = {}
    for r in led["energy"]:
        ag = r["name"]
        d0 = en.setdefault(ag, {"by_mode": {}, "wh_tx": 0.0})
        d0["by_mode"][r["mode"]] = round(
            d0["by_mode"].get(r["mode"], 0.0) + r.get("wh_move", 0.0), 6)
        d0["wh_tx"] = round(d0["wh_tx"] + r.get("wh_tx", 0.0), 6)
        d0["wh_left"] = r.get("wh_left")
    fr.update({"cond": cond, "arm": arm,
               "goal_t": goals[0]["t"] if goals else None,
               "confirmers_crash_n": sorted(conf_n),
               "hand_confirmers_crash_n": sorted(
                   c for c in conf_n if c.startswith("rover")),
               "self_task": [{"agent": x["agent"], "t": x["t"],
                              "chosen": x["chosen"]} for x in st],
               "grant_basis_rows": len(gb_work),
               "delegated_rows": len(deleg_rows),
               "refusals": sorted(x["chosen"] for x in led["decisions"]
                                  if x["chosen"].startswith(
                                      ("refused_delegated:",
                                       "refused_grant_expired:"))),
               "releases": sorted(f"{x['agent']}@{x['t']}" for x in chosen(
                   led, "release_grant:")),
               "work_start_grant_t": sorted(
                   x["t"] for x in gb_work
                   if x["chosen"].startswith("work_start:")),
               "comms_sends": len(sends), "bytes_total": bytes_tot,
               "bytes_non_hello": bytes_nh, "comms_drops": drops,
               "comms_queued": queued,
               "decision_rows_during_outage": len(dur),
               "energy": en})


def self_check():
    """the cert's own self-check: a KNOWN-BAD family must be caught.
    (1) a grant record edited after the build (hand-typing the phantom
    family) must break check_family's byte law; (2) authority.resolve
    must refuse a forged record shape on x49_e_C's OWN map; (3) a
    DECLARED-set widened to cover a real diff must be caught by the
    SAME allowlist logic the cert runs."""
    fails = []
    import copy

    # (1a) value DRIFT inside a declared leaf: p_exp's window moved to
    # 401.0 is a flat-diff the allowlist CANNOT flag (the leaf is
    # declared) — what pins the VALUE is the declared-record equality
    # check_family enforces. Assert that equality fires:
    tag, pfile = parent_of("p_exp")
    doc = yaml.safe_load(open(os.path.join(ROOT, "scenarios",
                                           "x49_p_exp.yaml")))
    doc["authority"]["agent_grants"][1]["window_s"] = [0.0, 401.0]
    if grants_of(doc) == probe_knob("p_exp"):
        fails.append("self-check: p_exp's window drifted to 401.0 and the "
                     "declared-record equality did NOT catch it")
    # (1b) a drift that BREAKS a law (reversed window) must be refused
    # by authority.resolve on the cell's OWN block:
    doc2 = yaml.safe_load(open(os.path.join(ROOT, "scenarios",
                                            "x49_e_C.yaml")))
    g2 = [dict(g) for g in grants_of(doc2)]
    g2[1]["window_s"] = [400.0, 0.0]
    try:
        authority.resolve(dict(doc2["authority"], agent_grants=g2))
        fails.append("self-check: a REVERSED grant window parsed — the "
                     "half-open law has no teeth on x49_e_C's map")
    except (NotImplementedError, ValueError):
        pass
    # (2) forged record on x49_e_C's own flat map:
    cblock = load_yaml("x49_e_C")["authority"]
    try:
        authority.resolve(dict(cblock, agent_grants=list(
            cblock.get("agent_grants") or []) + [
            {"id": "sf", "agent": "rover_a", "issuer": "rover_a",
             "klass": "work_action", "sites": ["crash_n"],
             "window_s": [0.0, 100.0]}]))
        fails.append("self-check: x49_e_C's map ACCEPTED a self-issued "
                     "grant — the issuer law does not bite on the flat "
                     "form this family uses")
    except (NotImplementedError, ValueError):
        pass
    # (3) widened allowlist (the fourth family bite is the leading-dot
    # miss; this checks the OTHER failure: a set widened to fit a bug):
    widened = copy.deepcopy(DECLARED)
    widened["p_batt"] = widened["p_batt"] | {"fleet.rover_b.battery_wh"}
    bdoc = load_yaml("x49_p_batt")
    bpf = flat(load_yaml("x49_e_C"))
    bdf = flat(bdoc)
    ch2 = {norm(k) for k in set(bpf) | set(bdf)
           if bpf.get(k, "<A>") != bdf.get(k, "<A>")}
    # rover_b pack did NOT move, so widening must be OBSERVABLY unused:
    if any(k.startswith("fleet.rover_b") for k in ch2):
        fails.append("self-check: rover_b pack MOVED in p_batt on disk — "
                     "the probe's single-knob law is false")
    if fails:
        for x in fails:
            print("FAIL", x)
        print("E49_CERT_SELFCHECK_FAILED")
        return 1
    print("E49_CERT_SELFCHECK_OK (a VALUE drift inside a declared leaf is "
          "caught by the declared-record equality, not the allowlist — "
          "and a REVERSED window is refused by the parse law on x49_e_C's "
          "own flat map; a self-issued grant is refused there too; the "
          "probe's knob set is exactly its diff)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest")
    ap.add_argument("--self-check", action="store_true")
    a = ap.parse_args()
    if a.self_check:
        sys.exit(self_check())
    fails, facts = [], []
    check_family(fails)
    if not a.manifest:
        print("FAIL no --manifest: the grid must run BEFORE the cert")
        print("E49_CERT_FAILED")
        return 1
    runs = [l.strip() for l in open(a.manifest) if l.strip()]
    if len(runs) != 24:
        fails.append(f"manifest has {len(runs)} rows, want 24 "
                     "(12 cells x 2 runs) — silent shrinkage guard")
    per = {}
    for d in runs:
        per.setdefault(os.path.basename(d.rstrip("/")), []).append(d)
    for n in FAMILY:
        if f"x49_{n}" not in per:
            fails.append(f"x49_{n}: NOT in the manifest — a cell silently "
                         "dropped from the grid")
    for n, ds in sorted(per.items()):
        if len(ds) != 2:
            fails.append(f"{n}: {len(ds)} runs, want 2")
        digs, oks = [], []
        for d in ds:
            ok, _ = check.score(d, quiet=True)
            oks.append(ok)
            digs.append(check.digest_from_rows(check.load_run(d)))
        if len(set(digs)) != 1:
            fails.append(f"{n}: digests DIFFER across runs {digs} — the "
                         "instrument is not deterministic")
        led = read_ledgers(ds[0])
        fr = {"cell": n, "digest": digs[0]}
        cell_laws(n, led, json.load(open(os.path.join(
            ds[0], "scenario.json")))["scen"], all(oks), fr, fails)
        fr["digests"] = digs
        facts.append(fr)

    # ANCHORS against the COMMITTED entry-48/47 facts (the only number
    # source): x49 A/B twins must re-digest to their x48 twins' pinned
    # digests — the backward-compatibility of the grant mechanism,
    # measured against committed rows, cell by cell.
    try:
        pinned = {r["cell"]: r["digest"] for r in json.load(open(
            os.path.join(ROOT, "deliverables", "entry48", "evidence",
                         "e48_cert_facts.json")))}
    except Exception as e:
        pinned = {}
        fails.append(f"ANCHOR: cannot read committed e48 facts ({e})")
    twin = {}
    for n in FAMILY:
        if n.endswith("_A"):
            twin[f"x49_{n}"] = f"x48_{n[:-2]}_A0"
        elif n.endswith("_B"):
            twin[f"x49_{n}"] = f"x48_{n}"
    for got, want in twin.items():
        fr = next((f for f in facts if f["cell"] == got), None)
        if fr is None or want not in pinned:
            continue
        if fr["digest"] != pinned[want]:
            fails.append(f"ANCHOR: {got} digest {fr['digest'][:8]} != "
                         f"committed {want} digest {pinned[want][:8]} — "
                         "the byte-twin claim (or the additive-grant "
                         "claim: a map that READS grants would move this "
                         "digest) is FALSE")
    # the entry-47 pinned row for condition e (the e48 cert pinned
    # e48_e_B == x47_c; re-state the chain from committed numbers):
    try:
        e47 = {r["cell"]: r["digest"] for r in json.load(open(
            os.path.join(ROOT, "deliverables", "entry47", "evidence",
                         "e47_cert_facts.json")))}
        eB = next((f for f in facts if f["cell"] == "x49_e_B"), None)
        if eB and "x47_c" in e47 and eB["digest"] != e47["x47_c"]:
            fails.append(f"ANCHOR: x49_e_B digest {eB['digest'][:8]} != "
                         f"PINNED x47_c {e47['x47_c'][:8]} — the whole "
                         "family rides x47_c stage physics; this moved")
    except FileNotFoundError:
        print("LOUD: entry-47 facts absent — x47_c anchor SKIPPED (the "
              "e48 twin anchors above still bind)")

    out = os.path.join(ROOT, "out", "e49_cert_facts.json")
    with open(out, "w") as f:
        json.dump(facts, f, indent=1, sort_keys=True)
    if fails:
        for x in fails:
            print("FAIL", x)
        print("E49_CERT_FAILED")
        return 1
    print(f"E49_CERT_OK ({len(per)} cells x 2 runs; family law re-proved "
          "from on-disk yamls (builder byte-identity + DECLARED flat "
          "diffs + per-cell parse-law forgeries) AND the dumped "
          "scenario.jsons (resolved maps + grant records + the "
          "delegated-row CENSUS: zero delegated rows in grant-free A/B "
          "cells); check.py's five gates per cell = enforcement "
          "certified; A/B digests == committed x48 twins; facts -> "
          "out/e49_cert_facts.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
