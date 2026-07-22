import json
from pathlib import Path

ROOT = Path(__file__).parents[1]


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round16_realistic_eval_covers_six_main_agents():
    report = load_json("data/legal-methodology/reports/round16-effectiveness-and-source-intake.json")
    corpora = {row["corpus"]: row for row in report["corpora"]}

    assert report["production_integration"] is False
    assert set(corpora) == {"brandeis", "marshall", "born", "lipton", "takano", "zhang_sizhi"}
    for row in corpora.values():
        metrics = row["evaluation"]["metrics"]
        assert metrics["case_count"] >= 3
        assert metrics["axis_hit_at_5"] == 1.0
        assert metrics["source_family_hit_at_5"] == 1.0
        assert metrics["nonzero_lexical_hit_at_5"] == 1.0
        assert metrics["dry_run_output_rate"] == 1.0
        for case in row["evaluation"]["cases"]:
            dry_run = case["methodology_result_dry_run"]
            assert dry_run["methodology_result_contract"] == "round16_dry_run_methodology_result_v1"
            assert dry_run["current_law_boundary"]
            assert dry_run["top_chunk_ids"]


def test_round16_records_remaining_material_weaknesses():
    report = load_json("data/legal-methodology/reports/round16-effectiveness-and-source-intake.json")
    corpora = {row["corpus"]: row for row in report["corpora"]}

    assert "case_result_only_no_strategy_context" not in corpora["marshall"]["risks"]
    assert "official_rules_only_no_born_method_text" not in corpora["born"]["risks"]
    assert "source_count_below_8" not in corpora["marshall"]["risks"]
    assert "source_count_below_8" not in corpora["zhang_sizhi"]["risks"]
    assert "source_count_below_8" not in corpora["born"]["risks"]
    assert "method_material_share_below_25_percent" in corpora["born"]["risks"]
    assert "method_material_share_below_25_percent" in corpora["takano"]["risks"]
    assert corpora["marshall"]["risks"] == []
    assert corpora["zhang_sizhi"]["risks"] == []
    assert corpora["brandeis"]["risks"] == []


def test_round16_chunks_have_method_layers_and_controlled_axes():
    marshall = load_jsonl("data/legal-methodology/chunks/marshall/marshall.chunks.jsonl")
    born = load_jsonl("data/legal-methodology/chunks/born/born.chunks.jsonl")
    takano = load_jsonl("data/legal-methodology/chunks/takano/takano.chunks.jsonl")
    zhang = load_jsonl("data/legal-methodology/chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl")

    assert len({row["structure_axis"] for row in marshall}) <= 8
    assert len({row["structure_axis"] for row in born}) <= 10
    assert any(row["structure_axis"] == "detention and counsel access" for row in takano)
    assert any(row["structure_axis"] == "appeal posture" for row in zhang)
    for rows in (marshall, born, takano, zhang):
        for row in rows[:25]:
            assert row["method_layer"]
            assert row["round16_effectiveness"]["production_integration"] is False
            assert row["retrieval_terms"]


def test_round16_source_gap_fetch_audit_is_rights_gated():
    intake = load_jsonl("data/legal-methodology/manifests/round16.source-gap-intake.jsonl")
    audit = load_json("data/legal-methodology/reports/round16-source-gap-fetch-audit.json")

    assert len(intake) >= 33
    assert all(row["download_authorization"] != "approved_for_download" for row in intake)
    assert audit["production_integration"] is False
    assert all(row["download_status"] == "skipped_rights_review_required" for row in audit["rows"])


def test_round16_source_gap_has_authorized_overlay_after_user_permission():
    report = load_json("data/legal-methodology/reports/round16-effectiveness-and-source-intake.json")
    assert all(row["download_authorization"] == "approved_for_download" for row in report["source_gap_intake"])
    assert all(row["authorized_overlay"]["production_approved"] is False for row in report["source_gap_intake"])
