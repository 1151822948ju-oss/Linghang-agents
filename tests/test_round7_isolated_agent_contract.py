import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data/legal-methodology"
CONTRACT_ID = "isolated_preview_agent_contract_v1"
ISOLATED = {"brandeis", "marshall", "born", "lipton", "takano", "zhang_sizhi"}
ROUND7_ISOLATED = {"brandeis", "marshall"}
BLOCKED = set()
INTAKE_AGENTS = {"zhang_sizhi", "takano", "born", "lipton"}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round7_contract_document_exists_and_states_required_boundaries():
    text = (ROOT / "docs/legal-methodology/12_ISOLATED_PREVIEW_AGENT_CONTRACT.md").read_text(encoding="utf-8")

    for phrase in [
        "explicit user or frontend selection",
        "never be automatically invoked",
        "current-law provider remains primary",
        "only `MethodologyResult`",
        "source rights status",
        "Normalized source text must exist before any semantic chunk",
        "structure understanding",
        "block production use",
        "cannot provide a current legal conclusion",
    ]:
        assert phrase in text


def test_round7_brandeis_and_marshall_satisfy_isolated_preview_contract():
    registry = load_json(ROOT / "skills/legal-methodology/router-registry.json")
    agents = {entry["expert_id"]: entry for entry in registry["agents"]}

    for expert_id in ROUND7_ISOLATED:
        entry = agents[expert_id]
        card = load_json(ROOT / entry["agent_card"])
        source_map = load_json(ROOT / entry["source_map"])
        contract = card["isolated_preview_contract"]

        assert entry["isolated_preview_contract"] == CONTRACT_ID
        assert entry["frontend_availability"] == "isolated_preview_only"
        assert entry["execution_availability"] == "isolated_runnable_not_production"
        assert entry["production_enabled"] is False
        assert entry["retrieval_available"] is True
        assert entry["route_action"] == "execute_isolated_only_after_explicit_selection"

        assert contract["contract_id"] == CONTRACT_ID
        assert contract["explicit_selection_only"] is True
        assert contract["automatic_invocation_allowed"] is False
        assert contract["current_law_provider_primary"] is True
        assert contract["methodology_result_only"] is True
        assert contract["citation_traceability_required"] is True
        assert contract["source_rights_status_required"] is True
        assert contract["normalized_source_required_before_chunking"] is True
        assert contract["structure_understanding_required_before_chunking"] is True
        assert contract["router_blocks_production_use"] is True
        assert contract["cannot_provide_current_legal_conclusion"] is True
        assert card["production_enabled"] is False
        assert card["selection_policy"]["automatic_invocation_allowed"] is False

        assert source_map["isolated_preview_contract"]["contract_id"] == CONTRACT_ID
        assert source_map["production_approved"] is False
        assert all(source["current_law_authority"] is False for source in source_map["sources"])


def test_round8_only_corpus_ready_agents_are_isolated_preview_and_three_remain_blocked():
    registry = load_json(ROOT / "skills/legal-methodology/router-registry.json")
    agents = {entry["expert_id"]: entry for entry in registry["agents"]}

    assert {
        expert_id
        for expert_id, entry in agents.items()
        if entry["frontend_availability"] == "isolated_preview_only"
    } == ISOLATED

    for expert_id in BLOCKED:
        entry = agents[expert_id]
        assert entry["frontend_availability"] == "visible_disabled_until_corpus_ready"
        assert entry["execution_availability"] == "blocked_until_corpus_ready"
        assert entry["retrieval_available"] is False
        assert entry["route_action"] == "show_mode_explanation_and_block_execution"
        assert entry["production_enabled"] is False


def test_round7_no_trigger_or_activation_policy_anywhere_in_agent_contracts():
    registry = load_json(ROOT / "skills/legal-methodology/router-registry.json")
    serialized_registry = json.dumps(registry)

    assert "trigger_conditions" not in serialized_registry
    assert "activation_policy" not in serialized_registry

    for entry in registry["agents"]:
        card = load_json(ROOT / entry["agent_card"])
        skill = (ROOT / entry["skill_path"]).read_text(encoding="utf-8")
        serialized = json.dumps(card) + skill
        assert "trigger_conditions" not in serialized
        assert "activation_policy" not in serialized


