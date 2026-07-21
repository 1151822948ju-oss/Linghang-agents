import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILL_DIR = ROOT / "skills/legal-methodology/brandeis-empirical-analysis"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_agent_card_defines_isolated_methodology_boundary():
    card = load_json(SKILL_DIR / "agent-card.json")

    assert card["schema_version"] == "agent-card.v0.2"
    assert card["version"] == "0.2.0"
    assert card["lifecycle_status"] == "isolated_runnable"
    assert card["production_enabled"] is False
    assert card["rule_status"] == "automated_provisional"
    assert card["corpus_version"] == "brandeis-corpus-v0.2"
    assert card["retrieval_stack"]["chunk_count"] >= 500
    assert card["retrieval_stack"]["chunking_strategy"] == "semantic_section_paragraph_sentence_window"
    assert card["retrieval_stack"]["minimum_chunk_tokens"] >= 25
    assert card["retrieval_stack"]["maximum_chunk_tokens"] <= 450
    assert card["retrieval_stack"]["dense_provider"] == "local_lsa_svd"

    prohibited_roles = set(card["not_a_role"])
    assert "current-law retrieval provider" in prohibited_roles
    assert "final-answer generator" in prohibited_roles
    assert "legal conclusion writer" in prohibited_roles

    forbidden = set(card["output_contract"]["forbidden_fields"])
    assert {"final_answer", "legal_conclusion", "binding_law"} <= forbidden


def test_agent_card_has_trigger_stop_and_linghang_chain_rules():
    card = load_json(SKILL_DIR / "agent-card.json")
    policy = card["activation_policy"]

    assert len(policy["trigger_conditions"]) >= 3
    assert len(policy["non_trigger_conditions"]) >= 4
    assert len(policy["stop_conditions"]) >= 4
    assert {item["status"] for item in policy["stop_conditions"]} >= {
        "not_applicable",
        "insufficient_facts",
        "insufficient_sources",
        "partial",
    }

    chain = card["linghang_chain_position"]
    assert "base_current_law_analysis" in chain["runs_after"]
    assert "final_answer_composition" in chain["runs_before"]
    assert "current_law_retrieval_requests" in chain["may_modify"]
    assert "final_answer" in chain["must_not_modify"]
    assert "legal_conclusion" in chain["must_not_modify"]
    assert "production_feature_flags" in chain["must_not_modify"]


def test_methodology_and_template_reference_agent_card_v02():
    methodology = (SKILL_DIR / "methodology.yaml").read_text(encoding="utf-8")
    template = (SKILL_DIR / "reasoning-template.yaml").read_text(encoding="utf-8")
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    domain_schema = (ROOT / "src/legal-methodology/domain/legal_methodology.schema.json").read_text(
        encoding="utf-8"
    )

    assert "version: 0.2.0" in methodology
    assert "status: isolated_runnable" in methodology
    assert "agent_card: agent-card.json" in methodology
    assert "brandeis-corpus-v0.2" in methodology
    assert "bm25_dense_lsa_rule" in methodology
    assert "final_answer" in methodology
    assert "legal_conclusion" in methodology
    assert "binding_law" in methodology
    assert "automated_provisional" in methodology
    assert "approved rules" in methodology.lower()

    assert "template.v0.2.0" in template
    assert "retrieve" in template
    assert "boundary_check" in template
    assert "agent_card_version" in template

    assert "status: isolated_runnable" in skill
    assert "agent-card.json" in skill
    assert "source-map.real-corpus.json" in skill

    assert "isolated_runnable" in domain_schema


def test_round2_state_tracks_schema_completion_without_production_enablement():
    state = load_json(ROOT / "project-state/legal-methodology-state.json")
    brandeis = state["experts"]["brandeis"]

    assert state["current_phase"] in {
        "ROUND_2_BRANDEIS_AGENT_SCHEMA_COMPLETE",
        "ROUND_2_BRANDEIS_SEMANTIC_CHUNKING_REPAIR_COMPLETE",
        "ROUND_3_AGENT_SKELETONS_COMPLETE",
    }
    assert state["production_integration"] is False
    assert not any(state["feature_flags"].values())
    assert brandeis["agent_card_status"] == "brandeis_agent_card_v0.2_complete"
    assert brandeis["methodology_schema_status"] == "v0.2_isolated_contract_complete"
    assert brandeis["skill_status"] == "isolated_runnable"
    assert brandeis["rule_status"] == "automated_provisional"
    assert brandeis["production_enabled"] is False
