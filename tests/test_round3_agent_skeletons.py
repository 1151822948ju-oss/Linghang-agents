import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILLS = ROOT / "skills/legal-methodology"
MANIFESTS = ROOT / "data/legal-methodology/manifests"

AGENTS = {
    "zhang_sizhi": "zhang-sizhi-rights-procedure",
    "takano": "takano-criminal-evidence",
    "marshall": "marshall-strategic-litigation",
    "born": "born-cross-border-arbitration",
    "lipton": "lipton-corporate-governance",
}
STILL_SKELETON_AGENTS = {}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_round3_agent_card_template_exists():
    template = load_json(SKILLS / "agent-card.template.json")

    assert template["schema_version"] == "agent-card.v0.3"
    assert "corpus_skeleton" in template["allowed_lifecycle_status"]
    assert "isolated_runnable" in template["allowed_lifecycle_status"]
    assert "production_enabled" in template["allowed_lifecycle_status"]
    assert "round3_requirement" in template
    assert "selection_policy" in template["required_top_level_fields"]
    assert "frontend_mode" in template["required_top_level_fields"]
    assert "activation_policy" not in template["required_top_level_fields"]


def test_non_brandeis_agent_skeletons_have_safe_boundaries():
    for expert_id, slug in STILL_SKELETON_AGENTS.items():
        skill_dir = SKILLS / slug
        card = load_json(skill_dir / "agent-card.json")
        source_map = load_json(skill_dir / "source-map.skeleton.json")
        skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")

        assert card["expert_id"] == expert_id
        assert card["schema_version"] == "agent-card.v0.3"
        assert card["lifecycle_status"] == "corpus_skeleton"
        assert card["production_enabled"] is False
        assert card["rule_status"] == "not_started"
        assert card["frontend_mode"]["availability"] == "visible_disabled_until_corpus_ready"
        assert card["selection_policy"]["selection_mode"] == "explicit_user_or_frontend_mode_selection"
        assert card["selection_policy"]["automatic_invocation_allowed"] is False
        assert card["selection_policy"]["execution_availability"] == "blocked_until_corpus_ready"
        assert "activation_policy" not in card
        assert card["retrieval_stack"]["chunk_count"] == 0
        assert card["retrieval_stack"]["bm25_manifest"] is None
        assert card["retrieval_stack"]["dense_manifest"] is None
        assert {"final_answer", "legal_conclusion", "binding_law"} <= set(
            card["output_contract"]["forbidden_fields"]
        )
        assert "final-answer generator" in card["not_a_role"]
        assert "current-law retrieval provider" in card["not_a_role"]
        assert len(card["method_axes"]) >= 8

        assert source_map["expert_id"] == expert_id
        assert source_map["production_approved"] is False
        assert source_map["current_law_authority"] is False
        assert all(not row["chunk_ids"] for row in source_map["sources"])
        assert all(row["current_law_authority"] is False for row in source_map["sources"])

        assert "status: corpus_skeleton" in skill
        assert "production_enabled: false" in skill
        assert "final_answer" in skill

    marshall = load_json(SKILLS / "marshall-strategic-litigation/agent-card.json")
    assert marshall["expert_id"] == "marshall"
    assert marshall["production_enabled"] is False
    assert marshall["lifecycle_status"] in {"corpus_skeleton", "isolated_runnable"}
    born = load_json(SKILLS / "born-cross-border-arbitration/agent-card.json")
    assert born["expert_id"] == "born"
    assert born["production_enabled"] is False
    assert born["lifecycle_status"] in {"corpus_skeleton", "isolated_runnable"}


def test_round3_source_skeletons_cover_required_categories():
    required = {"primary", "case_result", "secondary_context"}
    for expert_id in AGENTS:
        rows = load_jsonl(MANIFESTS / f"{expert_id}.sources.skeleton.jsonl")

        assert len(rows) == 3
        assert {row["source_category"] for row in rows} == required
        assert all(row["source_status"] == "skeleton_only" for row in rows)
        assert all(row["rights_status"] == "not_reviewed" for row in rows)
        assert all(row["ingestion_status"] == "not_started" for row in rows)
        assert all(row["chunk_count"] == 0 for row in rows)
        assert all(row["locator_required_before_ingestion"] is True for row in rows)


def test_round3_state_registers_skeleton_agents_without_production():
    state = load_json(ROOT / "project-state/legal-methodology-state.json")

    assert state["current_phase"] in {
        "ROUND_3_AGENT_SKELETONS_COMPLETE",
        "ROUND_4_ROUTER_REGISTRY_COMPLETE",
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
    assert not any(state["feature_flags"].values())
    for expert_id in STILL_SKELETON_AGENTS:
        expert = state["experts"][expert_id]
        assert expert["skill_status"] == "corpus_skeleton"
        assert expert["source_policy_status"] in {
            "rights_review_required",
            "metadata_and_citation_only_pending_rights_review",
            "public_domain_court_opinions_downloaded",
            "round7_rights_review_recorded",
            "round8_rights_review_recorded",
            "round9_rights_review_recorded",
        }
        assert expert["chunk_status"] == "not_started"
        assert expert["retrieval_status"] == "not_started"
        assert expert["rule_status"] == "not_started"
        assert expert["production_enabled"] is False

    marshall = state["experts"]["marshall"]
    assert marshall["production_enabled"] is False
    assert marshall["skill_status"] in {"corpus_skeleton", "isolated_runnable"}
    born = state["experts"]["born"]
    assert born["production_enabled"] is False
    assert born["skill_status"] in {"corpus_skeleton", "isolated_runnable"}
    lipton = state["experts"]["lipton"]
    assert lipton["production_enabled"] is False
    assert lipton["skill_status"] in {"corpus_skeleton", "isolated_runnable"}
    takano = state["experts"]["takano"]
    assert takano["production_enabled"] is False
    assert takano["skill_status"] in {"corpus_skeleton", "isolated_runnable"}
