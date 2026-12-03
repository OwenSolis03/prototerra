#!/usr/bin/env bash
#SBATCH -A p089
#SBATCH -J p089-t9-refine
#SBATCH -p cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH -o /lustre/proyectos/p089/output/t9_refine_%j.log
#SBATCH -e /lustre/proyectos/p089/output/t9_refine_%j.log

set -euo pipefail

PROJECT_DIR="/lustre/proyectos/p089"
CODE_DIR="${CODE_DIR:-${SLURM_SUBMIT_DIR:-$PROJECT_DIR/code}}"
UNIVERSE="${UNIVERSE:?set UNIVERSE to Stage-1 analogs_universe.json}"
EARTH_DEM="${EARTH_DEM:-$PROJECT_DIR/data/derived/copernicus_30m.vrt}"
MOON_DEM="${MOON_DEM:-$PROJECT_DIR/data/raw/moon/Lunar_LRO_LOLA_Global_LDEM_118m.tif}"
MARS_DEM="${MARS_DEM:-$PROJECT_DIR/data/raw/mars/Mars_MGS_MOLA_DEM_mosaic_global_463m.tif}"
OUT_DIR="${OUT_DIR:-$PROJECT_DIR/runs/${SLURM_JOB_ID:-manual}}"

mkdir -p "$OUT_DIR" "$PROJECT_DIR/output"
source /apps/miniconda3/etc/profile.d/conda.sh
conda activate spaceapps_2026
cd "$CODE_DIR"
export PYTHONPATH="$CODE_DIR/scripts${PYTHONPATH:+:$PYTHONPATH}"

python -m pipeline.refine \
  --universe "$UNIVERSE" \
  --earth-dem "$EARTH_DEM" \
  --moon-dem "$MOON_DEM" \
  --mars-dem "$MARS_DEM" \
  --out-dir "$OUT_DIR" \
  "$@"
