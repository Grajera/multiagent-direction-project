#!/bin/bash
# entry-40 e2v CERTIFICATION (DESIGN §12.9.18 PART 3) — hand-set
# arms ONLY (fixed_a/fixed_b/feas/rule_based — pure python, no
# torch anywhere), run BEFORE any evaluated grid and before ANY
# checkpoint touches an e2v stage (the entry-30 certification law).
# The numeral sets and pairs come from tools/rl_e40_cert.py — ONE
# registry the cert gate re-checks (no design/run drift possible).
# Bare python3: the hand-set arms never import torch (entry-39
# precedent: cert scans ran under python3 -I); CUDA_VISIBLE_DEVICES
# is set anyway — belt law.
cd "$(dirname "$0")/.."
MAN=out/e40_cert_dirs.txt
: > "$MAN"
fails=0
runcert () {
  local tag=$1; shift
  CUDA_VISIBLE_DEVICES="" python3 -I tools/rl_budget_sweep.py "$@" \
    > "out/e40_cert_${tag}.log" 2>&1
  local rc=$?
  local dir
  dir=$(grep -oE "out/rl_budget_sweep_[^ ]+" "out/e40_cert_${tag}.log" \
        | tail -1)
  if [ "$rc" -ne 0 ] || [ -z "$dir" ]; then
    echo "cert $tag FAILED rc=$rc (log out/e40_cert_${tag}.log)"
    fails=$((fails + 1)); return
  fi
  echo "$tag $dir" >> "$MAN"
  echo "cert $tag OK -> $dir"
}
for s in rl_coord_e2v_e60 rl_coord_e2v_e100 rl_coord_e2v_d180 rl_coord_e2v_d300; do
  short=${s#rl_coord_}
  AS=$(python3 -I -c "import sys; sys.path.insert(0,'tools'); import rl_e40_cert as C; print(C.scan_list('$s'))")
  BL=$(python3 -I -c "import sys; sys.path.insert(0,'tools'); import rl_e40_cert as C; a,b=C.BOTHLOW['$s']; print(f'{a}_{b}')")
  runcert ${short}_ascan --stages "$s" --agent rover_a --budgets "$AS" --arms fixed_a
  runcert ${short}_bscan --stages "$s" --agent rover_b --budgets "$AS" --arms fixed_b
  runcert ${short}_hold   --stages "$s" --pairs "$BL" --arms feas,fixed_a,fixed_b
  runcert ${short}_rule   --stages "$s" --pairs 150_150 --arms rule_based
done
if [ "$fails" -ne 0 ]; then
  echo "CERT_SWEEPS_FAILED ($fails sweep command(s) errored — the cert gate below will not paper over it)"
fi
python3 -I tools/rl_e40_cert.py --manifest "$MAN"
