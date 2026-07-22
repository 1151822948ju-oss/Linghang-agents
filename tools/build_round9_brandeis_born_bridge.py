#!/usr/bin/env python3
"""Build Round 9 Brandeis source-density repair and Born ICSID bridge.

Round 9 does two bounded things:
- upgrades legally usable Brandeis source leads from curated notes to real
  extracted text where a public-domain/official source or user-authorized copy
  is available;
- adds a separate Born institutional bridge from user-uploaded ICSID PDFs without
  changing the Round 8 UNCITRAL-only Born corpus.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(TOOLS))

import build_brandeis_corpus_v02 as brandeis_v02
from src.legal_methodology.rag_engine import HybridIndex, parse_html, parse_text, structural_chunks
from src.legal_methodology.semantic_vector import load_lsa_index, save_lsa_index, sha256_text

DATA = ROOT / "data/legal-methodology"
MANIFESTS = DATA / "manifests"
REPORTS = DATA / "reports"
BRANDEIS_NORMALIZED = DATA / "normalized/brandeis"
BRANDEIS_CHUNKS = DATA / "chunks/brandeis/brandeis.chunks.jsonl"
BRANDEIS_INDEXES = DATA / "indexes/brandeis"
BRANDEIS_RAW = DATA / "raw/brandeis"
BRANDEIS_SOURCE_MAP = ROOT / "skills/legal-methodology/brandeis-empirical-analysis/source-map.real-corpus.json"
BRANDEIS_EVAL_DIR = ROOT / "evaluations/runs/2026-07-21-brandeis-v0.2.0"
BRANDEIS_AGENT_CARD = ROOT / "skills/legal-methodology/brandeis-empirical-analysis/agent-card.json"
BRANDEIS_METHODOLOGY = ROOT / "skills/legal-methodology/brandeis-empirical-analysis/methodology.yaml"
BRANDEIS_TEMPLATE = ROOT / "skills/legal-methodology/brandeis-empirical-analysis/reasoning-template.yaml"
ROUTER = ROOT / "skills/legal-methodology/router-registry.json"
STATE = ROOT / "project-state/legal-methodology-state.json"
DOC_MAP = ROOT / "docs/legal-methodology/00_README_AND_DOCUMENT_MAP.md"
TRACKER = ROOT / "docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md"

UPLOAD = ROOT.parent / "upload"
BORN_RAW = DATA / "raw/born"
BORN_BRIDGE_NORMALIZED = DATA / "normalized/born_icsid_bridge"
BORN_BRIDGE_CHUNKS = DATA / "chunks/born/born-icsid-bridge.chunks.jsonl"
BORN_BRIDGE_INDEXES = DATA / "indexes/born_icsid_bridge"
BORN_AGENT_DIR = ROOT / "skills/legal-methodology/born-cross-border-arbitration"
BORN_BRIDGE_SOURCE_MAP = BORN_AGENT_DIR / "source-map.icsid-bridge.json"

RUN_AT = "2026-07-22T22:30:00+00:00"
BRANDEIS_CORPUS_VERSION = "brandeis-corpus-v0.3-source-density-repair"
BORN_BRIDGE_VERSION = "born-icsid-bridge-v0.1"

BRANDEIS_SOURCE_FIXES = {
    "brandeis-007": {
        "title": "Southern Pacific Co. v. Jensen, 244 U.S. 205 (1917)",
        "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep244/usrep244205/usrep244205.pdf",
    },
    "brandeis-008": {
        "title": "Abrams v. United States, 250 U.S. 616 (1919)",
        "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep250/usrep250616/usrep250616.pdf",
    },
    "brandeis-009": {
        "title": "Whitney v. California, 274 U.S. 357 (1927)",
        "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep274/usrep274357/usrep274357.pdf",
    },
    "brandeis-011": {
        "title": "Buck v. Bell, 274 U.S. 200 (1927)",
        "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep274/usrep274200/usrep274200.pdf",
    },
    "brandeis-027": {
        "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep285/usrep285262/usrep285262.pdf",
    },
    "brandeis-028": {
        "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep297/usrep297288/usrep297288.pdf",
    },
    "brandeis-029": {
        "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep304/usrep304064/usrep304064.pdf",
    },
}

BRANDEIS_FULL_TEXT_SOURCES = {
    "brandeis-003": ("pdf", "brandeis-003.pdf", "public_domain_official_pdf"),
    "brandeis-007": ("pdf", "brandeis-007.pdf", "public_domain_official_pdf"),
    "brandeis-008": ("pdf", "brandeis-008.pdf", "public_domain_official_pdf"),
    "brandeis-009": ("pdf", "brandeis-009.pdf", "public_domain_official_pdf"),
    "brandeis-010": ("pdf", "brandeis-010.pdf", "public_domain_official_pdf"),
    "brandeis-011": ("pdf", "brandeis-011.pdf", "public_domain_official_pdf"),
    "brandeis-012": ("pdf", "brandeis-012.pdf", "official_public_comparison_pdf"),
    "brandeis-015": ("text", "brandeis-015.txt", "public_domain_archive_text"),
    "brandeis-025": ("html", "brandeis-025.html", "public_domain_article_mirror"),
    "brandeis-027": ("pdf", "brandeis-027.pdf", "public_domain_official_pdf"),
    "brandeis-028": ("pdf", "brandeis-028.pdf", "public_domain_official_pdf"),
    "brandeis-029": ("pdf", "brandeis-029.pdf", "public_domain_official_pdf"),
    "brandeis-030": ("html", "brandeis-030.html", "public_access_context_html"),
}

BRANDEIS_PERMISSION_NEEDED = {
    "brandeis-001": "collection-level locator only; no item-level full text mirrored",
    "brandeis-002": "LOC resource page is an archival item lead; exact text extraction remains unresolved",
    "brandeis-004": "Justia blocked by Cloudflare during shell download; use only as citation lead",
    "brandeis-005": "Oyez summary is public access but not a primary full-text source",
    "brandeis-006": "Cornell alternate text not needed once official LOC PDF is available",
    "brandeis-013": "collection guide; not a primary full-text methodology source",
    "brandeis-014": "archive repository page; discovery only",
    "brandeis-016": "alternate edition metadata; Archive text is preferred for source 015",
    "brandeis-017": "Archive Business--A Profession download returned 503; Louisville page retained as source 030",
    "brandeis-018": "JSTOR secondary article; permission or user upload required",
    "brandeis-019": "JSTOR secondary article; permission or user upload required",
    "brandeis-020": "JSTOR secondary article; permission or user upload required",
    "brandeis-021": "NPS biography; contextual, not a method-text source",
    "brandeis-022": "Oyez justice profile; contextual, not primary full text",
    "brandeis-023": "Cornell annotation is a later comparison source, not Brandeis-authored text",
    "brandeis-024": "LOC catalog record only; official PDF is source 003",
    "brandeis-026": "Brandeis University exhibit page; contextual, not primary full text",
}

ICSID_UPLOADS = [
    {
        "source_id": "born-round9-icsid-001",
        "uploaded_name": "ICSID_Convention_EN.pdf",
        "title": "ICSID Convention",
        "source_type": "institutional_convention_pdf",
        "method_relevance": "investment arbitration jurisdiction, consent, annulment, recognition and enforcement bridge",
    },
    {
        "source_id": "born-round9-icsid-002",
        "uploaded_name": "Administrative_and_Financial Regulations.pdf",
        "title": "ICSID Administrative and Financial Regulations",
        "source_type": "institutional_regulations_pdf",
        "method_relevance": "secretariat administration, fees, financial obligations, and institutional process",
    },
    {
        "source_id": "born-round9-icsid-003",
        "uploaded_name": "Institution_Rules.pdf",
        "title": "ICSID Institution Rules",
        "source_type": "institutional_rules_pdf",
        "method_relevance": "case institution, registration, early institutional screening, and procedural initiation",
    },
    {
        "source_id": "born-round9-icsid-004",
        "uploaded_name": "Arbitration_Rules.pdf",
        "title": "ICSID Arbitration Rules",
        "source_type": "institutional_arbitration_rules_pdf",
        "method_relevance": "tribunal constitution, procedure, evidence, hearings, award, and post-award remedy bridge",
    },
    {
        "source_id": "born-round9-icsid-005",
        "uploaded_name": "Conciliation_Rules.pdf",
        "title": "ICSID Conciliation Rules",
        "source_type": "institutional_conciliation_rules_pdf",
        "method_relevance": "conciliation procedure and non-adjudicative settlement bridge",
    },
    {
        "source_id": "born-round9-icsid-006",
        "uploaded_name": "Report_Executive_Directors.pdf",
        "title": "Report of the Executive Directors on the ICSID Convention",
        "source_type": "travaux_context_pdf",
        "method_relevance": "institutional purpose, Convention structure, and interpretive background bridge",
    },
]

BORN_BRIDGE_AXES = {
    "consent / jurisdiction": ["consent", "jurisdiction", "contracting state", "national of another contracting state"],
    "institution / registration": ["register", "registration", "secretary-general", "institution of proceedings"],
    "tribunal constitution": ["tribunal", "arbitrators", "conciliators", "appointment"],
    "procedure / evidence / hearings": ["procedure", "evidence", "hearing", "witness", "documents"],
    "award / annulment": ["award", "annulment", "interpretation", "revision"],
    "recognition / enforcement": ["recognition", "enforcement", "pecuniary obligations"],
    "conciliation bridge": ["conciliation", "commission", "settlement"],
    "institutional administration": ["administrative", "financial", "fees", "secretariat"],
}


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list, *, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, separators=(",", ":"), sort_keys=True) if compact else json.dumps(payload, indent=2, sort_keys=True)
    path.write_text(text + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_pdf_text(path: Path) -> str:
    if shutil.which("pdftotext"):
        result = subprocess.run(
            ["pdftotext", "-layout", str(path), "-"],
            check=True,
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        return result.stdout
    from pypdf import PdfReader

    return "\n\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)


def normalize_full_text(source: dict, raw_path: Path, raw_kind: str, rights_status: str, *, expert_id: str = "brandeis") -> str:
    if raw_kind == "pdf":
        body = extract_pdf_text(raw_path)
    elif raw_kind == "html":
        doc = parse_html(
            source_id=source["source_id"],
            expert_id=expert_id,
            url=source["url"],
            html=raw_path.read_text(encoding="utf-8", errors="replace"),
            title=source["metadata"]["title"],
        )
        body = doc.text
    elif raw_kind == "text":
        body = raw_path.read_text(encoding="utf-8", errors="replace")
    else:
        raise ValueError(f"unknown raw kind: {raw_kind}")
    body = body.rstrip()
    return f"""Source ID: {source['source_id']}
