#!/usr/bin/env python3
"""isaac/presentation.py — the PRESENTATION-EVIDENCE text laws
(DESIGN entry 24; the author's 2026-11-24 ask: "someone watching a
video or looking at a screenshot can understand what the experiment
is testing, what each agent is trying to accomplish, what decision
was made, and why the event matters").

ONE module of TEXT laws, consumed by the tools that ALREADY own the
artifacts — no second visualization system, no duplicate logs:
  isaac/encode_video.py        title + closing cards as video
                               segments; chapter titles = callouts
  isaac/visual_playback.py     the event STILL's bottom callout band
  tools/experiment_package.py  the RL/LLM model block + the evidence
                               index (package/evidence_index.md)

It renders NOTHING on its own initiative and re-measures NOTHING: it
READS scenario.json, the six ledgers (via observe.Trace),
isaac/offline_batch.json (arm labels — pinned experiment metadata)
and a recording's OWN rows, and returns LINES. THE LAW THAT OUTRANKS
EVERY LINE: a field with no row behind it prints the SAME UNKNOWN tag
observe.py prints, WITH its reason — the author's "Do not invent
thoughts or future decisions. Everything should still come from the
existing logs, with UNKNOWN where necessary." A title card never
states a research question the scenario never declared; a closing
card never states a cause the ledger never recorded.

Presentation output is kept SEPARATE from raw evidence (the author's
requirement 6): cards and callout bands are painted on VIEWER
captures (the recording's own PNGs, the encoder's mp4); the isaac
perception frames (isaac/frames/), the six ledgers, every pinned
digest and every scenario file are never touched here — this module
has no writer for any of them (its only file writes are card PNGs
and index text handed to callers, under explicit caller paths).

For FUTURE RL/LLM arms (the author's requirement 7): model_block()
prints model id / version / policy type / inference latency / token
counts / compute — each from a row if one exists, each UNKNOWN with
its reason when none does. The schema is SUPPORTED; the values are
NEVER invented, and no model integration is built here.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

UNKNOWN = "unknown (not in ledger)"   # the SAME tag observe.py prints —
                                      # one honesty word, two modules

CARD_NOTE = ("PREVIEW CARD — text generated from scenario.json + ledger "
             "rows; this frame is NOT footage")

# import observe.Trace (the ledger view) CPU-side, like the tools do;
# pure stdlib, venv-safe (visual_playback imports this module too)
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))


def find_run_dir(start):
    """walk up from a recording dir to the run dir (the dir that owns
    scenario.json); None when the walk finds none — every card then
    answers with UNKNOWN + the reason, never with a guess."""
    p = Path(start).resolve()
    for d in (p, *p.parents):
        if (d / "scenario.json").is_file():
            return d
    return None


def scenario_of(run_dir):
    if not run_dir:
        return {}
    try:
        return json.loads(Path(run_dir, "scenario.json").read_text()
                          ).get("scen", {})
    except Exception:
        return {}


def batch_arm(run_dir):
    """the run's ARM label from isaac/offline_batch.json — pinned
    experiment metadata (which batch arm a dir is). None when the dir
    is not listed: the card says so, it never infers an arm from the
    directory name."""
    try:
        b = json.loads((_ROOT / "isaac" / "offline_batch.json")
                       .read_text())
    except Exception:
        return None
    name = Path(run_dir).name
    for d in b.get("dirs", []):
        if Path(d.get("dir", "")).name == name:
            return d.get("arm")
    return None


# entry 26: the comparison surface grew. The STRIP set names what an
# experiment may VARY by POLICY without leaving the comparison family:
# the authority surface (arms), the scenario NAME and variant LABEL,
# the seventh-ledger instrument knob, and the ENTRY-26 surfaces —
# research/decision_engines metadata, the live-seam stamps + sensor
# latency + per-agent isaac knobs (a live dir is a DATA-variant of its
# pinned parent's own saved scenario), and the verification-policy
# knobs (confirm_required / relay_provenance). Everything ELSE —
# world, sites, fleet, faults, clocks — stays IN the fingerprint: it is
# a controlled condition, and an experiment that changes a fault or a
# fleet number is no longer compatible by this law (author's Part 4:
# "compare only runs with compatible controlled conditions").
FP_STRIP = ("authority", "authority_grants", "authority_policy",
            "scenario", "variant", "instrument", "research",
            "decision_engines", "live_seam", "isaac_sensor_latency_s")
FLEET_FP_STRIP = ("isaac_eye", "isaac_feed", "confirm_required",
                  "relay_provenance")


def world_fp(scen):
    """the package's comparison law (tools/experiment_package.py
    _world_fp), mirrored HERE so a closing card can name compatible
    baselines without importing the package tool. The two laws must
    never disagree — tests/test_presentation.py pins byte-equality of
    the digests on the REAL shipped scenario dicts."""
    import hashlib
    s = {k: v for k, v in scen.items() if k not in FP_STRIP}
    if isinstance(s.get("fleet"), dict):
        s["fleet"] = {a: {k: v for k, v in (sp or {}).items()
                          if k not in FLEET_FP_STRIP}
                      for a, sp in s["fleet"].items()}
    return hashlib.sha256(json.dumps(s, sort_keys=True,
                                     separators=(",", ":")).encode()
                          ).hexdigest()


# ------------------------------------------------- decision engines
# entry 26 requirement: EVERY artifact names the decision engine.
# The correct label for this project TODAY is the author's pinned
# one: the agents are DETERMINISTIC PYTHON brains under the
# scenario's authority + comms laws — NOT LLM, NOT RL. Two
# distinctions the law keeps loud:
#   * AUTHORITY != ENGINE: "Adaptive Authority" names WHO may decide
#     (a scenario-declared seat map), never HOW — it is not an
#     "adaptive learned model".
#   * ISAAC EVIDENCE != ENGINE: an isaac-fed eye supplies recorded
#     pixel rows the rules consume; a rendered frame is not a model
#     deciding.
# When a scenario grows a `decision_engines` block (the future mixed
# config the author sketches — C2 LLM / UAV RL / rover rule-based,
# NOT implemented), those per-agent fields print VERBATIM; until
# then every agent prints the derived Rule-Based Baseline label with
# UNKNOWN model identity, never a fabricated id.

ENGINE_LABEL = "Rule-Based Baseline (deterministic python — no LLM, no RL)"


def engine_fields(scen, notes_rows=None):
    """machine-readable per-agent engine rows (the author's support
    fields). Values come ONLY from fleet/scenario rows; unavailable
    fields are None with a reason printed beside them by the text
    renderers. A scenario `decision_engines` block rides verbatim."""
    de = scen.get("decision_engines") or {}
    pol = scen.get("authority_policy")
    out = []
    for a, f in sorted((scen.get("fleet") or {}).items()):
        d = dict(de.get(a) or {})
        isaac = bool(f.get("isaac_eye"))
        out.append({
            "agent": a,
            "level": ("tier-1 radio-only command" if f.get("kind") == "c2"
                      else "tier-2 airborne relay/tasker/eye"
                      if f.get("kind") == "uav"
                      else "tier-3 execution"),
            "engine_type": d.get("engine_type") or "rule-based",
            "engine_label": (d.get("engine_label") or ENGINE_LABEL),
            "authority_policy": pol,
            "model_id": d.get("model_id"),          # None = none exists
            "model_version": d.get("model_version"),
            "inference_latency_s": d.get("inference_latency_s"),
            "tokens": d.get("tokens"),
            "compute": d.get("compute"),
            "isaac_eye": isaac or None,
            "scenario_stamped": bool(de.get(a)) or None,
            "reason": (d.get("reason") or
                       ("rule-based: no model row exists in "
                        "scenario.json or the ledgers; identity is the "
                        "six-ledger digest" +
                        ("; isaac pixels are EVIDENCE its rules "
                         "consume, not a model deciding"
                         if isaac else ""))),
        })
    return out


def engine_lines(scen):
    """the CARD form: concise, the author's example shape
    `UAV | Rule-Based | Adaptive Authority` — one line per agent,
    plus the two loud distinctions (authority != learned model;
    isaac eye != model). A scenario decision_engines block replaces
    the derived label with ITS fields, printed verbatim."""
    pol = scen.get("authority_policy") or "?"
    de = scen.get("decision_engines") or {}
    L = ["decision engine : Rule-Based Baseline — deterministic python "
         "agents under the scenario's authority + comms laws. These "
         "agents are NOT LLM-powered and NOT RL agents; no model is "
         "loaded (model id/version: " + UNKNOWN + " — no model row "
         "exists)"]
    for e in engine_fields(scen):
        tag = f"{e['agent']} | {e['engine_label'].split(' (')[0]} | " \
              f"{pol} Authority"
        if e.get("scenario_stamped"):
            tag += " (scenario-stamped engine block — printed verbatim)"
        if e.get("isaac_eye"):
            tag += " | isaac eye: recorded pixel evidence feeds its " \
                   "rules (frames are EVIDENCE, not a model deciding)"
        L.append("  " + tag)
    L.append("  distinctions: authority policy '" + str(pol) + "' names "
             "WHO may decide (a seat map), never HOW; isaac-derived "
             "perception is evidence entering the rules, not a learned "
             "policy")
    return L


def research_lines(scen):
    """the research-context block (author's Part 3): a live experiment
    cell stamps question/hypothesis/IV/controlled/dependent-measures/"
    expected-failures into its OWN scenario.json from the experiment "
    config (isaac/offline_batch.json entry) — cards then fill "
    AUTOMATICALLY. No block (every shipped pinned scenario) prints the "
    honest UNKNOWN pair naming the prose pointer — the law entry 25 "
    set, unchanged."""
    rs = scen.get("research") or {}
    L = []
    if rs:
        L.append(f"research question : {rs.get('question') or UNKNOWN} — "
                 "scenario-stamped research block (the experiment "
                 "config rode this run's scenario.json)")
        L.append(f"hypothesis        : {rs.get('hypothesis') or UNKNOWN}"
                 " — same block")
        for key, lab in (("independent_variable", "IV           "),
                         ("controlled_conditions", "controlled  "),
                         ("dependent_measures", "measures    "),
                         ("expected_failure_modes", "exp. failures")):
            v = rs.get(key)
            if v:
                L.append(f"{lab}: " + (", ".join(v) if isinstance(v, list)
                                       else str(v)) + " (stamped)")
    else:
        L.append(f"research question : {UNKNOWN} — scenario.json carries "
                 "NO question field (the loader validates a fixed "
                 "schema); this study's question rides SCENARIOS.md / "
                 "DESIGN prose")
        L.append(f"hypothesis        : {UNKNOWN} — same reason; the "
                 "arms' MEASURED signatures ride package/compare.txt "
                 "+ the charts")
    return L


# ------------------------------------------------------------ title card
def intro_lines(run_dir, rec_dir=None):
    """the video's SHORT title card: what the experiment tests, per
    the author's field list — research question, hypothesis, mission
    goal, agents, policy/model config, scenario, comms + authority
    conditions, success criteria. EVERY field reads scenario.json or
    the batch manifest; a field with no metadata row prints UNKNOWN
    WITH its reason. The research question and hypothesis have no
    machine-readable field in this project's scenario schema (the
    loader TOP_KEYS validates the schema — question/hypothesis were
    never added and scenarios stay pinned): they print UNKNOWN naming
    the pointer (SCENARIOS.md / DESIGN prose), because a PhD slide
    that quietly printed an invented question is exactly the fiction
    the author forbade."""
    scen = scenario_of(run_dir)
    L = ["== RESEARCH PREVIEW ==", CARD_NOTE]
    if not scen:
        L.append(f"scenario  : {UNKNOWN} — no scenario.json found by "
                 "walking up from the recording dir; the card prints "
                 "UNKNOWN for every field rather than guess one")
        return L
    L.append(f"run       : {Path(run_dir).name}")
    arm = batch_arm(run_dir)
    L.append("arm       : " + (
        f"{arm} (isaac/offline_batch.json — the pinned batch manifest)"
        if arm else f"{UNKNOWN} — this dir is not listed in "
                    "isaac/offline_batch.json (arm names are not "
                    "inferred from the folder name)"))
    src = json.loads(Path(run_dir, "scenario.json").read_text()
                     ).get("source_path")
    L.append(f"scenario  : {scen.get('scenario', UNKNOWN)} variant "
             f"{scen.get('variant', UNKNOWN)} — mission_s "
             f"{scen.get('mission_s', UNKNOWN)} (source "
             f"{src or UNKNOWN})")
    goal_agent = next((a for a, f in (scen.get("fleet") or {}).items()
                       if f.get("goal")), None)
    goal = (scen.get("fleet") or {}).get(goal_agent, {}).get("goal") \
        if goal_agent else None
    target = (scen.get("fleet") or {}).get(goal_agent, {}).get(
        "target_site") if goal_agent else None
    L.append("mission   : " + (
        f"{goal} — target site {target} (fleet spec of {goal_agent})"
        if goal else f"{UNKNOWN} — no fleet spec declares a goal field"))
    L.append("agents    : " + ", ".join(
        f"{a}({f.get('kind', '?')})"
        for a, f in sorted((scen.get("fleet") or {}).items())))
    pol = scen.get("authority_policy")
    L.append(f"authority : policy {pol} — seats "
             + json.dumps(scen.get("authority", {}), sort_keys=True)
             + (f"; grant windows {json.dumps(scen.get('authority_grants'))}"
                if scen.get("authority_grants") else "; no grant windows"))
    fl = scen.get("faults") or []
    L.append("comms     : " + ("; ".join(
        f"{f['kind']} {f.get('radio') or '-'.join(f.get('pair', []))} "
        f"at {f['at_s']:g}"
        + (f" until {f['until_s']:g}" if f.get("until_s") is not None
           else " PERMANENT") + " (scenario-declared GROUND TRUTH)"
        for f in fl) if fl else "no faults declared — links stay whole"))
    L += model_fields(scen, None, "model")
    L += engine_lines(scen)
    L += research_lines(scen)
    L.append("success   : decisions.jsonl carries a goal_met decision "
             "row (observe.key_events 'mission_complete'); the closing "
             "card prints REACHED t=... or NEVER — never a guess")
    L.append("provenance: every field above is a citation of "
             "scenario.json / the batch manifest — this card states "
             "zero agent beliefs beyond recorded rows")
    return L


# ------------------------------------------------------------ model block
def model_fields(scen, notes_rows, label):
    """the RL/LLM recording schema (requirement 7), printed as
    'label  : field ...' lines. For TODAY's rule-based arms every
    model field answers UNKNOWN with its reason — the brain is the
    scenario-declared authority/rule law, no weights exist to
    version. The schema SUPPORTS a future 'model' block in the
    scenario (id/version/type fields printed VERBATIM from it);
    latency/tokens/compute print UNKNOWN until a ledger row exists.
    notes_rows: the run's notes.jsonl rows when known (the recorded
    policy OUTPUT for instrumented runs) — never required."""
    m = scen.get("model") or {}
    out = []
    out.append(f"{label} id    : {m.get('id', UNKNOWN)} — "
               + ("scenario-declared model block" if m.get("id")
                  else "rule-based brains; no model row exists in "
                       "scenario.json or the ledgers"))
    out.append(f"{label} ver   : {m.get('version', UNKNOWN)} — "
               + ("scenario-declared" if m.get('version')
                  else "no model exists to version; run identity is the "
                       "six-ledger digest (tools/experiment_package.py)"))
    out.append(f"{label} type  : " + (
        m.get("policy_type") or
        f"rule-based (scenario-declared authority_policy="
        f"{scen.get('authority_policy', '?')}; no RL/LLM policy is "
        "loaded — this is a support schema, NOT a model integration)"))
    lat = m.get("inference_latency_s")
    out.append(f"{label} latency : {lat if lat is not None else UNKNOWN}"
               " — " + ("scenario-declared" if lat is not None else
                        "no processing/inference cost row exists; the "
                        "sim bills MOVE and TX energy only"))
    tk = m.get("token_counts")
    notes_note = ("ABSENT — run not instrumented, recorded policy "
                  "outputs were never logged" if notes_rows is not None
                  and not notes_rows else
                  (f"notes.jsonl PRESENT — {len(notes_rows)} recorded "
                   "policy-output rows (chosen + candidates)"
                   if notes_rows else
                   "UNKNOWN — notes.jsonl not consulted from here"))
    out.append(f"{label} tokens/outputs : "
               + (json.dumps(tk, sort_keys=True) + " (scenario-declared)"
                  if tk else notes_note))
    out.append(f"{label} compute : {m.get('compute', UNKNOWN)} — "
               + ("scenario-declared" if m.get('compute')
                  else "no compute/resource row exists in these ledgers"))
    return out


def model_block(scen, notes_rows=None):
    return ["model block:"] + model_fields(scen, notes_rows, "model")


# ----------------------------------------------------------- closing card
def summary_lines(run_dir, frame_rows=None):
    """the video's closing RESULTS card — outcome, time to completion,
    key events, resource usage, and MEASURED comparisons against
    compatible baseline runs (same WORLD fingerprint), when they are
    on disk. OBSERVED vs INTERPRETATION is printed, not implied: every
    value line is a row citation; the card itself states that it draws
    no conclusions. Degrades to UNKNOWN lines (never a crash) when
    the ledgers are absent."""
    scen = scenario_of(run_dir)
    L = ["== RESEARCH RESULTS — CLOSING CARD ==", CARD_NOTE]
    if not scen:
        L.append(f"outcome   : {UNKNOWN} — no scenario.json/ledgers "
                 "beside this recording; the card refuses to narrate "
                 "what it cannot read")
        return L
    trace = None
    try:
        import observe
        trace = observe.Trace.load(str(run_dir))
    except Exception:
        pass
    if trace is None:
        L.append(f"outcome   : {UNKNOWN} — ledgers incomplete next to "
                 "the recording (Trace.load refused); no numbers printed")
        return L
    ev = trace.key_events()
    goal = next((e for e in ev if e["kind"] == "mission_complete"), None)
    L.append("outcome   : " + (
        f"goal REACHED t={goal['t']:g} by {goal['agent']} — goal_met "
        "decision row (OBSERVED)" if goal else
        "NEVER — no goal_met decision row in decisions.jsonl (OBSERVED "
        "absence)"))
    if frame_rows:
        ts = [float(r["t"]) for r in frame_rows]
        L.append(f"recorded  : sim t {min(ts):g}..{max(ts):g} s across "
                 f"{len(ts)} frames; mission_s {scen.get('mission_s')}")
    from collections import Counter
    kc = Counter(e["kind"] for e in ev)
    L.append("key events: " + " ".join(f"{k}:{v}" for k, v in
                                       sorted(kc.items())))
    t_end = max((p["t"] for p in trace.positions), default=0.0)
    for n in trace.names:
        billed, left = trace.energy_at(n, t_end)
        tall = trace.comms_tally(n, t_end)
        en = (f"energy billed {billed} Wh -> {left} Wh left"
              if billed is not None else "energy UNKNOWN — no battery rows")
        L.append(f"  {n:8s}: {en}; tx {tall['tx_bytes']} B / "
                 f"rx {tall['rx_bytes']} B / dropped {tall['drop_n']}")
    # compatible baselines: the package's WORLD-fingerprint law — same
    # world/faults/fleet, the authority surface the ONLY thing that may
    # differ; goal times read from each dir's OWN goal_met row:
    fp = world_fp(scen)
    comp = []
    for sib in sorted(Path(run_dir).parent.glob("*/scenario.json")):
        rd = sib.parent
        if rd == Path(run_dir):
            continue
        try:
            s2 = json.loads(sib.read_text()).get("scen", {})
        except Exception:
            continue
        if world_fp(s2) != fp:
            continue
        gt = None
        try:
            for l in open(rd / "decisions.jsonl"):
                dd = json.loads(l)
                if dd["chosen"].split(":")[0] == "goal_met":
                    gt = dd["t"]
                    break
        except FileNotFoundError:
            continue
        comp.append((rd.name, gt))
    if comp:
        L.append("baselines : " + "; ".join(
            f"{n} goal {'t=' + format(g, 'g') if g is not None else 'NEVER'}"
            for n, g in comp[:6])
            + (f" (+{len(comp) - 6} more)" if len(comp) > 6 else "")
            + " — same WORLD fingerprint; the authority policy is the "
            "only surface (comparison structure from the fingerprint "
            "law; times are OBSERVED row values)")
    else:
        L.append(f"baselines : {UNKNOWN} — no run on disk shares this "
                 "WORLD fingerprint (tools/experiment_package.py "
                 "multi-run mode prints the full comparison table)")
    L += model_fields(scen, trace.notes, "model")
    L += engine_lines(scen)
    L.append("observation/interpretation: every line above is a row "
             "citation (OBSERVED). Why an arm stalled, what a policy "
             "COST: interpretation — the author's analysis, never this "
             "card's. The ledgers record acts, not causes.")
    return L


# ---------------------------------------------------------- event callout
def key_kind(row):
    """the event kind for BOTH on-disk shapes: NEW rows wear kind
    "key_event" + event_kind; the 20261123 recordings wear the EVENT
    kind directly (entry 20's mislabeled merge) — read both, title
    either honestly (the same law encode_video.read_recording uses)."""
    if row.get("event_kind"):
        return row["event_kind"]
    k = row.get("kind", "?")
    return "?" if k == "key_event" else k


def event_callout(row, limit=100):
    """the SHORT event explanation — the recorded key_events text,
    which observe.key_events derives ONLY from rows (a REPORT send, a
    decision act, a declared grant edge...). The callout adds kind + the LEDGER
    row's t and clips: it NEVER rewords the event into a
    claim the ledger does not carry."""
    t = row.get("row_t", row.get("t"))
    txt = row.get("event_text") or row.get("text") or "?"
    line = f"{key_kind(row)} @ t={t:g}: {txt}"
    return line[:limit]


# ---------------------------------------------------------- evidence index
# which ledger row each key-event kind cites — the index's "source
# evidence reference" column, one law shared by every row kind:
KIND_EVIDENCE = {
    "order": ("decisions.jsonl", "mission_goal decision row"),
    "task_issued": ("decisions.jsonl", "assignment decision row"),
    "task_accepted": ("decisions.jsonl", "accept_task decision row"),
    "task_rejected": ("decisions.jsonl", "reject_task decision row"),
    "task_retry": ("decisions.jsonl", "task_retry decision row"),
    "task_timed_out": ("decisions.jsonl", "task_timed_out decision row"),
    "task_released": ("decisions.jsonl", "revoke_task decision row"),
    "work_refused": ("decisions.jsonl", "refused_work decision row"),
    "work_started": ("decisions.jsonl", "work_start decision row"),
    "work_done": ("decisions.jsonl", "work_done decision row"),
    "sight": ("decisions.jsonl", "saw decision row"),
    "confirmed": ("decisions.jsonl", "confirmed decision row"),
    "mission_complete": ("decisions.jsonl", "goal_met decision row"),
    "discovery": ("comms.jsonl", "own first REPORT(contact) send row"),
    "comms_cut": ("comms.jsonl", "link_down row"),
    "comms_restore": ("comms.jsonl", "link_up row"),
    "partition": ("comms.jsonl", "partition row"),
    "authority_change": ("scenario.json", "authority_grants edge "
                                          "(GROUND declaration)"),
    "fault": ("scenario.json", "faults[] entry (GROUND declaration)"),
    "debris_cleared": ("world_edits.jsonl", "clear row (the physical "
                                            "moment)"),
    "shutdown": ("shutdowns.jsonl", "battery SHUTDOWN row"),
}


def read_rec_rows(rec_dir):
    rows = [json.loads(l) for l in
            (Path(rec_dir) / "events.jsonl").read_text().splitlines()
            if l.strip()]
    stills = [r for r in rows if r.get("kind") == "frame"
              and "event_kind" in r]
    key_ev = [r for r in rows if r.get("kind") not in
              ("frame", "event", "video", "video_frame", "video_card")]
    frames = [r for r in rows if r.get("kind") == "frame"
              and "event_kind" not in r]
    return frames, stills, key_ev


def read_video_map(rec_dir):
    """the encoder's OWN map (video_sidecar.jsonl): header (fps,
    monotonic, lead_in/outro for the presented copy) + video_frame
    rows. Returns (hdr or None, {frame: (video_t, video_t_presented)}).
    The index reads THE MAP, never wall clocks — the author's time
    law: pausing the video to a moment means the SIDE CAR row, not a
    capture timestamp."""
    p = Path(rec_dir) / "video_sidecar.jsonl"
    if not p.is_file():
        return None, {}
    lines = p.read_text().splitlines()
    hdr = json.loads(lines[0]) if lines else None
    vmap = {}
    for l in lines[1:]:
        r = json.loads(l)
        if r.get("kind") == "video_frame":
            vmap[r["frame"]] = (r.get("video_t"),
                                r.get("video_t_presented"))
    return hdr, vmap


def evidence_index_rows(rec_dir):
    """ONE index row per presentation-worthy moment, built by JOINING
    three already-written artifacts (no new log):
      * the recording's event rows (the stills fired at crossings —
        event_kind/agent/text/row_t, the same key_events law)
      * the video map (sidecar): the frame the chapter lands on ->
        video_t (presented copy preferred when cards were encoded)
      * KIND_EVIDENCE: the ledger file + row each kind cites
    plus a row per card the encoder painted. Consistency the author's
    requirement 10 demands: the video time here IS the sidecar's
    video_t for the SAME frame, the caption IS the recorded event
    text, the screenshot path IS the recording's own filename."""
    frames, stills, key_ev = read_rec_rows(rec_dir)
    hdr, vmap = read_video_map(rec_dir)
    # entry 26: the engine beside every moment — a viewer picking
    # slides must see WHO decided (agent), UNDER WHAT ENGINE and WHAT
    # AUTHORITY. Derived from the run's own scenario rows; a scenario
    # decision_engines block overrides verbatim.
    scen = scenario_of(find_run_dir(rec_dir))
    eng_map = {}
    for e in engine_fields(scen):
        eng_map[e["agent"]] = (
            "Rule-Based" if e["engine_type"] == "rule-based"
            else f"{e['engine_type']} (scenario-stamped)")
    ts = [float(r["t"]) for r in frames]
    monot = hdr["monotonic"] if hdr else (
        all(b >= a - 1e-9 for a, b in zip(ts, ts[1:])))

    def chapter_video_t(t):
        """the moment to PAUSE the video at: the first routine frame
        whose sim t reaches the event (the chapter law, verbatim)."""
        if not monot:
            return None, None
        for r in frames:
            if float(r["t"]) >= t - 1e-9:
                vt, vtp = vmap.get(r["frame"], (None, None))
                return (vtp if vtp is not None else vt), r["frame"]
        return None, None

    rows = []
    for s in stills:
        # the row's "t" is the LEDGER row time (the event's exact sim
        # t, the author's requirement 5), NOT the frame the shot rode
        # — the frame's own crossing time is a capture fact and lives
        # in the recording rows; the pause position already encodes it
        vt, _ = chapter_video_t(float(s.get("row_t", s["t"])))
        src, note = KIND_EVIDENCE.get(key_kind(s), ("?", "ledger row"))
        rows.append({
            "event": key_kind(s), "t": s.get("row_t", s["t"]),
            "row_t": s.get("row_t", s["t"]),
            "agent": s.get("event_agent"),
            "engine": eng_map.get(s.get("event_agent")),
            "view": s.get("view"),
            "video_t": vt, "screenshot": s["frame"],
            "caption": event_callout(s),
            "evidence": f"{src} — {note} at t={s.get('row_t', s['t']):g}",
            "shares_shot": bool(s.get("shares_shot"))})
    # events the recording indexed but never got a still for (feed
    # crossed between captures, or the annotator skipped one): they
    # still deserve a slide moment — video pause only.
    shot_t = {(s.get("row_t"), key_kind(s)) for s in stills}
    for e in key_ev:
        if (e.get("t"), key_kind(e)) in shot_t:
            continue
        vt, _ = chapter_video_t(float(e["t"]))
        src, note = KIND_EVIDENCE.get(key_kind(e), ("?", "ledger row"))
        rows.append({
            "event": key_kind(e), "t": e["t"], "row_t": e["t"],
            "agent": e.get("agent"), "view": None,
            "engine": eng_map.get(e.get("agent")),
            "video_t": vt, "screenshot": None,
            "caption": event_callout(e),
            "evidence": f"{src} — {note} at t={e['t']:g}",
            "shares_shot": False})
    rows.sort(key=lambda r: (r["t"], r["event"], str(r["agent"])))
    return rows, hdr


