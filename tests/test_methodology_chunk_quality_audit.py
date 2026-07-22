import json
from pathlib import Path

ROOT = Path(__file__).parents[1]


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_chunk_quality_audit_records_all_corpora_and_next_priorities():
    report = load_json("data/legal-methodology/reports/round14-methodology-chunk-quality-audit.json")
    corpora = {row["corpus"]: row for row in report["corpora"]}

    assert report["production_integration"] is False
    assert set(corpora) == {
        "brandeis",
        "marshall",
        "born",
        "born_icsid_bridge",
        "lipton",
        "takano",
        "zhang_sizhi",
    }
    assert corpora["takano"]["long_cjk_count"] == 0
    assert corpora["born_icsid_bridge"]["missing_v2_count"] == 0
    assert corpora["brandeis"]["structure_axis_count"] <= 12
    assert corpora["born_icsid_bridge"]["structure_axis_count"] <= 12
    assert all(not row["quality_flags"] for row in corpora.values())
    assert any(item["corpus"] == "all" for item in report["next_round_priorities"])


def test_chunk_quality_audit_markdown_exists():
    text = (ROOT / "data/legal-methodology/reports/round14-methodology-chunk-quality-audit.md").read_text(
        encoding="utf-8"
    )

    assert "Round 14 methodology chunk quality audit" in text
    assert "| takano |" in text
    assert "Next Round Priorities" in text
