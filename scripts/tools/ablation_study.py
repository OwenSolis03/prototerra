#!/usr/bin/env python3
"""Formal ablation study comparing two PROTOTERRA universe exports (e.g., baseline means vs. Huber-MAD/median).

Computes per-target Top-5 / Top-10 Jaccard & overlap, Top-1 match stability, MSI delta,
and slope/roughness shifts across curated mission sites, emitting both Markdown and JSON reports.

Usage:
    python scripts/tools/ablation_study.py --baseline old_universe.json --variant new_universe.json \
        --preset mobility_and_traction --out docs/ablation_report.md
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def _sorted_analogs(target: dict, preset: str) -> list[dict]:
    return sorted(
        [a for a in target.get("analogs", []) if a.get("msi_by_preset", {}).get(preset) is not None],
        key=lambda x: (-float(x["msi_by_preset"][preset]), str(x["id"])),
    )


def _overlap_at_k(a_list: list[dict], b_list: list[dict], k: int) -> float:
    sa = {str(x["id"]) for x in a_list[:k]}
    sb = {str(x["id"]) for x in b_list[:k]}
    denom = min(k, len(sa), len(sb))
    return (len(sa & sb) / float(denom)) if denom > 0 else float("nan")


def _jaccard_at_k(a_list: list[dict], b_list: list[dict], k: int) -> float:
    sa = {str(x["id"]) for x in a_list[:k]}
    sb = {str(x["id"]) for x in b_list[:k]}
    union = sa | sb
    return (len(sa & sb) / float(len(union))) if union else float("nan")


def run_ablation(
    baseline: dict,
    variant: dict,
    preset: str = "mobility_and_traction",
    curated_only: bool = True,
) -> dict[str, object]:
    """Compare baseline and variant universe dicts on one mission preset."""
    base_targets = {
        str(t["id"]): t
        for t in baseline.get("targets", [])
        if (not curated_only) or t.get("type") == "CURATED"
    }
    var_targets = {
        str(t["id"]): t
        for t in variant.get("targets", [])
        if (not curated_only) or t.get("type") == "CURATED"
    }

    rows: list[dict[str, object]] = []
    for tid, bt in base_targets.items():
        vt = var_targets.get(tid)
        if vt is None:
            continue
        ba = _sorted_analogs(bt, preset)
        va = _sorted_analogs(vt, preset)
        if not ba or not va:
            continue
        ov5 = _overlap_at_k(ba, va, 5)
        ov10 = _overlap_at_k(ba, va, 10)
        jac10 = _jaccard_at_k(ba, va, 10)
        top1_same = str(ba[0]["id"]) == str(va[0]["id"])
        bf = bt.get("features", {})
        vf = vt.get("features", {})
        rows.append(
            {
                "target_id": tid,
                "name": bt.get("name"),
                "body": bt.get("body"),
                "base_slope_mean": bf.get("mean_slope_deg"),
                "var_slope_median": vf.get("median_slope_deg", vf.get("mean_slope_deg")),
                "var_slope_p90": vf.get("p90_slope_deg"),
                "base_top1_id": ba[0]["id"],
                "base_top1_country": ba[0].get("country"),
                "base_top1_msi": round(float(ba[0]["msi_by_preset"][preset]), 4),
                "var_top1_id": va[0]["id"],
                "var_top1_country": va[0].get("country"),
                "var_top1_msi": round(float(va[0]["msi_by_preset"][preset]), 4),
                "top1_same": top1_same,
                "overlap_at_5": round(float(ov5), 4),
                "overlap_at_10": round(float(ov10), 4),
                "jaccard_at_10": round(float(jac10), 4),
            }
        )

    summary = {
        "preset": preset,
        "n_targets": len(rows),
        "baseline_job": baseline.get("metadata", {}).get("slurm_job_id"),
        "variant_job": variant.get("metadata", {}).get("slurm_job_id"),
        "mean_overlap_at_5": round(float(np.nanmean([r["overlap_at_5"] for r in rows])), 4) if rows else 0.0,
        "mean_overlap_at_10": round(float(np.nanmean([r["overlap_at_10"] for r in rows])), 4) if rows else 0.0,
        "mean_jaccard_at_10": round(float(np.nanmean([r["jaccard_at_10"] for r in rows])), 4) if rows else 0.0,
        "top1_changed_count": sum(1 for r in rows if not r["top1_same"]),
    }
    return {"summary": summary, "targets": rows}


def render_markdown(report: dict[str, object]) -> str:
    s = report["summary"]
    lines = [
        f"# Ablation Study ({s['preset']})",
        "",
        f"- **Baseline job:** `{s['baseline_job']}` -> **Variant job:** `{s['variant_job']}`",
        f"- **Targets compared:** `{s['n_targets']}`",
        f"- **Mean Top-5 overlap:** `{s['mean_overlap_at_5'] * 100:.1f}%` | **Mean Top-10 overlap:** `{s['mean_overlap_at_10'] * 100:.1f}%` | **Mean Jaccard@10:** `{s['mean_jaccard_at_10']:.3f}`",
        f"- **Top-1 changed:** `{s['top1_changed_count']} / {s['n_targets']}`",
        "",
        "| Target | Body | Base mean slope | Var P50 slope | Var P90 slope | Overlap@10 | Base #1 | Var #1 |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for r in report["targets"]:
        lines.append(
            f"| `{r['target_id']}` | {r['body']} | {r['base_slope_mean']}° | {r['var_slope_median']}° | "
            f"{r['var_slope_p90']}° | {r['overlap_at_10'] * 100:.0f}% | "
            f"{r['base_top1_country']} ({r['base_top1_msi']:.3f}) | "
            f"{r['var_top1_country']} ({r['var_top1_msi']:.3f}) |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", type=Path, required=True)
    p.add_argument("--variant", type=Path, required=True)
    p.add_argument("--preset", type=str, default="mobility_and_traction")
    p.add_argument("--all-targets", action="store_true")
    p.add_argument("--out", type=Path, default=None, help="Output Markdown path")
    p.add_argument("--json-out", type=Path, default=None, help="Optional JSON output path")
    args = p.parse_args(argv)

    base = json.loads(args.baseline.read_text(encoding="utf-8"))
    var = json.loads(args.variant.read_text(encoding="utf-8"))
    rep = run_ablation(base, var, preset=args.preset, curated_only=not args.all_targets)
    md = render_markdown(rep)
    print(md)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(rep, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