def render_index_md(run_name, stamp, rows, hdr):
    L = [f"# EVIDENCE INDEX — {run_name} / recording {stamp}",
         "",
         "Select slides and clips FROM THIS INDEX, not by reviewing "
         "every frame. One row per presentation-worthy moment; the "
         "video time is the encoder's OWN sidecar value (presented "
         "copy when cards exist — pause THERE and the picture is the "
         "ledger moment's); 'no sidecar' rows mean encode the video "
         "first (python3 -I isaac/encode_video.py <rec> [--present]).",
         "Captions are the RECORDED key_events text — evidence, never "
         "reworded interpretation.", ""]
    if hdr and hdr.get("presented"):
        L.append(f"video: {hdr['presented']} (title+closing cards, "
                 "callout chapters) — raw footage stays in video.mp4; "
                 f"{hdr['lead_in_frames']} card frames lead in.")
    elif hdr:
        L.append("video: video.mp4 (raw, no cards — re-encode with "
                 "--present for the presentation copy)")
    L += ["", "| video t (s) | sim t | event | agent | decision engine "
          "| camera/view | screenshot | suggested caption | source "
          "evidence |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        vt = ("" if r["video_t"] is None else f"{r['video_t']:.1f}")
        shot = r["screenshot"] or "— (no still; pause the video)"
        if r["shares_shot"]:
            shot += " (shares a shot)"
        cap = r["caption"].replace("|", "/")
        L.append(f"| {vt} | {r['t']:g} | {r['event']} | {r['agent']} | "
                 f"{r.get('engine') or '?'} | "
                 f"{r['view'] or '?'} | {shot} | {cap} | {r['evidence']} |")
    if not rows:
        L.append("| — | — | none | — | — | — | — | the recording holds "
                 "no key-event rows (nothing crossed) | — |")
    L.append("")
    L.append("Cards (title/closing) are presentation artifacts in "
             "cards/ — never counted as evidence frames; the isaac "
             "perception frames (isaac/frames/) are NOT listed here — "
             "they are raw evidence and live in isaac_manifest.json "
             "(pinned).")
    return "\n".join(L) + "\n"


# ----------------------------------------------------------- card paint
_CARD_FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
               "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf")


