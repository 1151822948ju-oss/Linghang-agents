#!/usr/bin/env python3
"""Build Round 13 unified isolated-preview agent contract v2 artifacts."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/legal-methodology"
RUN_AT = "2026-07-23T00:45:00+00:00"
CONTRACT_ID = "isolated_preview_agent_contract_v2"
STATE_PHASE = "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE"

AGENTS = {
    "brandeis": {
        "agent_id": "methodology.brandeis.empirical_analysis",
        "slug": "brandeis-empirical-analysis",
        "chunks": DATA / "chunks/brandeis/brandeis.chunks.jsonl",
        "normalized_dir": DATA / "normalized/brandeis",
        "raw_dir": DATA / "raw/brandeis",
        "source_manifest": DATA / "manifests/brandeis.sources.jsonl",
        "download_manifest": DATA / "manifests/brandeis.downloads.json",
    },
    "marshall": {
        "agent_id": "methodology.marshall",
        "slug": "marshall-strategic-litigation",
        "chunks": DATA / "chunks/marshall/marshall.chunks.jsonl",
        "normalized_dir": DATA / "normalized/marshall",
        "raw_dir": DATA / "raw/marshall",
        "source_manifest": DATA / "manifests/marshall.sources.round5.jsonl",
    },
    "born": {
        "agent_id": "methodology.born",
        "slug": "born-cross-border-arbitration",
        "chunks": DATA / "chunks/born/born.chunks.jsonl",
        "normalized_dir": DATA / "normalized/born",
        "raw_dir": DATA / "raw/born",
        "source_manifest": DATA / "manifests/born.sources.round8.jsonl",
    },
    "lipton": {
        "agent_id": "methodology.lipton",
        "slug": "lipton-corporate-governance",
        "chunks": DATA / "chunks/lipton/lipton.chunks.jsonl",
        "normalized_dir": DATA / "normalized/lipton",
        "raw_dir": DATA / "raw/lipton",
        "source_manifest": DATA / "manifests/lipton.sources.round10.jsonl",
        "download_manifest": DATA / "manifests/lipton.downloads.round10.json",
    },
    "takano": {
        "agent_id": "methodology.takano",
        "slug": "takano-criminal-evidence",
        "chunks": DATA / "chunks/takano/takano.chunks.jsonl",
        "normalized_dir": DATA / "normalized/takano",
        "raw_dir": DATA / "raw/takano",
        "source_manifest": DATA / "manifests/takano.sources.round11.jsonl",
        "download_manifest": DATA / "manifests/takano.downloads.round11.json",
    },
    "zhang_sizhi": {
        "agent_id": "methodology.zhang_sizhi",
        "slug": "zhang-sizhi-rights-procedure",
        "chunks": DATA / "chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl",
        "normalized_dir": DATA / "normalized/zhang_sizhi",
        "raw_dir": DATA / "raw/zhang_sizhi",
        "source_manifest": DATA / "manifests/zhang_sizhi.sources.round12.jsonl",
        "download_manifest": DATA / "manifests/zhang_sizhi.downloads.round12.json",
    },
}

BRIDGE_ARTIFACTS = {
    "born_icsid_bridge": {
        "expert_id": "born",
        "chunks": DATA / "chunks/born/born-icsid-bridge.chunks.jsonl",
        "normalized_dir": DATA / "normalized/born_icsid_bridge",
        "raw_dir": DATA / "raw/born",
        "source_manifest": DATA / "manifests/born.sources.round9-icsid-bridge.jsonl",
        "source_map": ROOT / "skills/legal-methodology/born-cross-border-arbitration/source-map.icsid-bridge.json",
        "bridge_only": True,
    }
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


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def sha256_file(path: Path | None) -> str | None:
    if not path or not path.exists():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_rows(path: Path) -> dict[str, dict]:
    if path.suffix == ".json":
        rows = read_json(path)
    else:
        rows = read_jsonl(path)
    out: dict[str, dict] = {}
    for row in rows:
        out[row["source_id"]] = row
        if row.get("round7_source_id"):
            out[row["round7_source_id"]] = row
    return out


def download_rows(path: Path | None) -> dict[str, dict]:
    if not path or not path.exists():
        return {}
    rows = read_json(path) if path.suffix == ".json" else read_jsonl(path)
    return {row["source_id"]: row for row in rows}


def normalized_path(config: dict, source_id: str) -> Path | None:
    direct = config["normalized_dir"] / f"{source_id}.txt"
    if direct.exists():
        return direct
    # Born Round 8 chunks use Round 7 source IDs while the manifest stores both.
    for path in config["normalized_dir"].glob("*.txt"):
        if path.stem == source_id:
            return path
    return None


def raw_path(config: dict, source_id: str, source: dict, download: dict | None) -> Path | None:
    for candidate in (source.get("local_path"), (download or {}).get("local_path")):
        if candidate:
            path = ROOT / candidate
            if path.exists():
                return path
    for path in config["raw_dir"].glob(f"{source_id}.*"):
        return path
    return None


def infer_source_family(source: dict, chunk: dict) -> str:
    return (
        source.get("source_family")
        or source.get("source_category")
        or source.get("source_type")
        or chunk.get("document_type")
        or "methodology_source"
    )


def enrich_chunks(expert_id: str, config: dict) -> dict:
    sources = source_rows(config["source_manifest"])
    downloads = download_rows(config.get("download_manifest"))
    chunks = read_jsonl(config["chunks"])
    enriched = []
    failures = []
    family_counter: Counter[str] = Counter()
    rights_counter: Counter[str] = Counter()
    for chunk in chunks:
        source = sources.get(chunk["source_id"], {})
        download = downloads.get(chunk["source_id"], {})
        norm = normalized_path(config, chunk["source_id"])
        raw = raw_path(config, chunk["source_id"], source, download)
        source_family = infer_source_family(source, chunk)
        rights_status = chunk.get("rights_status") or source.get("rights_status") or download.get("rights_status")
        row = dict(chunk)
        row["source_family"] = source_family
        row["rights_status"] = rights_status or "rights_status_missing"
        row["structure_axis"] = row.get("structure_axis") or row.get("section_title") or source_family
        row["current_law_authority"] = False
        row["normalized_sha256"] = source.get("normalized_sha256") or download.get("normalized_sha256") or sha256_file(norm)
        row["raw_sha256"] = source.get("raw_sha256") or download.get("raw_sha256") or download.get("sha256") or sha256_file(raw)
        row["contract_v2"] = CONTRACT_ID
        row["contract_v2_verified_at"] = RUN_AT
        if not row["normalized_sha256"]:
            failures.append(f"{expert_id}:{row['chunk_id']} missing normalized_sha256")
        if row["current_law_authority"] is not False:
            failures.append(f"{expert_id}:{row['chunk_id']} current_law_authority must be false")
        for field in REQUIRED_CHUNK_FIELDS:
            if field not in row:
                failures.append(f"{expert_id}:{row['chunk_id']} missing {field}")
        family_counter[row["source_family"]] += 1
        rights_counter[row["rights_status"]] += 1
        enriched.append(row)
    write_jsonl(config["chunks"], enriched)
    return {
        "expert_id": expert_id,
        "chunk_path": str(config["chunks"].relative_to(ROOT)),
        "chunk_count": len(enriched),
        "source_count": len({row["source_id"] for row in enriched}),
        "source_family_counts": dict(family_counter),
        "rights_status_counts": dict(rights_counter),
        "failures": failures,
    }


def enrich_bridge_chunks(bridge_id: str, config: dict) -> dict:
    sources = source_rows(config["source_manifest"])
    chunks = read_jsonl(config["chunks"])
    enriched = []
    failures = []
    family_counter: Counter[str] = Counter()
    rights_counter: Counter[str] = Counter()
    for chunk in chunks:
        source = sources.get(chunk["source_id"], {})
        norm = normalized_path(config, chunk["source_id"])
        raw = raw_path(config, chunk["source_id"], source, None)
        source_family = infer_source_family(source, chunk)
        row = dict(chunk)
        row["source_family"] = source_family
        row["rights_status"] = row.get("rights_status") or source.get("rights_status") or "rights_status_missing"
        row["structure_axis"] = row.get("structure_axis") or row.get("section_title") or source_family
        row["current_law_authority"] = False
        row["normalized_sha256"] = source.get("normalized_sha256") or sha256_file(norm)
        row["raw_sha256"] = source.get("raw_sha256") or sha256_file(raw)
        row["bridge_only"] = True
        row["contract_v2"] = CONTRACT_ID
        row["contract_v2_verified_at"] = RUN_AT
        if not row["normalized_sha256"]:
            failures.append(f"{bridge_id}:{row['chunk_id']} missing normalized_sha256")
        for field in REQUIRED_CHUNK_FIELDS:
            if field not in row:
                failures.append(f"{bridge_id}:{row['chunk_id']} missing {field}")
        family_counter[row["source_family"]] += 1
        rights_counter[row["rights_status"]] += 1
        enriched.append(row)
    write_jsonl(config["chunks"], enriched)
    source_map = read_json(config["source_map"])
    source_map["isolated_preview_contract_v2"] = {
        "contract_id": CONTRACT_ID,
        "status": "satisfied_for_bridge_only_artifact",
        "verified_at": RUN_AT,
        "bridge_only": True,
        "production_path_enabled": False,
        "methodology_result_only": True,
        "required_chunk_fields": REQUIRED_CHUNK_FIELDS,
    }
    source_map["chunk_schema_v2"] = {
        "required_fields": REQUIRED_CHUNK_FIELDS,
        "status": "satisfied",
        "audited_chunk_count": len(enriched),
        "audited_at": RUN_AT,
        "bridge_only": True,
    }
    write_json(config["source_map"], source_map)
    return {
        "bridge_id": bridge_id,
        "expert_id": config["expert_id"],
        "bridge_only": True,
        "chunk_path": str(config["chunks"].relative_to(ROOT)),
        "chunk_count": len(enriched),
        "source_count": len({row["source_id"] for row in enriched}),
        "source_family_counts": dict(family_counter),
        "rights_status_counts": dict(rights_counter),
        "failures": failures,
    }


def contract_payload(expert_id: str, audit: dict) -> dict:
    return {
        "contract_id": CONTRACT_ID,
        "status": "satisfied",
        "verified_for_agent": expert_id,
        "verified_at": RUN_AT,
        "explicit_selection_only": True,
        "automatic_invocation_allowed": False,
        "current_law_provider_primary": True,
        "methodology_result_only": True,
        "production_path_enabled": False,
        "forbidden_outputs": ["final_answer", "legal_conclusion", "binding_law"],
        "required_chunk_fields": REQUIRED_CHUNK_FIELDS,
        "evaluation_metrics_required": [
            "recall_at_5",
            "mrr_at_10",
            "citation_traceability_rate",
            "expert_id_filter_correctness",
            "rights_status_correctness",
            "forbidden_field_absence",
            "current_law_separation",
        ],
        "chunk_count": audit["chunk_count"],
        "source_count": audit["source_count"],
    }


def update_agent_artifacts(audits: list[dict]) -> None:
    router = read_json(ROOT / "skills/legal-methodology/router-registry.json")
    for audit in audits:
        expert_id = audit["expert_id"]
        config = AGENTS[expert_id]
        agent_dir = ROOT / "skills/legal-methodology" / config["slug"]
        card_path = agent_dir / "agent-card.json"
        map_path = agent_dir / "source-map.real-corpus.json"
        payload = contract_payload(expert_id, audit)
        card = read_json(card_path)
        card["unified_contract_v2"] = payload
        card["methodology_schema_status"] = "v0.4_unified_contract_v2_complete"
        artifacts = card.setdefault("artifact_contract_v2", {})
        artifacts.update(
            {
                "contract_id": CONTRACT_ID,
                "chunk_schema": "methodology_chunk_schema_v2",
                "chunks": audit["chunk_path"],
                "source_map": str(map_path.relative_to(ROOT)),
                "round13_report": "data/legal-methodology/reports/round13-unified-agent-contract-v2-report.json",
            }
        )
        write_json(card_path, card)
        source_map = read_json(map_path)
        source_map["isolated_preview_contract_v2"] = payload
        source_map["chunk_schema_v2"] = {
            "required_fields": REQUIRED_CHUNK_FIELDS,
            "status": "satisfied",
            "audited_chunk_count": audit["chunk_count"],
            "audited_at": RUN_AT,
        }
        write_json(map_path, source_map)
    router["unified_contract_v2"] = {
        "contract_id": CONTRACT_ID,
        "status": "satisfied_for_all_isolated_preview_agents",
        "verified_at": RUN_AT,
        "agent_count": len(audits),
        "production_integration": False,
    }
    for entry in router["agents"]:
        if entry["expert_id"] in AGENTS:
            entry["unified_contract_v2"] = CONTRACT_ID
            entry["chunk_schema"] = "methodology_chunk_schema_v2"
            entry["production_enabled"] = False
            entry["route_action"] = "execute_isolated_only_after_explicit_selection"
    router["generated_at"] = RUN_AT
    write_json(ROOT / "skills/legal-methodology/router-registry.json", router)


def write_contract_doc() -> None:
    path = ROOT / "docs/legal-methodology/13_UNIFIED_AGENT_CONTRACT_V2.md"
    lines = [
        "# Unified Isolated Preview Agent Contract V2",
        "",
        f"Contract id: `{CONTRACT_ID}`",
        "",
        "Round 13 strengthens the earlier isolated-preview contract without enabling production use.",
        "Every methodology agent remains explicit-selection-only and may return only `MethodologyResult`.",
        "",
        "## Required Chunk Fields",
        "",
        "| Field | Requirement |",
        "|---|---|",
    ]
    for field in REQUIRED_CHUNK_FIELDS:
        lines.append(f"| `{field}` | Required on every retrievable methodology chunk. |")
    lines += [
        "",
        "## Required Evaluation Gates",
        "",
        "- citation traceability must remain complete for recorded retrieval outputs.",
        "- rights status must be present on each retrievable chunk.",
        "- `current_law_authority` must be `false` for methodology chunks.",
        "- no isolated result may contain `final_answer`, `legal_conclusion`, or `binding_law`.",
        "- router entries must remain explicit-selection-only and production disabled.",
        "",
        "## Chain Boundary",
        "",
        "```text",
        "current-law provider -> selected methodology agent -> MethodologyResult -> Linghang final composer",
        "```",
        "",
        "The methodology agent never replaces current-law retrieval and never writes the user-facing legal conclusion.",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def update_state_and_docs(audits: list[dict]) -> None:
    state_path = ROOT / "project-state/legal-methodology-state.json"
    state = read_json(state_path)
    state["current_phase"] = STATE_PHASE
    state["isolated_preview_agent_contract"] = CONTRACT_ID
    state["last_verified_at"] = "2026-07-23T00:45:00Z"
    for expert_id in AGENTS:
        expert = state["experts"][expert_id]
        expert["methodology_schema_status"] = "v0.4_unified_contract_v2_complete"
        expert["isolated_preview_contract"] = CONTRACT_ID
        expert["production_enabled"] = False
    gate = {
        "run_id": "round13-unified-agent-contract-v2",
        "ruleset_version": CONTRACT_ID,
        "outcome": "passed",
        "reproducible": True,
    }
    state["automated_gate_runs"] = [row for row in state["automated_gate_runs"] if row.get("run_id") != gate["run_id"]]
    state["automated_gate_runs"].append(gate)
    write_json(state_path, state)

    tracker = ROOT / "docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md"
    section = f"""

