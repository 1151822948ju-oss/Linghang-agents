import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data/legal-methodology"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round6_marshall_normalized_text_is_structure_understood_before_chunking():
    structure = load_json(DATA / "reports/round6-marshall-structure-analysis.json")
    normalized = sorted((DATA / "normalized/marshall").glob("marshall-round5-*.txt"))

    assert len(normalized) == 5
    assert len(structure["sources"]) == 5
    for source in structure["sources"]:
        assert source["understanding_before_chunking"]["not_hard_token_split"] is True
        assert source["understanding_before_chunking"]["chunking_input"] == "normalized_text_with_semantic_headings"
        assert source["detected_sections"]
        assert any(section["section_title"] == "Opinion of the Court" for section in source["detected_sections"])
        assert source["method_axis_marker_hits"]

    sipuel = (DATA / "normalized/marshall/marshall-round5-002.txt").read_text(encoding="utf-8")
    assert "shall to that extent be void" not in sipuel
    assert "OYAMA" not in sipuel
    assert "SIPUEL v. BOARD OF REGENTS" in sipuel


def test_round6_marshall_chunks_are_semantic_and_traceable():
    chunks = [
        row
        for row in load_jsonl(DATA / "chunks/marshall/marshall.chunks.jsonl")
        if row["source_id"].startswith("marshall-round5-")
    ]

    assert 60 <= len(chunks) <= 70
    assert {row["source_id"] for row in chunks} == {
        "marshall-round5-001",
        "marshall-round5-002",
        "marshall-round5-003",
        "marshall-round5-004",
        "marshall-round5-005",
    }
    assert all(row["expert_id"] == "marshall" for row in chunks)
    assert all(row["section_type"] == "semantic_section" for row in chunks)
    assert all(row["section_title"] for row in chunks)
    assert all(row["chunk_type"] for row in chunks)
    assert all(row["pipeline_version"] == "marshall-round6-structure-aware-semantic" for row in chunks)
    assert min(row["token_count"] for row in chunks) >= 25
    assert max(row["token_count"] for row in chunks) <= 450
    assert any(row["chunk_type"] == "semantic_merged_short_unit" for row in chunks)
    assert any(row["chunk_type"] == "semantic_paragraph_group" for row in chunks)
    assert all(row["locator"]["canonical_url"].startswith("https://tile.loc.gov/") for row in chunks)


def test_round6_marshall_indexes_and_evaluation_pass():
    chunks = load_jsonl(DATA / "chunks/marshall/marshall.chunks.jsonl")
    dense = load_json(DATA / "indexes/marshall/dense-vector-build.json")
    bm25 = load_json(DATA / "indexes/marshall/bm25-build.json")
    evaluation = load_json(ROOT / "evaluations/runs/2026-07-21-marshall-v0.1.0/baseline-treatment-comparison.json")

    assert bm25["chunk_count"] == len(chunks)
    assert dense["provider"] == "local_lsa_svd"
    assert dense["model_type"] == "latent_semantic_analysis"
    assert dense["chunk_count"] == len(chunks)
    assert evaluation["gate_status"] == "passed"
    assert evaluation["treatment"]["metrics"]["recall_at_5"] == 1.0
    assert evaluation["treatment"]["metrics"]["mrr_at_10"] == 1.0
    assert evaluation["treatment"]["metrics"]["citation_traceability_rate"] == 1.0
    assert evaluation["production_feature_flags"]["LEGAL_METHODOLOGY_MARSHALL_ENABLED"] is False


def test_round6_marshall_router_and_state_are_isolated_preview_only():
    state = load_json(ROOT / "project-state/legal-methodology-state.json")
    router = load_json(ROOT / "skills/legal-methodology/router-registry.json")
    card = load_json(ROOT / "skills/legal-methodology/marshall-strategic-litigation/agent-card.json")
    agents = {entry["expert_id"]: entry for entry in router["agents"]}

    assert state["current_phase"] in {
        "ROUND_6_MARSHALL_SEMANTIC_CORPUS_COMPLETE",
        "ROUND_7_ISOLATED_AGENT_PARITY_AND_INTAKE_COMPLETE",
        "ROUND_8_BORN_SEMANTIC_CORPUS_COMPLETE",
        "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE",
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }
    assert state["production_integration"] is False
    assert state["experts"]["marshall"]["skill_status"] == "isolated_runnable"
    assert state["experts"]["marshall"]["production_enabled"] is False
    assert state["experts"]["marshall"]["retrieval_status"] == "bm25_dense_lsa_ready_v0.1"

    assert agents["marshall"]["retrieval_available"] is True
    assert agents["marshall"]["frontend_availability"] == "isolated_preview_only"
    assert agents["marshall"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["marshall"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert card["selection_policy"]["automatic_invocation_allowed"] is False
    assert card["production_enabled"] is False
    assert card["retrieval_stack"]["chunking_strategy"] == "pdf_structure_understanding_then_semantic_section_paragraph_sentence_window"

    assert agents["lipton"]["retrieval_available"] is True
    assert agents["lipton"]["route_action"] == "execute_isolated_only_after_explicit_selection"

    assert agents["takano"]["retrieval_available"] is True
    assert agents["takano"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert agents["zhang_sizhi"]["retrieval_available"] is True
    assert agents["zhang_sizhi"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert agents["zhang_sizhi"]["production_enabled"] is False
