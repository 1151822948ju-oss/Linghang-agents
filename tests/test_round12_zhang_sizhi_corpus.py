import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data/legal-methodology"


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round12_zhang_sizhi_builds_true_full_text_corpus_and_excludes_metadata_only():
    sources = load_jsonl("data/legal-methodology/manifests/zhang_sizhi.sources.round12.jsonl")
    downloads = load_json("data/legal-methodology/manifests/zhang_sizhi.downloads.round12.json")
    chunks = load_jsonl("data/legal-methodology/chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl")
    source_map = load_json("skills/legal-methodology/zhang-sizhi-rights-procedure/source-map.real-corpus.json")

    ingested = [row for row in downloads if row["ingested"]]
    metadata = [row for row in downloads if row["source_id"] in {"zhang-sizhi-round12-007", "zhang-sizhi-round12-008"}]

    assert len(sources) == 8
    assert len(ingested) >= 6
    assert metadata and all(row["ingested"] is False for row in metadata)
    assert all("metadata_only" in row["download_status"] for row in metadata)
    assert len(chunks) >= 200
    assert len({row["source_id"] for row in chunks}) >= 6
    assert not {"zhang-sizhi-round12-007", "zhang-sizhi-round12-008"} & {row["source_id"] for row in chunks}
    round12_chunks = [row for row in chunks if row["source_id"].startswith("zhang-sizhi-round12-")]
    assert max(row["token_count"] for row in round12_chunks) <= 500
    assert source_map["corpus_version"] == "zhang_sizhi-corpus-v0.1-rights-procedure"
    assert source_map["source_density"]["full_text_sources"] >= 6
    assert source_map["production_approved"] is False
    assert source_map["current_law_authority"] is False


def test_round12_zhang_sizhi_chunks_are_structure_aware_and_traceable():
    chunks = load_jsonl("data/legal-methodology/chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl")
    bm25 = load_json("data/legal-methodology/indexes/zhang_sizhi/bm25-build.json")
    dense = load_json("data/legal-methodology/indexes/zhang_sizhi/dense-vector-build.json")
    evaluation = load_json("evaluations/runs/2026-07-22-zhang-sizhi-v0.1.0/baseline-treatment-comparison.json")
    isolated = load_json("data/legal-methodology/reports/zhang-sizhi-isolated-skill-run.json")

    assert bm25["chunk_count"] == len(chunks)
    assert dense["provider"] == "local_lsa_svd"
    assert dense["model_type"] == "latent_semantic_analysis"
    assert dense["chunk_count"] == len(chunks)
    assert evaluation["gate_status"] == "passed"
    assert evaluation["treatment"]["metrics"]["citation_traceability_rate"] == 1.0
    assert evaluation["treatment"]["metrics"]["rights_status_correctness"] == 1.0
    assert isolated["status"] == "isolated_runnable"
    assert isolated["production_enabled"] is False
    assert "final_answer" not in isolated
    assert "legal_conclusion" not in isolated
    assert "binding_law" not in isolated
    assert all(row["expert_id"] == "zhang_sizhi" for row in chunks)
    round12_chunks = [row for row in chunks if row["source_id"].startswith("zhang-sizhi-round12-")]
    assert all(row["pipeline_version"] == "zhang-sizhi-round12-rights-procedure-semantic" for row in round12_chunks)
    assert all(row["locator"]["canonical_url"] for row in chunks)
    assert all(row["structure_axis"] for row in chunks)
    assert all(row["rights_status"] for row in chunks)
    assert all(row["current_law_authority"] is False for row in chunks)


def test_round12_six_agent_status_report_and_router_state_are_consistent():
    report = (DATA / "reports/round12-six-agent-corpus-status.md").read_text(encoding="utf-8")
    state = load_json("project-state/legal-methodology-state.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    assert "| Zhang Sizhi | 8 / 6 |" in report
    assert state["current_phase"] in {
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
    assert agents["zhang_sizhi"]["retrieval_available"] is True
    assert agents["zhang_sizhi"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["zhang_sizhi"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert agents["zhang_sizhi"]["production_enabled"] is False
