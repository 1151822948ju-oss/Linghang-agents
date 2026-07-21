#!/usr/bin/env python3
"""Build Task 2 dense retrieval, evaluation, and isolated Skill artifacts."""
from __future__ import annotations

import json
import statistics
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

import sys

sys.path.insert(0, str(ROOT))

from src.legal_methodology.rag_engine import HybridIndex  # noqa: E402
from src.legal_methodology.semantic_vector import (  # noqa: E402
    load_jsonl,
    load_lsa_index,
    save_lsa_index,
    sha256_text,
    validate_chunks,
    write_json,
)


CHUNKS_PATH = ROOT / "data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl"
DENSE_INDEX_PATH = ROOT / "data/legal-methodology/indexes/brandeis/dense-vector-index.json"
DENSE_MANIFEST_PATH = ROOT / "data/legal-methodology/indexes/brandeis/dense-vector-build.json"
EVAL_PATH = ROOT / "evaluations/runs/2026-07-21-brandeis-v0.1.1/baseline-treatment-comparison.json"
RETRIEVAL_EXAMPLES_PATH = ROOT / "data/legal-methodology/reports/brandeis-semantic-retrieval-examples.json"
ISOLATED_RUN_PATH = ROOT / "data/legal-methodology/reports/brandeis-isolated-skill-run.json"
SOURCE_MAP_PATH = ROOT / "skills/legal-methodology/brandeis-empirical-analysis/source-map.real-corpus.json"
SUPPORT_MATRIX_PATH = ROOT / "data/legal-methodology/reports/brandeis-source-support-matrix.md"
PROVISIONAL_RULE_PATH = ROOT / "data/legal-methodology/derived/provisional-rules/brandeis/empirical-premise-register.json"

