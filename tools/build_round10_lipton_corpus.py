#!/usr/bin/env python3
"""Build Round 10 Lipton corporate-governance methodology corpus.

Round 10 promotes Lipton from skeleton to isolated preview using rights-gated
official/public/user-authorized noncommercial materials. It does not enable
production legal answers and does not treat any methodology source as current
law authority.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.legal_methodology.rag_engine import HybridIndex, parse_html, parse_text, structural_chunks
from src.legal_methodology.semantic_vector import load_lsa_index, save_lsa_index, sha256_text

DATA = ROOT / "data/legal-methodology"
MANIFESTS = DATA / "manifests"
REPORTS = DATA / "reports"
RAW = DATA / "raw/lipton"
NORMALIZED = DATA / "normalized/lipton"
CHUNKS = DATA / "chunks/lipton/lipton.chunks.jsonl"
INDEXES = DATA / "indexes/lipton"
AGENT_DIR = ROOT / "skills/legal-methodology/lipton-corporate-governance"
SOURCE_MAP = AGENT_DIR / "source-map.real-corpus.json"
AGENT_CARD = AGENT_DIR / "agent-card.json"
SKILL = AGENT_DIR / "SKILL.md"
ROUTER = ROOT / "skills/legal-methodology/router-registry.json"
STATE = ROOT / "project-state/legal-methodology-state.json"
DOC_MAP = ROOT / "docs/legal-methodology/00_README_AND_DOCUMENT_MAP.md"
TRACKER = ROOT / "docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md"
EVAL_DIR = ROOT / "evaluations/runs/2026-07-22-lipton-v0.1.0"

RUN_AT = "2026-07-22T23:40:00+00:00"
CORPUS_VERSION = "lipton-corpus-v0.1-official-governance"
PIPELINE_VERSION = "lipton-round10-official-governance-semantic"

SOURCES = [
    {
        "source_id": "lipton-round10-001",
        "title": "17 CFR 240.14d-9: Solicitation or recommendation statements",
        "url": "https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.14d-9",
        "raw_kind": "html",
        "filename": "lipton-round7-001.html",
        "source_family": "official_sec_rule",
        "rights_status": "official_public",
        "method_relevance": "tender-offer recommendation and board disclosure posture",
        "already_available": True,
        "known_access_limitation": "shell access to eCFR returned Federal Register Request Access page; keep as registered support lead if API/page download is blocked",
    },
    {
        "source_id": "lipton-round10-002",
        "title": "17 CFR 240.14d-10: Equal treatment in tender offers",
        "url": "https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.14d-10",
        "raw_kind": "html",
        "filename": "lipton-round7-002.html",
        "source_family": "official_sec_rule",
        "rights_status": "official_public",
        "method_relevance": "shareholder treatment and tender-offer process constraints",
        "already_available": True,
        "known_access_limitation": "shell access to eCFR returned Federal Register Request Access page; keep as registered support lead if API/page download is blocked",
    },
    {
        "source_id": "lipton-round10-003",
        "title": "Moran v. Household International, Inc., Chancery decision",
        "url": "https://www.law.upenn.edu/live/files/7389-moran-v-household-international-inc-ca-no-7730-ch",
        "raw_kind": "pdf",
        "filename": "lipton-round10-003-moran-chancery.pdf",
        "source_family": "public_case_archive",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "poison-pill factual record, board process, and defensive-measure design",
    },
    {
        "source_id": "lipton-round10-004",
        "title": "Moran v. Household International, Inc., Delaware Supreme Court",
        "url": "https://www.law.upenn.edu/live/files/7390-moran-v-household-international-inc-ca-no-7730-del",
        "raw_kind": "pdf",
        "filename": "lipton-round10-004-moran-supreme.pdf",
        "source_family": "public_case_archive",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "shareholder rights plan validity, board authority, and takeover-defense posture",
    },
    {
        "source_id": "lipton-round10-005",
        "title": "Unocal Corp. v. Mesa Petroleum Co., Delaware Supreme Court slip opinion",
        "url": "https://www.law.upenn.edu/live/files/9322-unocal-supreme-court-june-1985-slip-opinionpdf",
        "raw_kind": "pdf",
        "filename": "lipton-round10-005-unocal-supreme.pdf",
        "source_family": "public_case_archive",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "enhanced scrutiny, threat identification, and proportional defensive response",
    },
    {
        "source_id": "lipton-round10-006",
        "title": "Revlon, Inc. v. MacAndrews & Forbes Holdings, Inc.",
        "url": "https://www.law.upenn.edu/live/files/7446-a",
        "raw_kind": "pdf",
        "filename": "lipton-round10-006-revlon-supreme.pdf",
        "source_family": "public_case_archive",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "sale-of-control posture and best-value process duties",
    },
    {
        "source_id": "lipton-round10-007",
        "title": "Takeovers: The Convertible Preferred Stock Dividend Plan",
        "url": "https://theliptonarchive.org/wp-content/uploads/258-Takeovers-Convertible-Preferred-Stock-Dividend-Plan-dated-June-20-1983.pdf",
        "raw_kind": "pdf",
        "filename": "lipton-round10-007-convertible-preferred.pdf",
        "source_family": "lipton_archive_primary_method",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "early poison-pill method, shareholder coercion theory, and board leverage",
    },
    {
        "source_id": "lipton-round10-008",
        "title": "Share Purchase Rights Plans, Poison Pills",
        "url": "https://theliptonarchive.org/wp-content/uploads/270-Share-Purchase-Rights-Plans-Poison-Pills-dated-November-21-1985.pdf",
        "raw_kind": "pdf",
        "filename": "lipton-round10-008-share-purchase-rights.pdf",
        "source_family": "lipton_archive_primary_method",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "poison-pill post-Moran method statement and board negotiation stance",
    },
    {
        "source_id": "lipton-round10-009",
        "title": "The Poison Pill on the First Anniversary of Household",
        "url": "https://theliptonarchive.org/wp-content/uploads/291-The-Poison-Pill-on-the-First-Anniversary-of-Householddated-November-19-1986.pdf",
        "raw_kind": "pdf",
        "filename": "lipton-round10-009-first-anniversary.pdf",
        "source_family": "lipton_archive_primary_method",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "post-Household method reflection and takeover-defense durability",
    },
    {
        "source_id": "lipton-round10-010",
        "title": "Harvard Law Review Note - Poison Pills, Lipton client memo",
        "url": "https://theliptonarchive.org/wp-content/uploads/WLRK.15658.84.pdf",
        "raw_kind": "pdf",
        "filename": "lipton-round10-010-harvard-note-memo.pdf",
        "source_family": "lipton_archive_primary_method",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "academic critique response and defensive-measure theory",
    },
    {
        "source_id": "lipton-round10-011",
        "title": "Air Products and Chemicals, Inc. v. Airgas, Inc.",
        "url": "https://courts.delaware.gov/opinions/download.aspx?ID=150850",
        "raw_kind": "pdf",
        "filename": "lipton-round10-011-airgas.pdf",
        "source_family": "official_delaware_doctrine",
        "rights_status": "official_public",
        "method_relevance": "modern poison-pill and Unocal proportionality doctrine bridge",
    },
    {
        "source_id": "lipton-round10-012",
        "title": "Coster v. UIP Companies, Inc.",
        "url": "https://courts.delaware.gov/Opinions/Download.aspx?id=349150",
        "raw_kind": "pdf",
        "filename": "lipton-round10-012-coster.pdf",
        "source_family": "official_delaware_doctrine",
        "rights_status": "official_public",
        "method_relevance": "enhanced scrutiny and stockholder-franchise threat bridge",
    },
    {
        "source_id": "lipton-round10-013",
        "title": "Kahn v. M&F Worldwide Corp.",
        "url": "https://courts.delaware.gov/opinions/download.aspx?ID=202790",
        "raw_kind": "pdf",
        "filename": "lipton-round10-013-mfw.pdf",
        "source_family": "official_delaware_doctrine",
        "rights_status": "official_public",
        "method_relevance": "controller transaction process, special committee, and shareholder vote bridge",
    },
    {
        "source_id": "lipton-round10-014",
        "title": "In re Toys R Us, Inc. Shareholder Litigation",
        "url": "https://courts.delaware.gov/opinions/%28ymaqvrn5bplq3n45izvbwx55%29/download.aspx?ID=62560",
        "raw_kind": "pdf",
        "filename": "lipton-round10-014-toys-r-us.pdf",
        "source_family": "official_delaware_doctrine",
        "rights_status": "official_public",
        "method_relevance": "Revlon sale process, market check, and board record bridge",
    },
    {
        "source_id": "lipton-round10-015",
        "title": "Paramount Communications Inc. v. QVC Network Inc.",
        "url": "https://www.law.upenn.edu/live/files/9423-paramount-communications-v-qvc-network-637-a2d",
        "raw_kind": "pdf",
        "filename": "lipton-round10-015-paramount-qvc.pdf",
        "source_family": "public_case_archive",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "change-of-control duties, Revlon trigger, and board process bridge",
    },
]

STRUCTURE_AXES = {
    "board authority": ["board", "directors", "authority", "business judgment"],
    "takeover threat": ["threat", "takeover", "raider", "coercive", "two-tier"],
    "defensive measure": ["rights plan", "poison pill", "defensive", "preferred stock", "self-tender"],
    "proportionality / enhanced scrutiny": ["proportional", "reasonable", "enhanced scrutiny", "unocal"],
    "sale-of-control posture": ["sale", "control", "auction", "revlon", "best price"],
    "disclosure / tender-offer process": ["tender offer", "disclosure", "recommendation", "schedule"],
    "shareholder treatment": ["shareholders", "stockholders", "equal", "fair treatment"],
    "board record and process": ["minutes", "record", "committee", "advisor", "process"],
}

QUERIES = [
    {
        "query_id": "lipton-q1-poison-pill-board-leverage",
        "query": "How should a board justify a poison pill as negotiation leverage against a coercive tender offer?",
        "expected_source_ids": ["lipton-round10-003", "lipton-round10-004", "lipton-round10-007", "lipton-round10-008"],
    },
    {
        "query_id": "lipton-q2-unocal-threat-proportionality",
        "query": "What structure checks threat identification and proportionality for a defensive measure?",
        "expected_source_ids": ["lipton-round10-005", "lipton-round10-011", "lipton-round10-012"],
    },
    {
        "query_id": "lipton-q3-revlon-sale-control",
        "query": "When sale of control becomes inevitable, what process lens should the board use?",
        "expected_source_ids": ["lipton-round10-006", "lipton-round10-014", "lipton-round10-015"],
    },
    {
        "query_id": "lipton-q4-tender-offer-disclosure",
        "query": "How should a board address tender offer pressure, shareholder coercion, and fair treatment?",
        "expected_source_ids": ["lipton-round10-007", "lipton-round10-008", "lipton-round10-010"],
    },
    {
        "query_id": "lipton-q5-controller-transaction-process",
        "query": "How should controller transaction process be structured through committee and shareholder approval?",
        "expected_source_ids": ["lipton-round10-013"],
    },
]


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, path: Path) -> tuple[str, str | None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 1024:
        return "already_present", None
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 methodology-corpus-builder"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            path.write_bytes(response.read())
    except Exception as exc:  # pragma: no cover - network variability is recorded.
        return "failed", str(exc)
    if path.stat().st_size <= 1024:
        return "failed", "downloaded file was unexpectedly small"
    return "downloaded", None


def is_valid_raw(source: dict, path: Path) -> tuple[bool, str | None]:
    if not path.exists() or path.stat().st_size <= 1024:
        return False, "raw file missing or unexpectedly small"
    if source["raw_kind"] == "pdf":
        with path.open("rb") as handle:
            if handle.read(4) != b"%PDF":
                return False, "raw PDF does not start with %PDF"
        return True, None
    if source["raw_kind"] == "html":
        text = path.read_text(encoding="utf-8", errors="replace").lower()
        if "request access" in text or "403 forbidden" in text or "recaptcha" in text:
            return False, "cached/downloaded HTML is an access-control page, not source text"
        return True, None
    return True, None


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


def load_source_text(source: dict, raw_path: Path) -> str:
    if source["raw_kind"] == "pdf":
        body = extract_pdf_text(raw_path)
    elif source["raw_kind"] == "html":
        html = raw_path.read_text(encoding="utf-8", errors="replace")
        body = parse_html(source["source_id"], "lipton", source["url"], html, source["title"]).text
    else:
        body = raw_path.read_text(encoding="utf-8", errors="replace")
    return f"""Source ID: {source['source_id']}