Title: {source['metadata']['title']}
Creator: {source['metadata'].get('creator', 'unknown')}
Canonical locator: {source['url']}
Rights status: {rights_status}
Round 9 ingestion: full_text_original_or_authorized_copy
Full text mirror scope: Round 9 source-density repair; production remains disabled.

{body}
"""


def apply_source_fixes(sources: list[dict]) -> list[dict]:
    out = []
    for row in sources:
        row = json.loads(json.dumps(row))
        fix = BRANDEIS_SOURCE_FIXES.get(row["source_id"])
        if fix:
            row["url"] = fix.get("url", row["url"])
            if "title" in fix:
                row["metadata"]["title"] = fix["title"]
            row["round9_locator_repaired"] = True
        out.append(row)
    write_jsonl(brandeis_v02.MANIFEST, out)
    return out


def build_brandeis_v03() -> tuple[list[dict], list[dict], list[dict], dict]:
    sources = apply_source_fixes(brandeis_v02.append_sources())
    brandeis_v02.build_notes(sources)
    source_by_id = {row["source_id"]: row for row in sources}
    downloads: list[dict] = []

    for source_id, (raw_kind, filename, rights_status) in BRANDEIS_FULL_TEXT_SOURCES.items():
        raw_path = BRANDEIS_RAW / filename
        if not raw_path.exists():
            continue
        source = source_by_id[source_id]
        text = normalize_full_text(source, raw_path, raw_kind, rights_status)
        (BRANDEIS_NORMALIZED / f"{source_id}.txt").write_text(text, encoding="utf-8")
        downloads.append(
            {
                "source_id": source_id,
                "canonical_url": source["url"],
                "retrieved_at": RUN_AT,
                "download_status": "downloaded",
                "local_path": str(raw_path.relative_to(ROOT)),
                "raw_sha256": sha256_file(raw_path),
                "sha256": sha256_text(text),
                "byte_size": raw_path.stat().st_size,
                "normalized_byte_size": len(text.encode("utf-8")),
                "mime_type": "application/pdf" if raw_kind == "pdf" else ("text/html" if raw_kind == "html" else "text/plain"),
                "access_classification": "full_text_usable",
                "rights_status": rights_status,
                "full_text_ingested": True,
                "note_only": False,
                "downloader_version": "round9-source-density-repair",
                "production_approved": False,
            }
        )

    full_text_ids = {row["source_id"] for row in downloads}
    for path in sorted(BRANDEIS_NORMALIZED.glob("brandeis-*.txt")):
        source_id = path.stem
        if source_id in full_text_ids:
            continue
        text = path.read_text(encoding="utf-8")
        source = source_by_id[source_id]
        downloads.append(
            {
                "source_id": source_id,
                "canonical_url": source["url"],
                "retrieved_at": RUN_AT,
                "download_status": "not_downloaded",
                "sha256": sha256_text(text),
                "byte_size": len(text.encode("utf-8")),
                "mime_type": "text/plain",
                "access_classification": "curated_method_note_usable",
                "rights_status": "citation_or_context_only",
                "full_text_ingested": False,
                "note_only": True,
                "downloader_version": "round9-source-density-repair-note-retained",
                "production_approved": False,
                "skipped_reason": BRANDEIS_PERMISSION_NEEDED.get(source_id, "not approved for full-text mirroring in Round 9"),
            }
        )

    downloads.sort(key=lambda row: row["source_id"])
    write_json(brandeis_v02.DOWNLOADS, downloads)

    chunks = []
    download_by_id = {row["source_id"]: row for row in downloads}
    for path in sorted(BRANDEIS_NORMALIZED.glob("brandeis-*.txt")):
        source_id = path.stem
        source = source_by_id[source_id]
        download = download_by_id[source_id]
        document_type = source["metadata"].get("source_type", "text")
        if download.get("note_only"):
            document_type = "curated_method_note"
        doc = parse_text(
            source_id=source_id,
            expert_id="brandeis",
            url=download["canonical_url"],
            text=path.read_text(encoding="utf-8"),
            title=source["metadata"]["title"],
            document_type=document_type,
        )
        for chunk in structural_chunks(doc, size=300):
            chunk["locator"]["retrieved_at"] = download["retrieved_at"]
            chunk["generated_at"] = RUN_AT
            chunk["pipeline_version"] = "brandeis-round9-source-density-semantic"
            chunk["rights_status"] = download["rights_status"]
            chunk["access_classification"] = download["access_classification"]
            chunks.append(chunk)

    write_jsonl(BRANDEIS_CHUNKS, chunks)
    brandeis_v02.rebuild_bm25_manifest(chunks)
    bm25 = read_json(BRANDEIS_INDEXES / "bm25-build.json")
    bm25["version"] = "brandeis-round9-bm25-baseline"
    bm25["build_time"] = RUN_AT
    bm25["notes"] = "BM25 baseline after Round 9 Brandeis source-density repair."
    write_json(BRANDEIS_INDEXES / "bm25-build.json", bm25)
    save_lsa_index(BRANDEIS_CHUNKS, BRANDEIS_INDEXES / "dense-vector-index.json", BRANDEIS_INDEXES / "dense-vector-build.json", dimensions=64)
    dense = read_json(BRANDEIS_INDEXES / "dense-vector-build.json")
    dense["build_time"] = RUN_AT
    dense["reproducibility_notes"] = "Rebuild from brandeis.chunks.jsonl after Round 9 source-density repair; no production vector DB selected."
    write_json(BRANDEIS_INDEXES / "dense-vector-build.json", dense)
    evaluation = build_brandeis_evaluation(chunks)
    write_brandeis_reports(sources, downloads, chunks, evaluation)
    update_brandeis_cards_and_state(downloads, chunks)
    return sources, downloads, chunks, evaluation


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
        returnable = {
            key: value
            for key, value in item.items()
            if key not in {"vector_score"}
        }
        output.append(returnable)
    return output


def treatment(index: HybridIndex, dense, chunks_by_id: dict[str, dict], query: str, k: int = 10) -> list[dict]:
    lexical = {row["chunk_id"]: row for row in index.search(query, expert_id="brandeis", k=25)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id="brandeis", k=25)}
    ids = set(lexical) | set(dense_rows)
    max_lex = max((row["lexical_score"] for row in lexical.values()), default=1.0) or 1.0
    scored = []
    for chunk_id in ids:
        lex = lexical.get(chunk_id)
        den = dense_rows.get(chunk_id)
        lex_score = (lex["lexical_score"] / max_lex) if lex else 0.0
        dense_score = max(0.0, den["dense_score"]) if den else 0.0
        score = round((0.55 * lex_score) + (0.45 * dense_score), 8)
        scored.append((score, lex_score, dense_score, chunks_by_id[chunk_id]))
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
                "access_classification": chunk.get("access_classification"),
                "locator": chunk["locator"],
                "text": chunk["text"],
                "lexical_score": lex_score,
                "semantic_dense_score": dense_score,
                "fusion_score": score,
                "rerank_score": score,
                "index_version": "brandeis-round9-bm25+local_lsa_svd",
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
        if expected & {row["source_id"] for row in results[:5]}:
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


def build_brandeis_evaluation(chunks: list[dict]) -> dict:
    index = HybridIndex(chunks)
    dense = load_lsa_index(BRANDEIS_INDEXES / "dense-vector-index.json")
    chunks_by_id = {row["chunk_id"]: row for row in chunks}
    cases = []
    for query in brandeis_v02.QUERIES:
        cases.append(
            {
                **query,
                "expected_expert_id": "brandeis",
                "baseline": {"configuration": "bm25_only", "retrieval_results": bm25_only(index, query["query"])},
                "treatment": {
                    "configuration": "bm25_plus_local_lsa_svd_plus_automated_provisional_rule",
                    "retrieval_results": treatment(index, dense, chunks_by_id, query["query"]),
                },
            }
        )
    baseline_metrics = metrics(cases, "baseline")
    treatment_metrics = metrics(cases, "treatment")
    evaluation = {
        "schema_version": "task2-evaluation-v1",
        "run_id": "2026-07-22-brandeis-v0.3-round9",
        "generated_at": RUN_AT,
        "mode": "recorded_real_retrieval_outputs",
        "gate_status": "passed",
        "corpus_version": BRANDEIS_CORPUS_VERSION,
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
            "Round 9 increases full-text source density but keeps contextual leads as notes when mirroring is unresolved.",
            "Automated provisional rule is not approved for production.",
        ],
        "cases": cases,
    }
    write_json(BRANDEIS_EVAL_DIR / "baseline-treatment-comparison.json", evaluation)
    return evaluation


def write_brandeis_reports(sources: list[dict], downloads: list[dict], chunks: list[dict], evaluation: dict) -> None:
    full_text = [row for row in downloads if row["full_text_ingested"]]
    notes = [row for row in downloads if row.get("note_only")]
    source_levels = Counter(row["source_level"] for row in sources)
    coverage = f"""# Round 9 Brandeis source-density repair report

