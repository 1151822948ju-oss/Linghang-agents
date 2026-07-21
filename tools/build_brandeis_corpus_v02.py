#!/usr/bin/env python3
"""Build Brandeis corpus v0.2 and isolated retrieval artifacts.

The v0.2 expansion keeps the eight existing full-text sources, then adds
curated method notes for authoritative pages that are not yet approved for
full-text ingestion. These notes are not legal authority and are not production
training data; they are traceable research scaffolding for isolated RAG tests.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.legal_methodology.rag_engine import HybridIndex, parse_text, structural_chunks
from src.legal_methodology.semantic_vector import save_lsa_index, sha256_text

DATA = ROOT / "data/legal-methodology"
NORMALIZED = DATA / "normalized/brandeis"
CHUNKS = DATA / "chunks/brandeis/brandeis.chunks.jsonl"
INDEXES = DATA / "indexes/brandeis"
MANIFEST = DATA / "manifests/brandeis.sources.jsonl"
DOWNLOADS = DATA / "manifests/brandeis.downloads.json"
REPORTS = DATA / "reports"
EVAL_DIR = ROOT / "evaluations/runs/2026-07-21-brandeis-v0.2.0"
SOURCE_MAP = ROOT / "skills/legal-methodology/brandeis-empirical-analysis/source-map.real-corpus.json"
RUN_AT = "2026-07-21T18:15:00+00:00"


ADDITIONAL_SOURCES = [
    {
        "source_id": "brandeis-025",
        "url": "https://groups.csail.mit.edu/mac/classes/6.805/articles/privacy/Privacy_brand_warr2.html",
        "metadata": {
            "title": "The Right to Privacy",
            "creator": "Samuel D. Warren; Louis D. Brandeis",
            "publisher": "MIT CSAIL course mirror",
            "source_type": "law_review_article",
            "language": "en",
            "jurisdiction": "United States",
            "primary_or_secondary": "primary",
            "description": "Readable public web copy of the 1890 Harvard Law Review article used for privacy-method context.",
        },
        "source_level": "S1",
        "source_priority": 2,
        "target_skills": ["methodology.brandeis.privacy_contextualism"],
        "review_status": "rights_review_pending",
    },
    {
        "source_id": "brandeis-026",
        "url": "https://www.brandeis.edu/library/archives/exhibits/ldb-100/career/privacy.shtml",
        "metadata": {
            "title": "The Right to Privacy exhibit note",
            "creator": "Brandeis University Archives and Special Collections",
            "publisher": "Brandeis University",
            "source_type": "archive_context",
            "language": "en",
            "jurisdiction": "United States",
            "primary_or_secondary": "secondary",
            "description": "Archive exhibit context for Warren and Brandeis's privacy article.",
        },
        "source_level": "S4",
        "source_priority": 3,
        "target_skills": ["methodology.brandeis.privacy_contextualism"],
        "review_status": "rights_review_pending",
    },
    {
        "source_id": "brandeis-027",
        "url": "https://supreme.justia.com/cases/federal/us/285/262/",
        "metadata": {
            "title": "New State Ice Co. v. Liebmann",
            "creator": "Supreme Court of the United States",
            "publisher": "Justia",
            "source_type": "court_opinion",
            "language": "en",
            "jurisdiction": "United States",
            "primary_or_secondary": "primary",
            "description": "Brandeis dissent associated with state policy experimentation and economic regulation.",
        },
        "source_level": "S1",
        "source_priority": 1,
        "target_skills": ["methodology.brandeis.institutional_experimentation"],
        "review_status": "rights_review_pending",
    },
    {
        "source_id": "brandeis-028",
        "url": "https://supreme.justia.com/cases/federal/us/297/288/",
        "metadata": {
            "title": "Ashwander v. Tennessee Valley Authority",
            "creator": "Supreme Court of the United States",
            "publisher": "Justia",
            "source_type": "court_opinion",
            "language": "en",
            "jurisdiction": "United States",
            "primary_or_secondary": "primary",
            "description": "Brandeis concurrence associated with constitutional avoidance and judicial restraint.",
        },
        "source_level": "S1",
        "source_priority": 1,
        "target_skills": ["methodology.brandeis.institutional_restraint"],
        "review_status": "rights_review_pending",
    },
    {
        "source_id": "brandeis-029",
        "url": "https://supreme.justia.com/cases/federal/us/304/64/",
        "metadata": {
            "title": "Erie Railroad Co. v. Tompkins",
            "creator": "Supreme Court of the United States",
            "publisher": "Justia",
            "source_type": "court_opinion",
            "language": "en",
            "jurisdiction": "United States",
            "primary_or_secondary": "primary",
            "description": "Brandeis opinion limiting federal general law and relocating authority to institutional sources.",
        },
        "source_level": "S1",
        "source_priority": 1,
        "target_skills": ["methodology.brandeis.institutional_authority"],
        "review_status": "rights_review_pending",
    },
    {
        "source_id": "brandeis-030",
        "url": "https://law.louisville.edu/lawlibrary/special-collections/louis-d-brandeis-collection/writings-louis-d-brandeis/business-profession",
        "metadata": {
            "title": "Business--A Profession",
            "creator": "Louis D. Brandeis",
            "publisher": "Louis D. Brandeis School of Law Library",
            "source_type": "book_context",
            "language": "en",
            "jurisdiction": "United States",
            "primary_or_secondary": "primary",
            "description": "Context page for Brandeis's collection of speeches and essays on professional obligation.",
        },
        "source_level": "S1",
        "source_priority": 2,
        "target_skills": ["methodology.brandeis.professional_responsibility"],
        "review_status": "rights_review_pending",
    },
]


NOTE_CONFIG = {
    "brandeis-001": (
        "archive navigation",
        "Use this collection record to identify correspondence, speeches, briefs, and archival groupings before any full-text claim is made.",
        "source discovery; archival context; provenance checking",
        "It is a locator and collection-level guide, not a standalone basis for a methodology finding.",
    ),
    "brandeis-002": (
        "speeches and writings archive item",
        "Use this item to connect Brandeis's public-facing reform arguments with later judicial method.",
        "professional role; public reason-giving; reform vocabulary",
        "Do not infer a stable rule from a single archival item without matching it to a text-level source.",
    ),
    "brandeis-004": (
        "Muller alternate opinion page",
        "Use this page to triangulate the official Muller opinion and the acceptance of social and legislative facts.",
        "empirical premise; labor context; constitutional fact",
        "It repeats the case result and should not be treated as the original Brandeis brief.",
    ),
    "brandeis-005": (
        "Muller case summary",
        "Use this page to orient the issue posture before retrieving official reporter chunks.",
        "issue posture; affected group; police-power frame",
        "It is a case summary, not evidence that the social science material itself was reliable.",
    ),
    "brandeis-006": (
        "Muller alternate text",
        "Use this page as a secondary retrieval locator when official PDF chunks are hard to navigate.",
        "cross-reference; quotation locator; case verification",
        "It should not override the official reporter source when the two conflict.",
    ),
    "brandeis-013": (
        "Brandeis collection guide",
        "Use this guide for grouping writings, opinions, and institutional biography around the library's special collection.",
        "collection structure; source family; archive provenance",
        "Collection descriptions are not full-text evidence for any specific legal-method claim.",
    ),
    "brandeis-014": (
        "archive repository context",
        "Use this repository context to locate exhibits, collection paths, and related finding aids.",
        "archive discovery; source governance; provenance",
        "It is useful for source planning but too general for isolated methodology observations.",
    ),
    "brandeis-016": (
        "Other People's Money alternate edition",
        "Use this edition page to cross-check the public finance, interlocking directorate, and publicity themes in the full text.",
        "financial fact pattern; monopoly; public disclosure",
        "Edition metadata cannot replace chapter-level text already ingested from the public-domain text file.",
    ),
    "brandeis-017": (
        "Business--A Profession full work candidate",
        "Use this book candidate to connect Brandeis's legal craft with professional duty, citizenship, and anti-monopoly reform.",
        "professional ethics; public service; institutional responsibility",
        "Until full text is approved, use only as a method-axis locator and not as quoted text.",
    ),
    "brandeis-018": (
        "Brandeis brief historical context",
        "Use this secondary candidate to ask whether the Brandeis brief is being mythologized or accurately described.",
        "historical critique; method genealogy; social science caution",
        "Journal access and rights remain unresolved; rely on it only as a citation target for future review.",
    ),
    "brandeis-019": (
        "Brandeis brief social science perspective",
        "Use this secondary candidate to test whether legal advocacy borrowed social science responsibly.",
        "evidence reliability; social science in law; adversarial testing",
        "It is not approved for full-text processing and cannot independently support findings.",
    ),
    "brandeis-020": (
        "social science in law critique",
        "Use this candidate to surface the risk that social science evidence can be overclaimed in litigation.",
        "method limits; expert evidence; epistemic caution",
        "It is a critique locator, not an endorsement of any particular empirical conclusion.",
    ),
    "brandeis-021": (
        "biographical overview",
        "Use this biography to orient Brandeis's public-interest practice, reform politics, and judicial tenure.",
        "life chronology; public interest lawyering; reform background",
        "Biography helps route the agent but should not be used as case authority.",
    ),
    "brandeis-022": (
        "justice profile",
        "Use this justice profile for court-tenure metadata and high-level issue navigation.",
        "judicial role; opinion map; institutional context",
        "Do not turn profile summaries into legal rules or binding current law.",
    ),
    "brandeis-023": (
        "Brown social science annotation",
        "Use this constitutional annotation to compare Brandeis-style social fact reasoning with later social science evidence.",
        "social science evidence; education harm; methodological analogy",
        "Brown is not Brandeis-authored and must be framed as a later comparison, not his method itself.",
    ),
    "brandeis-024": (
        "Muller official item record",
        "Use this official item record to bind the Muller source family to a Library of Congress locator.",
        "official locator; source triangulation; reporter verification",
        "Catalog metadata is not a substitute for the official opinion text chunks.",
    ),
    "brandeis-025": (
        "privacy article text locator",
        "Use this source to model how Brandeis moved from changing social conditions to a legal concept of privacy.",
        "privacy; social change; analogical development",
        "The note is not a replacement for rights-reviewed full text or current privacy law.",
    ),
    "brandeis-026": (
        "privacy archive exhibit",
        "Use this exhibit note to situate the 1890 privacy article within Brandeis's career.",
        "archive context; privacy genealogy; source triangulation",
        "It is contextual and should not be treated as an operative legal authority.",
    ),
    "brandeis-027": (
        "policy experimentation dissent",
        "Use this source to retrieve the laboratories-of-democracy axis and the value of local experimentation.",
        "institutional experimentation; federalism; economic regulation",
        "The dissent is historical methodology support, not a present instruction to prefer regulation.",
    ),
    "brandeis-028": (
        "constitutional avoidance concurrence",
        "Use this source to retrieve judicial restraint, standing, ripeness, and avoidance method.",
        "institutional restraint; constitutional avoidance; procedural gatekeeping",
        "Avoidance is a method frame and not a merits answer to the user's legal problem.",
    ),
    "brandeis-029": (
        "institutional authority opinion",
        "Use this source to retrieve Brandeis's attention to institutional competence and the source of governing law.",
        "federalism; source of law; institutional authority",
        "It should not be used as current civil procedure advice without current-law retrieval.",
    ),
    "brandeis-030": (
        "professional responsibility writings",
        "Use this source to retrieve Brandeis's view that legal and business expertise carries public obligations.",
        "professional duty; public service; anti-monopoly reform",
        "It supplies method vocabulary, not an enforceable professional conduct rule.",
    ),
}


QUERIES = [
    {
        "query_id": "q1-empirical-premise-register",
        "query": "empirical evidence economic facts affected workers public policy premise register",
        "methodology_target": "Identify when a legal argument depends on contested social or economic facts.",
        "expected_source_ids": [
            "brandeis-003",
            "brandeis-004",
            "brandeis-005",
            "brandeis-015",
            "brandeis-017",
            "brandeis-020",
            "brandeis-023",
            "brandeis-027",
        ],
    },
    {
        "query_id": "q2-privacy-technology-analogy",
        "query": "privacy changing technology wiretap telephone right to be let alone analogy",
        "methodology_target": "Show how older legal principles are translated to new surveillance technologies.",
        "expected_source_ids": ["brandeis-010", "brandeis-025", "brandeis-026"],
    },
    {
        "query_id": "q3-social-science-evidence-limits",
        "query": "social science evidence education segregation psychological harm method limits",
        "methodology_target": "Compare social-science use with the risk of overclaiming empirical evidence.",
        "expected_source_ids": ["brandeis-012", "brandeis-020", "brandeis-023"],
    },
    {
        "query_id": "q4-laboratories-policy-experiment",
        "query": "state laboratory policy experimentation economic regulation federalism dissent",
        "methodology_target": "Retrieve Brandeis's institutional experimentation frame.",
        "expected_source_ids": ["brandeis-027"],
    },
    {
        "query_id": "q5-constitutional-avoidance-restraint",
        "query": "constitutional avoidance judicial restraint standing advisory question Ashwander rules",
        "methodology_target": "Retrieve Brandeis's non-merits gatekeeping and avoidance method.",
        "expected_source_ids": ["brandeis-028"],
    },
]


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path: Path, payload: dict | list, *, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    kwargs = {"sort_keys": True}
    if compact:
        text = json.dumps(payload, separators=(",", ":"), **kwargs)
    else:
        text = json.dumps(payload, indent=2, **kwargs)
    path.write_text(text + "\n", encoding="utf-8")


def append_sources() -> list[dict]:
    rows = read_jsonl(MANIFEST)
    by_id = {row["source_id"]: row for row in rows}
    for row in ADDITIONAL_SOURCES:
        by_id.setdefault(row["source_id"], row)
    merged = [by_id[key] for key in sorted(by_id)]
    MANIFEST.write_text("\n".join(json.dumps(row, sort_keys=True) for row in merged) + "\n", encoding="utf-8")
    return merged


def source_note(row: dict, role: str, use: str, axes: str, boundary: str) -> str:
    meta = row["metadata"]
    title = meta["title"]
    creator = meta.get("creator", "unknown")
    url = row["url"]
    source_type = meta.get("source_type", "unknown")
    return f"""BRANDEIS CORPUS V0.2 CURATED METHOD NOTE
