import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
MANIFESTS = ROOT / "data/legal-methodology/manifests"

AGENTS = {"zhang_sizhi", "takano", "marshall", "born", "lipton"}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round5_registers_source_candidates_for_all_five_agents():
    for expert_id in AGENTS:
        rows = load_jsonl(MANIFESTS / f"{expert_id}.sources.round5.jsonl")
        reviews = load_jsonl(MANIFESTS / f"{expert_id}.rights-review.round5.jsonl")

        assert len(rows) == 5
        assert len(reviews) == 5
        assert {row["expert_id"] for row in rows} == {expert_id}
        assert all(row["round"] == "round5" for row in rows)
        assert all(row["locator_verified"] is True for row in rows)
        assert all(row["production_approved"] is False for row in reviews)


def test_round5_download_authorization_is_rights_gated():
    rows = []
    for expert_id in AGENTS:
        rows.extend(load_jsonl(MANIFESTS / f"{expert_id}.sources.round5.jsonl"))

    approved = [row for row in rows if row["download_authorization"] == "approved_for_download"]
    blocked = [row for row in rows if row["download_authorization"] != "approved_for_download"]

    assert len(approved) == 5
    assert {row["expert_id"] for row in approved} == {"marshall"}
    assert {row["rights_status"] for row in approved} == {"public_domain"}
    assert all(row["ingestion_status"] == "download_queue" for row in approved)
    assert all(row["rights_status"] in {"public_access_citation_only", "metadata_only"} for row in blocked)
    assert all(row["ingestion_status"] == "registered_no_download" for row in blocked)


def test_round5_download_audit_records_only_authorized_downloads():
    audit = load_json(MANIFESTS / "round5.downloads.json")
    downloaded = [row for row in audit if row["download_status"] == "downloaded"]
    skipped = [row for row in audit if row["download_status"] == "skipped_not_authorized"]
    failed = [row for row in audit if row["download_status"] == "failed"]

    assert len(audit) == 25
    assert len(downloaded) == 5
    assert len(skipped) == 20
    assert not failed
    assert {row["expert_id"] for row in downloaded} == {"marshall"}
    assert all(row["local_path"].startswith("data/legal-methodology/raw/marshall/") for row in downloaded)
    assert all(row["sha256"] for row in downloaded)
    assert all(row["byte_size"] > 0 for row in downloaded)


def test_round5_state_keeps_non_brandeis_agents_non_runnable():
    state = load_json(ROOT / "project-state/legal-methodology-state.json")

    assert state["current_phase"] in {
        "ROUND_5_FIVE_AGENT_SOURCE_QUEUE_PARTIAL_DOWNLOAD_COMPLETE",
        "ROUND_6_MARSHALL_SEMANTIC_CORPUS_COMPLETE",
        "ROUND_7_ISOLATED_AGENT_PARITY_AND_INTAKE_COMPLETE",
        "ROUND_8_BORN_SEMANTIC_CORPUS_COMPLETE",
        "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE",
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }
    assert state["production_integration"] is False
    expert = state["experts"]["zhang_sizhi"]
    assert expert["production_enabled"] is False
    assert expert["chunk_status"].startswith("built_v0.1_")
    assert expert["retrieval_status"] == "bm25_dense_lsa_ready_v0.1"
    assert expert["rule_status"] == "automated_provisional"
    assert expert["integration_status"] == "round12_router_registry_isolated_preview"

    marshall = state["experts"]["marshall"]
    assert marshall["production_enabled"] is False
    assert marshall["skill_status"] in {"corpus_skeleton", "isolated_runnable"}
    if state["current_phase"] in {
        "ROUND_6_MARSHALL_SEMANTIC_CORPUS_COMPLETE",
        "ROUND_7_ISOLATED_AGENT_PARITY_AND_INTAKE_COMPLETE",
        "ROUND_8_BORN_SEMANTIC_CORPUS_COMPLETE",
        "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE",
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }:
        assert marshall["chunk_status"].startswith("built_v0.1_")
        assert marshall["retrieval_status"] == "bm25_dense_lsa_ready_v0.1"
    born = state["experts"]["born"]
    assert born["production_enabled"] is False
    assert born["skill_status"] in {"corpus_skeleton", "isolated_runnable"}
    if state["current_phase"] in {
        "ROUND_8_BORN_SEMANTIC_CORPUS_COMPLETE",
        "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE",
        "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
        "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
    }:
        assert born["chunk_status"].startswith("built_v0.1_")
        assert born["retrieval_status"] == "bm25_dense_lsa_ready_v0.1"
    takano = state["experts"]["takano"]
    assert takano["production_enabled"] is False
    assert takano["skill_status"] in {"corpus_skeleton", "isolated_runnable"}
    if state["current_phase"] == "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE":
        assert takano["chunk_status"].startswith("built_v0.1_")
        assert takano["retrieval_status"] == "bm25_dense_lsa_ready_v0.1"
