#!/usr/bin/env python3
"""Dependency-free structural gate for the Brandeis offline artifacts."""
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PENDING = "human_review_pending"


def load_json(relative: str) -> dict:
    with (ROOT / relative).open(encoding="utf-8") as handle:
        return json.load(handle)


def main() -> None:
    failures: list[str] = []
    manifest = ROOT / "data/legal-methodology/manifests/brandeis.approved.sources.jsonl"
    sources = [json.loads(line) for line in manifest.read_text(encoding="utf-8").splitlines() if line]
    if len(sources) < 3 or any(item["review_status"] != "approved" for item in sources):
        failures.append("approved-corpus manifest must contain at least three approved sources")
    if any(item["methodology_status"] != PENDING for item in sources):
        failures.append("manifest methodology statuses must remain human_review_pending")

    source_map = load_json("skills/legal-methodology/brandeis-empirical-analysis/source-map.json")
    if any(source["chunk_ids"] for source in source_map["sources"]):
        failures.append("unreviewed source map must not expose approved rule chunks")
    if any(source["current_law_authority"] for source in source_map["sources"]):
        failures.append("methodology source must not be current-law authority")

    suite = load_json("skills/legal-methodology/brandeis-empirical-analysis/evaluations/offline-evaluation-set.json")
    categories = {case["category"] for case in suite["cases"]}
    if categories != set(suite["required_categories"]):
        failures.append("evaluation suite must cover exactly all required risk categories")
    if suite["gate"]["fabricated_sources_max"] != 0 or suite["gate"]["veto_errors_max"] != 0:
        failures.append("release gate must require zero fabricated sources and zero veto errors")

    comparison = load_json("evaluations/runs/2026-07-21-brandeis-v0.1.0/baseline-treatment-comparison.json")
    if comparison["production_feature_flags"] != {"LEGAL_METHODOLOGY_ENABLED": False, "LEGAL_METHODOLOGY_BRANDEIS_ENABLED": False}:
        failures.append("production feature flags must remain disabled")
    if comparison["gate_status"] == "passed":
        failures.append("fixture-only run must never be marked passed")

    if failures:
        raise SystemExit("Artifact verification failed:\n- " + "\n- ".join(failures))
    print("Artifact verification passed: structural safeguards are intact; release gate remains unevaluated.")


if __name__ == "__main__":
    main()
