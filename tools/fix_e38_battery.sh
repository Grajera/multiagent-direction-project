#!/bin/bash
# entry-38 battery FIX-UP (sequential single writer; the .venv RL
# pytest pair already completed clean in out/e38_pytest_rl.log:
# 51 passed):
#  1) TRUNCATE the failed appended section from gates_e38 (it died
#     with the ImportError — entry-37 precedent: truncate at the
#     section header, re-execute ONCE, incident recorded IN the log);
#  2) append the CORRECTED audit section (BARE VENV python — the
#     tool's own docstring line 47);
#  3) system pytest (never ran: the && short-circuited on the audit
#     failure in both attempts).
set -u
cd "$(dirname "$0")/.."
G="out/gates_e38_20261129.log"

python3 -I - <<'PYEOF'
g = "out/gates_e38_20261129.log"
lines = open(g).read().split("\n")
idx = [i for i, l in enumerate(lines) if l.startswith("== ENTRY-38 CORRECTION APPENDED")]
assert len(idx) == 1, idx
open(g, "w").write("\n".join(lines[:idx[0]]).rstrip("\n") + "\n")
print("TRUNCATED gates log at line", idx[0] + 1, "-> new length",
      len(open(g).read().split("\n")))
PYEOF

{
  echo
  echo "== ENTRY-38 CORRECTED RL-THREAD AUDIT SECTION (replaces the truncated one)"
  echo "   INCIDENT (recorded IN the log, never silent): attempt-1 appended"
  echo "   'python3 -I tools/rl_energy_audit.py' — copied from RUN.md's/report"
  echo "   §9's reproduce line — and ImportErrors'd replaying the ppo arms"
  echo "   (bare python has no sb3_contrib). That section was TRUNCATED at its"
  echo "   header and this section RE-EXECUTES it ONCE with the interpreter the"
  echo "   tool's OWN docstring (line 47) always named: the BARE .venv-rl"
  echo "   python. RUN.md (x2), report §9 (x2) and run_gates_e38.sh corrected"
  echo "   in the same commit. No other section of this log was affected."
  .venv-rl/bin/python3 tools/rl_energy_audit.py
} >> "$G" 2>&1
AUD_RC=$?
echo "AUDIT_RC=$AUD_RC; verdict: $(grep -c 'RL_ENERGY_AUDIT_OK' "$G") OK line(s) in log"

python3 -I -m pytest tests -q > out/e38_pytest_system.log 2>&1
echo "PYTEST_SYSTEM: $(tail -1 out/e38_pytest_system.log)"

echo "AUDIT verdict: $(grep -n 'RL_ENERGY_AUDIT_OK' "$G" | tail -1)"
echo "PYTEST_RL (from prior chain): $(tail -1 out/e38_pytest_rl.log)"