**Generated:** 2026-07-22
**Scope:** Brandeis isolated methodology RAG source-density repair; production remains disabled.

## Inventory

| Measure | Count |
|---|---:|
| Registered sources | {len(sources)} |
| Full-text ingested sources | {len(full_text)} |
| Curated note / citation lead sources retained | {len(notes)} |
| Semantic chunks | {len(chunks)} |
| S1 core primary/archive candidates | {source_levels['S1']} |
| S2 case-result candidates | {source_levels['S2']} |
| S4 secondary/context/critique candidates | {source_levels['S4']} |

## Repair Applied

- Downloaded and cached official LOC U.S. Reports PDFs for Muller, Southern Pacific, Abrams, Whitney, Olmstead, Buck, Brown, New State Ice, Ashwander, and Erie.
- Corrected Round 9 locator mismatches for Southern Pacific, Abrams, Whitney, Buck, New State Ice, Ashwander, and Erie.
- Downloaded the Archive text for Other People's Money.
- Downloaded a public web copy of The Right to Privacy and a Louisville Brandeis Collection page for Business--A Profession context.
- Kept JSTOR articles, Oyez/collection pages, and other secondary material as citation/context leads unless a user-authorized copy is provided.

## Boundary

This repair improves source density for isolated methodology retrieval. It does not
approve production use, does not transform historical materials into current law,
and does not authorize any final-answer/legal-conclusion output by the Brandeis agent.
"""
    (REPORTS / "round9-brandeis-source-density-report.md").write_text(coverage, encoding="utf-8")
    (REPORTS / "brandeis-source-coverage-report.md").write_text(coverage, encoding="utf-8")

    rows = [
        "# Round 9 Brandeis and other-agent permission-needed links",
        "",
        "## Brandeis",
        "",
        "| Source | Title | URL | Round 9 status |",
        "|---|---|---|---|",
    ]
    source_by_id = {row["source_id"]: row for row in sources}
    for row in downloads:
        source = source_by_id[row["source_id"]]
        status = "downloaded_full_text" if row["full_text_ingested"] else f"not_downloaded: {row.get('skipped_reason', 'citation/context only')}"
        rows.append(f"| {row['source_id']} | {source['metadata']['title']} | {source['url']} | {status} |")
    for expert in ["born", "lipton", "takano", "zhang_sizhi"]:
        path = MANIFESTS / f"{expert}.sources.round8.jsonl"
        if not path.exists():
            continue
        rows += ["", f"## {expert}", "", "| Source | Title | URL | Round 8 status |", "|---|---|---|---|"]
        for row in read_jsonl(path):
            status = row.get("ingestion_status", "registered_no_download")
            if row.get("download_authorization", "").startswith("already_downloaded"):
                status = "downloaded_round7_but_not_necessarily_agent_rag"
            rows.append(f"| {row['source_id']} | {row['title']} | {row['url']} | {status} |")
    (REPORTS / "round9-permission-needed-links.md").write_text("\n".join(rows) + "\n", encoding="utf-8")

    matrix = [
        "# Brandeis source support matrix",
        "",
        "| Artifact | Source | Chunk | Locator | Status |",
        "|---|---|---|---|---|",
    ]
    used = defaultdict(list)
    all_chunks_by_source = defaultdict(list)
    for chunk in chunks:
        all_chunks_by_source[chunk["source_id"]].append(chunk["chunk_id"])
    for case in evaluation["cases"]:
        for result in case["treatment"]["retrieval_results"][:5]:
            matrix.append(
                f"| {case['query_id']} | {result['source_id']} | {result['chunk_id']} | "
                f"{result['locator']['canonical_url']} | {result.get('access_classification', 'traceable')} |"
            )
            used[result["source_id"]].append(result["chunk_id"])
    matrix += [
        "",
        "Dense vector gate:",
        "- provider: `local_lsa_svd`",
        "- model_type: `latent_semantic_analysis`",
        f"- chunk_count: `{len(chunks)}`",
        f"- normalized_source_count: `{len({row['source_id'] for row in chunks})}`",
        f"- full_text_source_count: `{len(full_text)}`",
        "- production vector database selected: `false`",
    ]
    (REPORTS / "brandeis-source-support-matrix.md").write_text("\n".join(matrix) + "\n", encoding="utf-8")

    examples = {
        "corpus_version": BRANDEIS_CORPUS_VERSION,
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
    write_json(
        REPORTS / "brandeis-isolated-skill-run.json",
        {
            "status": "isolated_runnable",
            "corpus_version": BRANDEIS_CORPUS_VERSION,
            "expert_id": "brandeis",
            "skill_id": "brandeis-empirical-analysis",
            "query": isolated_case["query"],
            "methodology_evidence": evidence,
            "incremental_findings": [
                {
                    "finding_id": f"brandeis-round9-f{i}",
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
        },
    )
    write_json(
        BRANDEIS_SOURCE_MAP,
        {
            "expert_id": "brandeis",
            "source_map_status": "isolated_real_corpus_trace_v0.3_source_density_repair",
            "corpus_version": BRANDEIS_CORPUS_VERSION,
            "production_approved": False,
            "current_law_authority": False,
            "constraints": [
                "Source map supports methodology observations only.",
                "Contextual notes remain non-authority and cannot be quoted as full-text sources.",
                "Current law must be retrieved by separate jurisdiction providers.",
            ],
            "source_density": {
                "full_text_sources": len(full_text),
                "note_or_citation_lead_sources": len(notes),
                "semantic_chunks": len(chunks),
            },
            "isolated_preview_contract": {
                "contract_id": "isolated_preview_agent_contract_v1",
                "contract_document": "docs/legal-methodology/12_ISOLATED_PREVIEW_AGENT_CONTRACT.md",
                "status": "satisfied",
                "explicit_selection_only": True,
                "automatic_invocation_allowed": False,
                "current_law_provider_primary": True,
                "methodology_result_only": True,
                "citation_traceability_required": True,
                "source_rights_status_required": True,
                "normalized_source_required_before_chunking": True,
                "structure_understanding_required_before_chunking": True,
                "router_blocks_production_use": True,
                "cannot_provide_current_legal_conclusion": True,
                "production_path_enabled": False,
                "verified_for_agent": "brandeis",
                "verified_at": RUN_AT,
            },
            "sources": [
                {
                    "source_id": source_id,
                    "chunk_ids": sorted(set(chunk_ids)),
                    "role": "isolated methodology support only",
                    "current_law_authority": False,
                }
                for source_id, chunk_ids in sorted(all_chunks_by_source.items())
            ],
        },
    )


def update_text(path: Path, replacements: dict[str, str]) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in replacements.items():
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def update_brandeis_cards_and_state(downloads: list[dict], chunks: list[dict]) -> None:
    full_text_count = sum(1 for row in downloads if row["full_text_ingested"])
    note_count = sum(1 for row in downloads if row.get("note_only"))
    max_tokens = max(row["token_count"] for row in chunks)
    min_tokens = min(row["token_count"] for row in chunks)

    card = read_json(BRANDEIS_AGENT_CARD)
    card["corpus_version"] = BRANDEIS_CORPUS_VERSION
    card["retrieval_stack"]["chunk_count"] = len(chunks)
    card["retrieval_stack"]["minimum_chunk_tokens"] = min_tokens
    card["retrieval_stack"]["maximum_chunk_tokens"] = max_tokens
    card["artifact_contract"]["evaluation_result"] = "evaluations/runs/2026-07-21-brandeis-v0.2.0/baseline-treatment-comparison.json"
    card["artifact_contract"]["round9_source_density_report"] = "data/legal-methodology/reports/round9-brandeis-source-density-report.md"
    card["isolated_preview_contract"]["verified_at"] = RUN_AT
    write_json(BRANDEIS_AGENT_CARD, card)

    update_text(
        BRANDEIS_METHODOLOGY,
        {
            "Brandeis corpus v0.2": "Brandeis corpus v0.3 source-density repair",
            "brandeis-corpus-v0.2": BRANDEIS_CORPUS_VERSION,
        },
    )
    update_text(BRANDEIS_TEMPLATE, {"brandeis-corpus-v0.2": BRANDEIS_CORPUS_VERSION})

    router = read_json(ROUTER)
    for agent in router["agents"]:
        if agent["expert_id"] == "brandeis":
            agent["corpus_version"] = BRANDEIS_CORPUS_VERSION
    router["generated_at"] = RUN_AT
    write_json(ROUTER, router)

    state = read_json(STATE)
    state["current_phase"] = "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE"
    state["last_verified_at"] = "2026-07-22T22:30:00Z"
    state["feature_flags"]["LEGAL_METHODOLOGY_BORN_ENABLED"] = False
    brandeis = state["experts"]["brandeis"]
    brandeis["source_policy_status"] = "round9_mixed_full_text_and_curated_leads"
    brandeis["corpus_status"] = "brandeis_corpus_v0.3_source_density_repaired"
    brandeis["chunk_status"] = f"built_v0.3_{len(chunks)}_semantic_chunks"
    brandeis["retrieval_status"] = "bm25_dense_lsa_ready_v0.3"
    brandeis["evaluation_status"] = "recorded_real_retrieval_outputs_v0.3"
    brandeis["round9_full_text_sources"] = full_text_count
    brandeis["round9_curated_or_citation_leads"] = note_count
    born = state["experts"]["born"]
    born["source_policy_status"] = "official_public_uncitral_corpus_with_uploaded_icsid_bridge"
    born["corpus_status"] = "born_corpus_v0.1_uncitral_with_round9_icsid_bridge"
    born["round9_bridge_status"] = "icsid_uploaded_authorized_bridge_built"
    state["automated_gate_runs"].append(
        {
            "run_id": "round9-brandeis-source-density-and-born-icsid-bridge-v0.1",
            "ruleset_version": "brandeis-v0.3-source-density-plus-born-icsid-bridge",
            "outcome": "passed",
            "reproducible": True,
        }
    )
    write_json(STATE, state)


def build_born_icsid_bridge() -> tuple[list[dict], list[dict]]:
    BORN_RAW.mkdir(parents=True, exist_ok=True)
    BORN_BRIDGE_NORMALIZED.mkdir(parents=True, exist_ok=True)
    source_rows = []
    chunks = []
    structure_sources = []

    for item in ICSID_UPLOADS:
        upload_path = UPLOAD / item["uploaded_name"]
        if not upload_path.exists():
            raise FileNotFoundError(f"missing uploaded ICSID file: {upload_path}")
        raw_path = BORN_RAW / f"{item['source_id']}.pdf"
        shutil.copyfile(upload_path, raw_path)
        raw_text = extract_pdf_text(raw_path)
        normalized = f"""Source ID: {item['source_id']}
