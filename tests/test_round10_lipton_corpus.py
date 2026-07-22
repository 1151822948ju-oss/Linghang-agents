import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data/legal-methodology"


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round10_lipton_builds_true_full_text_corpus_and_excludes_bad_ecfr_cache():
    sources = load_jsonl("data/legal-methodology/manifests/lipton.sources.round10.jsonl")
    downloads = load_json("data/legal-methodology/manifests/lipton.downloads.round10.json")
    chunks = load_jsonl("data/legal-methodology/chunks/lipton/lipton.chunks.jsonl")
    source_map = load_json("skills/legal-methodology/lipton-corporate-governance/source-map.real-corpus.json")

    ingested = [row for row in downloads if row["ingested"]]
    blocked_ecfr = [row for row in downloads if row["source_id"] in {"lipton-round10-001", "lipton-round10-002"}]

    assert len(sources) == 15
    assert len(ingested) == 13
    assert all(row["ingested"] is False for row in blocked_ecfr)
    assert all("access-control page" in row["download_error"] for row in blocked_ecfr)
    assert len(chunks) >= 600
    round10_chunks = [row for row in chunks if row["source_id"].startswith("lipton-round10-")]
    assert len({row["source_id"] for row in round10_chunks}) == 13
    assert not {"lipton-round10-001", "lipton-round10-002"} & {row["source_id"] for row in chunks}
    assert source_map["corpus_version"] == "lipton-corpus-v0.1-official-governance"
    assert source_map["source_density"]["full_text_sources"] == 13
    assert source_map["production_approved"] is False
    assert source_map["current_law_authority"] is False


def test_round10_lipton_chunks_are_structure_aware_and_traceable():
    chunks = load_jsonl("data/legal-methodology/chunks/lipton/lipton.chunks.jsonl")
    bm25 = load_json("data/legal-methodology/indexes/lipton/bm25-build.json")
    dense = load_json("data/legal-methodology/indexes/lipton/dense-vector-build.json")
    evaluation = load_json("evaluations/runs/2026-07-22-lipton-v0.1.0/baseline-treatment-comparison.json")
    isolated = load_json("data/legal-methodology/reports/lipton-isolated-skill-run.json")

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
    assert all(row["expert_id"] == "lipton" for row in chunks)
    round10_chunks = [row for row in chunks if row["source_id"].startswith("lipton-round10-")]
    assert all(row["pipeline_version"] == "lipton-round10-official-governance-semantic" for row in round10_chunks)
    assert all(row["locator"]["canonical_url"] for row in chunks)
    assert all(row["structure_axis"] for row in chunks)
    assert all(row["current_law_authority"] is False for row in chunks)


def test_round10_six_agent_status_report_and_router_state_are_consistent():
    report = (DATA / "reports/round10-six-agent-corpus-status.md").read_text(encoding="utf-8")
    state = load_json("project-state/legal-methodology-state.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    assert "| Lipton | 15 / 13 |" in report
    assert "| Takano | 6 / 1 downloaded raw | 0 | not built | visible_disabled_until_corpus_ready |" in report
    assert "| Zhang Sizhi | 6 / 0 | 0 | not built | visible_disabled_until_corpus_ready |" in report
    assert state["current_phase"] in {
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
    assert agents["lipton"]["retrieval_available"] is True
    assert agents["lipton"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["lipton"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert agents["lipton"]["production_enabled"] is False

    assert agents["zhang_sizhi"]["frontend_availability"] == "isolated_preview_only"
    assert agents["zhang_sizhi"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["zhang_sizhi"]["retrieval_available"] is True
    assert agents["zhang_sizhi"]["production_enabled"] is False
