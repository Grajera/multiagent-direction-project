#!/bin/bash
#SBATCH -J e42-setup
#SBATCH -p debug
#SBATCH -N 1
#SBATCH -n 8
#SBATCH --gres=gpu:1
#SBATCH -t 02:00:00
#SBATCH -o /home/mgrajera/e42_logs/setup_%x_%j.out
# entry 42 SETUP on the compute node: conda env with CUDA toolkit +
# gcc 12 (system gcc is 14, too new for nvcc 12.8), build llama.cpp
# for sm_120 (RTX 5090 = Blackwell; verified by smoke job 1781), pull
# the Q4_K_M GGUF, install the CPU-torch pair for the hybrid arm's
# PPO half, and EXECUTE one real completion through llama-server so
# the serving path is proven before the mission job depends on it.
# Nothing here is assumed: every step's rc decides the verdict token.
set -u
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
rm -rf "$E42/env"   # the 1789 rollback residue — clean start, verified rc
step conda create -y -p "$E42/env" python=3.11 cmake ninja gxx_linux-64=12 cuda-toolkit=12.8
step conda activate "$E42/env"
step which nvcc
step nvcc --version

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
step pip install --quiet torch --index-url https://download.pytorch.org/whl/cpu
step pip install --quiet stable-baselines3 sb3-contrib

# ---- 5. EXECUTE the server once: this is the "one instance" proof,
#         real inference, not a version print ----
"$E42/llama.cpp/build/bin/llama-server" -m "$M" --port 8100 \
    --ctx-size 8192 --n-gpu-layers 99 -ngs 4 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
for i in $(seq 1 60); do
  curl -sf http://127.0.0.1:8100/health >/dev/null && break
  sleep 2
done
step curl -sf http://127.0.0.1:8100/health
step python3 -I "$E42/repo/tools/hpc/probe_serve.py" http://127.0.0.1:8100
nvidia-smi --query-gpu=name,memory.used,utilization.gpu --format=csv
echo "E42_SETUP_OK"
