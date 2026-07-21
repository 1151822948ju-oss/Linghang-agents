"""Build Round 3 skeletons for the remaining legal methodology agents.

The generated files are intentionally non-runnable. They establish source
families, agent-card contracts, explicit mode-selection metadata, and safety
boundaries for later corpus work.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills/legal-methodology"
MANIFESTS = ROOT / "data/legal-methodology/manifests"
REPORTS = ROOT / "data/legal-methodology/reports"
RUN_AT = "2026-07-21T19:30:00+00:00"

COMMON_CHAIN = {
    "runs_after": [
        "user_intent_and_fact_collection",
        "jurisdiction_routing",
        "base_current_law_analysis",
        "source_inventory_collection",
    ],
    "runs_before": ["final_answer_composition", "lawyer_referral_or_document_packaging"],
    "may_modify": [
        "methodology_observations",
        "evidence_gap_list",
        "counterargument_list",
        "current_law_retrieval_requests",
        "confidence_downgrade_reasons",
    ],
    "must_not_modify": [
        "jurisdiction_determination",
        "binding_rule_statement",
        "legal_conclusion",
        "final_answer",
        "production_feature_flags",
    ],
}

OUTPUT_CONTRACT = {
    "type": "MethodologyResult",
    "required_fields": [
        "expert_id",
        "skill_id",
        "applicability",
        "status",
        "incremental_findings",
        "new_questions",
        "evidence_gaps",
        "methodology_evidence",
        "current_law_retrieval_requests",
        "counterarguments",
        "conflicts_with_base",
        "recommended_next_steps",
        "confidence",
        "limitations",
        "run_provenance",
    ],
    "forbidden_fields": ["final_answer", "legal_conclusion", "binding_law"],
    "traceability_requirement": "Every methodology observation must carry source_id, chunk_id, and locator after corpus ingestion. Skeleton sources are not executable evidence.",
}

AGENTS = [
    {
        "expert_id": "zhang_sizhi",
        "slug": "zhang-sizhi-rights-procedure",
        "display_name": "Zhang Sizhi rights-and-procedure methodology agent",
        "short_role": "Preserve procedural objections, rights claims, defense ethics, and state-power checks in legally difficult cases.",
        "method_axes": [
            "procedure",
            "defense_right",
            "state_power",
            "evidence_threshold",
            "lawyer_ethics",
            "record_preservation",
            "appeal",
            "human_dignity",
        ],
        "best_for": [
            "A dispute turns on procedural fairness, defense rights, evidence sufficiency, or state-power constraints.",
            "The user needs to separate legal responsibility from political or moral characterization.",
            "The answer needs a record-preservation or appeal-oriented issue map.",
        ],
        "not_for": [
            "The request is a pure statute lookup with no procedural or rights-method issue.",
            "The user asks for private case files, client materials, or non-public archives.",
            "The answer requires current Chinese law retrieval before any methodology comparison.",
        ],
        "sources": [
            ("primary", "Published defenses, agency statements, appeals, memoirs, interviews, speeches, and articles by Zhang Sizhi", "rights-procedure primary writings"),
            ("case_result", "Public judgments, rulings, and official records for cases connected to Zhang Sizhi's defense or representation", "case outcome and procedural posture"),
            ("secondary_context", "Chinese lawyer-system history, criminal defense history, legal scholarship on rights defense, and critiques of Zhang's method", "historical and critical context"),
        ],
    },
    {
        "expert_id": "takano",
        "slug": "takano-criminal-evidence",
        "display_name": "Takano criminal-evidence and trial-technique methodology agent",
        "short_role": "Map criminal case theory, proof propositions, witness credibility, cross-examination, and reasonable doubt.",
        "method_axes": [
            "case_theory",
            "proof_proposition",
            "witness_credibility",
            "cross_examination",
            "reasonable_doubt",
            "opening_statement",
            "closing_argument",
            "trial_sequence",
        ],
        "best_for": [
            "The answer needs a defense theory, proof map, or reasonable-doubt structure.",
            "The user asks how testimony, contradictions, or witness credibility should be tested.",
            "The case needs trial-stage sequencing from opening through cross-examination and closing.",
        ],
        "not_for": [
            "The dispute is not criminal or evidence-centered.",
            "The user asks for jurisdiction-specific evidentiary admissibility without current-law retrieval.",
            "The request would require non-public criminal files or personal witness data.",
        ],
        "sources": [
            ("primary", "Takano's published trial-technique books, official articles, lectures, training materials, and public case analyses", "criminal defense primary teaching"),
            ("case_result", "Public judgments, acquittal records, disputed-case records, and court responses to defense strategies", "case outcome and evidence structure"),
            ("secondary_context", "Japanese criminal procedure, lay-judge system research, witness psychology, adversarial advocacy studies, and critiques", "trial-system context and critique"),
        ],
    },
    {
        "expert_id": "marshall",
        "slug": "marshall-strategic-litigation",
        "display_name": "Thurgood Marshall strategic-litigation methodology agent",
        "short_role": "Plan test-case sequencing, factual record building, adverse-precedent control, and institutional-change litigation.",
        "method_axes": [
            "impact_litigation",
            "test_case",
            "precedent_sequence",
            "fact_pattern_selection",
            "institutional_change",
            "adverse_precedent",
            "social_science",
            "remedy_and_enforcement",
        ],
        "best_for": [
            "The user asks how a sequence of cases can change a rule or institution over time.",
            "The analysis needs test-case selection, factual record design, or adverse-precedent risk control.",
            "The answer needs to distinguish single-case relief from scalable institutional change.",
        ],
        "not_for": [
            "The user only needs an immediate single-case answer.",
            "No current-law or jurisdiction-specific baseline exists.",
            "The request asks the agent to guarantee a court strategy or outcome.",
        ],
        "sources": [
            ("primary", "NAACP Legal Defense Fund materials, Marshall briefs, oral argument records, speeches, memoirs, and archive guides", "strategic-litigation primary sources"),
            ("case_result", "Gaines, Sipuel, Sweatt, McLaurin, Brown, and related Supreme Court opinions and procedural histories", "precedent sequence"),
            ("secondary_context", "Strategic litigation history, civil-rights legal scholarship, social-science evidence studies, and critiques of implementation limits", "strategy context and critique"),
        ],
    },
    {
        "expert_id": "born",
        "slug": "born-cross-border-arbitration",
        "display_name": "Gary Born cross-border arbitration methodology agent",
        "short_role": "Structure arbitration agreement, seat, governing-law, jurisdiction, non-signatory, interim-measure, award, and enforcement issues.",
        "method_axes": [
            "arbitration_agreement",
            "seat",
            "governing_law",
            "jurisdiction",
            "non_signatory",
            "arbitrability",
            "interim_measure",
            "procedure",
            "award",
            "set_aside",
            "recognition",
            "enforcement",
        ],
        "best_for": [
            "The user has a cross-border contract, arbitration clause, seat, institution, enforcement, or non-signatory issue.",
            "The answer needs to separate arbitral jurisdiction from court jurisdiction and enforcement venue.",
            "The analysis needs a treaty/rules/source-of-law checklist before current-law advice.",
        ],
        "not_for": [
            "The dispute is purely domestic and has no arbitration clause or award issue.",
            "The request asks for copyrighted treatise text rather than public-source methodology.",
            "Current treaty, institutional-rule, or seat-law retrieval has not yet been performed.",
        ],
        "sources": [
            ("primary", "Born's public lectures, public articles, interviews, conference talks, course descriptions, and rights-permitted excerpts", "public arbitration methodology"),
            ("case_result", "New York Convention cases, Model Law cases, seat-court cases, enforcement decisions, and public award materials", "arbitration outcome and enforcement"),
            ("secondary_context", "New York Convention, UNCITRAL instruments, institutional rules, conflict-of-laws materials, book reviews, and arbitration scholarship", "treaty and institutional context"),
        ],
    },
    {
        "expert_id": "lipton",
        "slug": "lipton-corporate-governance",
        "display_name": "Martin Lipton corporate-governance and transaction-strategy methodology agent",
        "short_role": "Analyze board control, fiduciary duties, takeover defense, poison pills, activism, long-term value, and transaction leverage.",
        "method_axes": [
            "board_control",
            "fiduciary_duty",
            "hostile_takeover",
            "poison_pill",
            "activist_shareholder",
            "long_term_value",
            "deal_timetable",
            "negotiation_leverage",
        ],
        "best_for": [
            "The user asks about board power, takeover defense, activist pressure, or corporate transaction strategy.",
            "The analysis needs to map fiduciary-duty risk against deal timing, voting, financing, and negotiation leverage.",
            "The answer needs both board-centered and shareholder-centered counterarguments.",
        ],
        "not_for": [
            "The request is a pure corporate filing or disclosure-format task.",
            "No company, transaction, jurisdiction, or governance posture is known.",
            "The answer requires current Delaware, SEC, or exchange-rule retrieval first.",
        ],
        "sources": [
            ("primary", "Wachtell public memoranda, Lipton public governance articles, public speeches, interviews, and forum posts", "governance primary writings"),
            ("case_result", "Delaware takeover-defense, poison-pill, fiduciary-duty, activist, and transaction-timing decisions", "corporate case outcome"),
            ("secondary_context", "Shareholder-rights critiques, proxy-advisor positions, institutional-investor materials, SEC materials, and academic governance scholarship", "market and critique context"),
        ],
    },
]


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def build_template() -> None:
    write_json(
        SKILLS / "agent-card.template.json",
        {
            "schema_version": "agent-card.v0.3",
            "required_top_level_fields": [
                "agent_id",
                "expert_id",
                "display_name",
                "version",
                "lifecycle_status",
                "production_enabled",
                "rule_status",
                "corpus_version",
                "retrieval_stack",
                "primary_role",
                "not_a_role",
                "linghang_chain_position",
                "frontend_mode",
                "selection_policy",
                "required_inputs",
                "output_contract",
                "method_axes",
                "negative_boundaries",
                "evaluation_gates",
            ],
            "allowed_lifecycle_status": ["corpus_skeleton", "isolated_runnable", "production_enabled"],
            "router_policy": "Agents are selected only through explicit user or frontend mode selection. The router must not auto-invoke methodology agents from inferred user intent.",
            "round3_requirement": "Non-Brandeis agents remain corpus_skeleton until rights review, source ingestion, chunking, index build, and isolated evaluation pass.",
        },
    )


def agent_card(agent: dict) -> dict:
    return {
        "schema_version": "agent-card.v0.3",
        "agent_id": f"methodology.{agent['expert_id']}",
        "expert_id": agent["expert_id"],
        "display_name": agent["display_name"],
        "version": "0.3.0-skeleton",
        "lifecycle_status": "corpus_skeleton",
        "production_enabled": False,
        "rule_status": "not_started",
        "corpus_version": f"{agent['expert_id']}-corpus-skeleton-v0.1",
        "retrieval_stack": {
            "chunk_count": 0,
            "chunking_strategy": "semantic_section_paragraph_sentence_window_planned",
            "bm25_manifest": None,
            "dense_manifest": None,
            "dense_provider": None,
            "fusion_mode": None,
            "source_map": f"skills/legal-methodology/{agent['slug']}/source-map.skeleton.json",
        },
        "primary_role": agent["short_role"],
        "frontend_mode": {
            "mode_id": f"methodology.{agent['expert_id']}",
            "display_label": agent["display_name"],
            "user_facing_summary": agent["short_role"],
            "best_for": agent["best_for"],
            "not_for": agent["not_for"],
            "availability": "visible_disabled_until_corpus_ready",
            "disabled_reason": "Round 3 created only source skeletons. This mode needs rights review, source ingestion, semantic chunking, indexing, and isolated evaluation before execution.",
        },
        "not_a_role": [
            "current-law retrieval provider",
            "jurisdiction resolver",
            "final-answer generator",
            "legal conclusion writer",
            "historical-persona simulator",
        ],
        "linghang_chain_position": COMMON_CHAIN,
        "selection_policy": {
            "selection_mode": "explicit_user_or_frontend_mode_selection",
            "automatic_invocation_allowed": False,
            "router_may_suggest_mode": True,
            "router_must_respect_user_selection": True,
            "execution_availability": "blocked_until_corpus_ready",
            "pre_execution_checks": [
                {"id": "selected-mode", "status": "required", "description": "Proceed only when the user or frontend explicitly selects this methodology mode."},
                {"id": "no-source-corpus", "status": "insufficient_sources", "description": "Block execution because Round 3 only creates source skeletons and no executable corpus."},
                {"id": "current-law-needed-first", "status": "partial", "description": "Defer methodology comparison when current-law retrieval is needed first."},
                {"id": "private-or-restricted-material", "status": "not_applicable", "description": "Block when the requested source would require non-public or restricted materials."},
            ],
        },
        "required_inputs": [
            "jurisdiction",
            "procedural_stage",
            "user_goal",
            "known_facts",
            "source_inventory",
            "base_legal_analysis",
        ],
        "optional_inputs": ["opposing_materials", "time_period", "institutional_context"],
        "output_contract": OUTPUT_CONTRACT,
        "method_axes": agent["method_axes"],
        "negative_boundaries": [
            "Do not treat skeleton sources as retrievable evidence.",
            "Do not produce final legal advice, current-law conclusions, or binding-law claims.",
            "Do not simulate the historical lawyer's personality or guarantee an outcome.",
            "Do not ingest private, restricted, or copyright-protected materials without rights review.",
        ],
        "evaluation_gates": [
            "source_family_completeness",
            "rights_review_required",
            "source_chunk_locator_integrity",
            "forbidden_field_absence",
            "production_flag_disabled",
            "rule_status_not_approved",
        ],
    }


def source_rows(agent: dict) -> list[dict]:
    rows = []
    for index, (category, description, method_note) in enumerate(agent["sources"], 1):
        rows.append(
            {
                "source_id": f"{agent['expert_id']}-skeleton-{index:02d}",
                "expert_id": agent["expert_id"],
                "round": "round3",
                "source_category": category,
                "description": description,
                "method_note": method_note,
                "source_status": "skeleton_only",
                "rights_status": "not_reviewed",
                "ingestion_status": "not_started",
                "chunk_count": 0,
                "locator_required_before_ingestion": True,
                "created_at": RUN_AT,
            }
        )
    return rows


def source_map(agent: dict, rows: list[dict]) -> dict:
    return {
        "schema_version": "source-map.skeleton.v0.1",
        "expert_id": agent["expert_id"],
        "corpus_version": f"{agent['expert_id']}-corpus-skeleton-v0.1",
        "production_approved": False,
        "current_law_authority": False,
        "source_map_status": "round3_skeleton_no_chunks",
        "sources": [
            {
                "source_id": row["source_id"],
                "category": row["source_category"],
                "role": row["method_note"],
                "chunk_ids": [],
                "current_law_authority": False,
            }
            for row in rows
        ],
        "limitations": [
            "Skeleton sources are planning records only.",
            "No chunk, index, or retrieval result exists for this agent yet.",
            "Any future ingestion requires rights review and locator verification.",
        ],
    }


def skill_md(agent: dict) -> str:
    axes = "\n".join(f"- {axis}" for axis in agent["method_axes"])
    return f"""# {agent['display_name']}

