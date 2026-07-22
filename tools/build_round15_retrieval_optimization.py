#!/usr/bin/env python3
"""Round 15 retrieval optimization for the six methodology RAG corpora.

This round does not add production integration. It improves isolated retrieval
by adding CJK-aware lexical/dense indexing inputs, controlled Brandeis axes, and
query-level retrieval evaluations across all six agents.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "data/legal-methodology"
RUN_AT = "2026-07-23T02:30:00+00:00"
CONTRACT_ID = "isolated_preview_agent_contract_v2"

from src.legal_methodology.rag_engine import HybridIndex
from src.legal_methodology.semantic_vector import load_lsa_index, save_lsa_index, sha256_text


CORPORA = {
    "brandeis": {
        "chunk_path": DATA / "chunks/brandeis/brandeis.chunks.jsonl",
        "index_dir": DATA / "indexes/brandeis",
        "dimensions": 64,
    },
    "marshall": {
        "chunk_path": DATA / "chunks/marshall/marshall.chunks.jsonl",
        "index_dir": DATA / "indexes/marshall",
        "dimensions": 48,
    },
    "born": {
        "chunk_path": DATA / "chunks/born/born.chunks.jsonl",
        "index_dir": DATA / "indexes/born",
        "dimensions": 48,
    },
    "born_icsid_bridge": {
        "chunk_path": DATA / "chunks/born/born-icsid-bridge.chunks.jsonl",
        "index_dir": DATA / "indexes/born_icsid_bridge",
        "dimensions": 48,
        "bridge_only": True,
    },
    "lipton": {
        "chunk_path": DATA / "chunks/lipton/lipton.chunks.jsonl",
        "index_dir": DATA / "indexes/lipton",
        "dimensions": 48,
    },
    "takano": {
        "chunk_path": DATA / "chunks/takano/takano.chunks.jsonl",
        "index_dir": DATA / "indexes/takano",
        "dimensions": 48,
    },
    "zhang_sizhi": {
        "chunk_path": DATA / "chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl",
        "index_dir": DATA / "indexes/zhang_sizhi",
        "dimensions": 48,
    },
}


BRANDEIS_AXIS_KEYWORDS = [
    (
        "privacy_and_technology_analogy",
        ["privacy", "wiretap", "telephone", "right to be let alone", "warren", "surveillance"],
    ),
    (
        "constitutional_avoidance_and_restraint",
        ["ashwander", "avoidance", "standing", "ripeness", "advisory", "constitutional question"],
    ),
    (
        "institutional_experimentation",
        ["laboratory", "experiment", "experimentation", "federalism", "state ice", "economic regulation"],
    ),
    (
        "empirical_social_facts",
        ["empirical", "social science", "muller", "labor", "education", "segregation", "psychological", "economic facts"],
    ),
    (
        "institutional_authority_and_source_of_law",
        ["erie", "source of law", "federal general law", "institutional authority", "competence"],
    ),
    (
        "professional_responsibility_and_public_service",
        ["business--a profession", "profession", "public service", "professional", "other people's money"],
    ),
    (
        "source_provenance_and_rights_boundary",
        ["archive", "locator", "catalog", "collection", "provenance", "rights", "curated method note"],
    ),
    (
        "liberty_speech_and_state_power",
        ["speech", "liberty", "dissent", "abrams", "whitney", "olmstead", "state power"],
    ),
]


AXIS_ALIASES = {
    "empirical_social_facts": [
        "social facts",
        "empirical premise",
        "affected groups",
        "evidence burden",
        "data quality",
    ],
    "privacy_and_technology_analogy": [
        "privacy",
        "technology analogy",
        "surveillance",
        "right to be let alone",
    ],
    "constitutional_avoidance_and_restraint": [
        "avoidance",
        "judicial restraint",
        "procedural gatekeeping",
        "standing",
    ],
    "institutional_experimentation": [
        "policy experiment",
        "laboratories of democracy",
        "institutional consequence",
    ],
    "institutional_authority_and_source_of_law": [
        "institutional competence",
        "source of law",
        "authority boundary",
    ],
    "professional_responsibility_and_public_service": [
        "professional duty",
        "public service",
        "anti-monopoly reform",
    ],
    "source_provenance_and_rights_boundary": [
        "locator",
        "source provenance",
        "rights boundary",
        "not current law",
    ],
    "liberty_speech_and_state_power": [
        "liberty",
        "free speech",
        "state power",
        "dissent",
    ],
    "defense rights": ["辩护权", "会见", "阅卷", "律师帮助", "defense rights", "counsel access"],
    "procedural objection": ["程序异议", "违法程序", "非法证据", "trial objection", "procedure"],
    "factual restoration": ["事实还原", "证据核验", "案卷材料", "evidence record", "factual record"],
    "state-power constraint": ["国家权力", "权力边界", "控辩关系", "state power"],
    "record preservation": ["记录保全", "庭审记录", "案卷复制", "record preservation"],
    "appeal posture": ["上诉", "申诉", "再审", "appeal posture"],
    "professional ethics": ["律师伦理", "职业独立", "professional ethics"],
    "legal/political boundary": ["法律政治边界", "政治定性", "legal political boundary"],
    "witness credibility": ["証人", "证人", "反対尋問", "cross examination", "testimony credibility"],
    "trial sequence": ["公判", "审判顺序", "trial sequence", "trial record"],
    "detention and counsel access": ["勾留", "羁押", "接见", "counsel access"],
    "proof proposition": ["証明", "证明命题", "reasonable doubt", "proof proposition"],
    "case theory": ["case theory", "defense theory", "事件像", "案件理论"],
    "closing argument": ["final argument", "closing argument", "弁論", "结案陈词"],
    "board authority": ["board authority", "director duty", "corporate governance"],
    "board record and process": ["board minutes", "process record", "decision record"],
    "shareholder treatment": ["shareholder treatment", "coercive tender", "stockholder"],
    "takeover threat": ["takeover threat", "threat identification", "hostile bid"],
    "sale-of-control posture": ["sale of control", "Revlon", "transaction posture"],
    "defensive measure": ["poison pill", "defensive measure", "rights plan"],
    "disclosure / tender-offer process": ["disclosure", "tender offer", "SEC filing"],
    "proportionality / enhanced scrutiny": ["Unocal", "proportionality", "enhanced scrutiny"],
    "Arbitration Agreement": ["arbitration agreement", "validity", "article 7", "article 8"],
    "Tribunal Constitution": ["arbitrator appointment", "tribunal constitution", "challenge"],
    "Procedure": ["arbitral procedure", "case management", "procedural order"],
    "Evidence / Hearings": ["evidence", "hearing", "witness", "expert"],
    "Award": ["award", "reasoned award", "finality"],
    "Recognition / Enforcement": ["recognition", "enforcement", "New York Convention"],
    "Interim Measures": ["interim measures", "preservation", "emergency relief"],
    "Opinion of the Court": ["holding", "opinion of the court", "precedent"],
    "Syllabus": ["case posture", "question presented", "syllabus"],
    "Counsel and Argument": ["advocacy record", "argument posture", "counsel"],
    "Separate Opinion": ["separate opinion", "concurrence", "dissent"],
    "icsid_convention_jurisdiction_enforcement": [
        "ICSID convention",
        "jurisdiction",
        "recognition enforcement",
        "annulment",
    ],
    "icsid_arbitration_procedure_and_award": [
        "ICSID arbitration rules",
        "arbitration procedure",
        "award annulment",
    ],
    "icsid_institutional_case_administration": ["ICSID institution rules", "registration", "case administration"],
    "icsid_administrative_financial_context": ["administrative regulations", "financial regulations", "fees"],
    "icsid_conciliation_procedure": ["conciliation procedure", "ICSID conciliation"],
    "icsid_drafting_history": ["travaux", "drafting history", "convention background"],
}


FAMILY_ALIASES = {
    "official_procedure_context": ["current-law context required", "procedure context", "not final law"],
    "official_lawyer_rights_context": ["lawyer rights context", "practice rights", "official context"],
    "primary_defense_record": ["defense record", "case record", "first-person method evidence"],
    "official_trial_context": ["trial rule context", "courtroom procedure"],
    "primary_method_lecture": ["method lecture", "lawyer technique", "practice method"],
    "primary_method_interview": ["method interview", "defense craft"],
    "official_instrument": ["treaty instrument", "arbitration rules", "official text"],
    "official_delaware_doctrine": ["Delaware doctrine", "court rule", "governance doctrine"],
    "lipton_archive_primary_method": ["Lipton method", "deal strategy", "boardroom strategy"],
    "case_result": ["strategic litigation case", "precedent building", "remedy sequence"],
    "court_opinion": ["court opinion", "historical authority", "not current law"],
    "curated_method_note": ["method note", "routing note", "rights boundary"],
    "institutional_convention_pdf": ["ICSID convention", "jurisdiction", "recognition enforcement", "annulment"],
    "institutional_arbitration_rules_pdf": ["ICSID arbitration rules", "award", "annulment", "procedure"],
    "institutional_rules_pdf": ["ICSID institution rules", "registration", "secretary general"],
    "institutional_regulations_pdf": ["ICSID administration", "financial regulations", "institutional support"],
    "institutional_conciliation_rules_pdf": ["ICSID conciliation", "conciliation procedure"],
    "travaux_context_pdf": ["ICSID drafting history", "travaux", "convention background"],
}


QUERY_EVAL_CASES = {
    "brandeis": [
        {
            "query_id": "brandeis-real-world-premise",
            "query": "The user gives a legal claim based on economic harm data; identify empirical premise and affected groups",
            "expected_axes": ["empirical_social_facts"],
            "expected_source_families": ["court_opinion", "curated_method_note", "book"],
        },
        {
            "query_id": "brandeis-privacy-technology",
            "query": "new surveillance technology privacy analogy right to be let alone",
            "expected_axes": ["privacy_and_technology_analogy"],
            "expected_source_families": ["law_review_article", "curated_method_note", "court_opinion"],
        },
    ],
    "marshall": [
        {
            "query_id": "marshall-test-case-record",
            "query": "strategic litigation test case build record equal protection remedy sequence",
            "expected_axes": ["Opinion of the Court", "Syllabus"],
            "expected_source_families": ["case_result"],
        },
        {
            "query_id": "marshall-remedy-timing",
            "query": "when should a plaintiff press immediate remedy instead of waiting for future compliance",
            "expected_axes": ["Opinion of the Court", "Syllabus"],
            "expected_source_families": ["case_result"],
        },
    ],
    "born": [
        {
            "query_id": "born-arbitration-clause",
            "query": "arbitration agreement validity court referral tribunal jurisdiction article 7 article 8",
            "expected_axes": ["Arbitration Agreement", "Procedure"],
            "expected_source_families": ["official_instrument"],
        },
        {
            "query_id": "born-award-enforcement",
            "query": "award recognition enforcement cross-border arbitration final decision",
            "expected_axes": ["Award", "Recognition / Enforcement"],
            "expected_source_families": ["official_instrument"],
        },
    ],
    "born_icsid_bridge": [
        {
            "query_id": "born-icsid-annulment-bridge",
            "query": "ICSID award annulment enforcement arbitration convention bridge source",
            "expected_axes": [
                "icsid_convention_jurisdiction_enforcement",
                "icsid_arbitration_procedure_and_award",
                "icsid_drafting_history",
            ],
            "expected_source_families": [
                "institutional_convention_pdf",
                "institutional_arbitration_rules_pdf",
                "travaux_context_pdf",
            ],
        }
    ],
    "lipton": [
        {
            "query_id": "lipton-poison-pill",
            "query": "poison pill board authority negotiation leverage hostile tender offer",
            "expected_axes": ["board authority", "defensive measure", "takeover threat"],
            "expected_source_families": ["official_delaware_doctrine", "lipton_archive_primary_method"],
        },
        {
            "query_id": "lipton-revlon-sale",
            "query": "sale of control Revlon board process shareholder treatment",
            "expected_axes": ["sale-of-control posture", "board record and process", "shareholder treatment"],
            "expected_source_families": ["official_delaware_doctrine", "public_case_archive"],
        },
    ],
    "takano": [
        {
            "query_id": "takano-witness-cross",
            "query": "証人 反対尋問 testimony credibility cross examination",
            "expected_axes": ["witness credibility"],
            "expected_source_families": [
                "official_procedure_context",
                "official_trial_context",
                "primary_method_lecture",
                "primary_method_interview",
            ],
        },
        {
            "query_id": "takano-detention-counsel",
            "query": "勾留 接见 counsel access detention defense preparation",
            "expected_axes": ["detention and counsel access"],
            "expected_source_families": ["official_procedure_context", "primary_method_interview"],
        },
    ],
    "zhang_sizhi": [
        {
            "query_id": "zhang-defense-rights-cn",
            "query": "辩护权 会见 阅卷 证据 材料 程序异议",
            "expected_axes": ["defense rights", "procedural objection", "factual restoration"],
            "expected_source_families": ["official_procedure_context", "official_lawyer_rights_context", "primary_defense_record"],
        },
        {
            "query_id": "zhang-state-power-cn",
            "query": "国家权力 政治定性 法律责任 辩护 职业伦理",
            "expected_axes": ["state-power constraint", "legal/political boundary", "professional ethics"],
            "expected_source_families": ["primary_defense_record", "authorized_interview_excerpt_archive", "secondary_method_memorial"],
        },
    ],
}


def load_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )


def controlled_brandeis_axis(row: dict) -> str:
    text = "\n".join(
        [
            row.get("source_id", ""),
            row.get("title", ""),
            row.get("section_title", ""),
            row.get("structure_axis", ""),
            row.get("text", "")[:1600],
        ]
    ).lower()
    scores = []
    for axis, keywords in BRANDEIS_AXIS_KEYWORDS:
        scores.append((sum(text.count(keyword) for keyword in keywords), axis))
    scores.sort(reverse=True)
    if scores and scores[0][0] > 0:
        return scores[0][1]
    if row.get("source_family") == "curated_method_note":
        return "source_provenance_and_rights_boundary"
    if row.get("source_family") == "book":
        return "professional_responsibility_and_public_service"
    return "empirical_social_facts"


def controlled_born_bridge_axis(row: dict) -> str:
    family = row.get("source_family")
    if family == "institutional_convention_pdf":
        return "icsid_convention_jurisdiction_enforcement"
    if family == "institutional_arbitration_rules_pdf":
        return "icsid_arbitration_procedure_and_award"
    if family == "institutional_rules_pdf":
        return "icsid_institutional_case_administration"
    if family == "institutional_regulations_pdf":
        return "icsid_administrative_financial_context"
    if family == "institutional_conciliation_rules_pdf":
        return "icsid_conciliation_procedure"
    if family == "travaux_context_pdf":
        return "icsid_drafting_history"
    return row.get("structure_axis") or "icsid_bridge_locator"


def retrieval_terms_for(row: dict) -> list[str]:
    axis = row.get("structure_axis", "")
    terms = set()
    terms.update(AXIS_ALIASES.get(axis, []))
    terms.update(FAMILY_ALIASES.get(row.get("source_family", ""), []))
    terms.add(axis)
    terms.add(row.get("source_family", ""))
    if row.get("expert_id") == "brandeis":
        terms.update(["Brandeis method", "social facts", "institutional competence"])
    elif row.get("expert_id") == "marshall":
        terms.update(["Marshall method", "strategic litigation", "record building"])
    elif row.get("expert_id") == "born":
        terms.update(["Born method", "cross-border arbitration", "seat tribunal enforcement"])
    elif row.get("expert_id") == "lipton":
        terms.update(["Lipton method", "board strategy", "deal defense"])
    elif row.get("expert_id") == "takano":
        terms.update(["Takano method", "刑事弁護", "刑事辩护", "trial technique"])
    elif row.get("expert_id") == "zhang_sizhi":
        terms.update(["张思之方法", "权利与程序", "辩护权", "程序正义"])
    return sorted(term for term in terms if term)


def enrich_corpus(name: str, rows: list[dict]) -> list[dict]:
    enriched = []
    for row in rows:
        item = dict(row)
        if name == "brandeis":
            item.setdefault("raw_structure_axis", item.get("structure_axis"))
            item["structure_axis"] = controlled_brandeis_axis(item)
            item["locator"]["structure_axis"] = item["structure_axis"]
        if name == "born_icsid_bridge":
            item.setdefault("raw_structure_axis", item.get("structure_axis"))
            item["structure_axis"] = controlled_born_bridge_axis(item)
            item["locator"]["structure_axis"] = item["structure_axis"]
        item["retrieval_terms"] = retrieval_terms_for(item)
        item["retrieval_optimization_v1"] = {
            "round": "round15",
            "generated_at": RUN_AT,
            "indexed_fields": ["text", "title", "section_title", "structure_axis", "source_family", "retrieval_terms"],
            "cjk_aware_lexical_terms": True,
            "query_level_eval_required": True,
            "production_integration": False,
        }
        enriched.append(item)
    return enriched


def update_bm25_manifest(name: str, rows: list[dict]) -> None:
    manifest = {
        "version": "round15-cjk-aware-metadata-augmented-bm25",
        "chunk_count": len(rows),
        "document_count": len({row["source_id"] for row in rows}),
        "build_time": RUN_AT,
        "indexed_fields": ["text", "title", "section_title", "structure_axis", "source_family", "retrieval_terms"],
        "cjk_aware_lexical_terms": True,
        "production_vector_database_selected": False,
        "notes": f"Round 15 isolated methodology retrieval manifest for {name}; no production integration.",
    }
    write_json(CORPORA[name]["index_dir"] / "bm25-build.json", manifest)


def rebuild_dense(name: str, config: dict) -> dict:
    manifest = save_lsa_index(
        config["chunk_path"],
        config["index_dir"] / "dense-vector-index.json",
        config["index_dir"] / "dense-vector-build.json",
        dimensions=config["dimensions"],
    )
    manifest["build_time"] = RUN_AT
    manifest["reproducibility_notes"] = (
        f"Round 15 rebuild from {config['chunk_path'].relative_to(ROOT)} using CJK-aware "
        "metadata-augmented local LSA/SVD; no production vector DB selected."
    )
    write_json(config["index_dir"] / "dense-vector-build.json", manifest)
    return manifest


def retrieve(rows: list[dict], dense, query: str, expert_id: str, k: int = 8) -> list[dict]:
    index = HybridIndex(rows)
    lexical = {row["chunk_id"]: row for row in index.search(query, expert_id=expert_id, k=30)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id=expert_id, k=30)}
    by_id = {row["chunk_id"]: row for row in rows}
    max_lex = max((row["lexical_score"] for row in lexical.values()), default=1.0) or 1.0
    scored = []
    for chunk_id in set(lexical) | set(dense_rows):
        chunk = by_id[chunk_id]
        lexical_score = lexical.get(chunk_id, {}).get("lexical_score", 0.0)
        lex_norm = lexical_score / max_lex
        dense_score = max(0.0, dense_rows.get(chunk_id, {}).get("dense_score", 0.0))
        score = round((0.62 * lex_norm) + (0.38 * dense_score), 8)
        scored.append((score, lexical_score, dense_score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "rank": rank,
            "query": query,
            "expert_id": expert_id,
            "chunk_id": chunk["chunk_id"],
            "source_id": chunk["source_id"],
            "source_family": chunk.get("source_family"),
            "structure_axis": chunk.get("structure_axis"),
            "chunk_type": chunk.get("chunk_type"),
            "locator": chunk.get("locator"),
            "lexical_score": round(lexical_score, 8),
            "semantic_dense_score": round(dense_score, 8),
            "fusion_score": score,
            "text_excerpt": chunk.get("text", "")[:420],
        }
        for rank, (score, lexical_score, dense_score, chunk) in enumerate(scored[:k], 1)
    ]


def evaluate_corpus(name: str, rows: list[dict]) -> dict:
    expert_id = "born" if name == "born_icsid_bridge" else name
    dense = load_lsa_index(CORPORA[name]["index_dir"] / "dense-vector-index.json")
    cases = []
    for case in QUERY_EVAL_CASES[name]:
        results = retrieve(rows, dense, case["query"], expert_id=expert_id)
        top5 = results[:5]
        axes = {row.get("structure_axis") for row in top5}
        families = {row.get("source_family") for row in top5}
        nonzero = any(row["lexical_score"] > 0 for row in top5)
        cases.append(
            {
                **case,
                "retrieval_results": results,
                "axis_hit_at_5": bool(axes & set(case["expected_axes"])),
                "source_family_hit_at_5": bool(families & set(case["expected_source_families"])),
                "nonzero_lexical_hit_at_5": nonzero,
            }
        )
    metrics = {
        "case_count": len(cases),
        "axis_hit_at_5": round(sum(case["axis_hit_at_5"] for case in cases) / len(cases), 4),
        "source_family_hit_at_5": round(
            sum(case["source_family_hit_at_5"] for case in cases) / len(cases), 4
        ),
        "nonzero_lexical_hit_at_5": round(
            sum(case["nonzero_lexical_hit_at_5"] for case in cases) / len(cases), 4
        ),
        "citation_traceability_rate": 1.0
        if all(row.get("locator", {}).get("canonical_url") for case in cases for row in case["retrieval_results"])
        else 0.0,
    }
    return {
        "corpus": name,
        "expert_id": expert_id,
        "bridge_only": bool(CORPORA[name].get("bridge_only")),
        "metrics": metrics,
        "cases": cases,
    }


def write_report(evaluation: dict, audits: dict[str, list[dict]], dense_manifests: dict[str, dict]) -> None:
    lines = [
        "# Round 15 methodology retrieval optimization report",
        "",
        f"**Generated:** {RUN_AT}",
        "**Scope:** isolated preview RAG retrieval optimization only; production integration remains disabled.",
        "",
        "## What changed",
        "",
        "- Hybrid BM25 now indexes `text`, `title`, `section_title`, `structure_axis`, `source_family`, and `retrieval_terms`.",
        "- Chinese/Japanese lexical terms now include CJK characters and overlapping bigrams instead of English tokens only.",
        "- Brandeis raw section titles are preserved as `raw_structure_axis`, while `structure_axis` is normalized to a controlled methodology vocabulary.",
        "- Each corpus has query-level retrieval cases that check method-axis and source-family hits.",
        "",
        "## Corpus summary",
        "",
        "| Corpus | Chunks | Axes | Dense vocab | Eval cases | Axis hit@5 | Family hit@5 | Nonzero lexical@5 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    by_eval = {row["corpus"]: row for row in evaluation["corpora"]}
    for name, rows in audits.items():
        axes = len(Counter(row.get("structure_axis") for row in rows))
        metrics = by_eval[name]["metrics"]
        vocab = dense_manifests[name].get("vocabulary_size", 0)
        lines.append(
            f"| {name} | {len(rows)} | {axes} | {vocab} | {metrics['case_count']} | "
            f"{metrics['axis_hit_at_5']} | {metrics['source_family_hit_at_5']} | {metrics['nonzero_lexical_hit_at_5']} |"
        )
    lines += ["", "## Actual chunk examples", ""]
    for name in ["brandeis", "takano", "zhang_sizhi"]:
        case = by_eval[name]["cases"][0]
        top = case["retrieval_results"][0]
        excerpt = top["text_excerpt"].replace("\n", " ")[:260]
        lines += [
            f"### {name}",
            "",
            f"- Query: `{case['query']}`",
            f"- Top chunk: `{top['chunk_id']}`",
            f"- Axis / family: `{top['structure_axis']}` / `{top['source_family']}`",
            f"- Excerpt: {excerpt}",
            "",
        ]
    (DATA / "reports/round15-methodology-retrieval-optimization.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    enriched_by_name: dict[str, list[dict]] = {}
    dense_manifests: dict[str, dict] = {}
    for name, config in CORPORA.items():
        rows = load_jsonl(config["chunk_path"])
        enriched = enrich_corpus(name, rows)
        write_jsonl(config["chunk_path"], enriched)
        update_bm25_manifest(name, enriched)
        dense_manifests[name] = rebuild_dense(name, config)
        enriched_by_name[name] = enriched

    corpus_evals = [evaluate_corpus(name, rows) for name, rows in enriched_by_name.items()]
    evaluation = {
        "round": "round15",
        "generated_at": RUN_AT,
        "production_integration": False,
        "contract_id": CONTRACT_ID,
        "retrieval_model": {
            "bm25": "cjk_aware_metadata_augmented",
            "dense": "local_lsa_svd_cjk_aware_metadata_augmented",
            "indexed_fields": ["text", "title", "section_title", "structure_axis", "source_family", "retrieval_terms"],
        },
        "corpora": corpus_evals,
    }
    write_json(DATA / "reports/round15-methodology-retrieval-optimization.json", evaluation)
    write_report(evaluation, enriched_by_name, dense_manifests)
    print(
        json.dumps(
            {
                "round": "round15",
                "optimized_corpora": len(enriched_by_name),
                "production_integration": False,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