def _card_font(size):
    for p in _CARD_FONTS:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _wrap(draw_lines, font, maxw):
    rows = []
    for ln in draw_lines:
        cur = ""
        for w in ln.split(" "):
            trial = (cur + " " + w).strip()
            if font.getlength(trial) > maxw and cur:
                rows.append(cur)
                cur = w
            else:
                cur = trial
        rows.append(cur)
    return rows


def compact_cards(run_dir, rec_dir=None, frame_rows=None):
    """entry 41b SHORT cards (--compact-cards): the author's brief on
    the 2026-12-01 watch — "avoid oversized title cards, long black
    screens of text". These are the SAME builders' SAME cited lines,
    FILTERED to the handful that orient a viewer: header, CARD_NOTE,
    run/scenario/mission on the intro, outcome/time on the closing,
    plus the engine + PLAYBACK attribution rows on BOTH (attribution
    may be SHORT, it may never be absent). Nothing new is stated: a
    line that intro_lines/summary_lines did not already cite simply
    does not exist here. The full research cards stay exactly as they
    were for --present without the flag — documentation and demo are
    different artifacts, and neither one may drift from the ledgers."""
    intro = intro_lines(run_dir, rec_dir)
    outro = summary_lines(run_dir, frame_rows)

    def keep(L, prefixes, cap):
        out = L[:2]                       # header + CARD_NOTE (the
        for ln in L[2:]:                  # PRESENT-1 note must stay at
            if any(ln.startswith(p) for p in prefixes):   # index 1 —
                out.append(ln)            # render_card reads the grey
                if len(out) >= 2 + cap:   # note row exactly there
                    break
        return out
    scen = scenario_of(run_dir) or {}
    # the engine row: scenario.json stamps per-agent model identities
    # ONLY for the stamped-LLM arms; a SHORT card may summarize the
    # rule-based truth (one line, the repo law) but may NEVER
    # paraphrase a stamped model identity — that one defers to the
    # full closing card rather than compressing it into a guess.
    if scen.get("decision_engines"):
        eng = ("engine   : scenario-STAMPED decision_engines (model "
               "rows live in scenario.json) — a short card refuses to "
               "paraphrase a model identity: read the FULL closing "
               "card (--present WITHOUT --compact-cards)")
    else:
        eng = f"engine   : {ENGINE_LABEL}"
    playback = ("playback : isaac-rendered REPLAY of RECORDED headless "
                "decisions — NOT live control; NOT RL/LLM deciding in "
                "isaac")
    # prefixes EXACTLY as intro_lines writes them (the aligned label
    # columns are part of the cited line — a filter that half-matches
    # silently drops the run name, which is what just happened here)
    i = keep(intro, ("run       :", "scenario  :", "mission   :"), 3)
    i += [eng, playback]
    o = keep(outro, ("outcome   :", "recorded  :", "key events:",
                     "baselines :"), 4)
    o += [eng, playback]
    return {"intro": i, "outro": o}