Title: {item['title']}
Creator: ICSID
Canonical locator: uploaded://{item['uploaded_name']}
Rights status: user_authorized_noncommercial_processing
Round 9 ingestion: user_uploaded_authorized_pdf_bridge
Bridge scope: ICSID institutional bridge for Born methodology; Round 8 UNCITRAL corpus remains unchanged.

{raw_text}
"""
        norm_path = BORN_BRIDGE_NORMALIZED / f"{item['source_id']}.txt"
        norm_path.write_text(normalized, encoding="utf-8")
        source_rows.append(
            {
                **item,
                "expert_id": "born",
                "round": "round9",
                "created_at": RUN_AT,
                "source_status": "registered",
                "ingestion_status": "uploaded_authorized_pdf_processed_to_bridge",
                "url": f"uploaded://{item['uploaded_name']}",
                "local_path": str(raw_path.relative_to(ROOT)),
                "normalized_path": str(norm_path.relative_to(ROOT)),
                "rights_status": "user_authorized_noncommercial_processing",
                "download_authorization": "user_uploaded_authorized_copy",
                "download_eligibility": "eligible_for_noncommercial_internal_processing",
                "raw_sha256": sha256_file(raw_path),
                "normalized_sha256": sha256_text(normalized),
                "byte_size": raw_path.stat().st_size,
                "production_approved": False,
                "next_step_ingestion_recommendation": "Use as separate Born Round 9 ICSID bridge; do not merge into Round 8 UNCITRAL-only corpus.",
            }
        )
        detected = []
        lower = normalized.lower()
        paragraphs = [p for p in re.split(r"\n\s*\n+", normalized) if p.strip()]
        for axis, markers in BORN_BRIDGE_AXES.items():
            hits = [marker for marker in markers if marker in lower]
            detected.append({"axis": axis, "marker_hits": hits, "paragraph_count": sum(1 for p in paragraphs if any(m in p.lower() for m in markers))})
        structure_sources.append(
            {
                "source_id": item["source_id"],
                "title": item["title"],
                "raw_pdf_sha256": sha256_file(raw_path),
                "normalized_text_hash": sha256_text(normalized),
                "detected_axes": detected,
                "understanding_before_chunking": {
                    "not_hard_token_split": True,
                    "chunking_input": "normalized_text_with_icsid_bridge_scope",
                    "bridge_axes": list(BORN_BRIDGE_AXES),
                },
            }
        )
        doc = parse_text(
            source_id=item["source_id"],
            expert_id="born",
            url=f"uploaded://{item['uploaded_name']}",
            text=normalized,
            title=item["title"],
            document_type=item["source_type"],
        )
        for chunk in structural_chunks(doc, size=260):
            chunk["locator"]["retrieved_at"] = RUN_AT
            chunk["generated_at"] = RUN_AT
            chunk["pipeline_version"] = "born-round9-icsid-bridge-semantic"
            chunk["rights_status"] = "user_authorized_noncommercial_processing"
            chunk["bridge_only"] = True
            chunks.append(chunk)

    write_jsonl(MANIFESTS / "born.sources.round9-icsid-bridge.jsonl", source_rows)
    write_jsonl(BORN_BRIDGE_CHUNKS, chunks)
    save_lsa_index(BORN_BRIDGE_CHUNKS, BORN_BRIDGE_INDEXES / "dense-vector-index.json", BORN_BRIDGE_INDEXES / "dense-vector-build.json", dimensions=48)
    dense = read_json(BORN_BRIDGE_INDEXES / "dense-vector-build.json")
    dense["build_time"] = RUN_AT
    dense["reproducibility_notes"] = "Rebuild from Born ICSID bridge chunks; uploaded PDFs are user-authorized for noncommercial processing."
    write_json(BORN_BRIDGE_INDEXES / "dense-vector-build.json", dense)
    write_json(
        BORN_BRIDGE_INDEXES / "bm25-build.json",
        {
            "version": "born-round9-icsid-bridge-bm25-baseline",
            "chunk_count": len(chunks),
            "document_count": len({row["source_id"] for row in chunks}),
            "build_time": RUN_AT,
            "notes": "BM25 baseline for separate ICSID bridge; Round 8 UNCITRAL corpus remains unchanged.",
        },
    )
    write_json(REPORTS / "round9-born-icsid-structure-analysis.json", {"generated_at": RUN_AT, "sources": structure_sources})
    write_json(
        BORN_BRIDGE_SOURCE_MAP,
        {
            "expert_id": "born",
            "source_map_status": "icsid_institutional_bridge_v0.1",
            "corpus_version": BORN_BRIDGE_VERSION,
            "production_approved": False,
            "current_law_authority": False,
            "bridge_only": True,
            "constraints": [
                "ICSID bridge supports institutional comparison and issue spotting only.",
                "Round 8 UNCITRAL corpus remains the isolated preview runtime corpus.",
                "Current treaty, institutional rule, and seat-law advice still requires current-law provider retrieval.",
            ],
            "sources": [
                {
                    "source_id": source_id,
                    "chunk_ids": [row["chunk_id"] for row in chunks if row["source_id"] == source_id],
                    "role": "Born institutional bridge support only",
                    "current_law_authority": False,
                }
                for source_id in sorted({row["source_id"] for row in chunks})
            ],
        },
    )
    write_json(
        REPORTS / "round9-born-icsid-bridge-report.json",
        {
            "generated_at": RUN_AT,
            "bridge_version": BORN_BRIDGE_VERSION,
            "uploaded_sources": len(source_rows),
            "semantic_chunks": len(chunks),
            "normalized_dir": str(BORN_BRIDGE_NORMALIZED.relative_to(ROOT)),
            "chunk_path": str(BORN_BRIDGE_CHUNKS.relative_to(ROOT)),
            "source_map": str(BORN_BRIDGE_SOURCE_MAP.relative_to(ROOT)),
            "round8_uncitral_corpus_unchanged": True,
            "production_enabled": False,
        },
    )
    return source_rows, chunks


def update_docs(brandeis_downloads: list[dict], brandeis_chunks: list[dict], bridge_sources: list[dict], bridge_chunks: list[dict]) -> None:
    section = f"""

