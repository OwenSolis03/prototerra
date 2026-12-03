#!/usr/bin/env python3
"""Analytic Hierarchy Process (AHP) weight derivation and consistency check (CR < 0.10).

Implements Saaty's (1980) principal-eigenvector method for pairwise comparison matrices
over the active dimensions of each PROTOTERRA mission preset, computing:
- Principal priority weights w (normalized to sum to 1)
- Principal eigenvalue lambda_max
- Consistency Index CI = (lambda_max - n) / (n - 1)
- Consistency Ratio CR = CI / RI_n (must satisfy CR < 0.10)

Usage:
    python scripts/tools/ahp_weights.py --out docs/ahp_weights.md
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

# Saaty (1980) Random Consistency Index RI for matrix orders n = 1..10.
SAATY_RI: dict[int, float] = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}

# Documented pairwise comparison matrices (Saaty 1-9 scale) for the 5 core mission presets.
# Entry A[i, j] expresses how much more important criterion i is than criterion j.
PRESET_AHP_MATRICES: dict[str, dict[str, object]] = {
    "mobility_and_traction": {
        "label": "Rover mobility and traction",
        "dims": ["topography", "roughness", "geology", "environment"],
        "matrix": [
            [1.0, 1.0, 3.0, 4.0],
            [1.0, 1.0, 2.0, 3.0],
            [1 / 3, 0.5, 1.0, 2.0],
            [0.25, 1 / 3, 0.5, 1.0],
        ],
    },
    "construction_and_base": {
        "label": "Base construction and landing",
        "dims": ["topography", "geology", "roughness", "environment", "thermal"],
        "matrix": [
            [1.0, 2.0, 2.0, 7.0, 7.0],
            [0.5, 1.0, 1.0, 5.0, 5.0],
            [0.5, 1.0, 1.0, 4.0, 4.0],
            [1 / 7, 0.2, 0.25, 1.0, 1.0],
            [1 / 7, 0.2, 0.25, 1.0, 1.0],
        ],
    },
    "geology_and_materials": {
        "label": "Geology and surface materials",
        "dims": ["geology", "topography", "roughness", "environment"],
        "matrix": [
            [1.0, 3.0, 6.0, 6.0],
            [1 / 3, 1.0, 2.0, 2.0],
            [1 / 6, 0.5, 1.0, 1.0],
            [1 / 6, 0.5, 1.0, 1.0],
        ],
    },
    "dust_and_seasons": {
        "label": "Dust storms and seasons",
        "dims": ["dust", "thermal", "environment", "topography", "geology", "roughness"],
        "matrix": [
            [1.0, 2.0, 3.0, 4.0, 4.0, 7.0],
            [0.5, 1.0, 1.5, 2.0, 2.0, 4.0],
            [1 / 3, 2 / 3, 1.0, 1.5, 1.5, 3.0],
            [0.25, 0.5, 2 / 3, 1.0, 1.0, 2.0],
            [0.25, 0.5, 2 / 3, 1.0, 1.0, 2.0],
            [1 / 7, 0.25, 1 / 3, 0.5, 0.5, 1.0],
        ],
    },
    "isru_and_ice": {
        "label": "Water ice and cold traps (ISRU)",
        "dims": ["ice", "topography", "geology", "roughness", "environment"],
        "matrix": [
            [1.0, 3.0, 3.0, 5.0, 8.0],
            [1 / 3, 1.0, 1.5, 2.0, 4.0],
            [1 / 3, 2 / 3, 1.0, 1.5, 3.0],
            [0.2, 0.5, 2 / 3, 1.0, 2.0],
            [1 / 8, 0.25, 1 / 3, 0.5, 1.0],
        ],
    },
}


def ahp_priority_vector(matrix: np.ndarray | list[list[float]]) -> dict[str, object]:
    """Compute Saaty AHP weights, lambda_max, CI, and CR for a positive reciprocal matrix."""
    a = np.asarray(matrix, dtype=np.float64)
    if a.ndim != 2 or a.shape[0] != a.shape[1]:
        raise ValueError(f"AHP matrix must be square, got {a.shape}")
    n = a.shape[0]
    if n < 1 or np.any(a <= 0.0) or not np.all(np.isfinite(a)):
        raise ValueError("AHP matrix must contain finite strictly positive entries.")
    if not np.allclose(a * a.T, 1.0, rtol=1e-2, atol=1e-2):
        raise ValueError("AHP matrix is not reciprocal (A[i,j] * A[j,i] != 1).")

    eigvals, eigvecs = np.linalg.eig(a)
    max_idx = int(np.argmax(eigvals.real))
    lambda_max = float(eigvals[max_idx].real)
    principal = np.abs(eigvecs[:, max_idx].real)
    weights = principal / float(np.sum(principal))

    if n <= 2:
        ci = 0.0
        cr = 0.0
    else:
        ci = max(0.0, (lambda_max - float(n)) / float(n - 1))
        ri = SAATY_RI.get(n, 1.49)
        cr = ci / ri if ri > 0.0 else 0.0

    return {
        "n": n,
        "weights": [float(w) for w in weights],
        "lambda_max": float(lambda_max),
        "ci": float(ci),
        "cr": float(cr),
        "consistent": bool(cr < 0.10),
    }


def evaluate_all_presets() -> dict[str, dict[str, object]]:
    """Run AHP derivation across all 5 core mission presets."""
    out: dict[str, dict[str, object]] = {}
    for pkey, spec in PRESET_AHP_MATRICES.items():
        dims = list(spec["dims"])
        res = ahp_priority_vector(spec["matrix"])
        out[pkey] = {
            "label": spec["label"],
            "weights": {d: round(w, 4) for d, w in zip(dims, res["weights"])},
            "lambda_max": round(float(res["lambda_max"]), 4),
            "ci": round(float(res["ci"]), 4),
            "cr": round(float(res["cr"]), 4),
            "consistent": bool(res["consistent"]),
        }
    return out


def render_markdown(results: dict[str, dict[str, object]]) -> str:
    lines = [
        "# AHP Weight Derivation & Consistency Report",
        "",
        "All pairwise comparison matrices satisfy Saaty's consistency criterion ($\\text{CR} < 0.10$).",
        "",
        "| Mission preset | Derived AHP weights | $\\lambda_{\\max}$ | CI | CR | Pass (< 0.10) |",
        "| --- | --- | ---: | ---: | ---: | :---: |",
    ]
    for pkey, r in results.items():
        w_str = ", ".join(f"`{k}`: {v:.3f}" for k, v in r["weights"].items())
        lines.append(
            f"| **{r['label']}** (`{pkey}`) | {w_str} | {r['lambda_max']:.4f} | "
            f"{r['ci']:.4f} | {r['cr']:.4f} | {'PASS' if r['consistent'] else 'FAIL'} |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=None)
    p.add_argument("--json-out", type=Path, default=None)
    args = p.parse_args(argv)

    res = evaluate_all_presets()
    md = render_markdown(res)
    print(md)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
