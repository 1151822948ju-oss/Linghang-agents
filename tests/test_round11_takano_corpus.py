import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data/legal-methodology"


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round11_takano_builds_true_full_text_corpus_and_excludes_metadata_only():
    sources = load_jsonl("data/legal-methodology/manifests/takano.sources.round11.jsonl")
    downloads = load_json("data/legal-methodology/manifests/takano.downloads.round11.json")
    chunks = load_jsonl("data/legal-methodology/chunks/takano/takano.chunks.jsonl")
    source_map = load_json("skills/legal-methodology/takano-criminal-evidence/source-map.real-corpus.json")

    ingested = [row for row in downloads if row["ingested"]]
    metadata = [row for row in downloads if row["source_id"] == "takano-round11-008"]

    assert len(sources) == 8
    assert len(ingested) >= 7
    assert metadata and metadata[0]["ingested"] is False
    assert "metadata_only" in metadata[0]["download_status"]
    assert len(chunks) >= 400
    assert len({row["source_id"] for row in chunks}) >= 7
    assert "takano-round11-008" not in {row["source_id"] for row in chunks}
    round11_chunks = [row for row in chunks if row["source_id"].startswith("takano-round11-")]
    assert max(row["token_count"] for row in round11_chunks) <= 500
    assert source_map["corpus_version"] == "takano-corpus-v0.1-criminal-evidence-trial-technique"
    assert source_map["source_density"]["full_text_sources"] >= 7
    assert source_map["production_approved"] is False
    assert source_map["current_law_authority"] is False


def test_round11_takano_chunks_are_structure_aware_and_traceable():
    chunks = load_jsonl("data/legal-methodology/chunks/takano/takano.chunks.jsonl")
    bm25 = load_json("data/legal-methodology/indexes/takano/bm25-build.json")
    dense = load_json("data/legal-methodology/indexes/takano/dense-vector-build.json")
    evaluation = load_json("evaluations/runs/2026-07-22-takano-v0.1.0/baseline-treatment-comparison.json")
    isolated = load_json("data/legal-methodology/reports/takano-isolated-skill-run.json")

    assert bm25["chunk_count"] == len(chunks)
    assert dense["provider"] == "local_lsa_svd"
    assert dense["model_type"] == "latent_semantic_analysis"
    assert dense["chunk_count"] == len(chunks)
    assert evaluation["gate_status"] == "passed"
    assert evaluation["treatment"]["metrics"]["citation_traceability_rate"] == 1.0
    assert isolated["status"] == "isolated_runnable"
    assert isolated["production_enabled"] is False
    assert "final_answer" not in isolated
    assert "legal_conclusion" not in isolated
    assert "binding_law" not in isolated
    assert all(row["expert_id"] == "takano" for row in chunks)
    round11_chunks = [row for row in chunks if row["source_id"].startswith("takano-round11-")]
    assert all(row["pipeline_version"] == "takano-round11-criminal-evidence-semantic" for row in round11_chunks)
    assert all(row["locator"]["canonical_url"] for row in chunks)
    assert all(row["structure_axis"] for row in chunks)
    assert all(row["current_law_authority"] is False for row in chunks)


def test_round11_six_agent_status_report_and_router_state_are_consistent():
    report = (DATA / "reports/round11-six-agent-corpus-status.md").read_text(encoding="utf-8")
    state = load_json("project-state/legal-methodology-state.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    assert "| Takano | 8 / 7 |" in report
    assert "| Zhang Sizhi | 6 / 0 | 0 | not built | visible_disabled_until_corpus_ready |" in report
    assert state["current_phase"] in {
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }
    assert state["production_integration"] is False
    assert all(flag is False for flag in state["feature_flags"].values())

    assert {
        expert_id
        for expert_id, entry in agents.items()
        if entry["frontend_availability"] == "isolated_preview_only"
    } == {"brandeis", "marshall", "born", "lipton", "takano", "zhang_sizhi"}
    assert agents["takano"]["retrieval_available"] is True
    assert agents["takano"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["takano"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert agents["takano"]["production_enabled"] is False

    assert agents["zhang_sizhi"]["frontend_availability"] == "isolated_preview_only"
    assert agents["zhang_sizhi"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["zhang_sizhi"]["retrieval_available"] is True
    assert agents["zhang_sizhi"]["production_enabled"] is False
