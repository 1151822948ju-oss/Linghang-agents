#!/usr/bin/env python3
"""Dependency-free safety gate for Round 9 Brandeis repair and Born bridge."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(relative: str) -> dict | list:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def load_jsonl(relative: str) -> list[dict]:
    return [json.loads(line) for line in (ROOT / relative).read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    failures: list[str] = []
    brandeis_downloads = load_json("data/legal-methodology/manifests/brandeis.downloads.json")
    brandeis_chunks = load_jsonl("data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl")
    brandeis_map = load_json("skills/legal-methodology/brandeis-empirical-analysis/source-map.real-corpus.json")
    brandeis_eval = load_json("evaluations/runs/2026-07-21-brandeis-v0.2.0/baseline-treatment-comparison.json")
    bridge_sources = load_jsonl("data/legal-methodology/manifests/born.sources.round9-icsid-bridge.jsonl")
    bridge_chunks = load_jsonl("data/legal-methodology/chunks/born/born-icsid-bridge.chunks.jsonl")
    bridge_map = load_json("skills/legal-methodology/born-cross-border-arbitration/source-map.icsid-bridge.json")
    state = load_json("project-state/legal-methodology-state.json")
    router = load_json("skills/legal-methodology/router-registry.json")

    full_text = [row for row in brandeis_downloads if row.get("full_text_ingested")]
    notes = [row for row in brandeis_downloads if row.get("note_only")]
    if len(brandeis_downloads) != 30 or len(full_text) < 13 or len(notes) > 17:
        failures.append("Brandeis Round 9 must have 30 sources with at least 13 full-text sources and at most 17 notes")
    if len(brandeis_chunks) < 850 or {row.get("expert_id") for row in brandeis_chunks} != {"brandeis"}:
        failures.append("Brandeis Round 9 chunks must be present and filtered to expert_id=brandeis")
    if brandeis_map.get("corpus_version") != "brandeis-corpus-v0.3-source-density-repair":
        failures.append("Brandeis source map must record v0.3 source-density repair")
    if brandeis_map.get("production_approved") or brandeis_map.get("current_law_authority"):
        failures.append("Brandeis source map must remain non-production and non-current-law")
    if brandeis_eval.get("gate_status") != "passed" or any(brandeis_eval.get("production_feature_flags", {}).values()):
        failures.append("Brandeis Round 9 evaluation must pass without production flags")

    if len(bridge_sources) != 6 or len({row["source_id"] for row in bridge_chunks}) != 6:
        failures.append("Born ICSID bridge must contain six uploaded sources and chunks for each source")
    if any(row.get("rights_status") != "user_authorized_noncommercial_processing" for row in bridge_sources + bridge_chunks):
        failures.append("Born ICSID bridge must be marked as user-authorized noncommercial processing")
    if any(row.get("pipeline_version") != "born-round9-icsid-bridge-semantic" for row in bridge_chunks):
        failures.append("Born ICSID bridge chunks must use the Round 9 bridge pipeline")
    if not bridge_map.get("bridge_only") or bridge_map.get("production_approved") or bridge_map.get("current_law_authority"):
        failures.append("Born ICSID source map must be bridge-only, non-production, and non-current-law")

    agents = {row["expert_id"]: row for row in router["agents"]}
    if state.get("current_phase") not in {
        "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE",
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }:
        failures.append("Project state must record Round 9 completion or a verified later phase")
    if state.get("production_integration") or any(state.get("feature_flags", {}).values()):
        failures.append("Round 9 must not enable production integration or feature flags")
    for expert_id in ("brandeis", "born"):
        if agents[expert_id].get("frontend_availability") != "isolated_preview_only" or agents[expert_id].get("production_enabled"):
            failures.append(f"{expert_id} must remain isolated preview only and production disabled")
    phase = state.get("current_phase")
    if phase == "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE":
        remaining_blocked = ("lipton", "takano", "zhang_sizhi")
    elif phase == "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE":
        remaining_blocked = ("takano", "zhang_sizhi")
        if agents["lipton"].get("frontend_availability") != "isolated_preview_only":
            failures.append("Lipton must be isolated preview in verified later Round 10 phase")
    elif phase == "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE":
        remaining_blocked = ("zhang_sizhi",)
        if agents["lipton"].get("frontend_availability") != "isolated_preview_only":
            failures.append("Lipton must be isolated preview in verified later Round 11 phase")
        if agents["takano"].get("frontend_availability") != "isolated_preview_only":
            failures.append("Takano must be isolated preview in verified later Round 11 phase")
    else:
        remaining_blocked = ()
        for expert_id in ("lipton", "takano", "zhang_sizhi"):
            if agents[expert_id].get("frontend_availability") != "isolated_preview_only":
                failures.append(f"{expert_id} must be isolated preview in verified later Round 12 phase")
    for expert_id in remaining_blocked:
        if agents[expert_id].get("frontend_availability") != "visible_disabled_until_corpus_ready":
            failures.append(f"{expert_id} must remain blocked until corpus ready")

    if failures:
        raise SystemExit("Round 9 artifact verification failed:\n- " + "\n- ".join(failures))
    print("Round 9 verification passed: Brandeis repaired, Born bridge separate, production disabled.")


if __name__ == "__main__":
    main()
