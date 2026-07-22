#!/usr/bin/env python3
"""Dependency-free safety gate for Round 11 Takano corpus."""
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
    sources = load_jsonl("data/legal-methodology/manifests/takano.sources.round11.jsonl")
    downloads = load_json("data/legal-methodology/manifests/takano.downloads.round11.json")
    chunks = load_jsonl("data/legal-methodology/chunks/takano/takano.chunks.jsonl")
    round11_chunks = [row for row in chunks if row["source_id"].startswith("takano-round11-")]
    source_map = load_json("skills/legal-methodology/takano-criminal-evidence/source-map.real-corpus.json")
    isolated = load_json("data/legal-methodology/reports/takano-isolated-skill-run.json")
    evaluation = load_json("evaluations/runs/2026-07-22-takano-v0.1.0/baseline-treatment-comparison.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    state = load_json("project-state/legal-methodology-state.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    if len(sources) != 8:
        failures.append("Takano Round 11 must register 8 sources")
    if sum(1 for row in downloads if row.get("ingested")) < 7:
        failures.append("Takano Round 11 must ingest at least 7 true full-text sources")
    if any(row.get("source_id") == "takano-round11-008" and row.get("ingested") for row in downloads):
        failures.append("CiNii bibliographic metadata must not be ingested as full text")
    if len(chunks) < 400 or len({row["source_id"] for row in chunks}) < 7:
        failures.append("Takano chunks must cover at least 7 full-text sources and 400 chunks")
    if max(row.get("token_count", 0) for row in round11_chunks) > 500:
        failures.append("Takano chunks must split oversized official-rule text")
    if any(row.get("expert_id") != "takano" for row in chunks):
        failures.append("All Takano chunks must use expert_id=takano")
    if any(row.get("current_law_authority") for row in chunks):
        failures.append("Takano methodology chunks must not be marked current law authority")
    if source_map.get("corpus_version") != "takano-corpus-v0.1-criminal-evidence-trial-technique":
        failures.append("Takano source map must record Round 11 corpus version")
    if source_map.get("production_approved") or source_map.get("current_law_authority"):
        failures.append("Takano source map must remain non-production and non-current-law")
    if isolated.get("status") != "isolated_runnable" or isolated.get("production_enabled"):
        failures.append("Takano isolated run must be isolated_runnable with production disabled")
    if evaluation.get("gate_status") != "passed":
        failures.append("Takano evaluation gate must pass")
    if state.get("current_phase") not in {
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }:
        failures.append("Project state must record Round 11 completion or a verified later phase")
    if state.get("production_integration") or any(state.get("feature_flags", {}).values()):
        failures.append("Round 11 must not enable production integration or feature flags")
    if agents["takano"].get("frontend_availability") != "isolated_preview_only" or not agents["takano"].get("retrieval_available"):
        failures.append("Router must promote Takano to isolated_preview_only retrieval")
    if agents["takano"].get("production_enabled") or agents["takano"].get("route_action") != "execute_isolated_only_after_explicit_selection":
        failures.append("Takano router entry must remain explicit-selection-only and production disabled")
    if state.get("current_phase") == "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE":
        if agents["zhang_sizhi"].get("frontend_availability") != "visible_disabled_until_corpus_ready":
            failures.append("Zhang Sizhi must remain blocked in Round 11")
        if agents["zhang_sizhi"].get("retrieval_available") or agents["zhang_sizhi"].get("production_enabled"):
            failures.append("Zhang Sizhi must not have retrieval or production enabled in Round 11")
    else:
        if agents["zhang_sizhi"].get("frontend_availability") != "isolated_preview_only":
            failures.append("Zhang Sizhi must be isolated preview in verified later Round 12 phase")
        if agents["zhang_sizhi"].get("production_enabled"):
            failures.append("Zhang Sizhi must remain production disabled")

    if failures:
        raise SystemExit("Round 11 artifact verification failed:\n- " + "\n- ".join(failures))
    print("Round 11 verification passed: Takano isolated preview built, metadata-only source excluded, production disabled.")


if __name__ == "__main__":
    main()
