"""Build Round 4 explicit-selection router registry for legal methodology agents."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills/legal-methodology"
REPORTS = ROOT / "data/legal-methodology/reports"
RUN_AT = "2026-07-21T20:15:00+00:00"

AGENT_PATHS = [
    ("brandeis", "brandeis-empirical-analysis"),
    ("zhang_sizhi", "zhang-sizhi-rights-procedure"),
    ("takano", "takano-criminal-evidence"),
    ("marshall", "marshall-strategic-litigation"),
    ("born", "born-cross-border-arbitration"),
    ("lipton", "lipton-corporate-governance"),
]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def route_action(card: dict) -> str:
    if card["production_enabled"]:
        return "execute_production"
    if card["lifecycle_status"] == "isolated_runnable":
        return "execute_isolated_only_after_explicit_selection"
    return "show_mode_explanation_and_block_execution"


def frontend_availability(card: dict) -> str:
    return card.get("frontend_mode", {}).get("availability", "not_available")


def registry_entry(expert_id: str, slug: str) -> dict:
    card_path = SKILLS / slug / "agent-card.json"
    card = load_json(card_path)
    mode = card["frontend_mode"]
    selection = card["selection_policy"]
    retrieval = card["retrieval_stack"]
    source_map = retrieval["source_map"]

    return {
        "agent_id": card["agent_id"],
        "agent_card": str(card_path.relative_to(ROOT)),
        "corpus_version": card["corpus_version"],
        "display_label": mode["display_label"],
        "execution_availability": selection["execution_availability"],
        "expert_id": expert_id,
        "frontend_availability": frontend_availability(card),
        "lifecycle_status": card["lifecycle_status"],
        "mode_id": mode["mode_id"],
        "mode_explanation": {
            "best_for": mode["best_for"],
            "not_for": mode["not_for"],
            "summary": mode["user_facing_summary"],
        },
        "production_enabled": card["production_enabled"],
        "retrieval_available": bool(retrieval["chunk_count"] and retrieval["bm25_manifest"]),
        "route_action": route_action(card),
        "rule_status": card["rule_status"],
        "selection_mode": selection["selection_mode"],
        "skill_path": f"skills/legal-methodology/{slug}/SKILL.md",
        "source_map": source_map,
    }


def build_registry() -> dict:
    entries = [registry_entry(expert_id, slug) for expert_id, slug in AGENT_PATHS]
    return {
        "schema_version": "methodology-router-registry.v0.1",
        "generated_at": RUN_AT,
        "router_policy": {
            "selection_mode": "explicit_user_or_frontend_mode_selection",
            "automatic_invocation_allowed": False,
            "router_may_suggest_modes": True,
            "frontend_must_show_mode_explanations": True,
            "current_law_provider_required_before_methodology_execution": True,
            "final_answer_composer_remains_linghang_main_chain": True,
        },
        "call_chain": [
            {"step": 1, "id": "frontend_mode_selection", "owner": "frontend", "description": "Show mode explanations and record the user's explicit selected methodology mode."},
            {"step": 2, "id": "fact_and_goal_collection", "owner": "linghang_main_chain", "description": "Collect jurisdiction, procedural stage, user goal, known facts, and source inventory."},
            {"step": 3, "id": "base_current_law_analysis", "owner": "current_law_provider_chain", "description": "Retrieve and compose the jurisdiction-specific legal baseline before methodology review."},
            {"step": 4, "id": "methodology_router", "owner": "router_registry", "description": "Read this registry and the selected agent card; block skeleton agents and allow only eligible isolated runs."},
            {"step": 5, "id": "methodology_agent_result", "owner": "selected_methodology_agent", "description": "Return MethodologyResult only; never final_answer, legal_conclusion, or binding_law."},
            {"step": 6, "id": "final_answer_composition", "owner": "linghang_main_chain", "description": "Merge current law, user facts, and methodology observations into the user-facing answer."},
        ],
        "agents": entries,
        "global_forbidden_outputs": ["final_answer", "legal_conclusion", "binding_law"],
        "production_integration": False,
    }


def build_report(registry: dict) -> None:
    rows = [
        "# Round 4 Methodology Router Registry Report",
        "",
        f"Generated: {RUN_AT}",
        "",
        "Round 4 replaces automatic invocation-style routing with explicit user or frontend mode selection.",
        "The registry is the shared contract for frontend mode cards and backend routing guards.",
        "",
        "## Router Policy",
        "",
        "- The router must not auto-invoke a methodology agent from inferred intent.",
        "- The frontend may show method modes and their explanations.",
        "- The user or frontend selection is required before any methodology agent run.",
        "- Current-law retrieval and base legal analysis must happen before methodology execution.",
        "- The Linghang main chain remains the only final-answer composer.",
        "",
        "## Agent Availability",
        "",
        "| Expert | Frontend availability | Lifecycle | Retrieval | Route action |",
        "|---|---|---|---|---|",
    ]
    for entry in registry["agents"]:
        rows.append(
            f"| {entry['expert_id']} | {entry['frontend_availability']} | {entry['lifecycle_status']} | {str(entry['retrieval_available']).lower()} | {entry['route_action']} |"
        )
    rows += [
        "",
        "## Important Boundary",
        "",
        "The five non-Brandeis modes have not downloaded or ingested large text corpora. They are visible only as disabled explanatory modes until rights review, ingestion, semantic chunking, indexing, and isolated evaluation pass.",
    ]
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "round4-router-registry-report.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main() -> None:
    registry = build_registry()
    write_json(SKILLS / "router-registry.json", registry)
    build_report(registry)
    print(json.dumps({"agents": len(registry["agents"]), "status": "round4_router_registry_built"}))


if __name__ == "__main__":
    main()