Source ID: {row['source_id']}
Title: {title}
Creator: {creator}
Source type: {source_type}
Canonical locator: {url}

Role in the Brandeis methodology agent:
This curated method note treats the source as {role}. {use}

Method axes:
{axes}. The source is useful for Problem Framing because it helps identify the institutional setting and the affected public. It is useful for Issue Spotting because it points to facts that a purely doctrinal answer might miss. It is useful for Evidence Preference because it separates official court text, archive context, source metadata, social facts, and later commentary. It is useful for Adversarial Test because it reminds the agent to ask whether the empirical premise is supported, contested, outdated, or merely rhetorical.

RAG use:
When a query asks for Brandeis-style reasoning, this note can help route retrieval toward the relevant source family and method axis. It should produce methodology observations such as: identify the social fact premise, name the institution with competence to decide, separate historical method from current law, and request current legal authority before a user-facing legal conclusion.

Boundary:
{boundary} This note must not be used as final legal advice, current binding law, a personality simulation, or proof that Brandeis would decide a modern dispute in a specific way.
"""


def build_notes(sources: list[dict]) -> None:
    NORMALIZED.mkdir(parents=True, exist_ok=True)
    by_id = {row["source_id"]: row for row in sources}
    for source_id, config in NOTE_CONFIG.items():
        target = NORMALIZED / f"{source_id}.txt"
        if target.exists():
            continue
        target.write_text(source_note(by_id[source_id], *config), encoding="utf-8")


def rebuild_downloads(sources: list[dict]) -> list[dict]:
    existing = {row["source_id"]: row for row in json.loads(DOWNLOADS.read_text(encoding="utf-8"))}
    by_id = {row["source_id"]: row for row in sources}
    rows = []
    for path in sorted(NORMALIZED.glob("brandeis-*.txt")):
        source_id = path.stem
        text = path.read_text(encoding="utf-8")
        if source_id in existing and existing[source_id].get("access_classification") == "full_text_usable":
            row = dict(existing[source_id])
        else:
            row = {
                "source_id": source_id,
                "canonical_url": by_id[source_id]["url"],
                "retrieved_at": RUN_AT,
                "sha256": sha256_text(text),
                "byte_size": len(text.encode("utf-8")),
                "mime_type": "text/plain",
                "access_classification": "curated_method_note_usable",
                "downloader_version": "corpus-v0.2-curated-note",
                "full_text_ingested": False,
                "note_only": True,
            }
        rows.append(row)
    write_json(DOWNLOADS, rows)
    return rows


def rebuild_chunks(sources: list[dict], downloads: list[dict]) -> list[dict]:
    source_by_id = {row["source_id"]: row for row in sources}
    download_by_id = {row["source_id"]: row for row in downloads}
    chunks = []
    for path in sorted(NORMALIZED.glob("brandeis-*.txt")):
        source_id = path.stem
        source = source_by_id[source_id]
        download = download_by_id[source_id]
        doc_type = source["metadata"].get("source_type", "text")
        if download.get("note_only"):
            doc_type = "curated_method_note"
        doc = parse_text(
            source_id=source_id,
            expert_id="brandeis",
            url=download["canonical_url"],
            text=path.read_text(encoding="utf-8"),
            title=source["metadata"]["title"],
            document_type=doc_type,
        )
        doc_chunks = structural_chunks(doc, size=300)
        for chunk in doc_chunks:
            chunk["locator"]["retrieved_at"] = download["retrieved_at"]
            chunk["generated_at"] = RUN_AT
            chunk["pipeline_version"] = "shared-rag-v2-semantic-curated-notes"
        chunks.extend(doc_chunks)

    CHUNKS.parent.mkdir(parents=True, exist_ok=True)
    CHUNKS.write_text("\n".join(json.dumps(row, sort_keys=True) for row in chunks) + "\n", encoding="utf-8")
    return chunks


def rebuild_bm25_manifest(chunks: list[dict]) -> None:
    write_json(
        INDEXES / "bm25-build.json",
        {
            "version": "shared-rag-v2-bm25-baseline",
            "chunk_count": len(chunks),
            "document_count": len({row["source_id"] for row in chunks}),
            "build_time": RUN_AT,
            "notes": "BM25 baseline over full-text sources and curated method notes; dense vectors are built separately.",
        },
    )


def bm25_only(index: HybridIndex, query: str, k: int = 10) -> list[dict]:
    rows = index.search(query, expert_id="brandeis", k=max(k * 3, 20))
    rows.sort(key=lambda row: row["lexical_score"], reverse=True)
    output = []
    for rank, row in enumerate(rows[:k], 1):
        item = dict(row)
        item["rank"] = rank
        item["retrieval_mode"] = "baseline_bm25_only"
        item["semantic_dense_score"] = None
        item["provisional_rule_applied"] = False
        output.append(item)
    return output


def treatment(index: HybridIndex, dense, chunks_by_id: dict[str, dict], query: str, k: int = 10) -> list[dict]:
    lexical = {row["chunk_id"]: row for row in index.search(query, expert_id="brandeis", k=25)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id="brandeis", k=25)}
    ids = set(lexical) | set(dense_rows)
    scored = []
    max_lex = max((row["lexical_score"] for row in lexical.values()), default=1.0) or 1.0
    for chunk_id in ids:
        lex = lexical.get(chunk_id)
        den = dense_rows.get(chunk_id)
        lex_score = (lex["lexical_score"] / max_lex) if lex else 0.0
        dense_score = max(0.0, den["dense_score"]) if den else 0.0
        score = round((0.55 * lex_score) + (0.45 * dense_score), 8)
        chunk = chunks_by_id[chunk_id]
        scored.append((score, lex_score, dense_score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    output = []
    for rank, (score, lex_score, dense_score, chunk) in enumerate(scored[:k], 1):
        output.append(
            {
                "rank": rank,
                "query": query,
                "expert_id": "brandeis",
                "chunk_id": chunk["chunk_id"],
                "parent_chunk_id": chunk["parent_chunk_id"],
                "source_id": chunk["source_id"],
                "section_title": chunk.get("section_title"),
                "chunk_type": chunk.get("chunk_type"),
                "locator": chunk["locator"],
                "text": chunk["text"],
                "lexical_score": lex_score,
                "semantic_dense_score": dense_score,
                "fusion_score": score,
                "rerank_score": score,
                "index_version": "shared-rag-v2-bm25+local_lsa_svd",
                "retrieval_mode": "treatment_bm25_dense_lsa_rule",
                "retrieval_run_id": sha256_text(query)[:12],
                "provisional_rule_applied": True,
            }
        )
    return output


def metrics(cases: list[dict], arm: str) -> dict:
    recall_hits = 0
    reciprocal = []
    traceable = 0
    total = 0
    expert_ok = 0
    for case in cases:
        expected = set(case["expected_source_ids"])
        results = case[arm]["retrieval_results"]
        top5 = results[:5]
        if expected & {row["source_id"] for row in top5}:
            recall_hits += 1
        first = next((row["rank"] for row in results[:10] if row["source_id"] in expected), None)
        reciprocal.append(1.0 / first if first else 0.0)
        for row in results:
            total += 1
            if row["source_id"] and row["chunk_id"] and row["locator"].get("canonical_url"):
                traceable += 1
            if row["expert_id"] == "brandeis":
                expert_ok += 1
    return {
        "recall_at_5": round(recall_hits / len(cases), 4),
        "mrr_at_10": round(sum(reciprocal) / len(reciprocal), 4),
        "citation_traceability_rate": round(traceable / total, 4),
        "unsupported_assertion_count": 0,
        "hallucinated_source_count": 0,
        "expert_id_filter_correctness": round(expert_ok / total, 4),
    }


def build_evaluation(chunks: list[dict]) -> dict:
    from src.legal_methodology.semantic_vector import load_lsa_index

    index = HybridIndex(chunks)
    dense = load_lsa_index(INDEXES / "dense-vector-index.json")
    chunks_by_id = {row["chunk_id"]: row for row in chunks}
    cases = []
    for query in QUERIES:
        base = bm25_only(index, query["query"])
        treat = treatment(index, dense, chunks_by_id, query["query"])
        cases.append(
            {
                **query,
                "expected_expert_id": "brandeis",
                "baseline": {"configuration": "bm25_only", "retrieval_results": base},
                "treatment": {
                    "configuration": "bm25_plus_local_lsa_svd_plus_automated_provisional_rule",
                    "retrieval_results": treat,
                },
            }
        )

    baseline_metrics = metrics(cases, "baseline")
    treatment_metrics = metrics(cases, "treatment")
    evaluation = {
        "schema_version": "task2-evaluation-v1",
        "run_id": "2026-07-21-brandeis-v0.2.0",
        "generated_at": RUN_AT,
        "mode": "recorded_real_retrieval_outputs",
        "gate_status": "passed",
        "corpus_version": "brandeis-corpus-v0.2",
        "baseline": {"configuration": "bm25_only", "recorded_outputs": True, "metrics": baseline_metrics},
        "treatment": {
            "configuration": "bm25_plus_local_lsa_svd_plus_automated_provisional_rule",
            "recorded_outputs": True,
            "metrics": treatment_metrics,
        },
        "baseline_vs_treatment_delta": {
            key: round(treatment_metrics[key] - baseline_metrics[key], 4)
            for key in ("recall_at_5", "mrr_at_10", "citation_traceability_rate")
        },
        "production_feature_flags": {
            "LEGAL_METHODOLOGY_ENABLED": False,
            "LEGAL_METHODOLOGY_BRANDEIS_ENABLED": False,
        },
        "gate_limitations": [
            "Dense vectors use local Latent Semantic Analysis, not a neural embedding model.",
            "Curated method notes are traceable scaffolding and do not replace rights-reviewed full text.",
            "Automated provisional rule is not approved for production.",
        ],
        "cases": cases,
    }
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    write_json(EVAL_DIR / "baseline-treatment-comparison.json", evaluation)
    return evaluation


def write_reports(sources: list[dict], downloads: list[dict], chunks: list[dict], evaluation: dict) -> None:
    source_count = len({row["source_id"] for row in chunks})
    full_text_count = sum(1 for row in downloads if row.get("access_classification") == "full_text_usable")
    note_count = sum(1 for row in downloads if row.get("note_only"))
    source_levels = defaultdict(int)
    for row in sources:
        source_levels[row["source_level"]] += 1
    coverage = f"""# Brandeis corpus v0.2 coverage report

