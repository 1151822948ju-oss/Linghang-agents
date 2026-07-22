import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
REGISTRY_PATH = ROOT / "skills/legal-methodology/router-registry.json"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_router_registry_uses_explicit_selection_only():
    registry = load_json(REGISTRY_PATH)
    policy = registry["router_policy"]

    assert registry["schema_version"] == "methodology-router-registry.v0.1"
    assert registry["production_integration"] is False
    assert policy["selection_mode"] == "explicit_user_or_frontend_mode_selection"
    assert policy["automatic_invocation_allowed"] is False
    assert policy["frontend_must_show_mode_explanations"] is True
    assert policy["current_law_provider_required_before_methodology_execution"] is True
    assert policy["final_answer_composer_remains_linghang_main_chain"] is True


def test_router_registry_covers_all_six_agents_with_mode_explanations():
    registry = load_json(REGISTRY_PATH)
    agents = {entry["expert_id"]: entry for entry in registry["agents"]}

    assert set(agents) == {"brandeis", "zhang_sizhi", "takano", "marshall", "born", "lipton"}
    for entry in agents.values():
        assert entry["selection_mode"] == "explicit_user_or_frontend_mode_selection"
        assert entry["production_enabled"] is False
        assert entry["mode_explanation"]["summary"]
        assert len(entry["mode_explanation"]["best_for"]) >= 3
        assert len(entry["mode_explanation"]["not_for"]) >= 3
        assert entry["agent_card"].endswith("agent-card.json")
        assert entry["skill_path"].endswith("SKILL.md")


def test_router_registry_blocks_skeleton_agents_until_corpus_ready():
    registry = load_json(REGISTRY_PATH)
    agents = {entry["expert_id"]: entry for entry in registry["agents"]}

    assert agents["brandeis"]["retrieval_available"] is True
    assert agents["brandeis"]["frontend_availability"] == "isolated_preview_only"
    assert agents["brandeis"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert agents["marshall"]["retrieval_available"] is True
    assert agents["marshall"]["frontend_availability"] == "isolated_preview_only"
    assert agents["marshall"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["marshall"]["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert agents["born"]["retrieval_available"] is True
    assert agents["born"]["frontend_availability"] == "isolated_preview_only"
    assert agents["born"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["born"]["route_action"] == "execute_isolated_only_after_explicit_selection"

    assert agents["lipton"]["retrieval_available"] is True
    assert agents["lipton"]["frontend_availability"] == "isolated_preview_only"
    assert agents["lipton"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["lipton"]["route_action"] == "execute_isolated_only_after_explicit_selection"

    assert agents["takano"]["retrieval_available"] is True
    assert agents["takano"]["frontend_availability"] == "isolated_preview_only"
    assert agents["takano"]["execution_availability"] == "isolated_runnable_not_production"
    assert agents["takano"]["route_action"] == "execute_isolated_only_after_explicit_selection"

    entry = agents["zhang_sizhi"]
    assert entry["retrieval_available"] is True
    assert entry["lifecycle_status"] == "isolated_runnable"
    assert entry["frontend_availability"] == "isolated_preview_only"
    assert entry["execution_availability"] == "isolated_runnable_not_production"
    assert entry["route_action"] == "execute_isolated_only_after_explicit_selection"
    assert entry["production_enabled"] is False


def test_current_agent_cards_do_not_use_trigger_condition_contracts():
    registry = load_json(REGISTRY_PATH)

    for entry in registry["agents"]:
        card = load_json(ROOT / entry["agent_card"])
        serialized = json.dumps(card)

        assert "activation_policy" not in card
        assert "trigger_conditions" not in serialized
        assert "non_trigger_conditions" not in serialized
        assert "stop_conditions" not in serialized
        assert card["selection_policy"]["automatic_invocation_allowed"] is False
