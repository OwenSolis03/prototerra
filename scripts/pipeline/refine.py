"""Stage-2 coarse-to-fine rover-scale refinement (T9, v3).

Stage 1 sweeps Earth, the Moon, and Mars globally at mesoscale (32 km patches @ 500 m/px).
This module takes the Stage-1 Top-N candidates per target (from ``analogs_universe.json`` or
``matches.parquet``) and re-evaluates them on higher-resolution DEMs (e.g. Copernicus GLO-30
at 30 m/px on Earth, LRO NAC / fine LOLA on the Moon, Mars CTX / HiRISE on Mars) using
local AEQD patches at rover-relevant scale (default: 4 km x 4 km @ 30 m/px -> 133x133 px).

It computes the exact same peak-robust, multiscale geomorphometric feature vector via
``pipeline.features.compute_features``, normalizes fine-scale features against the Earth
candidate pool, and scores fine-scale topography and roughness similarity alongside Stage-1
scores to produce a refined ranking and rank-shift diagnostics.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling

from .features import compute_features
from .geo import extract_patch
from .match import (
    MATCH_FEATURES,
    PRESETS,
    Normalizer,
    dimension_scores,
    msi,
)

logger = logging.getLogger(__name__)

DEFAULT_FINE_SIZE_KM: float = 4.0
DEFAULT_FINE_RES_M: float = 30.0
DEFAULT_FINE_WEIGHT: float = 0.50  # Blend between Stage-1 MSI and Stage-2 fine terrain MSI


def extract_fine_features(
    dem_src,
    lat: float,
    lon: float,
    body: str,
    size_km: float = DEFAULT_FINE_SIZE_KM,
    res_m: float = DEFAULT_FINE_RES_M,
) -> dict[str, float] | None:
    """Extract fine-scale AEQD patch and compute geomorphometric features at rover scale."""
    patch = extract_patch(
        dem_src,
        lat=float(lat),
        lon=float(lon),
        body=body,
        size_km=float(size_km),
        res_m=float(res_m),
        resampling=Resampling.average,
    )
    if patch is None:
        return None
    feats = compute_features(patch, res_m=float(res_m))
    return {k: float(v) for k, v in feats.items()}


def refine_target_candidates(
    target_meta: dict[str, object],
    candidates: list[dict[str, object]],
    target_dem,
    earth_dem,
    *,
    size_km: float = DEFAULT_FINE_SIZE_KM,
    res_m: float = DEFAULT_FINE_RES_M,
    preset: str = "mobility_and_traction",
    fine_weight: float = DEFAULT_FINE_WEIGHT,
    distance_metric: str = "mahalanobis",
    aggregation: str = "arithmetic",
) -> list[dict[str, object]]:
    """Re-evaluate Stage-1 Top-N candidates for one target on high-resolution DEMs.

    Returns a list of refined candidate records sorted by ``msi_refined`` descending,
    carrying ``stage1_rank``, ``refined_rank``, ``rank_delta``, ``fine_features``,
    ``S_topo_fine``, ``S_rough_fine``, and ``msi_fine``.
    """
    if not candidates:
        return []
    body = str(target_meta["body"])
    t_feats = extract_fine_features(
        target_dem,
        lat=float(target_meta["lat"]),
        lon=float(target_meta["lon"]),
        body=body,
        size_km=size_km,
        res_m=res_m,
    )

    earth_rows: list[dict[str, object]] = []
    valid_indices: list[int] = []
    for idx, cand in enumerate(candidates):
        e_feats = extract_fine_features(
            earth_dem,
            lat=float(cand["lat"]),
            lon=float(cand["lon"]),
            body="Earth",
            size_km=size_km,
            res_m=res_m,
        )
        if e_feats is not None:
            earth_rows.append(e_feats)
            valid_indices.append(idx)

    # If fine DEM coverage is unavailable for the target or all candidates, preserve Stage-1 order.
    if t_feats is None or not earth_rows:
        out = []
        for rank_i, cand in enumerate(candidates, start=1):
            s1_msi = float(cand.get("msi_by_preset", {}).get(preset) or cand.get("msi") or 0.0)
            out.append(
                {
                    "id": cand["id"],
                    "lat": float(cand["lat"]),
                    "lon": float(cand["lon"]),
                    "country": cand.get("country"),
                    "stage1_rank": rank_i,
                    "refined_rank": rank_i,
                    "rank_delta": 0,
                    "msi_stage1": round(s1_msi, 4),
                    "S_topo_fine": None,
                    "S_rough_fine": None,
                    "msi_refined": round(s1_msi, 4),
                    "fine_status": "no_fine_dem_coverage",
                }
            )
        return out

    earth_df = pd.DataFrame(earth_rows)
    target_df = pd.DataFrame([t_feats])
    norm = Normalizer.fit_earth(earth_df)
    z_e = norm.transform(earth_df)
    z_t = norm.transform(target_df)[0]

    inv_topo = norm.inv_cov_topo if distance_metric == "mahalanobis" else None
    inv_rough = norm.inv_cov_rough if distance_metric == "mahalanobis" else None
    fine_scores = dimension_scores(
        z_e=z_e,
        z_t=z_t,
        ndvi=np.zeros(len(earth_df), dtype=np.float64),
        zt_e=np.full(len(earth_df), np.nan, dtype=np.float64),
        zt_t=None,
        inv_cov_topo=inv_topo,
        inv_cov_rough=inv_rough,
    )

    weights = PRESETS.get(preset, PRESETS["mobility_and_traction"])["weights"]
    topo_w = float(weights.get("topography", 0.5))
    rough_w = float(weights.get("roughness", 0.5))
    fine_weights = {"topography": topo_w, "roughness": rough_w}
    fine_msi_arr = np.asarray(
        msi(fine_scores, fine_weights, aggregation=aggregation), dtype=np.float64
    )

    valid_pos = {orig_idx: pos for pos, orig_idx in enumerate(valid_indices)}
    records: list[dict[str, object]] = []
    alpha = float(np.clip(fine_weight, 0.0, 1.0))

    for rank_i, cand in enumerate(candidates, start=1):
        s1_msi = float(cand.get("msi_by_preset", {}).get(preset) or cand.get("msi") or 0.0)
        if (rank_i - 1) in valid_pos:
            p = valid_pos[rank_i - 1]
            s_topo_f = float(fine_scores["topography"][p])
            s_rough_f = float(fine_scores["roughness"][p])
            f_msi = float(fine_msi_arr[p])
            blended = (1.0 - alpha) * s1_msi + alpha * f_msi
            records.append(
                {
                    "id": cand["id"],
                    "lat": float(cand["lat"]),
                    "lon": float(cand["lon"]),
                    "country": cand.get("country"),
                    "stage1_rank": rank_i,
                    "msi_stage1": round(s1_msi, 4),
                    "S_topo_fine": round(s_topo_f, 4),
                    "S_rough_fine": round(s_rough_f, 4),
                    "msi_fine": round(f_msi, 4),
                    "msi_refined": round(blended, 4),
                    "fine_features": {k: round(float(earth_rows[p][k]), 4) for k in MATCH_FEATURES},
                    "fine_status": "ok",
                }
            )
        else:
            records.append(
                {
                    "id": cand["id"],
                    "lat": float(cand["lat"]),
                    "lon": float(cand["lon"]),
                    "country": cand.get("country"),
                    "stage1_rank": rank_i,
                    "msi_stage1": round(s1_msi, 4),
                    "S_topo_fine": None,
                    "S_rough_fine": None,
                    "msi_fine": None,
                    "msi_refined": round((1.0 - alpha) * s1_msi, 4),
                    "fine_features": None,
                    "fine_status": "missing_earth_dem",
                }
            )

    records.sort(key=lambda r: (-float(r["msi_refined"]), int(r["stage1_rank"])))
    for new_rank, rec in enumerate(records, start=1):
        rec["refined_rank"] = new_rank
        rec["rank_delta"] = int(rec["stage1_rank"]) - new_rank
    return records


def run_refinement(
    universe_path: Path,
    earth_dem_path: Path,
    moon_dem_path: Path | None,
    mars_dem_path: Path | None,
    out_dir: Path,
    *,
    size_km: float = DEFAULT_FINE_SIZE_KM,
    res_m: float = DEFAULT_FINE_RES_M,
    preset: str = "mobility_and_traction",
    top_k: int = 30,
    fine_weight: float = DEFAULT_FINE_WEIGHT,
    curated_only: bool = True,
) -> Path:
    """Run Stage-2 rover-scale refinement across targets in ``analogs_universe.json``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    universe = json.loads(universe_path.read_text(encoding="utf-8"))
    targets = universe.get("targets", [])
    if curated_only:
        targets = [t for t in targets if t.get("type") == "CURATED"]

    dem_paths = {"Moon": moon_dem_path, "Mars": mars_dem_path}
    results: dict[str, object] = {
        "metadata": {
            "stage": "T9_coarse_to_fine_refinement",
            "fine_size_km": float(size_km),
            "fine_res_m": float(res_m),
            "preset": preset,
            "fine_weight": float(fine_weight),
            "top_k": int(top_k),
        },
        "targets": [],
    }
    flat_rows: list[dict[str, object]] = []

    with rasterio.open(earth_dem_path) as earth_src:
        open_body_dems: dict[str, object] = {}
        try:
            for b, p in dem_paths.items():
                if p is not None and p.exists():
                    open_body_dems[b] = rasterio.open(p)

            for t in targets:
                body = str(t["body"])
                if body not in open_body_dems:
                    logger.warning("Skipping %s: no high-res DEM provided for %s", t["id"], body)
                    continue
                cands = sorted(
                    [a for a in t.get("analogs", []) if a.get("msi_by_preset", {}).get(preset) is not None],
                    key=lambda a: -float(a["msi_by_preset"][preset]),
                )[:top_k]
                refined = refine_target_candidates(
                    t,
                    cands,
                    target_dem=open_body_dems[body],
                    earth_dem=earth_src,
                    size_km=size_km,
                    res_m=res_m,
                    preset=preset,
                    fine_weight=fine_weight,
                )
                results["targets"].append(
                    {
                        "target_id": t["id"],
                        "body": body,
                        "name": t["name"],
                        "n_refined": sum(1 for r in refined if r["fine_status"] == "ok"),
                        "analogs": refined,
                    }
                )
                for r in refined:
                    flat_rows.append({"target_id": t["id"], "body": body, **{k: v for k, v in r.items() if k != "fine_features"}})
        finally:
            for src in open_body_dems.values():
                src.close()

    report_path = out_dir / "refinement_report.json"
    report_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    if flat_rows:
        pd.DataFrame(flat_rows).to_parquet(out_dir / "refined_matches.parquet", index=False)
    logger.info("Wrote Stage-2 refinement report (%d targets) -> %s", len(results["targets"]), report_path)
    return report_path


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(name)s: %(message)s")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--universe", type=Path, required=True, help="Stage-1 analogs_universe.json")
    p.add_argument("--earth-dem", type=Path, required=True, help="High-res Earth DEM/VRT (e.g. Copernicus GLO-30)")
    p.add_argument("--moon-dem", type=Path, default=None, help="High-res Moon DEM (e.g. LOLA/LRO NAC)")
    p.add_argument("--mars-dem", type=Path, default=None, help="High-res Mars DEM (e.g. CTX/HiRISE)")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--size-km", type=float, default=DEFAULT_FINE_SIZE_KM)
    p.add_argument("--res-m", type=float, default=DEFAULT_FINE_RES_M)
    p.add_argument("--preset", type=str, default="mobility_and_traction")
    p.add_argument("--top-k", type=int, default=30)
    p.add_argument("--fine-weight", type=float, default=DEFAULT_FINE_WEIGHT)
    p.add_argument("--all-targets", action="store_true", help="Refine clusters as well as curated targets")
    args = p.parse_args(argv)
    run_refinement(
        universe_path=args.universe,
        earth_dem_path=args.earth_dem,
        moon_dem_path=args.moon_dem,
        mars_dem_path=args.mars_dem,
        out_dir=args.out_dir,
        size_km=args.size_km,
        res_m=args.res_m,
        preset=args.preset,
        top_k=args.top_k,
        fine_weight=args.fine_weight,
        curated_only=not args.all_targets,
    )


if __name__ == "__main__":
    main()
