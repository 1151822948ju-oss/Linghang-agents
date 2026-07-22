#!/usr/bin/env python3
"""Dependency-free safety gate for Round 10 Lipton corpus."""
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
    sources = load_jsonl("data/legal-methodology/manifests/lipton.sources.round10.jsonl")
    downloads = load_json("data/legal-methodology/manifests/lipton.downloads.round10.json")
    chunks = load_jsonl("data/legal-methodology/chunks/lipton/lipton.chunks.jsonl")
    source_map = load_json("skills/legal-methodology/lipton-corporate-governance/source-map.real-corpus.json")
    isolated = load_json("data/legal-methodology/reports/lipton-isolated-skill-run.json")
    evaluation = load_json("evaluations/runs/2026-07-22-lipton-v0.1.0/baseline-treatment-comparison.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    state = load_json("project-state/legal-methodology-state.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    if len(sources) != 15:
        failures.append("Lipton Round 10 must register 15 sources")
    if sum(1 for row in downloads if row.get("ingested")) < 13:
        failures.append("Lipton Round 10 must ingest at least 13 true full-text sources")
    if any(row.get("source_id") in {"lipton-round10-001", "lipton-round10-002"} and row.get("ingested") for row in downloads):
        failures.append("eCFR access-control cache must not be ingested as source text")
    if len(chunks) < 600 or len({row["source_id"] for row in chunks}) < 13:
        failures.append("Lipton chunks must cover at least 13 full-text sources and 600 chunks")
    if any(row.get("expert_id") != "lipton" for row in chunks):
        failures.append("All Lipton chunks must use expert_id=lipton")
    if any(row.get("current_law_authority") for row in chunks):
        failures.append("Lipton methodology chunks must not be marked current law authority")
    if source_map.get("corpus_version") != "lipton-corpus-v0.1-official-governance":
        failures.append("Lipton source map must record Round 10 corpus version")
    if source_map.get("production_approved") or source_map.get("current_law_authority"):
        failures.append("Lipton source map must remain non-production and non-current-law")
    if isolated.get("status") != "isolated_runnable" or isolated.get("production_enabled"):
        failures.append("Lipton isolated run must be isolated_runnable with production disabled")
    if evaluation.get("gate_status") != "passed":
        failures.append("Lipton evaluation gate must pass")
    if state.get("current_phase") not in {
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }:
        failures.append("Project state must record Round 10 completion or a verified later phase")
    if state.get("production_integration") or any(state.get("feature_flags", {}).values()):
        failures.append("Round 10 must not enable production integration or feature flags")
    if agents["lipton"].get("frontend_availability") != "isolated_preview_only" or not agents["lipton"].get("retrieval_available"):
        failures.append("Router must promote Lipton to isolated_preview_only retrieval")
    if agents["lipton"].get("production_enabled") or agents["lipton"].get("route_action") != "execute_isolated_only_after_explicit_selection":
        failures.append("Lipton router entry must remain explicit-selection-only and production disabled")
    if state.get("current_phase") == "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE":
        if agents["takano"].get("frontend_availability") != "visible_disabled_until_corpus_ready":
            failures.append("takano must remain blocked in Round 10")
        if agents["takano"].get("retrieval_available") or agents["takano"].get("production_enabled"):
            failures.append("takano must not have retrieval or production enabled in Round 10")
    else:
        if agents["takano"].get("frontend_availability") != "isolated_preview_only":
            failures.append("takano must be isolated preview in verified later Round 11 phase")
        if agents["takano"].get("production_enabled"):
            failures.append("takano must remain production disabled")
    if state.get("current_phase") in {
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
    }:
        if agents["zhang_sizhi"].get("frontend_availability") != "visible_disabled_until_corpus_ready":
            failures.append("zhang_sizhi must remain blocked before Round 12")
        if agents["zhang_sizhi"].get("retrieval_available") or agents["zhang_sizhi"].get("production_enabled"):
            failures.append("zhang_sizhi must not have retrieval or production enabled before Round 12")
    else:
        if agents["zhang_sizhi"].get("frontend_availability") != "isolated_preview_only":
            failures.append("zhang_sizhi must be isolated preview in verified later Round 12 phase")
        if agents["zhang_sizhi"].get("production_enabled"):
            failures.append("zhang_sizhi must remain production disabled")

    if failures:
        raise SystemExit("Round 10 artifact verification failed:\n- " + "\n- ".join(failures))
    print("Round 10 verification passed: Lipton isolated preview built, eCFR bad cache excluded, production disabled.")


if __name__ == "__main__":
    main()
