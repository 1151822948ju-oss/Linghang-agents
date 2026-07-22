import json
from pathlib import Path

ROOT = Path(__file__).parents[1]


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_dense_vector_manifest_and_index_are_traceable():
    chunks = [
        json.loads(line)
        for line in (ROOT / "data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl").read_text().splitlines()
        if line.strip()
    ]
    manifest = load_json("data/legal-methodology/indexes/brandeis/dense-vector-build.json")
    index = load_json("data/legal-methodology/indexes/brandeis/dense-vector-index.json")

    assert manifest["provider"] == "local_lsa_svd"
    assert manifest["model_type"] == "latent_semantic_analysis"
    assert manifest["is_neural_embedding_model"] is False
    assert manifest["vector_dimension"] == 64
    assert manifest["chunk_count"] == len(chunks)
    assert len(chunks) >= 500
    assert min(row["token_count"] for row in chunks) >= 25
    assert max(row["token_count"] for row in chunks) <= 500
    assert all(row["section_type"] == "semantic_section" for row in chunks)
    assert all(row.get("section_title") for row in chunks)
    assert all(row.get("chunk_type") for row in chunks)
    assert any(row["chunk_type"] == "semantic_sentence_window" for row in chunks)
    assert any(row["chunk_type"] == "semantic_merged_short_unit" for row in chunks)
    assert set(["bm25", "char_ngram", "tfidf_without_svd", "fuzzy_matching"]) <= set(manifest["not_satisfied_by"])
    assert len(index["chunk_vectors"]) == manifest["chunk_count"]
    assert all(len(row["vector"]) == manifest["vector_dimension"] for row in index["chunk_vectors"])
    assert all(row["source_id"] and row["chunk_id"] and row["locator"]["canonical_url"] for row in index["chunk_vectors"])


def test_real_evaluation_replaces_fixture_gate():
    evaluation = load_json("evaluations/runs/2026-07-21-brandeis-v0.2.0/baseline-treatment-comparison.json")

    assert evaluation["mode"] == "recorded_real_retrieval_outputs"
    assert evaluation["gate_status"] == "passed"
    assert evaluation["baseline"]["recorded_outputs"] is True
    assert evaluation["treatment"]["recorded_outputs"] is True
    assert evaluation["baseline"]["configuration"] == "bm25_only"
    assert "local_lsa_svd" in evaluation["treatment"]["configuration"]
    assert evaluation["corpus_version"] in {
        "brandeis-corpus-v0.2",
        "brandeis-corpus-v0.3-source-density-repair",
    }
    assert len(evaluation["cases"]) >= 5
    assert not any(evaluation["production_feature_flags"].values())

    for case in evaluation["cases"]:
        assert case["expected_expert_id"] == "brandeis"
        assert case["baseline"]["retrieval_results"]
        assert case["treatment"]["retrieval_results"]
        assert all(row["retrieval_mode"] == "baseline_bm25_only" for row in case["baseline"]["retrieval_results"])
        assert all(row["retrieval_mode"] == "treatment_bm25_dense_lsa_rule" for row in case["treatment"]["retrieval_results"])
        assert all(row["source_id"] and row["chunk_id"] and row["locator"]["canonical_url"] for row in case["treatment"]["retrieval_results"])
        assert all(row.get("section_title") and row.get("chunk_type") for row in case["treatment"]["retrieval_results"])

    for metrics in (evaluation["baseline"]["metrics"], evaluation["treatment"]["metrics"]):
        assert metrics["recall_at_5"] >= 0.8
        assert metrics["mrr_at_10"] >= 0.8
        assert metrics["citation_traceability_rate"] == 1.0
        assert metrics["unsupported_assertion_count"] == 0
        assert metrics["hallucinated_source_count"] == 0
        assert metrics["expert_id_filter_correctness"] == 1.0


def test_isolated_skill_run_has_no_final_answer_or_current_law_claim():
    result = load_json("data/legal-methodology/reports/brandeis-isolated-skill-run.json")

    assert result["status"] == "isolated_runnable"
    assert result["expert_id"] == "brandeis"
    assert result["skill_id"] == "brandeis-empirical-analysis"
    assert "final_answer" not in result
    assert "legal_conclusion" not in result
    assert "binding_law" not in result
    assert result["methodology_evidence"]
    assert result["current_law_retrieval_requests"]
    assert all(item["source_id"] and item["chunk_id"] and item["locator"]["canonical_url"] for item in result["methodology_evidence"])
    assert all(item["source_id"] and item["chunk_id"] and item["locator"]["canonical_url"] for item in result["incremental_findings"])


def test_real_corpus_source_map_is_not_production_approval():
    source_map = load_json("skills/legal-methodology/brandeis-empirical-analysis/source-map.real-corpus.json")

    assert source_map["source_map_status"] in {
        "isolated_real_corpus_trace_v0.2",
        "isolated_real_corpus_trace_v0.3_source_density_repair",
    }
    assert source_map["corpus_version"] in {
        "brandeis-corpus-v0.2",
        "brandeis-corpus-v0.3-source-density-repair",
    }
    assert source_map["production_approved"] is False
    assert source_map["current_law_authority"] is False
    assert source_map["sources"]
    assert all(source["chunk_ids"] for source in source_map["sources"])
    assert all(source["current_law_authority"] is False for source in source_map["sources"])