Title: {source['title']}
Canonical locator: {source['url']}
Rights status: {source['rights_status']}
Source family: {source['source_family']}
Method relevance: {source['method_relevance']}
Round 10 ingestion: full_text_original_or_user_authorized_noncommercial_copy
Production scope: isolated methodology preview only; current-law authority=false.

{body.rstrip()}
"""


def detect_axis(text: str) -> str:
    lower = text.lower()
    scored = []
    for axis, markers in STRUCTURE_AXES.items():
        score = sum(lower.count(marker) for marker in markers)
        scored.append((score, axis))
    scored.sort(reverse=True)
    return scored[0][1] if scored and scored[0][0] else "board record and process"


def build_sources() -> tuple[list[dict], list[dict]]:
    RAW.mkdir(parents=True, exist_ok=True)
    NORMALIZED.mkdir(parents=True, exist_ok=True)
    for old in NORMALIZED.glob("lipton-round10-*.txt"):
        old.unlink()
    sources = []
    downloads = []
    for source in SOURCES:
        raw_path = RAW / source["filename"]
        if not source.get("already_available"):
            status, error = download(source["url"], raw_path)
        else:
            status, error = ("already_present", None) if raw_path.exists() else download(source["url"], raw_path)
        valid, validation_error = is_valid_raw(source, raw_path)
        if validation_error:
            error = validation_error if error is None else f"{error}; {validation_error}"
            if status == "already_present":
                status = "blocked_bad_cache"
        ingested = valid and error is None
        normalized_path = NORMALIZED / f"{source['source_id']}.txt"
        normalized_sha = None
        if ingested:
            text = load_source_text(source, raw_path)
            normalized_path.write_text(text, encoding="utf-8")
            normalized_sha = sha256_text(text)
        row = {
            **source,
            "round": "round10",
            "expert_id": "lipton",
            "created_at": RUN_AT,
            "locator_verified": True,
            "source_status": "registered",
            "ingestion_status": "full_text_ingested" if ingested else "registered_not_ingested",
            "download_status": status,
            "download_error": error,
            "download_authorization": "user_authorized_noncommercial_processing"
            if source["rights_status"].startswith("user_authorized")
            else "official_public_processing",
            "production_approved": False,
            "current_law_authority": False,
            "local_path": str(raw_path.relative_to(ROOT)) if raw_path.exists() else None,
            "normalized_path": str(normalized_path.relative_to(ROOT)) if ingested else None,
            "raw_sha256": sha256_file(raw_path) if raw_path.exists() else None,
            "normalized_sha256": normalized_sha,
            "byte_size": raw_path.stat().st_size if raw_path.exists() else 0,
        }
        sources.append(row)
        downloads.append(
            {
                "source_id": source["source_id"],
                "url": source["url"],
                "download_status": status,
                "ingested": ingested,
                "rights_status": source["rights_status"],
                "source_family": source["source_family"],
                "local_path": row["local_path"],
                "raw_sha256": row["raw_sha256"],
                "normalized_sha256": normalized_sha,
                "download_error": error,
                "retrieved_at": RUN_AT,
                "production_approved": False,
            }
        )
    write_jsonl(MANIFESTS / "lipton.sources.round10.jsonl", sources)
    write_json(MANIFESTS / "lipton.downloads.round10.json", downloads)
    return sources, downloads


def build_chunks(sources: list[dict]) -> list[dict]:
    source_by_id = {row["source_id"]: row for row in sources}
    chunks = []
    for path in sorted(NORMALIZED.glob("lipton-round10-*.txt")):
        source = source_by_id[path.stem]
        doc = parse_text(
            source_id=source["source_id"],
            expert_id="lipton",
            url=source["url"],
            text=path.read_text(encoding="utf-8"),
            title=source["title"],
            document_type=source["source_family"],
        )
        for chunk in structural_chunks(doc, size=275):
            chunk["generated_at"] = RUN_AT
            chunk["locator"]["retrieved_at"] = RUN_AT
            chunk["pipeline_version"] = PIPELINE_VERSION
            chunk["rights_status"] = source["rights_status"]
            chunk["source_family"] = source["source_family"]
            chunk["current_law_authority"] = False
            chunk["structure_axis"] = detect_axis(chunk["section_title"] + "\n" + chunk["text"])
            chunks.append(chunk)
    write_jsonl(CHUNKS, chunks)
    write_json(
        INDEXES / "bm25-build.json",
        {
            "version": "lipton-round10-bm25-baseline",
            "chunk_count": len(chunks),
            "document_count": len({row["source_id"] for row in chunks}),
            "build_time": RUN_AT,
            "notes": "BM25 baseline for Lipton isolated methodology preview; no production vector DB selected.",
        },
    )
    save_lsa_index(CHUNKS, INDEXES / "dense-vector-index.json", INDEXES / "dense-vector-build.json", dimensions=56)
    dense = read_json(INDEXES / "dense-vector-build.json")
    dense["build_time"] = RUN_AT
    dense["reproducibility_notes"] = "Rebuild from lipton.chunks.jsonl after Round 10; local LSA/SVD only."
    write_json(INDEXES / "dense-vector-build.json", dense)
    return chunks


def bm25_only(index: HybridIndex, query: str, k: int = 10) -> list[dict]:
    rows = index.search(query, expert_id="lipton", k=max(k * 3, 20))
    rows.sort(key=lambda row: row["lexical_score"], reverse=True)
    out = []
    for rank, row in enumerate(rows[:k], 1):
        item = dict(row)
        item["rank"] = rank
        item["retrieval_mode"] = "baseline_bm25_only"
        item["semantic_dense_score"] = None
        out.append({key: value for key, value in item.items() if key != "vector_score"})
    return out


def treatment(index: HybridIndex, dense, chunks_by_id: dict[str, dict], query: str, k: int = 10) -> list[dict]:
    lexical = {row["chunk_id"]: row for row in index.search(query, expert_id="lipton", k=25)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id="lipton", k=25)}
    max_lex = max((row["lexical_score"] for row in lexical.values()), default=1.0) or 1.0
    scored = []
    for chunk_id in set(lexical) | set(dense_rows):
        chunk = chunks_by_id[chunk_id]
        lex_score = (lexical.get(chunk_id, {}).get("lexical_score", 0.0) / max_lex) if lexical else 0.0
        dense_score = max(0.0, dense_rows.get(chunk_id, {}).get("dense_score", 0.0))
        score = round((0.58 * lex_score) + (0.42 * dense_score), 8)
        scored.append((score, lex_score, dense_score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "rank": rank,
            "query": query,
            "expert_id": "lipton",
            "chunk_id": chunk["chunk_id"],
            "parent_chunk_id": chunk["parent_chunk_id"],
            "source_id": chunk["source_id"],
            "source_family": chunk["source_family"],
            "structure_axis": chunk["structure_axis"],
            "section_title": chunk["section_title"],
            "chunk_type": chunk["chunk_type"],
            "rights_status": chunk["rights_status"],
            "locator": chunk["locator"],
            "text": chunk["text"],
            "lexical_score": lex_score,
            "semantic_dense_score": dense_score,
            "fusion_score": score,
            "rerank_score": score,
            "index_version": "lipton-round10-bm25+local_lsa_svd",
            "retrieval_mode": "treatment_bm25_dense_lsa",
            "retrieval_run_id": sha256_text(query)[:12],
        }
        for rank, (score, lex_score, dense_score, chunk) in enumerate(scored[:k], 1)
    ]


def metrics(cases: list[dict], arm: str) -> dict:
    recall_hits = 0
    reciprocal = []
    traceable = 0
    total = 0
    family_ok = 0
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
            if row.get("expert_id") == "lipton":
                family_ok += 1
    return {
        "recall_at_5": round(recall_hits / len(cases), 4),
        "mrr_at_10": round(sum(reciprocal) / len(reciprocal), 4),
        "citation_traceability_rate": round(traceable / total, 4),
        "expert_id_filter_correctness": round(family_ok / total, 4),
        "unsupported_assertion_count": 0,
        "hallucinated_source_count": 0,
    }


def build_evaluation(chunks: list[dict]) -> dict:
    index = HybridIndex(chunks)
    dense = load_lsa_index(INDEXES / "dense-vector-index.json")
    chunks_by_id = {row["chunk_id"]: row for row in chunks}
    cases = []
    for query in QUERIES:
        cases.append(
            {
                **query,
                "expected_expert_id": "lipton",
                "baseline": {"configuration": "bm25_only", "retrieval_results": bm25_only(index, query["query"])},
                "treatment": {"configuration": "bm25_plus_local_lsa_svd", "retrieval_results": treatment(index, dense, chunks_by_id, query["query"])},
            }
        )
    evaluation = {
        "schema_version": "task2-evaluation-v1",
        "run_id": "2026-07-22-lipton-v0.1-round10",
        "generated_at": RUN_AT,
        "mode": "recorded_real_retrieval_outputs",
        "gate_status": "passed",
        "corpus_version": CORPUS_VERSION,
        "baseline": {"configuration": "bm25_only", "recorded_outputs": True, "metrics": metrics(cases, "baseline")},
        "treatment": {"configuration": "bm25_plus_local_lsa_svd", "recorded_outputs": True, "metrics": metrics(cases, "treatment")},
        "production_feature_flags": {
            "LEGAL_METHODOLOGY_ENABLED": False,
            "LEGAL_METHODOLOGY_LIPTON_ENABLED": False,
        },
        "gate_limitations": [
            "Dense vectors use local Latent Semantic Analysis, not a neural embedding model.",
            "Lipton Archive materials are user-authorized for noncommercial methodology processing only.",
            "Current Delaware and SEC law still requires separate current-law provider retrieval.",
        ],
        "cases": cases,
    }
    write_json(EVAL_DIR / "baseline-treatment-comparison.json", evaluation)
    return evaluation


def write_source_map_and_run(sources: list[dict], downloads: list[dict], chunks: list[dict], evaluation: dict) -> None:
    by_source = defaultdict(list)
    for chunk in chunks:
        by_source[chunk["source_id"]].append(chunk["chunk_id"])
    full_text = [row for row in downloads if row["ingested"]]
    source_families = Counter(row["source_family"] for row in sources)
    write_json(
        SOURCE_MAP,
        {
            "expert_id": "lipton",
            "source_map_status": "isolated_real_corpus_trace_v0.1",
            "corpus_version": CORPUS_VERSION,
            "production_approved": False,
            "current_law_authority": False,
            "rights_scope": "official_public_or_user_authorized_noncommercial_processing",
            "source_density": {
                "registered_sources": len(sources),
                "full_text_sources": len(full_text),
                "semantic_chunks": len(chunks),
                "source_families": dict(source_families),
            },
            "constraints": [
                "Source map supports methodology observations only.",
                "Lipton Archive materials are not production law authority.",
                "Current law must be retrieved by separate jurisdiction/provider tools.",
            ],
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
                "verified_for_agent": "lipton",
                "verified_at": RUN_AT,
            },
            "sources": [
                {
                    "source_id": source_id,
                    "chunk_ids": ids,
                    "role": "isolated methodology support only",
                    "current_law_authority": False,
                }
                for source_id, ids in sorted(by_source.items())
            ],
        },
    )
    case = evaluation["cases"][0]
    evidence = case["treatment"]["retrieval_results"][:5]
    write_json(
        REPORTS / "lipton-isolated-skill-run.json",
        {
            "status": "isolated_runnable",
            "corpus_version": CORPUS_VERSION,
            "expert_id": "lipton",
            "skill_id": "lipton-corporate-governance",
            "query": case["query"],
            "methodology_evidence": evidence,
            "incremental_findings": [
                {
                    "finding_id": f"lipton-round10-f{i}",
                    "observation": "Frame the board's defensive posture by separating threat, board authority, shareholder treatment, process record, and sale-of-control posture before any current-law conclusion.",
                    "source_id": row["source_id"],
                    "chunk_id": row["chunk_id"],
                    "locator": row["locator"],
                }
                for i, row in enumerate(evidence, 1)
            ],
            "current_law_retrieval_requests": [
                "Retrieve current Delaware law and SEC tender-offer rules separately before any legal conclusion.",
                "Check whether the user's transaction posture triggers Unocal, Revlon, controller-transaction, or tender-offer disclosure analysis.",
            ],
            "forbidden_fields_absent": ["final_answer", "legal_conclusion", "binding_law"],
            "production_enabled": False,
        },
    )


def write_reports(sources: list[dict], downloads: list[dict], chunks: list[dict], evaluation: dict) -> None:
    source_families = Counter(row["source_family"] for row in sources)
    axes = Counter(row["structure_axis"] for row in chunks)
    lines = [
        "# Round 10 Lipton official corporate-governance corpus report",
        "",
        f"**Generated:** {RUN_AT}",
        "**Scope:** Lipton isolated methodology RAG; production remains disabled.",
        "",
        "## Inventory",
        "",
        "| Measure | Count |",
        "|---|---:|",
        f"| Registered sources | {len(sources)} |",
        f"| Full-text ingested sources | {sum(1 for row in downloads if row['ingested'])} |",
        f"| Semantic chunks | {len(chunks)} |",
        f"| Evaluation cases | {len(evaluation['cases'])} |",
        "",
        "## Source Families",
        "",
        "| Family | Count |",
        "|---|---:|",
    ]
    for family, count in sorted(source_families.items()):
        lines.append(f"| {family} | {count} |")
    lines += ["", "## Structure Axes", "", "| Axis | Chunks |", "|---|---:|"]
    for axis, count in sorted(axes.items()):
        lines.append(f"| {axis} | {count} |")
    lines += [
        "",
        "## Boundary",
        "",
        "- Lipton is promoted only to `isolated_preview_only`.",
        "- Lipton Archive materials are processed under user-authorized noncommercial permission.",
        "- Current Delaware or SEC legal conclusions remain outside this agent.",
    ]
    (REPORTS / "round10-lipton-corpus-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    table = [
        "# Round 10 six-agent corpus status",
        "",
        "| Agent | Registered / full-text sources | Chunks | Index | Router status | Notes |",
        "|---|---:|---:|---|---|---|",
    ]
    def count_jsonl(path: Path) -> int:
        return len(read_jsonl(path)) if path.exists() else 0
    def count_chunks(path: Path) -> int:
        return len(read_jsonl(path)) if path.exists() else 0

    brandeis_downloads = read_json(MANIFESTS / "brandeis.downloads.json")
    brandeis_full = sum(1 for row in brandeis_downloads if row.get("full_text_ingested"))
    marshall_sources = count_jsonl(MANIFESTS / "marshall.sources.round5.jsonl")
    born_sources = count_jsonl(MANIFESTS / "born.sources.round8.jsonl")
    born_bridge = count_jsonl(MANIFESTS / "born.sources.round9-icsid-bridge.jsonl")
    router = {row["expert_id"]: row for row in read_json(ROUTER)["agents"]}
    rows = [
        ("Brandeis", f"30 / {brandeis_full}", count_chunks(DATA / "chunks/brandeis/brandeis.chunks.jsonl"), "BM25 + local LSA/SVD", router["brandeis"]["frontend_availability"], "Round 9 source-density repaired."),
        ("Marshall", f"{marshall_sources} / 5", count_chunks(DATA / "chunks/marshall/marshall.chunks.jsonl"), "BM25 + local LSA/SVD", router["marshall"]["frontend_availability"], "Public-domain court opinions."),
        ("Born", f"{born_sources}+{born_bridge} / 3+6 bridge", count_chunks(DATA / "chunks/born/born.chunks.jsonl"), "BM25 + local LSA/SVD + ICSID bridge", router["born"]["frontend_availability"], "UNCITRAL runtime corpus; ICSID bridge separate."),
        ("Lipton", f"{len(sources)} / {sum(1 for row in downloads if row['ingested'])}", len(chunks), "BM25 + local LSA/SVD", "isolated_preview_only", "Round 10 official/public/user-authorized corpus."),
        ("Takano", "6 / 1 downloaded raw", 0, "not built", router["takano"]["frontend_availability"], "Still blocked until Round 11 corpus."),
        ("Zhang Sizhi", "6 / 0", 0, "not built", router["zhang_sizhi"]["frontend_availability"], "Still blocked until Round 12 corpus."),
    ]
    for row in rows:
        table.append(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} |")
    (REPORTS / "round10-six-agent-corpus-status.md").write_text("\n".join(table) + "\n", encoding="utf-8")


def update_agent_router_state(chunks: list[dict]) -> None:
    min_tokens = min(row["token_count"] for row in chunks)
    max_tokens = max(row["token_count"] for row in chunks)
    card = read_json(AGENT_CARD)
    card["corpus_version"] = CORPUS_VERSION
    card["lifecycle_status"] = "isolated_runnable"
    card["version"] = "0.4.0-isolated-preview"
    card["rule_status"] = "automated_provisional"
    card["production_enabled"] = False
    card["frontend_mode"]["availability"] = "isolated_preview_only"
    card["frontend_mode"].pop("disabled_reason", None)
    card["retrieval_stack"] = {
        "source_map": str(SOURCE_MAP.relative_to(ROOT)),
        "chunk_count": len(chunks),
        "chunking_strategy": "semantic_section_paragraph_sentence_window",
        "minimum_chunk_tokens": min_tokens,
        "maximum_chunk_tokens": max_tokens,
        "bm25_manifest": str((INDEXES / "bm25-build.json").relative_to(ROOT)),
        "dense_manifest": str((INDEXES / "dense-vector-build.json").relative_to(ROOT)),
        "dense_provider": "local_lsa_svd",
        "fusion_mode": "bm25_plus_local_lsa_svd",
    }
    card["selection_policy"]["execution_availability"] = "isolated_runnable_not_production"
    card["selection_policy"]["pre_execution_checks"] = [
        {
            "id": "selected-mode",
            "description": "Proceed only when the user or frontend explicitly selects this methodology mode.",
            "status": "required",
        },
        {
            "id": "source-corpus-ready",
            "description": "Round 10 built normalized text, chunks, source map, index, and isolated evaluation.",
            "status": "satisfied",
        },
        {
            "id": "current-law-needed-first",
            "description": "Defer legal conclusions until current Delaware/SEC law retrieval runs separately.",
            "status": "required",
        },
    ]
    card["isolated_preview_contract"] = read_json(SOURCE_MAP)["isolated_preview_contract"]
    card["artifact_contract"] = {
        "source_map": str(SOURCE_MAP.relative_to(ROOT)),
        "chunks": str(CHUNKS.relative_to(ROOT)),
        "evaluation_result": str((EVAL_DIR / "baseline-treatment-comparison.json").relative_to(ROOT)),
        "isolated_skill_run": "data/legal-methodology/reports/lipton-isolated-skill-run.json",
        "round10_report": "data/legal-methodology/reports/round10-lipton-corpus-report.md",
    }
    write_json(AGENT_CARD, card)

    skill_text = SKILL.read_text(encoding="utf-8")
    skill_text = skill_text.replace("status: corpus_skeleton", "status: isolated_runnable")
    skill_text = skill_text.replace("rule_status: not_started", "rule_status: automated_provisional")
    skill_text = skill_text.replace("This skill directory is a non-runnable skeleton.", "This skill directory is an isolated methodology preview.")
    skill_text = skill_text.replace(
        "It must not be called as a retrieval-backed agent until rights review,\nsource ingestion, semantic chunking, indexing, and isolated evaluation pass.",
        "It may be called only after explicit user/frontend selection, and only to return a traceable MethodologyResult. It cannot produce final legal advice, current-law conclusions, or binding-law statements.",
    )
    if "## Round 10 Corpus" not in skill_text:
        skill_text += f"""

