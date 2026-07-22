import json
from pathlib import Path

ROOT = Path(__file__).parents[1]


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round15_retrieval_eval_covers_all_methodology_corpora():
    report = load_json("data/legal-methodology/reports/round15-methodology-retrieval-optimization.json")
    corpora = {row["corpus"]: row for row in report["corpora"]}

    assert report["production_integration"] is False
    assert report["retrieval_model"]["bm25"] == "cjk_aware_metadata_augmented"
    assert set(corpora) == {
        "brandeis",
        "marshall",
        "born",
        "born_icsid_bridge",
        "lipton",
        "takano",
        "zhang_sizhi",
    }
    for row in corpora.values():
        assert row["metrics"]["axis_hit_at_5"] == 1.0
        assert row["metrics"]["source_family_hit_at_5"] == 1.0
        assert row["metrics"]["nonzero_lexical_hit_at_5"] == 1.0
        assert row["metrics"]["citation_traceability_rate"] == 1.0


def test_round15_chunks_have_retrieval_terms_and_controlled_axes():
    brandeis = load_jsonl("data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl")
    bridge = load_jsonl("data/legal-methodology/chunks/born/born-icsid-bridge.chunks.jsonl")
    zhang = load_jsonl("data/legal-methodology/chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl")

    assert len({row["structure_axis"] for row in brandeis}) <= 12
    assert all(row.get("raw_structure_axis") for row in brandeis)
    assert len({row["structure_axis"] for row in bridge}) <= 12
    assert all(row.get("bridge_only") is True for row in bridge)
    for rows in (brandeis, bridge, zhang):
        for row in rows[:25]:
            assert row["retrieval_terms"]
            assert row["retrieval_optimization_v1"]["cjk_aware_lexical_terms"] is True
            assert row["retrieval_optimization_v1"]["production_integration"] is False


def test_round15_dense_manifests_record_retrieval_document_hash():
    for name in ("brandeis", "marshall", "born", "lipton", "takano", "zhang_sizhi"):
        manifest = load_json(f"data/legal-methodology/indexes/{name}/dense-vector-build.json")
        assert manifest["input_retrieval_document_hash"]
        assert manifest["chunk_count"] > 0
        assert manifest["is_neural_embedding_model"] is False
    bridge = load_json("data/legal-methodology/indexes/born_icsid_bridge/dense-vector-build.json")
    assert bridge["input_retrieval_document_hash"]