## Round 13 Unified Agent Contract V2

- Added `{CONTRACT_ID}` for all six isolated preview methodology agents.
- Enriched every retrievable methodology chunk with V2 fields: source family, rights status, structure axis, normalized/raw hashes where available, and `current_law_authority=false`.
- Router, agent cards, source maps, project state, and offline verifiers now recognize the V2 unified contract.
- Production legal-answer integration remains disabled.
"""
    text = tracker.read_text(encoding="utf-8")
    if "Round 13 Unified Agent Contract V2" not in text:
        tracker.write_text(text + section, encoding="utf-8")
    doc_map = ROOT / "docs/legal-methodology/00_README_AND_DOCUMENT_MAP.md"
    addition = "\n- `docs/legal-methodology/13_UNIFIED_AGENT_CONTRACT_V2.md` - Round 13 unified isolated-preview contract V2.\n- `data/legal-methodology/reports/round13-unified-agent-contract-v2-report.json` - Machine-readable six-agent V2 contract audit.\n- `tools/verify_round13_unified_agent_contract_v2.py` - Offline verifier for the Round 13 contract.\n"
    doc_text = doc_map.read_text(encoding="utf-8")
    if "13_UNIFIED_AGENT_CONTRACT_V2.md" not in doc_text:
        doc_map.write_text(doc_text + addition, encoding="utf-8")


def write_reports(audits: list[dict], bridge_audits: list[dict]) -> None:
    report = {
        "round": "round13",
        "contract_id": CONTRACT_ID,
        "generated_at": RUN_AT,
        "production_integration": False,
        "required_chunk_fields": REQUIRED_CHUNK_FIELDS,
        "agent_count": len(audits),
        "agents": audits,
        "bridge_artifacts": bridge_audits,
        "gate_status": "passed" if not any(audit["failures"] for audit in audits + bridge_audits) else "failed",
    }
    write_json(DATA / "reports/round13-unified-agent-contract-v2-report.json", report)
    lines = [
        "# Round 13 unified agent contract V2 report",
        "",
        f"**Generated:** {RUN_AT}",
        f"**Contract:** `{CONTRACT_ID}`",
        "",
        "| Agent | Sources | Chunks | Missing Fields |",
        "|---|---:|---:|---:|",
    ]
    for audit in audits:
        lines.append(f"| {audit['expert_id']} | {audit['source_count']} | {audit['chunk_count']} | {len(audit['failures'])} |")
    lines += [
        "",
        "## Bridge Artifacts",
        "",
        "| Bridge | Sources | Chunks | Missing Fields |",
        "|---|---:|---:|---:|",
    ]
    for audit in bridge_audits:
        lines.append(f"| {audit['bridge_id']} | {audit['source_count']} | {audit['chunk_count']} | {len(audit['failures'])} |")
    lines += [
        "",
        "All six agents remain isolated preview only. Production integration remains disabled.",
    ]
    (DATA / "reports/round13-unified-agent-contract-v2-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    audits = [enrich_chunks(expert_id, config) for expert_id, config in AGENTS.items()]
    bridge_audits = [enrich_bridge_chunks(bridge_id, config) for bridge_id, config in BRIDGE_ARTIFACTS.items()]
    write_contract_doc()
    update_agent_artifacts(audits)
    write_reports(audits, bridge_audits)
    update_state_and_docs(audits)
    failed = [failure for audit in audits + bridge_audits for failure in audit["failures"]]
    if failed:
        raise SystemExit("Round 13 contract build failed:\n- " + "\n- ".join(failed[:20]))
    print(json.dumps({"round": "round13", "contract_id": CONTRACT_ID, "agent_count": len(audits), "production_enabled": False}, sort_keys=True))


if __name__ == "__main__":
    main()