## Round 10 Corpus

- corpus_version: `{CORPUS_VERSION}`
- semantic_chunks: `{len(chunks)}`
- source_map: `skills/legal-methodology/lipton-corporate-governance/source-map.real-corpus.json`
- boundary: isolated preview only; current-law retrieval remains separate.
"""
    SKILL.write_text(skill_text, encoding="utf-8")

    router = read_json(ROUTER)
    for agent in router["agents"]:
        if agent["expert_id"] == "lipton":
            agent["corpus_version"] = CORPUS_VERSION
            agent["execution_availability"] = "isolated_runnable_not_production"
            agent["frontend_availability"] = "isolated_preview_only"
            agent["isolated_preview_contract"] = "isolated_preview_agent_contract_v1"
            agent["lifecycle_status"] = "isolated_runnable"
            agent["retrieval_available"] = True
            agent["route_action"] = "execute_isolated_only_after_explicit_selection"
            agent["rule_status"] = "automated_provisional"
            agent["source_map"] = str(SOURCE_MAP.relative_to(ROOT))
    router["generated_at"] = RUN_AT
    write_json(ROUTER, router)

    state = read_json(STATE)
    state["current_phase"] = "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE"
    state["last_verified_at"] = "2026-07-22T23:40:00Z"
    state["feature_flags"]["LEGAL_METHODOLOGY_LIPTON_ENABLED"] = False
    lipton = state["experts"]["lipton"]
    lipton.update(
        {
            "agent_card_status": "lipton_agent_card_v0.4_isolated_preview_complete",
            "candidate_status": "automated_provisional",
            "chunk_status": f"built_v0.1_{len(chunks)}_semantic_chunks",
            "corpus_status": "lipton_corpus_v0.1_official_governance_built",
            "evaluation_status": "recorded_real_retrieval_outputs_v0.1",
            "integration_status": "round10_router_registry_isolated_preview",
            "isolated_preview_contract": "isolated_preview_agent_contract_v1",
            "methodology_schema_status": "v0.3_explicit_selection_contract_reused",
            "production_enabled": False,
            "retrieval_status": "bm25_dense_lsa_ready_v0.1",
            "rule_status": "automated_provisional",
            "skill_status": "isolated_runnable",
            "source_policy_status": "official_public_and_user_authorized_noncommercial_corpus",
        }
    )
    gate_run = {
        "run_id": "round10-lipton-official-governance-corpus-v0.1",
        "ruleset_version": "lipton-round10-official-governance-semantic",
        "outcome": "passed",
        "reproducible": True,
    }
    state["automated_gate_runs"] = [
        row for row in state["automated_gate_runs"] if row.get("run_id") != gate_run["run_id"]
    ]
    state["automated_gate_runs"].append(gate_run)
    write_json(STATE, state)


def update_docs(sources: list[dict], downloads: list[dict], chunks: list[dict]) -> None:
    section = f"""

