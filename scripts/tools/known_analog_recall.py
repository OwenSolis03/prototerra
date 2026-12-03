#!/usr/bin/env python3
"""Unforced recall of classic published planetary analog regions (data/known_analogs.json).

Evaluates how often PROTOTERRA independently recovers the classic terrestrial analog stations
(Atacama, McMurdo Dry Valleys, Iceland, Hawaii, Devon Island, Svalbard, Utah MDRS, etc.)
in Top-1 / Top-5 / Top-10 / Top-30 across targets without ever forcing them into the ranking.

Usage:
    python scripts/tools/known_analog_recall.py app/public/data/analogs_universe.json \
        --known data/known_analogs.json --out docs/known_analog_recall.md
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

DEFAULT_KNOWN_JSON: Path = Path(__file__).resolve().parents[2] / "data" / "known_analogs.json"


def load_known_region_ids(path: Path = DEFAULT_KNOWN_JSON) -> list[str]:
    if not path.exists():
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    regions = payload.get("regions", payload if isinstance(payload, list) else [])
    return [str(r["id"]) for r in regions if isinstance(r, dict) and r.get("id")]


def evaluate_recall(
    universe: dict,
    known_ids: list[str] | None = None,
    presets: list[str] | None = None,
) -> dict[str, object]:
    """Compute Recall@K, MRR, and per-region recovery across all targets and presets."""
    preset_keys = presets or list(universe.get("mission_presets", {}).keys())
    known_set = set(known_ids or [])
    targets = universe.get("targets", [])

    region_stats: dict[str, dict[str, object]] = {
        rid: {"region": rid, "appearances": 0, "best_rank": None, "best_msi": None, "targets_hit": set()}
        for rid in sorted(known_set)
    }

    per_preset: dict[str, dict[str, object]] = {}
    for pkey in preset_keys:
        hit_at = {1: 0, 5: 0, 10: 0, 30: 0}
        rrs: list[float] = []
        n_ranked = 0
        for t in targets:
            analogs = sorted(
                [a for a in t.get("analogs", []) if a.get("msi_by_preset", {}).get(pkey) is not None],
                key=lambda x: (-float(x["msi_by_preset"][pkey]), str(x["id"])),
            )
            if not analogs:
                continue
            n_ranked += 1
            first_known_rank: int | None = None
            for rank_i, a in enumerate(analogs, start=1):
                kr = a.get("known_region")
                is_known = a.get("classification") == "KNOWN_ANALOG" or (kr is not None and str(kr) != "")
                if not is_known:
                    continue
                if first_known_rank is None:
                    first_known_rank = rank_i
                rid = str(kr or "unknown_known")
                if rid not in region_stats:
                    region_stats[rid] = {
                        "region": rid,
                        "appearances": 0,
                        "best_rank": None,
                        "best_msi": None,
                        "targets_hit": set(),
                    }
                st = region_stats[rid]
                st["appearances"] = int(st["appearances"]) + 1
                st["targets_hit"].add(str(t["id"]))
                if st["best_rank"] is None or rank_i < int(st["best_rank"]):
                    st["best_rank"] = rank_i
                score = float(a["msi_by_preset"][pkey])
                if st["best_msi"] is None or score > float(st["best_msi"]):
                    st["best_msi"] = round(score, 4)

            if first_known_rank is not None:
                rrs.append(1.0 / float(first_known_rank))
                for k in hit_at:
                    if first_known_rank <= k:
                        hit_at[k] += 1
            else:
                rrs.append(0.0)

        per_preset[pkey] = {
            "targets_ranked": n_ranked,
            "hit_at_1": round(hit_at[1] / n_ranked, 4) if n_ranked else 0.0,
            "hit_at_5": round(hit_at[5] / n_ranked, 4) if n_ranked else 0.0,
            "hit_at_10": round(hit_at[10] / n_ranked, 4) if n_ranked else 0.0,
            "hit_at_30": round(hit_at[30] / n_ranked, 4) if n_ranked else 0.0,
            "mrr": round(float(np.mean(rrs)), 4) if rrs else 0.0,
        }

    regions_out = []
    for rid in sorted(region_stats):
        st = region_stats[rid]
        regions_out.append(
            {
                "region": rid,
                "appearances": int(st["appearances"]),
                "unique_targets_hit": len(st["targets_hit"]),
                "best_rank": st["best_rank"],
                "best_msi": st["best_msi"],
            }
        )
    recovered = sum(1 for r in regions_out if r["appearances"] > 0)
    return {
        "total_known_regions": len(regions_out),
        "regions_recovered": recovered,
        "region_recall": round(recovered / max(1, len(regions_out)), 4),
        "per_preset": per_preset,
        "regions": regions_out,
    }


def render_markdown(rep: dict[str, object]) -> str:
    lines = [
        "# Unforced Recall of Published Planetary Analog Regions",
        "",
        f"- **Regions recovered anywhere in exported Top-30 lists:** `{rep['regions_recovered']} / {rep['total_known_regions']}` (`{rep['region_recall'] * 100:.1f}%`)",
        "",
        "## Hit Rate & MRR by Mission Preset",
        "",
        "| Preset | Targets | Hit@1 | Hit@5 | Hit@10 | Hit@30 | MRR |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for pkey, st in rep["per_preset"].items():
        lines.append(
            f"| `{pkey}` | {st['targets_ranked']} | {st['hit_at_1']*100:.1f}% | "
            f"{st['hit_at_5']*100:.1f}% | {st['hit_at_10']*100:.1f}% | "
            f"{st['hit_at_30']*100:.1f}% | {st['mrr']:.3f} |"
        )
    lines += [
        "",
        "## Recovery by Classic Analog Region",
        "",
        "| Region | Appearances | Unique targets hit | Best rank | Best MSI |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for r in rep["regions"]:
        br = r["best_rank"] if r["best_rank"] is not None else "-"
        bm = f"{r['best_msi']:.3f}" if r["best_msi"] is not None else "-"
        lines.append(
            f"| `{r['region']}` | {r['appearances']} | {r['unique_targets_hit']} | {br} | {bm} |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("universe", type=Path)
    p.add_argument("--known", type=Path, default=DEFAULT_KNOWN_JSON)
    p.add_argument("--out", type=Path, default=None)
    p.add_argument("--json-out", type=Path, default=None)
    args = p.parse_args(argv)

    universe = json.loads(args.universe.read_text(encoding="utf-8"))
    known_ids = load_known_region_ids(args.known)
    rep = evaluate_recall(universe, known_ids=known_ids)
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