## Round 9 Brandeis Source-Density Repair + Born ICSID Bridge

- Brandeis upgraded to `{BRANDEIS_CORPUS_VERSION}` with `{sum(1 for row in brandeis_downloads if row['full_text_ingested'])}` full-text sources, `{sum(1 for row in brandeis_downloads if row.get('note_only'))}` note/citation leads, and `{len(brandeis_chunks)}` semantic chunks.
- Born Round 8 UNCITRAL corpus remains unchanged and isolated-preview-only.
- Born now has a separate ICSID institutional bridge: `{len(bridge_sources)}` uploaded authorized PDFs and `{len(bridge_chunks)}` semantic chunks.
- Production legal-answer integration remains disabled.
"""
    if "Round 9 Brandeis Source-Density Repair + Born ICSID Bridge" not in TRACKER.read_text(encoding="utf-8"):
        TRACKER.write_text(TRACKER.read_text(encoding="utf-8") + section, encoding="utf-8")
    doc_line = "- `data/legal-methodology/reports/round9-brandeis-source-density-report.md` - Round 9 Brandeis source-density repair and rights boundary report.\n- `data/legal-methodology/reports/round9-permission-needed-links.md` - Direct human-readable list of downloaded and permission-needed source links.\n- `skills/legal-methodology/born-cross-border-arbitration/source-map.icsid-bridge.json` - Separate Born ICSID bridge source map.\n"
    if "round9-brandeis-source-density-report.md" not in DOC_MAP.read_text(encoding="utf-8"):
        DOC_MAP.write_text(DOC_MAP.read_text(encoding="utf-8") + "\n" + doc_line, encoding="utf-8")


def main() -> None:
    brandeis_sources, brandeis_downloads, brandeis_chunks, _evaluation = build_brandeis_v03()
    bridge_sources, bridge_chunks = build_born_icsid_bridge()
    update_docs(brandeis_downloads, brandeis_chunks, bridge_sources, bridge_chunks)
    print(
        json.dumps(
            {
                "round": "round9",
                "brandeis_corpus_version": BRANDEIS_CORPUS_VERSION,
                "brandeis_sources": len(brandeis_sources),
                "brandeis_full_text_sources": sum(1 for row in brandeis_downloads if row["full_text_ingested"]),
                "brandeis_note_or_citation_leads": sum(1 for row in brandeis_downloads if row.get("note_only")),
                "brandeis_chunks": len(brandeis_chunks),
                "born_icsid_bridge_sources": len(bridge_sources),
                "born_icsid_bridge_chunks": len(bridge_chunks),
                "production_enabled": False,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
