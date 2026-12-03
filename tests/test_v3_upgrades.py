"""Unit tests for v3 scientific upgrades:
1. Structure-tensor directional anisotropy & multiscale roughness / Hurst scaling (features.py)
2. Robust Mahalanobis distance & non-compensatory geometric MSI (match.py)
3. Stage-2 coarse-to-fine rover refinement (refine.py)
4. Paper validation tools: AHP (CR < 0.10), ablation study, known analog recall
5. EMIT ferric NetCDF sampling (mineral.py)
"""

from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest
import rasterio
from rasterio.transform import from_origin

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "tools"))

from pipeline.features import compute_features
from pipeline.match import MATCH_FEATURES, Normalizer, dimension_scores, msi
from pipeline.mineral import sample_emit_ferric
from pipeline.minerals import Grid
from pipeline.refine import refine_target_candidates
import ablation_study
import ahp_weights
import known_analog_recall


# ------------------------------------------------------------------ Pillar 1
def test_anisotropy_distinguishes_cone_from_linear_ridge() -> None:
    res_m = 500.0
    n = 64
    coords = (np.arange(n, dtype=np.float64) - (n - 1) / 2.0) * res_m
    xx, yy = np.meshgrid(coords, coords)

    # Isotropic circular cone -> anisotropy near 0
    cone = np.maximum(0.0, 2000.0 * (1.0 - np.hypot(xx, yy) / 14000.0)).astype(np.float32)
    f_cone = compute_features(cone, res_m=res_m)
    assert float(f_cone["slope_anisotropy"]) < 0.05

    # Linear parallel ridge / dunes -> anisotropy near 1
    ridge = (500.0 * np.sin(xx / 3000.0)).astype(np.float32)
    f_ridge = compute_features(ridge, res_m=res_m)
    assert float(f_ridge["slope_anisotropy"]) > 0.99


def test_multiscale_tri_and_hurst_exponent() -> None:
    res_m = 500.0
    n = 64
    x = np.arange(n, dtype=np.float64) * res_m
    # Inclined plane: TRI scales linearly with cell size -> Hurst ~ 1.0
    plane = (x[None, :] * math.tan(math.radians(8.0))).repeat(n, axis=0).astype(np.float32)
    f_plane = compute_features(plane, res_m=res_m)
    assert float(f_plane["tri_2km_m"]) > float(f_plane["tri_median_m"])
    assert float(f_plane["tri_8km_m"]) > float(f_plane["tri_2km_m"])
    assert float(f_plane["hurst_exponent"]) == pytest.approx(1.0, abs=0.05)

    # Uncorrelated white noise: block averaging shrinks amplitude -> Hurst < 0
    rng = np.random.default_rng(7)
    noise = rng.normal(0.0, 100.0, size=(n, n)).astype(np.float32)
    f_noise = compute_features(noise, res_m=res_m)
    assert float(f_noise["hurst_exponent"]) < 0.0


# ------------------------------------------------------------------ Pillar 2
def test_geometric_msi_penalizes_zero_dimension() -> None:
    scores = {"topography": 0.98, "roughness": 0.95, "environment": 1.0, "geology": 0.0}
    weights = {"topography": 0.40, "roughness": 0.35, "environment": 0.10, "geology": 0.15}

    arith = float(msi(scores, weights, aggregation="arithmetic"))
    geom = float(msi(scores, weights, aggregation="geometric"))
    assert arith > 0.80
    assert geom < 0.40  # Non-compensatory: geology=0 drags geometric MSI sharply down

    # Balanced site with 0.80 everywhere beats the geology=0 site under geometric MSI
    balanced = {"topography": 0.80, "roughness": 0.80, "environment": 0.80, "geology": 0.80}
    assert float(msi(balanced, weights, aggregation="geometric")) > geom