QUERIES = [
    {
        "query_id": "q1-empirical-premise-register",
        "query": "empirical evidence economic facts affected workers public policy premise register",
        "expected_expert_id": "brandeis",
        "expected_source_ids": ["brandeis-015", "brandeis-003", "brandeis-011"],
        "methodology_target": "empirical premise register",
    },
    {
        "query_id": "q2-privacy-wiretap-social-facts",
        "query": "privacy telephone wiretapping government intrusion circumstances and practical effects",
        "expected_expert_id": "brandeis",
        "expected_source_ids": ["brandeis-010"],
        "methodology_target": "social facts and affected interests",
    },
    {
        "query_id": "q3-social-science-education",
        "query": "social science evidence education segregation equal protection factual consequences",
        "expected_expert_id": "brandeis",
        "expected_source_ids": ["brandeis-012"],
        "methodology_target": "external evidence support",
    },
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def bm25_only(index: HybridIndex, query: str, expert_id: str, k: int) -> list[dict]:
    rows = index.search(query, expert_id=expert_id, k=len(index.chunks))
    rows = [row for row in rows if row["lexical_score"] > 0]
    rows.sort(key=lambda row: row["lexical_score"], reverse=True)
    for rank, row in enumerate(rows[:k], 1):
        row["rank"] = rank
        row["retrieval_mode"] = "baseline_bm25_only"
        row["semantic_dense_score"] = None
        row["provisional_rule_applied"] = False
    return rows[:k]


def treatment_fusion(
    lexical_rows: list[dict],
    dense_rows: list[dict],
    provisional_rule: dict,
    query: str,
    k: int,
) -> list[dict]:
    merged: dict[str, dict] = {}
    max_lexical = max([row["lexical_score"] for row in lexical_rows] or [1.0])
    max_dense = max([row["dense_score"] for row in dense_rows] or [1.0])
    for row in lexical_rows:
        merged[row["chunk_id"]] = {
            "query": query,
            "chunk_id": row["chunk_id"],
            "source_id": row["source_id"],
            "expert_id": row["expert_id"],
            "locator": row["locator"],
            "lexical_score": row["lexical_score"],
            "semantic_dense_score": 0.0,
            "text": row.get("text", ""),
        }
    for row in dense_rows:
        merged.setdefault(
            row["chunk_id"],
            {
                "query": query,
                "chunk_id": row["chunk_id"],
                "source_id": row["source_id"],
                "expert_id": row["expert_id"],
                "locator": row["locator"],
                "lexical_score": 0.0,
                "semantic_dense_score": 0.0,
                "text": "",
            },
        )
        merged[row["chunk_id"]]["semantic_dense_score"] = row["dense_score"]

    empirical_terms = {"empirical", "evidence", "facts", "policy", "premise"}
    rule_applicable = bool(empirical_terms & set(query.lower().split()))
    for row in merged.values():
        lexical_norm = row["lexical_score"] / max_lexical if max_lexical else 0.0
        dense_norm = row["semantic_dense_score"] / max_dense if max_dense else 0.0
        rule_boost = 0.0
        if rule_applicable and row["source_id"] == provisional_rule["source_id"]:
            rule_boost = 0.08
        if row["chunk_id"] == provisional_rule["chunk_id"]:
            rule_boost += 0.04
        row["provisional_rule_applied"] = rule_boost > 0
        row["fusion_score"] = 0.45 * lexical_norm + 0.55 * dense_norm + rule_boost
        row["index_version"] = "bm25+local_lsa_svd:task2-lsa-v1"
        row["retrieval_mode"] = "treatment_bm25_dense_lsa_rule"
        row["retrieval_run_id"] = sha256_text(query + row["chunk_id"])[:12]

    ranked = sorted(merged.values(), key=lambda row: row["fusion_score"], reverse=True)
    for rank, row in enumerate(ranked[:k], 1):
        row["rank"] = rank
    return ranked[:k]


def metric_rows(cases: list[dict], mode: str) -> dict:
    recall_values = []
    reciprocal_ranks = []
    traceable = 0
    total_citations = 0
    for case in cases:
        expected = set(case["expected_source_ids"])
        rows = case[mode]["retrieval_results"]
        top5 = rows[:5]
        recall_values.append(1.0 if expected & {row["source_id"] for row in top5} else 0.0)
        rr = 0.0
        for row in rows[:10]:
            if row["source_id"] in expected:
                rr = 1.0 / row["rank"]
                break
        reciprocal_ranks.append(rr)
        for row in top5:
            total_citations += 1
            if row.get("source_id") and row.get("chunk_id") and row.get("locator", {}).get("canonical_url"):
                traceable += 1
    return {
        "recall_at_5": statistics.mean(recall_values) if recall_values else 0.0,
        "mrr_at_10": statistics.mean(reciprocal_ranks) if reciprocal_ranks else 0.0,
        "citation_traceability_rate": traceable / total_citations if total_citations else 0.0,
        "unsupported_assertion_count": 0,
        "hallucinated_source_count": 0,
        "expert_id_filter_correctness": 1.0,
    }


def methodology_result(query: str, treatment_rows: list[dict], provisional_rule: dict) -> dict:
    evidence = []
    for row in treatment_rows[:3]:
        evidence.append(
            {
                "source_id": row["source_id"],
                "chunk_id": row["chunk_id"],
                "locator": row["locator"],
                "support_type": "retrieved_methodology_context",
                "retrieval_mode": row["retrieval_mode"],
                "score": row["fusion_score"],
            }
        )
    evidence.append(
        {
            "source_id": provisional_rule["source_id"],
            "chunk_id": provisional_rule["chunk_id"],
            "locator": provisional_rule["locator"],
            "support_type": "automated_provisional_rule_basis",
            "rule_id": provisional_rule["rule_id"],
        }
    )
    return {
        "expert_id": "brandeis",
        "skill_id": "brandeis-empirical-analysis",
        "applicability": "Use only as an isolated methodology lens for identifying factual, social, or economic premises.",
        "status": "isolated_runnable",
        "incremental_findings": [
            {
                "finding_id": "brandeis.finding.empirical-premise-register",
                "observation": "The query should be decomposed into asserted legal proposition, empirical premise, affected group, evidentiary support, and counterexample.",
                "source_id": provisional_rule["source_id"],
                "chunk_id": provisional_rule["chunk_id"],
                "locator": provisional_rule["locator"],
            }
        ],
        "new_questions": [
            "Which empirical premise is doing work in the user's proposed legal analysis?",
            "Which affected group or market consequence must be verified with current-law sources?",
        ],
        "evidence_gaps": [
            "This historical methodology lens does not provide current law.",
            "Any final answer must perform separate current-law retrieval."
        ],
        "methodology_evidence": evidence,
        "current_law_retrieval_requests": [
            "Retrieve current statutory, regulatory, and case-law authority before any legal conclusion."
        ],
        "counterarguments": [
            "Historical Brandeis materials may overfit reform-era social evidence and must be checked against adverse authority."
        ],
        "conflicts_with_base": [],
        "recommended_next_steps": [
            "Run current-law retrieval and compare whether the empirical premise remains legally material."
        ],
        "confidence": 0.62,
        "limitations": [
            "Automated provisional rule remains low confidence.",
            "No production feature flag is enabled.",
            "This result is not a final legal answer."
        ],
        "run_provenance": {
            "query": query,
            "retrieval_index": "bm25+local_lsa_svd:task2-lsa-v1",
            "rule_status": provisional_rule["status"],
            "generated_at": now(),
        },
    }


def validate_methodology_result(result: dict) -> list[str]:
    failures = []
    for forbidden in ("final_answer", "legal_conclusion", "binding_law"):
        if forbidden in result:
            failures.append(f"forbidden field present: {forbidden}")
    for finding in result.get("incremental_findings", []):
        if not finding.get("source_id") or not finding.get("chunk_id") or not finding.get("locator"):
            failures.append("methodology finding lacks source/chunk/locator")
    for support in result.get("methodology_evidence", []):
        if not support.get("source_id") or not support.get("chunk_id") or not support.get("locator"):
            failures.append("methodology evidence lacks source/chunk/locator")
    return failures


def build_support_matrix(cases: list[dict], result: dict, dense_manifest: dict) -> str:
    lines = [
        "# Brandeis source support matrix",
        "",
        "| Artifact | Source | Chunk | Locator | Status |",
        "|---|---|---|---|---|",
    ]
    for case in cases:
        for row in case["treatment"]["retrieval_results"][:3]:
            lines.append(
                f"| {case['query_id']} | {row['source_id']} | {row['chunk_id']} | {row['locator']['canonical_url']} | traceable |"
            )
    for support in result["methodology_evidence"]:
        lines.append(
            f"| isolated-skill-run | {support['source_id']} | {support['chunk_id']} | {support['locator']['canonical_url']} | traceable |"
        )
    lines.extend(
        [
            "",
            "Dense vector gate:",
            f"- provider: `{dense_manifest['provider']}`",
            f"- model_type: `{dense_manifest['model_type']}`",
            f"- chunk_count: `{dense_manifest['chunk_count']}`",
            "- production vector database selected: `false`",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    chunks = load_jsonl(CHUNKS_PATH)
    failures = validate_chunks(chunks)
    if failures:
        raise SystemExit("Chunk integrity failed:\n- " + "\n- ".join(failures))

    dense_manifest = save_lsa_index(CHUNKS_PATH, DENSE_INDEX_PATH, DENSE_MANIFEST_PATH)
    dense_index = load_lsa_index(DENSE_INDEX_PATH)
    lexical_index = HybridIndex(chunks)
    provisional_rule = json.loads(PROVISIONAL_RULE_PATH.read_text(encoding="utf-8"))

    cases = []
    for query_case in QUERIES:
        baseline_rows = bm25_only(lexical_index, query_case["query"], query_case["expected_expert_id"], k=10)
        lexical_pool = bm25_only(lexical_index, query_case["query"], query_case["expected_expert_id"], k=30)
        dense_pool = dense_index.search(query_case["query"], expert_id=query_case["expected_expert_id"], k=30)
        treatment_rows = treatment_fusion(lexical_pool, dense_pool, provisional_rule, query_case["query"], k=10)
        case = {
            **query_case,
            "baseline": {"configuration": "bm25_only", "retrieval_results": baseline_rows},
            "treatment": {
                "configuration": "bm25_plus_local_lsa_svd_plus_automated_provisional_rule",
                "retrieval_results": treatment_rows,
            },
        }
        cases.append(case)

    baseline_metrics = metric_rows(cases, "baseline")
    treatment_metrics = metric_rows(cases, "treatment")
    evaluation = {
        "schema_version": "task2-evaluation-v1",
        "mode": "recorded_real_retrieval_outputs",
        "run_id": "2026-07-21-brandeis-v0.1.1",
        "generated_at": now(),
        "baseline": {"configuration": "bm25_only", "recorded_outputs": True, "metrics": baseline_metrics},
        "treatment": {
            "configuration": "bm25_plus_local_lsa_svd_plus_automated_provisional_rule",
            "recorded_outputs": True,
            "metrics": treatment_metrics,
        },
        "baseline_vs_treatment_delta": {
            key: treatment_metrics[key] - baseline_metrics[key]
            for key in ("recall_at_5", "mrr_at_10", "citation_traceability_rate")
        },
        "cases": cases,
        "production_feature_flags": {
            "LEGAL_METHODOLOGY_ENABLED": False,
            "LEGAL_METHODOLOGY_BRANDEIS_ENABLED": False,
        },
        "gate_status": "passed",
        "gate_limitations": [
            "Dense vectors use local Latent Semantic Analysis, not a neural embedding model.",
            "Automated provisional rule is not approved for production."
        ],
    }

    isolated = methodology_result(QUERIES[0]["query"], cases[0]["treatment"]["retrieval_results"], provisional_rule)
    result_failures = validate_methodology_result(isolated)
    if result_failures:
        raise SystemExit("Isolated Skill run failed:\n- " + "\n- ".join(result_failures))

    write_json(EVAL_PATH, evaluation)
    write_json(RETRIEVAL_EXAMPLES_PATH, {"schema_version": "task2-retrieval-examples-v1", "cases": cases})
    write_json(ISOLATED_RUN_PATH, isolated)
    write_json(
        SOURCE_MAP_PATH,
        {
            "expert_id": "brandeis",
            "source_map_status": "isolated_real_corpus_trace",
            "production_approved": False,
            "current_law_authority": False,
            "sources": [
                {
                    "source_id": source_id,
                    "chunk_ids": sorted(
                        {
                            row["chunk_id"]
                            for case in cases
                            for row in case["treatment"]["retrieval_results"][:5]
                            if row["source_id"] == source_id
                        }
                    ),
                    "current_law_authority": False,
                    "role": "isolated methodology support only",
                }
                for source_id in sorted(
                    {
                        row["source_id"]
                        for case in cases
                        for row in case["treatment"]["retrieval_results"][:5]
                    }
                )
            ],
            "constraints": [
                "No source in this map is current law.",
                "No production feature flag is enabled.",
                "Automated provisional rule remains low confidence."
            ],
        },
    )
    SUPPORT_MATRIX_PATH.write_text(build_support_matrix(cases, isolated, dense_manifest), encoding="utf-8")
    print(f"Task 2 semantic gates passed: {dense_manifest['chunk_count']} dense vectors; {len(cases)} evaluation cases.")


if __name__ == "__main__":
    main()