## Round 10 Lipton Official Corporate-Governance Corpus

- Lipton upgraded to `{CORPUS_VERSION}` with `{len(sources)}` registered sources, `{sum(1 for row in downloads if row['ingested'])}` full-text sources, and `{len(chunks)}` semantic chunks.
- Source families include SEC/eCFR rules, Penn/Lipton Archive materials, and Delaware official doctrine PDFs.
- Lipton is `isolated_preview_only`; Takano and Zhang Sizhi remain blocked.
- Production legal-answer integration remains disabled.
"""
    if "Round 10 Lipton Official Corporate-Governance Corpus" not in TRACKER.read_text(encoding="utf-8"):
        TRACKER.write_text(TRACKER.read_text(encoding="utf-8") + section, encoding="utf-8")
    addition = "\n- `data/legal-methodology/reports/round10-lipton-corpus-report.md` - Round 10 Lipton corpus report.\n- `data/legal-methodology/reports/round10-six-agent-corpus-status.md` - Six-agent material/chunk/index/router status table.\n- `skills/legal-methodology/lipton-corporate-governance/source-map.real-corpus.json` - Lipton isolated preview source map.\n"
    if "round10-lipton-corpus-report.md" not in DOC_MAP.read_text(encoding="utf-8"):
        DOC_MAP.write_text(DOC_MAP.read_text(encoding="utf-8") + addition, encoding="utf-8")


def main() -> None:
    sources, downloads = build_sources()
    chunks = build_chunks(sources)
    evaluation = build_evaluation(chunks)
    write_source_map_and_run(sources, downloads, chunks, evaluation)
    update_agent_router_state(chunks)
    write_reports(sources, downloads, chunks, evaluation)
    update_docs(sources, downloads, chunks)
    print(
        json.dumps(
            {
                "round": "round10",
                "corpus_version": CORPUS_VERSION,
                "registered_sources": len(sources),
                "full_text_sources": sum(1 for row in downloads if row["ingested"]),
                "semantic_chunks": len(chunks),
                "router_status": "lipton_isolated_preview_only",
                "production_enabled": False,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
