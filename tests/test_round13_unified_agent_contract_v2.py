import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
CONTRACT_ID = "isolated_preview_agent_contract_v2"
AGENTS = {
    "brandeis": ("brandeis-empirical-analysis", "data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl"),
    "marshall": ("marshall-strategic-litigation", "data/legal-methodology/chunks/marshall/marshall.chunks.jsonl"),
    "born": ("born-cross-border-arbitration", "data/legal-methodology/chunks/born/born.chunks.jsonl"),
    "lipton": ("lipton-corporate-governance", "data/legal-methodology/chunks/lipton/lipton.chunks.jsonl"),
    "takano": ("takano-criminal-evidence", "data/legal-methodology/chunks/takano/takano.chunks.jsonl"),
    "zhang_sizhi": ("zhang-sizhi-rights-procedure", "data/legal-methodology/chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl"),
}
REQUIRED_CHUNK_FIELDS = {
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
}


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round13_state_router_and_report_record_unified_contract_v2():
    state = load_json("project-state/legal-methodology-state.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    report = load_json("data/legal-methodology/reports/round13-unified-agent-contract-v2-report.json")

    assert state["current_phase"] in {
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }
    assert state["isolated_preview_agent_contract"] == CONTRACT_ID
    assert state["production_integration"] is False
    assert all(flag is False for flag in state["feature_flags"].values())
    assert router["unified_contract_v2"]["contract_id"] == CONTRACT_ID
    assert router["unified_contract_v2"]["agent_count"] == 6
    assert report["gate_status"] == "passed"
    assert report["agent_count"] == 6


def test_round13_all_agents_have_v2_contract_on_card_source_map_and_router():
    router = load_json("skills/legal-methodology/router-registry.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    assert set(agents) == set(AGENTS)
    for expert_id, (slug, _) in AGENTS.items():
        entry = agents[expert_id]
        card = load_json(f"skills/legal-methodology/{slug}/agent-card.json")
        source_map = load_json(f"skills/legal-methodology/{slug}/source-map.real-corpus.json")

        assert entry["unified_contract_v2"] == CONTRACT_ID
        assert entry["chunk_schema"] == "methodology_chunk_schema_v2"
        assert entry["frontend_availability"] == "isolated_preview_only"
        assert entry["execution_availability"] == "isolated_runnable_not_production"
        assert entry["route_action"] == "execute_isolated_only_after_explicit_selection"
        assert entry["production_enabled"] is False
        assert card["unified_contract_v2"]["contract_id"] == CONTRACT_ID
        assert card["artifact_contract_v2"]["chunk_schema"] == "methodology_chunk_schema_v2"
        assert source_map["isolated_preview_contract_v2"]["contract_id"] == CONTRACT_ID
        assert source_map["chunk_schema_v2"]["status"] == "satisfied"


def test_round13_retrievable_chunks_satisfy_unified_schema_v2():
    for expert_id, (_, chunk_path) in AGENTS.items():
        chunks = load_jsonl(chunk_path)
        assert chunks
        for row in chunks:
            assert REQUIRED_CHUNK_FIELDS <= set(row)
            assert row["expert_id"] == expert_id
            assert row["source_family"]
            assert row["rights_status"]
            assert row["structure_axis"]
            assert row["locator"]["canonical_url"]
            assert row["normalized_sha256"]
            assert row["current_law_authority"] is False
            assert row["contract_v2"] == CONTRACT_ID


def test_round13_born_icsid_bridge_is_v2_but_bridge_only():
    report = load_json("data/legal-methodology/reports/round13-unified-agent-contract-v2-report.json")
    source_map = load_json("skills/legal-methodology/born-cross-border-arbitration/source-map.icsid-bridge.json")
    chunks = load_jsonl("data/legal-methodology/chunks/born/born-icsid-bridge.chunks.jsonl")
    bridge = {row["bridge_id"]: row for row in report["bridge_artifacts"]}["born_icsid_bridge"]

    assert bridge["bridge_only"] is True
    assert bridge["chunk_count"] == len(chunks)
    assert source_map["bridge_only"] is True
    assert source_map["isolated_preview_contract_v2"]["contract_id"] == CONTRACT_ID
    assert source_map["chunk_schema_v2"]["status"] == "satisfied"
    for row in chunks:
        assert REQUIRED_CHUNK_FIELDS <= set(row)
        assert row["expert_id"] == "born"
        assert row["bridge_only"] is True
        assert row["contract_v2"] == CONTRACT_ID
        assert row["current_law_authority"] is False


def test_round13_contract_document_preserves_methodology_boundaries():
    text = (ROOT / "docs/legal-methodology/13_UNIFIED_AGENT_CONTRACT_V2.md").read_text(encoding="utf-8")

    assert CONTRACT_ID in text
    assert "Every methodology agent remains explicit-selection-only" in text
    assert "`current_law_authority` must be `false`" in text
    assert "The methodology agent never replaces current-law retrieval" in text
    for forbidden in ("final_answer", "legal_conclusion", "binding_law"):
        assert forbidden in text
