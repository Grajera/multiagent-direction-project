#!/bin/bash
#SBATCH -J e42-smoke
#SBATCH -p debug
#SBATCH -N 1
#SBATCH -n 4
#SBATCH --gres=gpu:1
#SBATCH --mem=4G
#SBATCH -t 00:10:00
#SBATCH -o /home/mgrajera/e42_logs/smoke_%x_%j.out
# entry 42 SLURM SMOKE TEST (brief: "Start with a small SLURM smoke
# test"). First submission was this script's out/ predecessor, job
# 1781, 2026-12-02: node adrian, RTX 5090 32607 MiB, driver
# 615.71.10 — that verified fact is why this repo copy exists.
# Directives use literal paths: slurm does NOT expand $USER inside
# #SBATCH lines (a $USER here writes a dir literally named "$USER").
# FILESYSTEM LAW, learned the expensive way (job 1782 died in 2 min
# and left NO evidence): /scratch on this cluster is NODE-LOCAL — a
# job's scratch writes and its scratch-pathed -o log are invisible
# from the login node. /home IS shared (adrian wrote the 1781 log
# here; login reads it). Every e42 path lives under /home/mgrajera.
set -u
echo "JOB $SLURM_JOB_ID on node $(hostname)"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
source /home/software/miniforge3/etc/profile.d/conda.sh
conda --version
echo "FS PROBE: /home shared, /scratch node-local — this node writes one marker into each; login must SEE the home marker and NOT the scratch one."
mkdir -p /home/mgrajera/e42_logs /scratch/$USER/e42
echo "marker from $(hostname)" > /home/mgrajera/e42_logs/fs_home_$(hostname).txt
echo "marker from $(hostname)" > /scratch/$USER/e42/fs_scratch_marker.txt
df -h /home/$USER /scratch 2>/dev/null | tail -2
if command -v module >/dev/null 2>&1; then module list 2>&1 | head -5; else echo "NO envmodules on this node (executed fact from job 1790: bowser has no 'module')"; fi
gcc --version | head -1
which nvcc || echo "nvcc NOT on default PATH (conda cuda-toolkit needed — setup job does this)"
