#!/bin/bash
#SBATCH -J e42-setup
#SBATCH -p debug
#SBATCH -N 1
#SBATCH -n 8
#SBATCH --gres=gpu:1
#SBATCH --mem=16G
#SBATCH -t 02:00:00
#SBATCH -o /home/mgrajera/e42_logs/setup_%x_%j.out
# entry 42 SETUP on the compute node: conda env with CUDA toolkit +
# gcc 12 (system gcc is 14, too new for nvcc 12.8), build llama.cpp
# for sm_120 (RTX 5090 = Blackwell; verified by smoke job 1781), pull
# the Q4_K_M GGUF, install the CPU-torch pair for the hybrid arm's
# PPO half, and EXECUTE one real completion through llama-server so
# the serving path is proven before the mission job depends on it.
# Nothing here is assumed: every step's rc decides the verdict token.
# NO set -u HERE, deliberately, and job 1794 EXECUTED why: conda's
# activate/deactivate are bash FUNCTIONS in this shell, and their own
# scripts touch unbound vars (SYS_SYSROOT, CONDA_BACKUP_CXX) — under
# set -u the shell DIES mid-conda with no RC echo and no failure
# token: a silent-death launcher, the exact class this repo already
# forbids for the 41c window. Every step's rc is still gated.
E42=/home/mgrajera/e42
source /home/software/miniforge3/etc/profile.d/conda.sh
step() { "$@"; rc=$?; echo "RC=$rc  $*"; [ $rc -eq 0 ] || { echo "E42_SETUP_FAILED at: $*"; exit 1; }; }

mkdir -p "$E42/logs" "$E42/model"

# ---- 1. conda env (prefix env: no writes to shared conda base) ----
# EXECUTED failure (job 1789): the SHARED pkgs dir is corrupt
# (CondaVerificationError: krb5 sbin/kadmin.local missing from the
# package cache at /home/software/miniforge3/pkgs — lab infra, I fix
# it by AVOIDANCE not mutation) and the cuda-* packages share LICENSE
# paths (ClobberError). Both die with a PRIVATE pkgs dir +
# allow_clobber in a private condarc — the shared install stays
# byte-untouched.
cat > "$E42/condarc" <<'EOF'
pkgs_dirs:
  - /home/mgrajera/e42/pkgs
allow_clobber: true
EOF
export CONDA_CONFIG_FILE="$E42/condarc"
# job 1791 EXECUTED proved CONFIG_FILE alone does NOT win: conda still
# verified the SHARED cache (/home/software/miniforge3/pkgs wins via
# the system condarc, which my config file does not replace). Env vars
# outrank every rc file, and conda maps CONDA_<OPTION> to any config
# key — so pkgs_dirs AND allow_clobber both go through the env:
export CONDA_PKGS_DIRS="$E42/pkgs"
export CONDA_ALLOW_CLOBBER=1
# IDEMPOTENT (deliberate): the earlier attempts each DESTROYED the env
# up front, so every new landmine rebuilt 15 GB before dying on it.
# Keep what works: create only if absent; each re-run advances to the
# next step instead of re-paying for the last one.
if [ ! -x "$E42/env/bin/nvcc" ]; then
  rm -rf "$E42/env"
  step conda create -y -p "$E42/env" python=3.11 cmake ninja gxx_linux-64=12 cuda-toolkit=12.8
else
  echo "env already built (harvest kept) — this run ADVANCES, it does not rebuild"
fi
# EXECUTED (job 1792): conda's activate.d scripts themselves violate
# set -u (activate-gcc_linux-64.sh: SYS_SYSROOT: unbound variable —
# the gcc activation runs before sysroot's, alphabetical order). conda
# documents the workaround; without it the env builds fine and the
# ACTIVATE kills the job (exactly the shape that wasted 1792's window).
set +u
step conda activate "$E42/env"
# (never re-enabling set -u: conda install re-runs these SAME
# in-shell functions — re-arming the trap mid-script is how 1794 died)
step which nvcc
step nvcc --version

# EXECUTED (job 1793): the compute node has NO git on PATH (login does
# — the usual PATH divergence; my clone step died rc=127). conda ships
# git INSIDE the env, immune to node PATH.
step conda install -y -p "$E42/env" git
step git --version

# ---- 2. llama.cpp (master; sm_120 support is only in recent code) ----
if [ ! -d "$E42/llama.cpp" ]; then
  step git clone --depth 1 https://github.com/ggml-org/llama.cpp "$E42/llama.cpp"
fi
cd "$E42/llama.cpp"
# conda's cross-compiler name is $CC/$CXX inside the activated env;
# cmake must see it BEFORE the first configure (a configure run with
# system gcc 14 half-fails and poisons the cache).
step cmake -B build -G Ninja -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=120
step cmake --build build --config Release --target llama-server -j 6

# ---- 3. model: verified URL (HEAD 200, 2497280448 bytes from the
#         login node 2026-12-02); lmstudio-community is ungated ----
M="$E42/model/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
if [ ! -f "$M" ]; then
  step curl -sSL --fail -o "$M.part" \
    "https://huggingface.co/lmstudio-community/Qwen3-4B-Instruct-2507-GGUF/resolve/main/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
  step mv "$M.part" "$M"
fi
step stat -c "%s bytes  %n" "$M"
step sha256sum "$M"          # identity rides the report

# ---- 4. python deps for the hybrid arm (CPU torch; sim core itself
#         is stdlib-zero-dep and needs NOTHING extra) ----
# yaml is NOT optional: src/run_mission.py:92 imports it (the zero-dep
# law covers the SIM CORE — rollout/check/agent — not the scenario
# loader; job 1800's arm died ModuleNotFoundError: No module named
# 'yaml' at exactly that import, mid-allocation, after bench passed)
step pip install --quiet pyyaml
step pip install --quiet torch --index-url https://download.pytorch.org/whl/cpu
step pip install --quiet stable-baselines3 sb3-contrib

# ---- 5. EXECUTE the server once: this is the "one instance" proof,
#         real inference, not a version print ----
"$E42/llama.cpp/build/bin/llama-server" -m "$M" --port 8100 \
    --ctx-size 8192 --n-gpu-layers 99 -np 4 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
for i in $(seq 1 60); do
  curl -sf http://127.0.0.1:8100/health >/dev/null && break
  sleep 2
done
step curl -sf http://127.0.0.1:8100/health
# the FULL endpoint path, not the bare host — llama-server serves the
# chat route at /v1/chat/completions; POSTing / 404s (executed rc=1
# on the first probe of this very line)
step python3 -I "$E42/repo/tools/hpc/probe_serve.py" \
  http://127.0.0.1:8100/v1/chat/completions
nvidia-smi --query-gpu=name,memory.used,utilization.gpu --format=csv
echo "E42_SETUP_OK"
