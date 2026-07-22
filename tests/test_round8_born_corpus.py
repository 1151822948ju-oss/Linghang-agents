import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data/legal-methodology"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round8_support_manifests_have_at_least_six_sources_each():
    for expert_id in {"born", "lipton", "takano", "zhang_sizhi"}:
        sources = load_jsonl(DATA / f"manifests/{expert_id}.sources.round8.jsonl")
        rights = load_jsonl(DATA / f"manifests/{expert_id}.rights-review.round8.jsonl")

        assert len(sources) >= 6
        assert len(rights) >= 6
        assert {row["source_id"] for row in sources} == {row["source_id"] for row in rights}
        assert all(row["production_approved"] is False for row in sources)
        assert all(row["production_approved"] is False for row in rights)
        assert all(row["method_relevance"] for row in sources)
        assert all(row["download_eligibility"] for row in sources)
        assert all(row["next_step_ingestion_recommendation"] for row in sources)


def test_round8_born_normalized_text_uses_only_round7_uncitral_downloads():
    downloads = load_json(DATA / "manifests/round7.downloads.json")
    born_downloads = {
        row["source_id"]: row
        for row in downloads
        if row.get("expert_id") == "born" and row.get("download_status") == "downloaded"
    }
    normalized = sorted((DATA / "normalized/born").glob("born-round7-*.txt"))
    structure = load_json(DATA / "reports/round8-born-structure-analysis.json")

    assert set(born_downloads) == {"born-round7-001", "born-round7-002", "born-round7-003"}
    assert {path.stem for path in normalized} == set(born_downloads)
    assert len(structure["sources"]) == 3
    for path in normalized:
        text = path.read_text(encoding="utf-8")
        assert "Full text mirror scope: Round 7 downloaded UNCITRAL official-public material only." in text
        assert len(text) > 20000


def test_round8_born_structure_understanding_covers_required_arbitration_axes():
    structure = load_json(DATA / "reports/round8-born-structure-analysis.json")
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

    for source in structure["sources"]:
        assert source["understanding_before_chunking"]["not_hard_token_split"] is True
        assert source["understanding_before_chunking"]["chunking_input"] == "normalized_text_with_axis_headings"
        assert set(source["understanding_before_chunking"]["required_axes"]) == required_axes
        detected = {row["axis"] for row in source["detected_axes"] if row["paragraph_count"] > 0}
        assert detected == required_axes
        assert any(row["marker_hits"] for row in source["detected_axes"])


def test_round8_born_chunks_are_semantic_traceable_and_axis_labeled():
    chunks = [
        row
        for row in load_jsonl(DATA / "chunks/born/born.chunks.jsonl")
        if row["source_id"].startswith("born-round7-")
    ]
    source_map = load_json(ROOT / "skills/legal-methodology/born-cross-border-arbitration/source-map.real-corpus.json")

    assert 300 <= len(chunks) <= 450
    assert {row["source_id"] for row in chunks} == {"born-round7-001", "born-round7-002", "born-round7-003"}
    assert all(row["expert_id"] == "born" for row in chunks)
    assert all(row["section_type"] == "semantic_section" for row in chunks)
    assert all(row["section_title"] for row in chunks)
    assert all(row["chunk_type"] for row in chunks)
    assert all(row["pipeline_version"] == "born-round8-uncitral-axis-aware-semantic" for row in chunks)
    assert min(row["token_count"] for row in chunks) >= 25
    assert max(row["token_count"] for row in chunks) <= 450
    assert all(row["rights_status"] == "official_public" for row in chunks)
    assert all(row["locator"]["canonical_url"].startswith("https://uncitral.un.org/") for row in chunks)

    generated_ids = {row["chunk_id"] for row in chunks}
    map_ids = {chunk_id for source in source_map["sources"] for chunk_id in source["chunk_ids"]}
    assert map_ids <= generated_ids
    assert source_map["production_approved"] is False
    assert all(source["current_law_authority"] is False for source in source_map["sources"])


def test_round8_born_indexes_evaluation_and_isolated_run_pass():
    chunks = load_jsonl(DATA / "chunks/born/born.chunks.jsonl")
    dense = load_json(DATA / "indexes/born/dense-vector-build.json")
    bm25 = load_json(DATA / "indexes/born/bm25-build.json")
    evaluation = load_json(ROOT / "evaluations/runs/2026-07-22-born-v0.1.0/baseline-treatment-comparison.json")
    isolated = load_json(DATA / "reports/born-isolated-skill-run.json")

    assert bm25["chunk_count"] == len(chunks)
    assert dense["provider"] == "local_lsa_svd"
    assert dense["model_type"] == "latent_semantic_analysis"
    assert dense["chunk_count"] == len(chunks)
    assert evaluation["gate_status"] == "passed"
    assert evaluation["treatment"]["metrics"]["recall_at_5"] == 1.0
    assert evaluation["treatment"]["metrics"]["mrr_at_10"] == 1.0
    assert evaluation["treatment"]["metrics"]["citation_traceability_rate"] == 1.0
    assert evaluation["production_feature_flags"]["LEGAL_METHODOLOGY_BORN_ENABLED"] is False
    assert isolated["status"] == "isolated_runnable"
    assert isolated["production_enabled"] is False
    assert "final_answer" not in isolated
    assert "legal_conclusion" not in isolated
    assert "binding_law" not in isolated


def test_round8_router_promotes_only_born_and_keeps_remaining_agents_blocked():
    state = load_json(ROOT / "project-state/legal-methodology-state.json")
    router = load_json(ROOT / "skills/legal-methodology/router-registry.json")
    agents = {entry["expert_id"]: entry for entry in router["agents"]}

    assert state["current_phase"] in {
        "ROUND_8_BORN_SEMANTIC_CORPUS_COMPLETE",
        "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE",
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }
    assert state["production_integration"] is False
    assert all(flag is False for flag in state["feature_flags"].values())

    assert {"brandeis", "marshall", "born", "lipton"} <= {
        expert_id
        for expert_id, entry in agents.items()
        if entry["frontend_availability"] == "isolated_preview_only"
    }
    assert agents["born"]["retrieval_available"] is True
    assert agents["born"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["born"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert agents["born"]["production_enabled"] is False

    entry = agents["zhang_sizhi"]
    assert entry["frontend_availability"] == "isolated_preview_only"
    assert entry["execution_availability"] == "isolated_runnable_not_production"
    assert entry["retrieval_available"] is True
    assert entry["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert entry["production_enabled"] is False
    assert state["experts"]["zhang_sizhi"]["chunk_status"].startswith("built_v0.1_")
    assert state["experts"]["zhang_sizhi"]["retrieval_status"] == "bm25_dense_lsa_ready_v0.1"