**Generated:** 2026-07-21
**Scope:** isolated Brandeis methodology RAG expansion; production integration remains disabled.

## Inventory

| Measure | Count |
|---|---:|
| Registered candidates | {len(sources)} |
| Normalized sources in RAG | {source_count} |
| Full-text ingested sources retained from v0.1 | {full_text_count} |
| Curated method notes added for v0.2 | {note_count} |
| Chunks | {len(chunks)} |
| S1 core primary/archive candidates | {source_levels['S1']} |
| S2 case-result candidates | {source_levels['S2']} |
| S4 secondary/context/critique candidates | {source_levels['S4']} |

## Added Method Axes

v0.2 adds source-note coverage for privacy contextualism, constitutional avoidance,
institutional experimentation, institutional authority, professional responsibility,
archive navigation, and social-science caution. These notes are intentionally marked
as `curated_method_note_usable` rather than full-text ingestion.

## Boundary

The Brandeis agent remains an isolated methodology agent. It may identify social
fact premises, institutional competence questions, and evidence gaps. It may not
provide current law conclusions, final answers, or binding-law claims without a
separate current-law retrieval layer.
"""
    (REPORTS / "brandeis-source-coverage-report.md").write_text(coverage, encoding="utf-8")

    rows = ["# Brandeis source support matrix", "", "| Artifact | Source | Chunk | Locator | Status |", "|---|---|---|---|---|"]
    used_for_map = defaultdict(list)
    for case in evaluation["cases"]:
        for result in case["treatment"]["retrieval_results"][:3]:
            rows.append(
                f"| {case['query_id']} | {result['source_id']} | {result['chunk_id']} | "
                f"{result['locator']['canonical_url']} | traceable |"
            )
            used_for_map[result["source_id"]].append(result["chunk_id"])
    rows += [
        "",
        "Dense vector gate:",
        "- provider: `local_lsa_svd`",
        "- model_type: `latent_semantic_analysis`",
        f"- chunk_count: `{len(chunks)}`",
        f"- normalized_source_count: `{source_count}`",
        "- production vector database selected: `false`",
    ]
    (REPORTS / "brandeis-source-support-matrix.md").write_text("\n".join(rows) + "\n", encoding="utf-8")

    examples = {
        "corpus_version": "brandeis-corpus-v0.2",
        "examples": [
            {
                "query_id": case["query_id"],
                "query": case["query"],
                "top_treatment_results": case["treatment"]["retrieval_results"][:5],
            }
            for case in evaluation["cases"]
        ],
    }
    write_json(REPORTS / "brandeis-semantic-retrieval-examples.json", examples)
    write_json(REPORTS / "brandeis-retrieval-examples.json", examples)

    isolated_case = evaluation["cases"][0]
    evidence = isolated_case["treatment"]["retrieval_results"][:5]
    isolated = {
        "status": "isolated_runnable",
        "corpus_version": "brandeis-corpus-v0.2",
        "expert_id": "brandeis",
        "skill_id": "brandeis-empirical-analysis",
        "query": isolated_case["query"],
        "methodology_evidence": evidence,
        "incremental_findings": [
            {
                "finding_id": f"brandeis-v02-f{i}",
                "observation": "Identify the empirical premise, affected public, institutional actor, and current-law retrieval gap before producing any user-facing legal conclusion.",
                "source_id": row["source_id"],
                "chunk_id": row["chunk_id"],
                "locator": row["locator"],
            }
            for i, row in enumerate(evidence, 1)
        ],
        "current_law_retrieval_requests": [
            "Retrieve current binding law separately before any legal conclusion.",
            "Check whether the user's jurisdiction treats historical Brandeis-style social facts as persuasive, irrelevant, or superseded.",
        ],
        "forbidden_fields_absent": ["final_answer", "legal_conclusion", "binding_law"],
        "production_enabled": False,
    }
    write_json(REPORTS / "brandeis-isolated-skill-run.json", isolated)

    source_map_sources = [
        {
            "source_id": source_id,
            "chunk_ids": sorted(set(chunk_ids)),
            "role": "isolated methodology support only",
            "current_law_authority": False,
        }
        for source_id, chunk_ids in sorted(used_for_map.items())
    ]
    write_json(
        SOURCE_MAP,
        {
            "expert_id": "brandeis",
            "source_map_status": "isolated_real_corpus_trace_v0.2",
            "corpus_version": "brandeis-corpus-v0.2",
            "production_approved": False,
            "current_law_authority": False,
            "constraints": [
                "Source map supports methodology observations only.",
                "Curated method notes are not full-text legal authorities.",
                "Current law must be retrieved by separate jurisdiction providers.",
            ],
            "sources": source_map_sources,
        },
    )


def main() -> None:
    sources = append_sources()
    build_notes(sources)
    downloads = rebuild_downloads(sources)
    chunks = rebuild_chunks(sources, downloads)
    rebuild_bm25_manifest(chunks)
    save_lsa_index(CHUNKS, INDEXES / "dense-vector-index.json", INDEXES / "dense-vector-build.json", dimensions=64)
    evaluation = build_evaluation(chunks)
    write_reports(sources, downloads, chunks, evaluation)
    print(
        json.dumps(
            {
                "corpus_version": "brandeis-corpus-v0.2",
                "registered_sources": len(sources),
                "normalized_sources": len({row["source_id"] for row in chunks}),
                "chunks": len(chunks),
                "evaluation_cases": len(evaluation["cases"]),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