def test_mahalanobis_reduces_to_euclidean_and_decorrelates() -> None:
    rng = np.random.default_rng(42)
    n = 120
    slope = rng.normal(5.0, 2.0, n)
    earth = pd.DataFrame(
        {
            "median_slope_deg": slope,
            "p90_slope_deg": 2.0 * slope + rng.normal(0.0, 0.1, n),  # strongly collinear
            "relief_m": np.maximum(10.0, 100.0 * slope + rng.normal(0.0, 20.0, n)),
            "hypsometric_integral": rng.uniform(0.2, 0.8, n),
            "slope_anisotropy": rng.uniform(0.0, 1.0, n),
            "detrended_mad_m": np.maximum(5.0, 20.0 * slope + rng.normal(0.0, 5.0, n)),
            "tri_median_m": np.maximum(5.0, 15.0 * slope + rng.normal(0.0, 4.0, n)),
            "hurst_exponent": rng.uniform(0.2, 0.9, n),
        }
    )
    norm = Normalizer.fit_earth(earth)
    assert norm.inv_cov_topo is not None and norm.inv_cov_topo.shape == (5, 5)
    assert norm.inv_cov_rough is not None and norm.inv_cov_rough.shape == (3, 3)

    z_e = norm.transform(earth)
    # Identical target still scores 1.0 under Mahalanobis
    sc = dimension_scores(
        z_e,
        z_e[0],
        ndvi=np.zeros(n),
        zt_e=np.full(n, np.nan),
        zt_t=None,
        inv_cov_topo=norm.inv_cov_topo,
        inv_cov_rough=norm.inv_cov_rough,
    )
    assert float(sc["topography"][0]) == pytest.approx(1.0)
    assert float(sc["roughness"][0]) == pytest.approx(1.0)
    assert np.all((sc["topography"] > 0.0) & (sc["topography"] <= 1.0))


# ------------------------------------------------------------------ Pillar 3
def _write_synthetic_dem(path: Path, slope_deg: float, lat0: float, lon0: float, crs: str = "EPSG:4326", m_per_deg: float = 111320.0) -> None:
    res_deg = 0.0005
    h, w = 200, 200
    transform = from_origin(lon0 - w * res_deg / 2, lat0 + h * res_deg / 2, res_deg, res_deg)
    px_m = res_deg * m_per_deg
    xs = np.arange(w, dtype=np.float32) * px_m
    data = (xs[None, :] * math.tan(math.radians(slope_deg))).repeat(h, axis=0).astype(np.float32)
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        height=h,
        width=w,
        count=1,
        dtype="float32",
        crs=crs,
        transform=transform,
    ) as dst:
        dst.write(data, 1)


def test_coarse_to_fine_refinement_reorders_candidates(tmp_path: Path) -> None:
    t_dem = tmp_path / "mars_hi.tif"
    e_dem = tmp_path / "earth_hi.tif"
    mars_crs = "+proj=longlat +R=3396190.0 +no_defs"
    mars_m_per_deg = math.pi * 3396190.0 / 180.0
    _write_synthetic_dem(t_dem, slope_deg=10.0, lat0=0.0, lon0=0.0, crs=mars_crs, m_per_deg=mars_m_per_deg)

    # Build Earth DEM with two separated zones: candidate A (flat 1°) at lon=0, candidate B (10°) at lon=0.2
    res_deg = 0.0005
    h, w = 200, 600
    transform = from_origin(-0.05, 0.05, res_deg, res_deg)
    data = np.zeros((h, w), dtype=np.float32)
    xs = np.arange(w, dtype=np.float32) * 55.0
    data[:, :300] = xs[:300][None, :] * math.tan(math.radians(1.0))
    data[:, 300:] = (xs[300:] - xs[300])[None, :] * math.tan(math.radians(10.0))
    with rasterio.open(
        e_dem, "w", driver="GTiff", height=h, width=w, count=1, dtype="float32", crs="EPSG:4326", transform=transform
    ) as dst:
        dst.write(data, 1)

    target_meta = {"id": "mars-t", "body": "Mars", "lat": 0.0, "lon": 0.0}
    # Stage-1 had A slightly ahead of B, but at fine scale B matches 10° while A is 1°
    cands = [
        {"id": "cand-A", "lat": 0.0, "lon": 0.02, "country": "X", "msi_by_preset": {"mobility_and_traction": 0.85}},
        {"id": "cand-B", "lat": 0.0, "lon": 0.18, "country": "Y", "msi_by_preset": {"mobility_and_traction": 0.82}},
    ]
    with rasterio.open(t_dem) as t_src, rasterio.open(e_dem) as e_src:
        refined = refine_target_candidates(
            target_meta, cands, t_src, e_src, size_km=2.0, res_m=50.0, fine_weight=0.7
        )
    assert refined[0]["id"] == "cand-B"
    assert refined[0]["rank_delta"] == 1
    assert refined[0]["fine_status"] == "ok"


