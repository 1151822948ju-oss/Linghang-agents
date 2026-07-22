#!/usr/bin/env python3
"""Dependency-free verifier for Round 13 unified isolated-preview contract v2."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_ID = "isolated_preview_agent_contract_v2"
AGENTS = {
    "brandeis": ("brandeis-empirical-analysis", "data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl"),
    "marshall": ("marshall-strategic-litigation", "data/legal-methodology/chunks/marshall/marshall.chunks.jsonl"),
    "born": ("born-cross-border-arbitration", "data/legal-methodology/chunks/born/born.chunks.jsonl"),
    "lipton": ("lipton-corporate-governance", "data/legal-methodology/chunks/lipton/lipton.chunks.jsonl"),
    "takano": ("takano-criminal-evidence", "data/legal-methodology/chunks/takano/takano.chunks.jsonl"),
    "zhang_sizhi": ("zhang-sizhi-rights-procedure", "data/legal-methodology/chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl"),
}
BRIDGE_ARTIFACTS = {
    "born_icsid_bridge": (
        "skills/legal-methodology/born-cross-border-arbitration/source-map.icsid-bridge.json",
        "data/legal-methodology/chunks/born/born-icsid-bridge.chunks.jsonl",
    )
}
REQUIRED_CHUNK_FIELDS = [
    "source_id",
    "chunk_id",
    "expert_id",
    "source_family",
    "rights_status",
    "structure_axis",
    "section_title",
    "locator",
    "normalized_sha256",
    "raw_sha256",
    "current_law_authority",
]


def load_json(path: str | Path) -> dict | list:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path: str | Path) -> list[dict]:
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    failures: list[str] = []
    state = load_json("project-state/legal-methodology-state.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    report = load_json("data/legal-methodology/reports/round13-unified-agent-contract-v2-report.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    if state.get("current_phase") not in {
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }:
        failures.append("Project state must record Round 13 completion or a verified later phase")
    if state.get("isolated_preview_agent_contract") != CONTRACT_ID:
        failures.append("Project state must name the V2 contract")
    if state.get("production_integration") or any(state.get("feature_flags", {}).values()):
        failures.append("Round 13 must not enable production integration or feature flags")
    if router.get("unified_contract_v2", {}).get("contract_id") != CONTRACT_ID:
        failures.append("Router must record unified contract V2")
    if report.get("gate_status") != "passed" or report.get("agent_count") != 6:
        failures.append("Round 13 report must pass for all six agents")

    for expert_id, (slug, chunk_path) in AGENTS.items():
        entry = agents[expert_id]
        if entry.get("unified_contract_v2") != CONTRACT_ID:
            failures.append(f"{expert_id} router entry missing V2 contract")
        if entry.get("production_enabled") or entry.get("route_action") != "execute_isolated_only_after_explicit_selection":
            failures.append(f"{expert_id} router entry must remain explicit-selection-only and production disabled")
        card = load_json(f"skills/legal-methodology/{slug}/agent-card.json")
        source_map = load_json(f"skills/legal-methodology/{slug}/source-map.real-corpus.json")
        if card.get("unified_contract_v2", {}).get("contract_id") != CONTRACT_ID:
            failures.append(f"{expert_id} agent card missing V2 contract")
        if source_map.get("isolated_preview_contract_v2", {}).get("contract_id") != CONTRACT_ID:
            failures.append(f"{expert_id} source map missing V2 contract")
        chunks = load_jsonl(chunk_path)
        if not chunks:
            failures.append(f"{expert_id} has no chunks")
        for row in chunks:
            missing = [field for field in REQUIRED_CHUNK_FIELDS if field not in row]
            if missing:
                failures.append(f"{expert_id}:{row.get('chunk_id')} missing {missing}")
            if row.get("contract_v2") != CONTRACT_ID:
                failures.append(f"{expert_id}:{row.get('chunk_id')} missing contract_v2")
            if row.get("current_law_authority") is not False:
                failures.append(f"{expert_id}:{row.get('chunk_id')} current_law_authority must be false")
            if not row.get("rights_status") or not row.get("source_family") or not row.get("structure_axis"):
                failures.append(f"{expert_id}:{row.get('chunk_id')} missing source/routing metadata")
            if not row.get("normalized_sha256"):
                failures.append(f"{expert_id}:{row.get('chunk_id')} missing normalized_sha256")
        isolated_run_name = "zhang-sizhi-isolated-skill-run.json" if expert_id == "zhang_sizhi" else f"{expert_id}-isolated-skill-run.json"
        isolated_path = ROOT / f"data/legal-methodology/reports/{isolated_run_name}"
        if isolated_path.exists():
            isolated = json.loads(isolated_path.read_text(encoding="utf-8"))
            for forbidden in ("final_answer", "legal_conclusion", "binding_law"):
                if forbidden in isolated:
                    failures.append(f"{expert_id} isolated run contains forbidden field {forbidden}")

    bridge_report = {row.get("bridge_id"): row for row in report.get("bridge_artifacts", [])}
    for bridge_id, (source_map_path, chunk_path) in BRIDGE_ARTIFACTS.items():
        source_map = load_json(source_map_path)
        chunks = load_jsonl(chunk_path)
        bridge = bridge_report.get(bridge_id)
        if not bridge or not bridge.get("bridge_only"):
            failures.append(f"{bridge_id} must be reported as bridge-only")
        if source_map.get("isolated_preview_contract_v2", {}).get("contract_id") != CONTRACT_ID:
            failures.append(f"{bridge_id} source map missing V2 contract")
        if source_map.get("chunk_schema_v2", {}).get("status") != "satisfied":
            failures.append(f"{bridge_id} source map chunk schema V2 must be satisfied")
        for row in chunks:
            missing = [field for field in REQUIRED_CHUNK_FIELDS if field not in row]
            if missing:
                failures.append(f"{bridge_id}:{row.get('chunk_id')} missing {missing}")
            if row.get("contract_v2") != CONTRACT_ID:
                failures.append(f"{bridge_id}:{row.get('chunk_id')} missing contract_v2")
            if row.get("bridge_only") is not True:
                failures.append(f"{bridge_id}:{row.get('chunk_id')} must remain bridge_only")
            if row.get("current_law_authority") is not False:
                failures.append(f"{bridge_id}:{row.get('chunk_id')} current_law_authority must be false")

    if failures:
        raise SystemExit("Round 13 V2 verification failed:\n- " + "\n- ".join(failures[:60]))
    print("Round 13 verification passed: all six agents satisfy contract V2 and production remains disabled.")


if __name__ == "__main__":
    main()
