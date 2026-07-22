#!/usr/bin/env python3
"""Dependency-free safety gate for Round 12 Zhang Sizhi corpus."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(path: str) -> dict | list:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path: str) -> list[dict]:
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    failures: list[str] = []
    sources = load_jsonl("data/legal-methodology/manifests/zhang_sizhi.sources.round12.jsonl")
    downloads = load_json("data/legal-methodology/manifests/zhang_sizhi.downloads.round12.json")
    chunks = load_jsonl("data/legal-methodology/chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl")
    round12_chunks = [row for row in chunks if row["source_id"].startswith("zhang-sizhi-round12-")]
    source_map = load_json("skills/legal-methodology/zhang-sizhi-rights-procedure/source-map.real-corpus.json")
    isolated = load_json("data/legal-methodology/reports/zhang-sizhi-isolated-skill-run.json")
    evaluation = load_json("evaluations/runs/2026-07-22-zhang-sizhi-v0.1.0/baseline-treatment-comparison.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    state = load_json("project-state/legal-methodology-state.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    if len(sources) != 8:
        failures.append("Zhang Sizhi Round 12 must register 8 sources")
    if sum(1 for row in downloads if row.get("ingested")) < 6:
        failures.append("Zhang Sizhi Round 12 must ingest at least 6 true full-text sources")
    if any(row.get("source_id") in {"zhang-sizhi-round12-007", "zhang-sizhi-round12-008"} and row.get("ingested") for row in downloads):
        failures.append("Metadata-only Zhang sources must not be ingested as full text")
    if len(chunks) < 200 or len({row["source_id"] for row in chunks}) < 6:
        failures.append("Zhang Sizhi chunks must cover at least 6 full-text sources and 200 chunks")
    if max(row.get("token_count", 0) for row in round12_chunks) > 500:
        failures.append("Zhang Sizhi chunks must split oversized Chinese source text")
    if any(row.get("expert_id") != "zhang_sizhi" for row in chunks):
        failures.append("All Zhang Sizhi chunks must use expert_id=zhang_sizhi")
    if any(row.get("current_law_authority") for row in chunks):
        failures.append("Zhang Sizhi methodology chunks must not be marked current law authority")
    if source_map.get("corpus_version") != "zhang_sizhi-corpus-v0.1-rights-procedure":
        failures.append("Zhang source map must record Round 12 corpus version")
    if source_map.get("production_approved") or source_map.get("current_law_authority"):
        failures.append("Zhang source map must remain non-production and non-current-law")
    if isolated.get("status") != "isolated_runnable" or isolated.get("production_enabled"):
        failures.append("Zhang isolated run must be isolated_runnable with production disabled")
    if evaluation.get("gate_status") != "passed":
        failures.append("Zhang evaluation gate must pass")
    if evaluation["treatment"]["metrics"].get("citation_traceability_rate") != 1.0:
        failures.append("Zhang treatment retrieval must retain full citation traceability")
    if state.get("current_phase") not in {
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }:
        failures.append("Project state must record Round 12 completion or a verified later phase")
    if state.get("production_integration") or any(state.get("feature_flags", {}).values()):
        failures.append("Round 12 must not enable production integration or feature flags")
    if agents["zhang_sizhi"].get("frontend_availability") != "isolated_preview_only" or not agents["zhang_sizhi"].get("retrieval_available"):
        failures.append("Router must promote Zhang Sizhi to isolated_preview_only retrieval")
    if agents["zhang_sizhi"].get("production_enabled") or agents["zhang_sizhi"].get("route_action") != "execute_isolated_only_after_explicit_selection":
        failures.append("Zhang router entry must remain explicit-selection-only and production disabled")
    isolated_agents = {
        expert_id
        for expert_id, entry in agents.items()
        if entry.get("frontend_availability") == "isolated_preview_only"
    }
    if isolated_agents != {"brandeis", "marshall", "born", "lipton", "takano", "zhang_sizhi"}:
        failures.append("All six methodology agents must be isolated preview after Round 12")

    if failures:
        raise SystemExit("Round 12 artifact verification failed:\n- " + "\n- ".join(failures))
    print("Round 12 verification passed: Zhang Sizhi isolated preview built, metadata-only sources excluded, production disabled.")


if __name__ == "__main__":
    main()