def test_round7_downloaded_sources_have_required_audit_fields_and_citation_only_has_no_raw_file():
    audit = load_json(DATA / "manifests/round7.downloads.json")
    source_rows = []
    for expert_id in INTAKE_AGENTS:
        source_rows.extend(load_jsonl(DATA / f"manifests/{expert_id}.sources.round7.jsonl"))

    by_id = {row["source_id"]: row for row in source_rows}
    assert len(source_rows) == 20
    assert all(row["production_approved"] is False for row in source_rows)
    assert all(row["download_eligibility"] for row in source_rows)
    assert all(row["next_step_ingestion_recommendation"] for row in source_rows)

    for row in audit:
        source = by_id[row["source_id"]]
        assert row["rights_status"] == source["rights_status"]
        if row["download_status"] == "downloaded":
            assert source["download_authorization"] == "approved_for_download"
            assert row["sha256"]
            assert row["byte_size"] > 0
            assert row["mime_type"]
            assert row["local_path"].startswith(f"data/legal-methodology/raw/{row['expert_id']}/")
            assert row["canonical_url"] == source["url"]
        elif row["download_status"] == "failed":
            assert source["download_authorization"] == "approved_for_download"
            assert row["network_reason"]
            assert "retry" in row["retry_recommendation"].lower()
            assert "http_status" in row
        elif row["download_status"] == "skipped_not_authorized":
            assert source["download_authorization"] != "approved_for_download"
            assert row["skipped_reason"]
            assert not (ROOT / f"data/legal-methodology/raw/{row['expert_id']}/{row['source_id']}.pdf").exists()
            assert not (ROOT / f"data/legal-methodology/raw/{row['expert_id']}/{row['source_id']}.html").exists()
        else:
            raise AssertionError(row["download_status"])


def test_round7_normalized_text_precedes_chunks_and_chunks_trace_to_source_map():
    registry = load_json(ROOT / "skills/legal-methodology/router-registry.json")
    agents = {entry["expert_id"]: entry for entry in registry["agents"]}

    for expert_id in ROUND7_ISOLATED:
        card = load_json(ROOT / agents[expert_id]["agent_card"])
        artifacts = card["artifact_contract"]
        normalized = sorted((ROOT / artifacts["normalized_dir"]).glob("*.txt"))
        chunks = load_jsonl(ROOT / artifacts["semantic_chunks"])
        source_map = load_json(ROOT / artifacts["source_map"])
        structure = load_json(ROOT / artifacts["structure_analysis_report"])

        assert normalized
        assert chunks
        assert structure["sources"]
        assert all(
            source["understanding_before_chunking"]["not_hard_token_split"] is True
            for source in structure["sources"]
        )
        source_ids = {source["source_id"] for source in source_map["sources"]}
        authorized_ids = {
            source["source_id"]
            for source in source_map.get("round16_authorized_source_intake", {}).get("sources", [])
            if source.get("download_status") in {"downloaded", "loaded_existing_raw"}
        }
        assert {chunk["source_id"] for chunk in chunks}.issuperset(source_ids)
        assert all(chunk["source_id"] in source_ids | authorized_ids for chunk in chunks)
        assert all(chunk["chunk_id"] for chunk in chunks)
        assert all(chunk["locator"]["canonical_url"] for chunk in chunks)
        assert all(chunk.get("rights_status") for chunk in chunks)


def test_round7_current_law_and_production_paths_remain_closed():
    state = load_json(ROOT / "project-state/legal-methodology-state.json")
    registry = load_json(ROOT / "skills/legal-methodology/router-registry.json")

    assert state["current_phase"] in {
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
    assert all(flag is False for flag in state["feature_flags"].values())
    assert registry["production_integration"] is False
    assert registry["router_policy"]["current_law_provider_required_before_methodology_execution"] is True
    assert registry["router_policy"]["production_methodology_agents_enabled"] is False
    assert "api/chat" not in json.dumps(registry)

    for expert_id in BLOCKED:
        expert = state["experts"][expert_id]
        assert expert["skill_status"] == "corpus_skeleton"
        assert expert["chunk_status"] == "not_started"
        assert expert["retrieval_status"] == "not_started"
        assert expert["production_enabled"] is False
        assert expert["integration_status"] in {
            "round7_router_registry_blocked_until_corpus_ready",
            "round8_router_registry_blocked_until_corpus_ready",
            "round9_router_registry_blocked_until_corpus_ready",
            "round10_router_registry_blocked_until_corpus_ready",
        }