status: corpus_skeleton
production_enabled: false
rule_status: not_started

## Role

{agent['short_role']}

## Round 3 Boundary

This skill directory is a non-runnable skeleton. It defines source families,
method axes, explicit frontend mode-selection metadata, and output prohibitions for future corpus
work. It must not be called as a retrieval-backed agent until rights review,
source ingestion, semantic chunking, indexing, and isolated evaluation pass.

## Method Axes

{axes}

## Forbidden Outputs

- final_answer
- legal_conclusion
- binding_law
- current-law authority claims based on skeleton sources
"""


def build_agent(agent: dict) -> None:
    skill_dir = SKILLS / agent["slug"]
    rows = source_rows(agent)
    write_json(skill_dir / "agent-card.json", agent_card(agent))
    write_json(skill_dir / "source-map.skeleton.json", source_map(agent, rows))
    (skill_dir / "SKILL.md").write_text(skill_md(agent), encoding="utf-8")
    write_jsonl(MANIFESTS / f"{agent['expert_id']}.sources.skeleton.jsonl", rows)


def build_report() -> None:
    rows = [
        "# Round 3 Agent Skeletons Report",
        "",
        f"Generated: {RUN_AT}",
        "",
        "Round 3 creates non-runnable skeletons for the five non-Brandeis methodology agents.",
        "Each skeleton has a machine-readable agent card, source-map skeleton, source-family manifest, and SKILL boundary file.",
        "Agent cards use explicit frontend/user mode selection metadata rather than automatic invocation rules.",
        "",
        "| Expert | Skill directory | Source families | Lifecycle | Production |",
        "|---|---|---:|---|---|",
    ]
    for agent in AGENTS:
        rows.append(
            f"| {agent['display_name']} | `skills/legal-methodology/{agent['slug']}` | 3 | corpus_skeleton | false |"
        )
    rows += [
        "",
        "Shared boundaries:",
        "",
        "- No Round 3 skeleton is runnable.",
        "- No skeleton has chunks, BM25, dense vectors, approved rules, or production feature flags.",
        "- Each skeleton separates primary/source-author material, case-result material, and secondary/context/critique material.",
        "- Future rounds must perform rights review, locator verification, semantic chunking, indexing, and isolated evaluation before any lifecycle upgrade.",
    ]
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "round3-agent-skeletons-report.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main() -> None:
    build_template()
    for agent in AGENTS:
        build_agent(agent)
    build_report()
    print(json.dumps({"agents": len(AGENTS), "source_skeletons": len(AGENTS) * 3, "status": "round3_skeletons_built"}))


if __name__ == "__main__":
    main()