# ------------------------------------------------------------------ Pillar 4
def test_ahp_all_presets_are_consistent() -> None:
    res = ahp_weights.evaluate_all_presets()
    assert len(res) == 5
    for pkey, r in res.items():
        assert r["consistent"] is True, f"{pkey} failed CR < 0.10 (CR={r['cr']})"
        assert float(r["cr"]) < 0.10
        assert sum(r["weights"].values()) == pytest.approx(1.0, abs=1e-3)


def test_ablation_and_recall_tools() -> None:
    u_base = {
        "metadata": {"slurm_job_id": "100"},
        "mission_presets": {"mobility_and_traction": {"label": "Mob", "weights": {"topography": 1.0}}},
        "targets": [
            {
                "id": "mars-gale",
                "type": "CURATED",
                "body": "Mars",
                "name": "Gale",
                "features": {"mean_slope_deg": 5.8, "p90_slope_deg": 14.8},
                "analogs": [
                    {"id": "a1", "country": "Chile", "classification": "KNOWN_ANALOG", "known_region": "atacama", "msi_by_preset": {"mobility_and_traction": 0.90}},
                    {"id": "a2", "country": "China", "classification": "NEW_CANDIDATE", "known_region": None, "msi_by_preset": {"mobility_and_traction": 0.80}},
                ],
            }
        ],
    }
    u_var = {
        "metadata": {"slurm_job_id": "200"},
        "mission_presets": u_base["mission_presets"],
        "targets": [
            {
                "id": "mars-gale",
                "type": "CURATED",
                "body": "Mars",
                "name": "Gale",
                "features": {"mean_slope_deg": 5.1, "median_slope_deg": 2.7, "p90_slope_deg": 14.8},
                "analogs": [
                    {"id": "a2", "country": "China", "classification": "NEW_CANDIDATE", "known_region": None, "msi_by_preset": {"mobility_and_traction": 0.92}},
                    {"id": "a1", "country": "Chile", "classification": "KNOWN_ANALOG", "known_region": "atacama", "msi_by_preset": {"mobility_and_traction": 0.85}},
                ],
            }
        ],
    }
    ab = ablation_study.run_ablation(u_base, u_var)
    assert ab["summary"]["top1_changed_count"] == 1
    assert ab["summary"]["mean_overlap_at_10"] == pytest.approx(1.0)

    rec = known_analog_recall.evaluate_recall(u_var, known_ids=["atacama", "iceland"])
    assert rec["regions_recovered"] == 1
    assert rec["per_preset"]["mobility_and_traction"]["mrr"] == pytest.approx(0.5)


# ------------------------------------------------------------------ Pillar 5
def test_sample_emit_ferric_uses_hematite_plus_goethite(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    hem_grid = Grid(np.full((2, 2), 0.12, dtype=np.float64), west=-180.0, east=180.0, north=52.0, south=-52.0)
    goe_grid = Grid(np.full((2, 2), 0.08, dtype=np.float64), west=-180.0, east=180.0, north=52.0, south=-52.0)
    monkeypatch.setattr("pipeline.mineral.load_emit_grids", lambda *a, **kw: {"hematite": hem_grid, "goethite": goe_grid})

    lats = np.array([10.0, 75.0])  # 75°N is outside EMIT [-52, 52]
    lons = np.array([20.0, 20.0])
    h, g, f = sample_emit_ferric(tmp_path / "dummy.nc", lats, lons)
    assert h[0] == pytest.approx(0.12)
    assert g[0] == pytest.approx(0.08)
    assert f[0] == pytest.approx(0.20)
    assert np.isnan(f[1])
