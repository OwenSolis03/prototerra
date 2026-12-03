#!/usr/bin/env python3
"""How much does the ranking depend on the preset weights?

For every mission case and every target that case ranks, the exported analogs are re-ranked with perturbed
weights and compared with the ranking under the published weights. Same MSI rule as the pipeline and the app:
dimensions the target does not have are ignored, and a dimension the target has but the Earth patch lacks
counts as the policy's ``earth_missing_score``.

Two tests:

* ``near``: each non-zero weight is multiplied by exp(sigma * N(0, 1)) with sigma 0.4 (about plus or minus 50%).
  Zero weights stay zero. Answers: "is the result stable if the numbers are a bit different?"
* ``random``: weights drawn uniformly from the simplex over the dimensions that apply to the target (Dirichlet(1)).
  Answers: "how much does the choice of weights matter at all?" This is the upper bound of the sensitivity.

Limit: only the analogs that the export keeps (30 per case, union over cases) are re-ranked, not the whole Earth,
so the numbers describe ranking inside that pool.

    python tools/weight_sensitivity.py app/public/data/analogs_universe.json --out docs/weight_sensitivity.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

DIMS = ["topography", "roughness", "environment", "thermal", "geology", "dust", "ice"]


def msi_matrix(analogs: list[dict], dims: list[str], earth_missing: float) -> np.ndarray:
    """(n_analogs, n_dims) sub-scores, with Earth-missing dimensions already set to ``earth_missing``."""
    out = np.zeros((len(analogs), len(dims)))
    for i, a in enumerate(analogs):
        for j, d in enumerate(dims):
            s = a["sub_scores"].get(d)
            out[i, j] = earth_missing if s is None else s
    return out


def ranks(values: np.ndarray) -> np.ndarray:
    order = np.argsort(-values, kind="mergesort")
    r = np.empty(len(values))
    r[order] = np.arange(len(values))
    return r


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra, rb = ranks(a), ranks(b)
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def top_overlap(base: np.ndarray, other: np.ndarray, k: int) -> float:
    k = min(k, len(base))
    return len(set(np.argsort(-base, kind="mergesort")[:k]) & set(np.argsort(-other, kind="mergesort")[:k])) / k


def run(universe: dict, draws: int, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    earth_missing = universe["metadata"].get("scoring_policy", {}).get("earth_missing_score", 0.0)
    rows = []
    for pkey, preset in universe["mission_presets"].items():
        base_w = {d: float(preset["weights"].get(d, 0.0)) for d in DIMS}
        acc = {"near": {"t5": [], "t10": [], "rho": [], "top1_in_top3": []}, "random": {"t5": [], "t10": [], "rho": [], "top1_in_top3": []}}
        n_targets = 0
        for t in universe["targets"]:
            status = t.get("preset_status", {}).get(pkey, {}).get("status")
            if status != "ok":
                continue
            dims = [d for d in t["available_dims"] if d in DIMS]
            analogs = [a for a in t["analogs"] if a["msi_by_preset"].get(pkey) is not None]
            if len(analogs) < 10:
                continue
            n_targets += 1
            S = msi_matrix(analogs, dims, earth_missing)
            w0 = np.array([base_w[d] for d in dims])
            if w0.sum() <= 0:
                continue
            base = S @ (w0 / w0.sum())
            base_order = np.argsort(-base)
            base_top5 = set(base_order[:5].tolist())
            base_top10 = set(base_order[:10].tolist())
            best = int(base_order[0])
            n_pts = len(base)
            r_base = np.empty(n_pts, dtype=np.float64)
            r_base[base_order] = np.arange(n_pts, dtype=np.float64)
            r_base_c = r_base - r_base.mean()
            r_base_norm = float(np.linalg.norm(r_base_c))
            r_other = np.empty(n_pts, dtype=np.float64)
            ranks_seq = np.arange(n_pts, dtype=np.float64)
            ranks_mean = 0.5 * (n_pts - 1)

            for _ in range(draws):
                nz = w0 > 0
                w_near = np.where(nz, w0 * np.exp(0.4 * rng.standard_normal(len(dims))), 0.0)
                w_rand = rng.dirichlet(np.ones(len(dims)))
                for name, w in (("near", w_near), ("random", w_rand)):
                    other = S @ (w / w.sum())
                    ord_o = np.argsort(-other)
                    a_ = acc[name]
                    a_["t5"].append(len(base_top5.intersection(ord_o[:5].tolist())) / 5.0)
                    a_["t10"].append(len(base_top10.intersection(ord_o[:10].tolist())) / 10.0)
                    a_["top1_in_top3"].append(float(best in ord_o[:3]))
                    r_other[ord_o] = ranks_seq
                    ro_c = r_other - ranks_mean
                    denom = r_base_norm * float(np.linalg.norm(ro_c))
                    a_["rho"].append(float(np.dot(r_base_c, ro_c) / denom) if denom > 0 else float("nan"))
        if n_targets:
            print(f"[sensitivity] preset={pkey} targets={n_targets} done", flush=True)
            rows.append({
                "preset": pkey, "label": preset["label"], "targets": n_targets, "weights": base_w,
                **{f"{n}_{m}": float(np.nanmean(v)) for n, d in acc.items() for m, v in d.items()},
            })
    return rows


def markdown(rows: list[dict], draws: int, seed: int) -> str:
    lines = [
        "# Weight sensitivity of the mission cases", "",
        f"Generated by `tools/weight_sensitivity.py` ({draws} draws per target, seed {seed}). Each cell is the mean over the targets the case ranks and over the draws.", "",
        "| Mission case | Targets | `near`: top-5 kept | `near`: top-10 kept | `near`: rank correlation | `random`: top-10 kept | `random`: rank correlation |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['label']} | {r['targets']} | {r['near_t5'] * 100:.0f}% | {r['near_t10'] * 100:.0f}% | {r['near_rho']:.2f} | "
            f"{r['random_t10'] * 100:.0f}% | {r['random_rho']:.2f} |"
        )
    lines += [
        "", "`near`: each non-zero weight multiplied by exp(0.4 z), about plus or minus 50%, zero weights stay zero.",
        "`random`: any weights over the dimensions that apply to the target (uniform on the simplex).",
        "Top-k kept: share of the best k analogs under the published weights that are still among the best k.",
        "Rank correlation: Spearman between the two rankings of the target's exported analogs.", "",
    ]
    return "\n".join(lines)


def run_full_earth(
    t3_dir: Path,
    t4_dir: Path,
    t5_dir: Path,
    t12_dir: Path,
    t13_dir: Path,
    t14_dir: Path,
    draws: int,
    seed: int,
    curated_only: bool = True,
) -> list[dict]:
    """Run weight sensitivity over the FULL Earth patch table (~40,244 bare patches), not just the exported pool."""
    import pandas as pd
    from pipeline.match import (
        EARTH_MISSING_SCORE,
        PRESETS,
        Normalizer,
        available_dims,
        build_earth_arrays,
        load_layers,
        preset_status,
        score_target,
        target_vec_from_row,
        thermal_ranks,
    )

    earth = pd.read_parquet(t5_dir / "features_earth.parquet")
    targets = pd.read_parquet(t4_dir / "targets.parquet")
    mars_t3 = pd.read_parquet(t3_dir / "features_mars.parquet", columns=["themis_delta"])
    earth, targets = load_layers(earth, targets, t12_dir, t13_dir, t14_dir)
    if "status" in targets.columns:
        targets = targets[targets["status"] == "ok"].reset_index(drop=True)
    if curated_only and "type" in targets.columns:
        targets = targets[targets["type"] == "CURATED"].reset_index(drop=True)

    norm = Normalizer.fit_earth(earth)
    z_e = norm.transform(earth)
    z_t_all = norm.transform(targets)
    zt_e, zt_t_all = thermal_ranks(earth, mars_t3, targets)
    ea = build_earth_arrays(earth, z_e, zt_e)

    rng = np.random.default_rng(seed)
    rows = []
    for pkey, preset in PRESETS.items():
        if pkey not in ("mobility_and_traction", "construction_and_base", "geology_and_materials", "dust_and_seasons", "isru_and_ice"):
            continue
        base_w = {d: float(preset["weights"].get(d, 0.0)) for d in DIMS}
        acc = {"near": {"t5": [], "t10": [], "rho": [], "top1_in_top3": []}, "random": {"t5": [], "t10": [], "rho": [], "top1_in_top3": []}}
        n_targets = 0
        for t_idx, t_row in targets.iterrows():
            tv = target_vec_from_row(t_row, z_t_all[t_idx], float(zt_t_all[t_idx]))
            tdims = available_dims(tv)
            status, _, _ = preset_status(preset["weights"], tv.body, preset.get("applies_to"), tdims)
            if status != "ok":
                continue
            dims = [d for d in DIMS if d in tdims]
            scores = score_target(ea, tv, inv_cov_topo=norm.inv_cov_topo, inv_cov_rough=norm.inv_cov_rough)
            S = np.column_stack([np.where(np.isfinite(scores[d]), scores[d], EARTH_MISSING_SCORE) for d in dims])
            w0 = np.array([base_w[d] for d in dims])
            if w0.sum() <= 0:
                continue
            n_targets += 1
            base = S @ (w0 / w0.sum())
            base_order = np.argsort(-base)
            base_top5 = set(base_order[:5].tolist())
            base_top10 = set(base_order[:10].tolist())
            best = int(base_order[0])
            n_pts = len(base)
            r_base = np.empty(n_pts, dtype=np.float64)
            r_base[base_order] = np.arange(n_pts, dtype=np.float64)
            r_base_c = r_base - r_base.mean()
            r_base_norm = float(np.linalg.norm(r_base_c))
            r_other = np.empty(n_pts, dtype=np.float64)
            ranks_seq = np.arange(n_pts, dtype=np.float64)
            ranks_mean = 0.5 * (n_pts - 1)

            for _ in range(draws):
                nz = w0 > 0
                w_near = np.where(nz, w0 * np.exp(0.4 * rng.standard_normal(len(dims))), 0.0)
                w_rand = rng.dirichlet(np.ones(len(dims)))
                for name, w in (("near", w_near), ("random", w_rand)):
                    other = S @ (w / w.sum())
                    ord_o = np.argsort(-other)
                    a_ = acc[name]
                    a_["t5"].append(len(base_top5.intersection(ord_o[:5].tolist())) / 5.0)
                    a_["t10"].append(len(base_top10.intersection(ord_o[:10].tolist())) / 10.0)
                    a_["top1_in_top3"].append(float(best in ord_o[:3]))
                    r_other[ord_o] = ranks_seq
                    ro_c = r_other - ranks_mean
                    denom = r_base_norm * float(np.linalg.norm(ro_c))
                    a_["rho"].append(float(np.dot(r_base_c, ro_c) / denom) if denom > 0 else float("nan"))
        if n_targets:
            print(f"[sensitivity] preset={pkey} targets={n_targets} done", flush=True)
            rows.append({
                "preset": pkey, "label": preset["label"], "targets": n_targets, "weights": base_w,
                **{f"{n}_{m}": float(np.nanmean(v)) for n, d in acc.items() for m, v in d.items()},
            })
    return rows


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("universe", type=Path, nargs="?", default=None)
    p.add_argument("--full-earth", action="store_true", help="Run over all Earth patches instead of exported pool")
    p.add_argument("--t3-dir", type=Path, default=None)
    p.add_argument("--t4-dir", type=Path, default=None)
    p.add_argument("--t5-dir", type=Path, default=None)
    p.add_argument("--t12-dir", type=Path, default=None)
    p.add_argument("--t13-dir", type=Path, default=None)
    p.add_argument("--t14-dir", type=Path, default=None)
    p.add_argument("--draws", type=int, default=300)
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    if args.full_earth:
        rows = run_full_earth(args.t3_dir, args.t4_dir, args.t5_dir, args.t12_dir, args.t13_dir, args.t14_dir, args.draws, args.seed)
    else:
        if args.universe is None:
            p.error("Provide universe JSON path or --full-earth with --t3-dir..--t14-dir.")
        universe = json.loads(args.universe.read_text(encoding="utf-8"))
        rows = run(universe, args.draws, args.seed)
    text = markdown(rows, args.draws, args.seed)
    print(text)
    if args.out:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
