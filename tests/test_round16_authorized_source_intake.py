import json
from pathlib import Path

ROOT = Path(__file__).parents[1]


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round16_authorized_overlay_downloads_and_normalizes_sources():
    authorized = load_jsonl("data/legal-methodology/manifests/round16.authorized-source-intake.jsonl")
    report = load_json("data/legal-methodology/reports/round16-authorized-source-intake.json")

    assert len(authorized) == 33
    assert all(row["download_authorization"] == "approved_for_download" for row in authorized)
    assert all(row["production_approved"] is False for row in authorized)
    assert report["production_integration"] is False
    assert sum(row["download_status"] in {"downloaded", "loaded_existing_raw"} for row in report["rows"]) >= 31
    assert sum(row.get("normalize_status") == "normalized" for row in report["rows"]) >= 31
    assert sum(report["chunks_added_by_agent"].values()) >= 2500


def test_round16_authorized_chunks_remain_isolated_and_traceable():
    chunk_paths = [
        "data/legal-methodology/chunks/marshall/marshall.chunks.jsonl",
        "data/legal-methodology/chunks/born/born.chunks.jsonl",
        "data/legal-methodology/chunks/lipton/lipton.chunks.jsonl",
        "data/legal-methodology/chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl",
        "data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl",
        "data/legal-methodology/chunks/takano/takano.chunks.jsonl",
    ]
    authorized_chunks = []
    for path in chunk_paths:
        authorized_chunks.extend(row for row in load_jsonl(path) if "-round16-lead-" in row["source_id"])

    assert authorized_chunks
    assert all(row["current_law_authority"] is False for row in authorized_chunks)
    assert all(row["production_approved"] is False for row in authorized_chunks)
    assert all(row["round16_authorized_intake"]["production_integration"] is False for row in authorized_chunks)
    assert all(row["download_authorization"] == "approved_for_download" for row in authorized_chunks)
    assert all(row["raw_sha256"] and row["normalized_sha256"] for row in authorized_chunks)
