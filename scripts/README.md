# `scripts/` — High-Performance Computational Pipeline & HPC Jobs

This directory contains the computational heart of **PROTOTERRA**. Engineered to execute on the **Yuca supercomputer** at **ACARUS** (*Área de Cómputo de Alto Rendimiento de la Universidad de Sonora*), this codebase ingests over **80 GB** of open planetary rasters and computes multi-dimensional similarity across Earth, Moon, and Mars.

---

## Directory Overview

```text
scripts/
├── pipeline/                     # Core Python geoprocessing and matching package
│   ├── config.py                # Shared constants, scales, and v3 feature lists
│   ├── geo.py                   # Local AEQD projections, coordinate transforms, geodesy
│   ├── features.py              # Peak-robust geomorphometry, anisotropy, multiscale TRI & Hurst
│   ├── planet_features.py       # T3: Moon (LOLA) & Mars (MOLA) global patch sweeps
│   ├── targets.py               # T4: 16 curated targets + 60 k-means cluster medoids
│   ├── earth_features.py        # T5: Bare-land Earth Copernicus GLO-90 patch sweep
│   ├── earth_layers.py          # T6: MODIS NDVI masking, LST amplitude, roads & airports
│   ├── match.py                 # T7: Regularized Mahalanobis RBF & MSI ranking engine
│   ├── export.py                # T8: Schema validation & JSON universe serialization
│   ├── refine.py                # T9: Stage-2 coarse-to-fine rover-scale refinement
│   ├── ice.py                   # T12: Lunar PSR & Martian cryospheric stability markers
│   ├── dust.py                  # T13: Aerosol Optical Depth (AOD) dust climatology
│   ├── geology.py               # T14: USGS/GLiM stratigraphic unit harmonizer
│   ├── geology_rules.py         # 8x8 cross-planet lithology compatibility matrix
│   ├── minerals.py              # T18: Orbital mineralogy context (Kaguya MI, TES, EMIT)
│   └── mineral.py               # Ferric/silicate mineral decision & EMIT sampling utilities
├── jobs/                         # Slurm batch submission scripts (.slurm) for Yuca HPC
│   ├── t3_planet_features.slurm
│   ├── t4_targets.slurm
│   ├── t5_prepare.slurm / t5_earth_features.slurm / t5_merge.slurm / t5_submit.sh
│   ├── t6_earth_layers.slurm
│   ├── t7_match.slurm
│   ├── t9_refine.slurm
│   ├── t12_ice.slurm / t13_dust.slurm / t14_geology.slurm / t18_minerals.slurm
│   └── download_*.slurm
└── tools/                        # Validation, sensitivity, AHP, ablation & download utilities
    ├── ablation_study.py        # v1 -> v2 -> v3 ranking & slope-bias ablation
    ├── ahp_weights.py           # Analytic Hierarchy Process consistency ratios (CR < 0.10)
    ├── known_analog_recall.py   # Unforced recall (Hit@k, MRR) of 12 published analog regions
    ├── weight_sensitivity.py    # Full-Earth & exported weight perturbation analysis
    └── download_*.py            # Dataset download helpers (AOD, Earthdata, EMIT)
```

---

## The 8-Stage Processing Pipeline

```text
  [T1 / T2: Data Ingestion & Integrity Check]
      │  Download LOLA, MOLA, THEMIS, Copernicus GLO-90, MODIS (80 GB)
      ▼
  [T3: Planetary Feature Sweep]
      │  Process 140,916 Mars patches + 36,741 Moon patches (32 km AEQD, 500 m/px)
      ▼
  [T4: Target Definition & Clustering]
      │  16 Curated targets (Artemis III, Jezero) + 60 k-means cluster medoids
      ▼
  [T5: Terrestrial Bare-Land Sweep]
      │  Process 26,475 Copernicus tiles; filter by MODIS NDVI < 0.20 (~45,000 patches)
      ▼
  [T6: Context Layers Integration]
      │  MODIS LST thermal profiles + Natural Earth roads and airports distance vectors
      ▼
  [T7: Multi-Dimensional Matching Engine]
      │  7-dimensional Gaussian RBF kernels, mission presets, 150 km Haversine dispersion
      ▼
  [T8: Contract Packaging & Verification]
      │  Strict JSON schema export -> app/public/data/analogs_universe.json
```

---

## Execution Environment & Instructions

### Supercomputer Execution (Slurm Batch)

All heavy compute runs on the Yuca cluster using the Slurm workload manager. Slurm scripts automatically set `PYTHONPATH=scripts` and handle cluster module loading:

```bash
# Example: Submit Task T3 (Planet Feature Sweep) across compute nodes
sbatch scripts/jobs/t3_planet_features.slurm

# Check job status
squeue -u $USER
```

### Standalone Local Execution

All pipeline modules can be executed directly from the repository root:

```bash
# Set PYTHONPATH to include scripts/
export PYTHONPATH=scripts

# Inspect command-line parameters for targets ingestion
python -m pipeline.targets --help

# Run export verification
python -m pipeline.export --verify
```

### Synthetic Verification (No Cluster Needed)

To verify the pipeline logic on a local development machine without downloading the 80 GB raster dataset, run the automated synthetic test suite:

```bash
# Run 126 unit tests with synthetic numpy rasters
pytest -q tests
```
