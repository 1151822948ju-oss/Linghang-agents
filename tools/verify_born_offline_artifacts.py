#!/usr/bin/env python3
"""Dependency-free safety gate for Born isolated preview artifacts."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/legal-methodology"


def load_json(relative: str) -> dict | list:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def load_jsonl(relative: str) -> list[dict]:
    path = ROOT / relative
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    failures: list[str] = []
    chunks = load_jsonl("data/legal-methodology/chunks/born/born.chunks.jsonl")
    source_map = load_json("skills/legal-methodology/born-cross-border-arbitration/source-map.real-corpus.json")
    card = load_json("skills/legal-methodology/born-cross-border-arbitration/agent-card.json")
    evaluation = load_json("evaluations/runs/2026-07-22-born-v0.1.0/baseline-treatment-comparison.json")
    structure = load_json("data/legal-methodology/reports/round8-born-structure-analysis.json")
    isolated = load_json("data/legal-methodology/reports/born-isolated-skill-run.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    downloads = load_json("data/legal-methodology/manifests/round7.downloads.json")
    support = load_jsonl("data/legal-methodology/manifests/born.sources.round8.jsonl")
    rights = load_jsonl("data/legal-methodology/manifests/born.rights-review.round8.jsonl")

    downloaded = [row for row in downloads if row.get("expert_id") == "born" and row.get("download_status") == "downloaded"]
    if len(downloaded) != 3 or any(not row.get("sha256") or not row.get("byte_size") for row in downloaded):
        failures.append("Born must use the three audited Round 7 UNCITRAL downloads with hash and byte size")

    if len(support) < 6 or len(rights) < 6:
        failures.append("Born must have at least six Round 8 support sources and rights-review rows")
    if any(row.get("production_approved") for row in support + rights):
        failures.append("Born support sources and rights rows must not approve production use")

    normalized = sorted((DATA / "normalized/born").glob("born-round7-*.txt"))
    if len(normalized) != 3:
        failures.append("Born must have exactly three normalized UNCITRAL texts before chunking")
    if any(path.stat().st_size < 20000 for path in normalized):
        failures.append("Born normalized texts must be full normalized mirrors, not short summaries")

    if not chunks or any(row.get("expert_id") != "born" for row in chunks):
        failures.append("Born chunks must be present and filtered to expert_id=born")
    if {row.get("source_id") for row in chunks} != {"born-round7-001", "born-round7-002", "born-round7-003"}:
        failures.append("Born chunks must come only from the three Round 7 downloaded UNCITRAL PDFs")
    if any(not row.get("rights_status") or not row.get("locator", {}).get("canonical_url") for row in chunks):
        failures.append("Born chunks must carry rights status and locator URL")
    if any(row.get("pipeline_version") != "born-round8-uncitral-axis-aware-semantic" for row in chunks):
        failures.append("Born chunks must use the Round 8 axis-aware semantic pipeline")

    required_axes = {
        "arbitration agreement",
        "tribunal constitution",
        "procedure",
        "evidence / hearings",
        "interim measures",
        "award",
        "recognition / enforcement",
        "procedural discretion",
    }
    for source in structure.get("sources", []):
        if not source.get("understanding_before_chunking", {}).get("not_hard_token_split"):
            failures.append("Born must record structure understanding before chunking")
        axes = {row["axis"] for row in source.get("detected_axes", []) if row.get("paragraph_count", 0) > 0}
        missing = required_axes - axes
        if missing:
            failures.append(f"{source.get('source_id')} missing detected axes: {sorted(missing)}")

    map_chunk_ids = {chunk_id for source in source_map["sources"] for chunk_id in source["chunk_ids"]}
    generated_chunk_ids = {row["chunk_id"] for row in chunks}
    if not generated_chunk_ids.issuperset(map_chunk_ids):
        failures.append("Born source map chunk IDs must resolve to generated chunks")
    if source_map.get("production_approved") is not False or any(source.get("current_law_authority") for source in source_map["sources"]):
        failures.append("Born source map must remain methodology-only and non-current-law")

    if evaluation.get("gate_status") != "passed":
        failures.append("Born evaluation gate must pass")
    if any(evaluation.get("production_feature_flags", {}).values()):
        failures.append("Born evaluation must not enable production flags")
    if evaluation.get("treatment", {}).get("metrics", {}).get("citation_traceability_rate") != 1.0:
        failures.append("Born treatment output must remain fully traceable")

    forbidden = {"final_answer", "legal_conclusion", "binding_law"}
    actual_output_keys = set(isolated) - {"forbidden_fields_absent"}
    if actual_output_keys & forbidden:
        failures.append("Born isolated run must not contain final-answer or current-law fields")

    agents = {entry["expert_id"]: entry for entry in router["agents"]}
    if agents["born"]["frontend_availability"] != "isolated_preview_only" or agents["born"]["production_enabled"]:
        failures.append("Router must keep Born isolated preview only and production disabled")
    if card.get("production_enabled") or card.get("selection_policy", {}).get("automatic_invocation_allowed"):
        failures.append("Born card must disable production and automatic invocation")

    if failures:
        raise SystemExit("Born artifact verification failed:\n- " + "\n- ".join(failures))
    print("Born artifact verification passed: UNCITRAL corpus remains traceable and production-disabled.")


if __name__ == "__main__":
    main()
