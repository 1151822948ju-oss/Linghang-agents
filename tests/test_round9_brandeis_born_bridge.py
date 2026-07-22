import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data/legal-methodology"


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round9_brandeis_source_density_repair_upgrades_real_full_text():
    downloads = load_json("data/legal-methodology/manifests/brandeis.downloads.json")
    sources = {row["source_id"]: row for row in load_jsonl("data/legal-methodology/manifests/brandeis.sources.jsonl")}
    chunks = load_jsonl("data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl")
    source_map = load_json("skills/legal-methodology/brandeis-empirical-analysis/source-map.real-corpus.json")

    full_text = [row for row in downloads if row.get("full_text_ingested")]
    notes = [row for row in downloads if row.get("note_only")]

    assert len(downloads) == 30
    assert len(full_text) >= 13
    assert len(notes) <= 17
    assert len(chunks) >= 850
    assert source_map["corpus_version"] == "brandeis-corpus-v0.3-source-density-repair"
    assert source_map["source_density"]["full_text_sources"] >= 13
    assert source_map["production_approved"] is False
    assert source_map["current_law_authority"] is False

    expected_locators = {
        "brandeis-007": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep244/usrep244205/usrep244205.pdf",
        "brandeis-008": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep250/usrep250616/usrep250616.pdf",
        "brandeis-009": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep274/usrep274357/usrep274357.pdf",
        "brandeis-011": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep274/usrep274200/usrep274200.pdf",
        "brandeis-027": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep285/usrep285262/usrep285262.pdf",
        "brandeis-028": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep297/usrep297288/usrep297288.pdf",
        "brandeis-029": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep304/usrep304064/usrep304064.pdf",
    }
    for source_id, url in expected_locators.items():
        assert sources[source_id]["url"] == url
        assert sources[source_id]["round9_locator_repaired"] is True
        assert any(row["source_id"] == source_id and row["canonical_url"] == url for row in full_text)


def test_round9_permission_needed_report_is_human_readable():
    report = (DATA / "reports/round9-permission-needed-links.md").read_text(encoding="utf-8")

    assert "## Brandeis" in report
    assert "## born" in report
    assert "## lipton" in report
    assert "## takano" in report
    assert "## zhang_sizhi" in report
    assert "downloaded_full_text" in report
    assert "JSTOR secondary article; permission or user upload required" in report
    assert "https://www.wlrk.com/" in report


def test_round9_born_icsid_bridge_is_separate_from_round8_uncitral_corpus():
    round8_normalized = sorted((DATA / "normalized/born").glob("born-round7-*.txt"))
    bridge_sources = load_jsonl("data/legal-methodology/manifests/born.sources.round9-icsid-bridge.jsonl")
    bridge_chunks = load_jsonl("data/legal-methodology/chunks/born/born-icsid-bridge.chunks.jsonl")
    bridge_map = load_json("skills/legal-methodology/born-cross-border-arbitration/source-map.icsid-bridge.json")
    bridge_report = load_json("data/legal-methodology/reports/round9-born-icsid-bridge-report.json")

    assert {path.stem for path in round8_normalized} == {"born-round7-001", "born-round7-002", "born-round7-003"}
    assert len(bridge_sources) == 6
    assert len({row["source_id"] for row in bridge_chunks}) == 6
    assert len(bridge_chunks) >= 250
    assert all(row["rights_status"] == "user_authorized_noncommercial_processing" for row in bridge_chunks)
    assert all(row["bridge_only"] is True for row in bridge_chunks)
    assert all(row["pipeline_version"] == "born-round9-icsid-bridge-semantic" for row in bridge_chunks)
    assert bridge_map["bridge_only"] is True
    assert bridge_map["production_approved"] is False
    assert bridge_report["round8_uncitral_corpus_unchanged"] is True


def test_round9_state_keeps_router_production_disabled():
    state = load_json("project-state/legal-methodology-state.json")
    router = load_json("skills/legal-methodology/router-registry.json")
    agents = {row["expert_id"]: row for row in router["agents"]}

    assert state["current_phase"] in {
        "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE",
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }
    assert state["production_integration"] is False
    assert all(flag is False for flag in state["feature_flags"].values())
    assert agents["brandeis"]["frontend_availability"] == "isolated_preview_only"
    assert agents["born"]["frontend_availability"] == "isolated_preview_only"
    assert agents["brandeis"]["production_enabled"] is False
    assert agents["born"]["production_enabled"] is False
    assert agents["lipton"]["frontend_availability"] == "isolated_preview_only"
    assert agents["lipton"]["production_enabled"] is False
    assert agents["takano"]["frontend_availability"] == "isolated_preview_only"
    assert agents["takano"]["production_enabled"] is False
    assert agents["zhang_sizhi"]["frontend_availability"] == "isolated_preview_only"
    assert agents["zhang_sizhi"]["production_enabled"] is False
