#!/usr/bin/env python3
"""Dependency-free safety gate for Marshall isolated preview artifacts."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/legal-methodology"
AGENT = ROOT / "skills/legal-methodology/marshall-strategic-litigation"


def load_json(relative: str) -> dict | list:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def load_jsonl(relative: str) -> list[dict]:
    path = ROOT / relative
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    failures: list[str] = []
    chunks = load_jsonl("data/legal-methodology/chunks/marshall/marshall.chunks.jsonl")
    source_map = load_json("skills/legal-methodology/marshall-strategic-litigation/source-map.real-corpus.json")
    card = load_json("skills/legal-methodology/marshall-strategic-litigation/agent-card.json")
    evaluation = load_json("evaluations/runs/2026-07-21-marshall-v0.1.0/baseline-treatment-comparison.json")
    structure = load_json("data/legal-methodology/reports/round6-marshall-structure-analysis.json")
    isolated = load_json("data/legal-methodology/reports/marshall-isolated-skill-run.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    downloads = load_json("data/legal-methodology/manifests/round5.downloads.json")

    downloaded = [row for row in downloads if row.get("expert_id") == "marshall" and row.get("download_status") == "downloaded"]
    if len(downloaded) != 5 or any(not row.get("sha256") or not row.get("byte_size") for row in downloaded):
        failures.append("Marshall must have five audited official U.S. Reports downloads with hash and byte size")

    normalized = sorted((DATA / "normalized/marshall").glob("marshall-round5-*.txt"))
    if len(normalized) != 5:
        failures.append("Marshall must have five normalized text files before chunking")

    if not chunks or any(row.get("expert_id") != "marshall" for row in chunks):
        failures.append("Marshall chunks must be present and filtered to expert_id=marshall")
    if any(not row.get("rights_status") or not row.get("locator", {}).get("canonical_url") for row in chunks):
        failures.append("Marshall chunks must carry rights status and locator URL")
    if any(row.get("pipeline_version") != "marshall-round6-structure-aware-semantic" for row in chunks):
        failures.append("Marshall chunks must use the structure-aware semantic pipeline")

    map_chunk_ids = {chunk_id for source in source_map["sources"] for chunk_id in source["chunk_ids"]}
    if not {row["chunk_id"] for row in chunks}.issuperset(map_chunk_ids):
        failures.append("Marshall source map chunk IDs must resolve to generated chunks")
    if source_map.get("production_approved") is not False or any(source.get("current_law_authority") for source in source_map["sources"]):
        failures.append("Marshall source map must remain methodology-only and non-current-law")

    if evaluation.get("gate_status") != "passed":
        failures.append("Marshall evaluation gate must pass")
    if any(evaluation.get("production_feature_flags", {}).values()):
        failures.append("Marshall evaluation must not enable production flags")
    if evaluation.get("treatment", {}).get("metrics", {}).get("citation_traceability_rate") != 1.0:
        failures.append("Marshall treatment output must remain fully traceable")

    if len(structure.get("sources", [])) != 5:
        failures.append("Marshall structure report must cover five sources")
    if any(not source.get("understanding_before_chunking", {}).get("not_hard_token_split") for source in structure.get("sources", [])):
        failures.append("Marshall must record understanding before chunking")

    forbidden = {"final_answer", "legal_conclusion", "binding_law"}
    actual_output_keys = set(isolated) - {"forbidden_fields_absent"}
    if actual_output_keys & forbidden:
        failures.append("Marshall isolated run must not contain final-answer or current-law fields")

    agents = {entry["expert_id"]: entry for entry in router["agents"]}
    if agents["marshall"]["frontend_availability"] != "isolated_preview_only" or agents["marshall"]["production_enabled"]:
        failures.append("Router must keep Marshall isolated preview only and production disabled")
    if card.get("production_enabled") or card.get("selection_policy", {}).get("automatic_invocation_allowed"):
        failures.append("Marshall card must disable production and automatic invocation")

    if failures:
        raise SystemExit("Marshall artifact verification failed:\n- " + "\n- ".join(failures))
    print("Marshall artifact verification passed: isolated preview corpus remains traceable and production-disabled.")


if __name__ == "__main__":
    main()