def render_card(lines, size, out_path):
    """ONE card: black canvas at the video's OWN canvas size, text
    sized to it (the entry-23 readability law: never a fixed tiny
    font), header amber, body white, wrapped, and the font SHRINKS one
    notch at a time until every line fits — a card whose text runs
    off-edge carries no information. Cards live in the recording's
    cards/ dir; they are never mixed into isaac/frames/."""
    w, h = size
    out_path = str(out_path)
    # CORRECTION PRESENT-1 (entry 41, found while copying this law): the
    # entry-25 slice was lines[2:] when lines[1]==CARD_NOTE, which DROPPED
    # the disclaimer from the drawn rows — the note was excluded from
    # body, rows = [title]+body, so the grey "note" fill branch was dead
    # code and the NOT-footage label NEVER appeared in card pixels. The
    # gate was static (it pins the module text), no test read the
    # rendered text, so the bug rode invisible through every presented
    # video. body=lines[1:] is the entry-25 intent (title once, note
    # greyed); the else branch here would have printed the title twice.
    body = lines[1:]
    size_pt = max(14, w // 40)
    while True:
        font = _card_font(size_pt)
        pad = size_pt
        rows = _wrap([lines[0]] + body, font, w - 2 * pad)
        lh = int(size_pt * 1.35) + 4
        if len(rows) * lh + 2 * pad <= h or size_pt <= 10:
            break
        size_pt -= 2
    im = Image.new("RGB", (w, h), (8, 10, 12))
    d = ImageDraw.Draw(im)
    note = lines[1] if lines[1:2] == [CARD_NOTE] else None
    for i, ln in enumerate(rows):
        fill = ((255, 235, 80) if i == 0 or ln.startswith("==") else
                (170, 175, 180) if ln == note else (225, 228, 230))
        d.text((pad, pad + i * lh), ln, fill=fill, font=font)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    im.save(out_path)
    return out_path


HUD_NOTE = ("MISSION CONTROL HUD — VIEWER AID: every field is text "
            "generated by isaac/replay_law from the run's OWN ledgers "
            "(PLAYBACK of headless decisions); it annotates footage, "
            "it is never footage itself and never live control")


def render_hud_panel(lines, size, out_path):
    """entry 41 (DESIGN 12.9.19): the mission-control side PANEL for
    presented video/stills. Text comes ONLY from replay_law (the SAME
    law the in-window overlay, ticker and burned caption print — one
    HUD law, four renderers); this function only LAYS IT OUT: black
    panel, amber header, the same shrink-until-every-line-fits law as
    the cards. A panel with clipped text carries no information."""
    w, h = size
    out_path = str(out_path)
    # the SAME body=lines[1:] law as render_card post-PRESENT-1: the
    # VIEWER-AID header must be IN the pixels, not just in the call —
    # the panel's whole honesty claim is that label.
    body = lines[1:]
    size_pt = max(12, min(18, w // 24))
    while True:
        font = _card_font(size_pt)
        pad = size_pt
        rows = _wrap([lines[0]] + body, font, w - 2 * pad)
        lh = int(size_pt * 1.30) + 3
        if len(rows) * lh + 2 * pad <= h or size_pt <= 8:
            break
        size_pt -= 1
    if len(rows) * lh + 2 * pad > h:
        # shrink hit its floor and text STILL would clip: say so out
        # loud instead of shipping a silently truncated panel — a HUD
        # with clipped fields is a HUD with wrong fields.
        print(f"NOTE: HUD panel text DOES NOT FIT at the {size_pt} pt "
              f"floor ({len(rows)} rows in {h} px) — widen --hud-width; "
              "clipped fields are NEVER re-derivable from this copy")
    im = Image.new("RGB", (w, h), (8, 10, 12))
    d = ImageDraw.Draw(im)
    note = lines[1] if lines[1:2] == [HUD_NOTE] else None
    for i, ln in enumerate(rows):
        fill = ((255, 235, 80) if i == 0 or ln.startswith("==") else
                (170, 175, 180) if ln == note else (225, 228, 230))
        d.text((pad, pad + i * lh), ln, fill=fill, font=font)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    im.save(out_path)
    return out_path


def compose_hud_copy(foot_im, panel_im, out_path):
    """side-by-side composition: the footage frame at its OWN size +
    the HUD panel at the SAME height — the panel NEVER overlays the
    footage (the camera center stays clear; the burned caption law is
    untouched), so the isaac frame pixels survive byte-visible in the
    copy. HONEST padding only; a height mismatch is a bug, refused."""
    if foot_im.height != panel_im.height:
        raise ValueError(
            f"HUD compose needs equal heights: footage "
            f"{foot_im.height} vs panel {panel_im.height}")
    out = Image.new("RGB", (foot_im.width + panel_im.width,
                            foot_im.height), (8, 10, 12))
    out.paste(foot_im, (0, 0))
    out.paste(panel_im, (foot_im.width, 0))
    out.save(out_path)
    return out_path


# ------------------------------------------------------------- self-check
def _self_check() -> int:
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))
    src = Path(__file__).resolve().read_text()

    def lit(*parts):
        return "".join(parts)     # a positive pin spelling its own

    say(lit("research question : ") in src and "SCENARIOS.md" in src,
        "the title card answers research question/hypothesis with "
        "UNKNOWN + the prose pointer — the scenario schema has NO "
        "question field, and a card that invented one would be the "
        "exact fiction the author forbade")
    say(lit("scenario  : {UNKNOWN}") in src and "walking up from the "
        "recording dir" in src,
        "no scenario.json found -> EVERY intro field prints UNKNOWN "
        "with its reason; the card never guesses a condition")
    say(lit(".get('id', UNKN", "OWN)") in src
        and lit("no model row exists i", "n ") in src
        and lit("no processing/inference cost row", " exists") in src,
        "the RL/LLM model block is a SUPPORT schema: id/version/type/"
        "latency/tokens/compute print from a scenario 'model' block "
        "only when one exists, else UNKNOWN with the reason — values "
        "never fabricated, no integration built (requirement 7)")
    say(lit("observation/interpret", "ation:") in src
        and "the ledgers record acts, not causes" in src,
        "the closing card PRINTS the observation-vs-interpretation "
        "split: value lines are row citations; the card states it "
        "draws no conclusions")
    say(lit('FP_STRIP = ("authority", "authority_grants"') in src
        and lit("FLEET_FP_STRIP", " =") in src
        and "authority_policy" in src,
        "world_fp mirrors the package's comparison law (same stripped "
        "keys) — compatible baselines on a card and in compare.txt "
        "can never disagree (pinned live against the tool in "
        "tests/test_presentation.py). entry 26 grew the strip set: a "
        "live dir's isaac knobs / live_seam stamps / instrument knob / "
        "variant LABEL and the verification-policy knobs ride OUT of "
        "the fingerprint (a live run is a stamped DATA-variant of its "
        "parent's saved scenario; the verification policy is a POLICY "
        "surface like authority), while world/sites/fleet/faults/clocks "
        "stay IN — changing a controlled condition leaves the family")
    say(lit("ENGINE_LABEL = \"Rule-Based Baseline") in src
        and lit("NOT LLM-powered") in src
        and lit("names \"\n             \"WHO may decide") in src
        and "engine_lines" in src and "engine_fields" in src,
        "the decision-engine law is a TEXT law read by every card and "
        "the package: agents labeled Rule-Based Baseline (deterministic "
        "python) — never LLM/RL; authority policy names WHO decides not "
        "HOW; isaac pixels are EVIDENCE entering rules, not a model; a "
        "scenario decision_engines block prints VERBATIM (support for "
        "the future mixed config — none built) (requirement: engine ID "
        "on intro/closing/index/metadata)")
    say(lit("scenario-stamped research block") in src
        and lit('rs = scen.get("research")') in src,
        "research question/hypothesis fill AUTOMATICALLY from a stamped "
        "research block (the experiment config rode the scenario) — and "
        "WITHOUT one the entry-25 UNKNOWN pair + prose pointer still "
        "prints verbatim: cards never invent a question (both "
        "directions pinned live in tests)")
    say(lit('"event_text"') in src and lit('or row.get("te', 'xt")')
        in src and lit("kind + the L", "EDGER") in src,
        "event callouts ride the RECORDED key_events text (event_text/"
        "text) with the ledger row's t — kind + provenance, never a "
        "reworded claim")
    say(lit("video_sidecar", ".jsonl") in src
        and lit('r.get("video_t_pres', 'ented")') in src,
        "the evidence index joins the ENCODER'S sidecar mapping "
        "(video_t / video_t_presented), never a wall clock — index, "
        "video metadata and screenshot rows agree by construction "
        "(requirement 10)")
    say(lit("PREVIEW CARD — text", " generated") in src
        and lit("isaac/frames", "/) are NOT listed") in src,
        "cards label themselves NOT footage, and the index NEVER "
        "lists isaac raw frames — presentation output and raw "
        "evidence stay separated (requirement 6)")
    say(lit('HUD_NOTE = ("MISSION CONTROL HUD') in src
        and lit("render_hud_p", "anel") in src
        and lit("replay_l", "aw") in src
        and lit("never footage itself and never live contro", "l") in src,
        "entry 41: the HUD side PANEL is a VIEWER AID whose text is "
        "declared to come ONLY from isaac/replay_law's ledger law (the "
        "same law the overlay/ticker/caption print — one HUD law, four "
        "renderers) and its own header says so: the panel annotates, "
        "it never pretends to be footage or live control")
    say(lit("HUD compose needs equal he", "ights") in src
        and lit("out.paste(foot_im", ", (0, 0))") in src,
        "compose_hud_copy puts footage and panel SIDE BY SIDE (the "
        "panel NEVER overlays the footage — the burned caption law and "
        "camera center stay untouched) and REFUSES a height mismatch "
        "instead of silently padding: the isaac pixels survive "
        "byte-visible in the copy")
    say(lit("size_pt -= ", "1") in src
        and lit("_wrap([lines[0]] + ", "body") in src,
        "the panel re-uses the card shrink-until-every-line-fits law: "
        "a HUD panel whose text was CLIPPED carries no information, so "
        "wrapping + shrinking is mandatory, not decorative")
    say(lit("body = lines[1", ":]") in src
        and lit("body = lines[2", ":]") not in src
        and lit("CORRECTION PRESENT", "-1") in src,
        "PRESENT-1 (a REAL entry-25 bug the static gate could never see): "
        "the card body slice dropped the CARD_NOTE from the DRAWN rows, "
        "so the 'PREVIEW CARD — NOT footage' disclaimer never reached "
        "the pixels (its grey-fill branch was dead code); fixed to "
        "lines[1:] in card AND panel, and the live pair-render above is "
        "the permanent teeth — the bug class is a static pin confirming "
        "a string the renderer never paints")
    # live micro-check (teeth, not spelling): render a panel, compose
    # it, and prove the refusal fires — on temp files only, the
    # encode_check / manifest convention.
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        pn = os.path.join(td, "panel.png")
        lines = ["MISSION HUD TEST", HUD_NOTE,
                 "== header row that starts with equals",
                 "x " + "lorem ipsum dolor sit amet " * 20]
        render_hud_panel(lines, (480, 270), pn)
        p = Image.open(pn)
        say(p.size == (480, 270),
            "live: render_hud_panel produces exactly the requested "
            "panel size (the encoder letterboxes to the SAME height, "
            "so a wrong size would corrupt the composite)")
        foot = Image.new("RGB", (320, 270), (1, 2, 3))
        cp = os.path.join(td, "comp.png")
        compose_hud_copy(foot, p, cp)
        c = Image.open(cp)
        say(c.size == (320 + 480, 270) and c.getpixel((10, 10)) == (1, 2, 3),
            "live: composed copy keeps the footage pixels UNTOUCHED at "
            "offset (0,0) and only appends the panel — the copy is "
            "additive, never destructive")
        try:
            compose_hud_copy(foot, Image.new("RGB", (100, 9), (0, 0, 0)),
                             os.path.join(td, "bad.png"))
            say(False, "live: a height-mismatched panel must RAISE")
        except ValueError:
            say(True, "live: the equal-height refusal fires on a "
                      "mismatched panel (bug refused, not padded)")
        # PRESENT-1 teeth: the disclaimer must be IN the rendered
        # pixels. Entry 25's bug made these pairs IDENTICAL (the note
        # silently dropped); a static pin could never see that, and no
        # test ever read rendered text — pixel-difference is the only
        # honest check without an image encoder.
        for name, fn, note in (("card", render_card, CARD_NOTE),
                               ("panel", render_hud_panel, HUD_NOTE)):
            a = os.path.join(td, f"{name}_with.png")
            b = os.path.join(td, f"{name}_without.png")
            fn(["T", note], (640, 360), a)
            fn(["T"], (640, 360), b)
            say(Path(a).read_bytes() != Path(b).read_bytes(),
                f"live/PRESENT-1 [{name}]: a render that passes the "
                f"NOT-footage/VIEWER-AID note must DIFFER in pixels "
                f"from one that omits it — the note is printed, not "
                f"merely passed (entry 25 shipped it invisible)")
    print(f"PRESENTATION_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    if len(sys.argv) > 1:
        print("presentation.py has NO CLI mode — it is TEXT laws read "
              "by isaac/encode_video.py, isaac/visual_playback.py and "
              "tools/experiment_package.py; run it with no args (or "
              "--self-check) for its gate")
        sys.exit(2)
    # no CLI mode: this module is text laws consumed by the encoder,
    # the viewer and the package — printing a card to stdout is what
    # the tools do. The gate runs with NO ARGS, the pixel_audit /
    # isaac_observations convention RUN.md's menu line promises.
    sys.exit(_self_check())
