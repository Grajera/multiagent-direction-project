#!/bin/bash
#SBATCH -J e42-smoke
#SBATCH -p debug
#SBATCH -N 1
#SBATCH -n 4
#SBATCH --gres=gpu:1
#SBATCH -t 00:10:00
#SBATCH -o /scratch/mgrajera/e42_logs/smoke_%x_%j.out
# entry 42 SLURM SMOKE TEST (brief: "Start with a small SLURM smoke
# test"). First submission was this script's out/ predecessor, job
# 1781, 2026-12-02: node adrian, RTX 5090 32607 MiB, driver
# 615.71.10 — that verified fact is why this repo copy exists.
# Directives use literal paths: slurm does NOT expand $USER inside
# #SBATCH lines (a $USER here writes a dir literally named "$USER").
set -u
echo "JOB $SLURM_JOB_ID on node $(hostname)"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
source /home/software/miniforge3/etc/profile.d/conda.sh
conda --version
echo "SCRATCH:"; mkdir -p /scratch/$USER/e42 && df -h /scratch/$USER | tail -1
module list 2>&1 | head -5
gcc --version | head -1
which nvcc || echo "nvcc NOT on default PATH (conda cuda-toolkit needed — setup job does this)"
