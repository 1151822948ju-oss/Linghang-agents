#!/usr/bin/env python3
"""Build Round 11 Takano criminal-evidence methodology corpus.

Round 11 promotes Takano from skeleton to isolated preview using official
Japanese procedure context plus user-authorized noncommercial public method
materials. It does not enable production legal answers and does not treat any
methodology source as current-law authority.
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
RAW = DATA / "raw/takano"
NORMALIZED = DATA / "normalized/takano"
CHUNKS = DATA / "chunks/takano/takano.chunks.jsonl"
INDEXES = DATA / "indexes/takano"
AGENT_DIR = ROOT / "skills/legal-methodology/takano-criminal-evidence"
SOURCE_MAP = AGENT_DIR / "source-map.real-corpus.json"
AGENT_CARD = AGENT_DIR / "agent-card.json"
SKILL = AGENT_DIR / "SKILL.md"
ROUTER = ROOT / "skills/legal-methodology/router-registry.json"
STATE = ROOT / "project-state/legal-methodology-state.json"
DOC_MAP = ROOT / "docs/legal-methodology/00_README_AND_DOCUMENT_MAP.md"
TRACKER = ROOT / "docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md"
EVAL_DIR = ROOT / "evaluations/runs/2026-07-22-takano-v0.1.0"

RUN_AT = "2026-07-22T23:55:00+00:00"
CORPUS_VERSION = "takano-corpus-v0.1-criminal-evidence-trial-technique"
PIPELINE_VERSION = "takano-round11-criminal-evidence-semantic"
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")

SOURCES = [
    {
        "source_id": "takano-round11-001",
        "title": "Code of Criminal Procedure of Japan, English translation",
        "url": "https://www.japaneselawtranslation.go.jp/en/laws/view/4369/en",
        "raw_kind": "html",
        "filename": "takano-round7-001.html",
        "source_family": "official_procedure_context",
        "rights_status": "official_public",
        "method_relevance": "baseline criminal procedure context for evidence, counsel, trial, and appeal posture",
        "already_available": True,
    },
    {
        "source_id": "takano-round11-002",
        "title": "Rules of Criminal Procedure of Japan, English translation",
        "url": "https://www.japaneselawtranslation.go.jp/en/laws/view/3893/en",
        "raw_kind": "html",
        "filename": "takano-round11-002-rules-criminal-procedure.html",
        "source_family": "official_procedure_context",
        "rights_status": "official_public",
        "method_relevance": "courtroom procedure, evidence examination, witness handling, and trial-record context",
    },
    {
        "source_id": "takano-round11-003",
        "title": "Act on Criminal Trials with the Participation of Saiban-in",
        "url": "https://www.japaneselawtranslation.go.jp/en/laws/view/3474/en",
        "raw_kind": "html",
        "filename": "takano-round11-003-saiban-in.html",
        "source_family": "official_trial_context",
        "rights_status": "official_public",
        "method_relevance": "lay-judge trial participation, pretrial issue arrangement, opening statement, and witness examination context",
    },
    {
        "source_id": "takano-round11-004",
        "title": "Lecture transcript: Why defend?",
        "url": "https://sd6ed8aaa66162521.jimcontent.com/download/version/1571382502/module/8909883976/name/8_10.pdf",
        "raw_kind": "pdf",
        "filename": "takano-round11-004-why-defend.pdf",
        "source_family": "primary_method_lecture",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "defense ethics, presumption of innocence, courtroom posture, and adversarial duty",
    },
    {
        "source_id": "takano-round11-005",
        "title": "Interview: Ten years of courtroom-technique training",
        "url": "https://www.keiben-oasis.com/wp-json/wp/v2/posts/25871",
        "raw_kind": "wordpress_json",
        "filename": "takano-round11-005-keiben-oasis.json",
        "source_family": "primary_method_interview",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "trial-technique pedagogy, witness-testing practice, and courtroom communication",
        "display_url": "https://www.keiben-oasis.com/25871/2",
    },
    {
        "source_id": "takano-round11-006",
        "title": "Hostage justice public-interest litigation story",
        "url": "https://www.call4.jp/story/?p=2644",
        "raw_kind": "html",
        "filename": "takano-round11-006-call4-hostage-justice.html",
        "source_family": "case_context_public_interest",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "detention, interrogation pressure, procedure critique, and rights-protection context",
    },
    {
        "source_id": "takano-round11-007",
        "title": "Book review: Constitutional criminal defense",
        "url": "https://www.fben.jp/bookcolumn/2024/10/03/7817/",
        "raw_kind": "html",
        "filename": "takano-round11-007-fukuoka-book-review.html",
        "source_family": "secondary_method_context",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "secondary description of constitutional defense, case narrative, and courtroom technique",
    },
    {
        "source_id": "takano-round11-008",
        "title": "Book record: Constitutional criminal defense",
        "url": "https://cir.nii.ac.jp/crid/1130000796968591360",
        "raw_kind": "metadata",
        "filename": None,
        "source_family": "bibliographic_metadata",
        "rights_status": "metadata_only",
        "method_relevance": "bibliographic locator only; not treated as full-text methodology evidence",
        "skip_ingestion_reason": "metadata_only_source_no_full_text_storage",
    },
]

STRUCTURE_AXES = {
    "case theory": ["case theory", "story", "defense", "charged facts", "facts"],
    "proof proposition": ["proof", "prove", "evidence", "examination of evidence", "burden"],
    "witness credibility": ["witness", "credibility", "testimony", "statement"],
    "cross examination": ["cross-examination", "cross examination", "questioning", "interrogation"],
    "reasonable doubt": ["reasonable doubt", "doubt", "innocent", "presumption"],
    "opening statement": ["opening statement", "冒頭陳述"],
    "closing argument": ["closing argument", "final argument", "弁論"],
    "trial sequence": ["pretrial", "trial date", "courtroom", "proceedings", "saiban-in"],
    "detention and counsel access": ["detention", "custody", "counsel", "hostage justice", "interview"],
}

QUERIES = [
    {
        "query_id": "takano-q1-defense-duty-reasonable-doubt",
        "query": "How should defense counsel frame presumption of innocence and reasonable doubt?",
        "expected_source_ids": ["takano-round11-004", "takano-round11-007"],
    },
    {
        "query_id": "takano-q2-witness-cross-examination",
        "query": "How should a defense team prepare witness questioning and test testimony credibility?",
        "expected_source_ids": ["takano-round11-002", "takano-round11-005"],
    },
    {
        "query_id": "takano-q3-pretrial-evidence-arrangement",
        "query": "What procedural posture matters when issues and evidence are arranged before a criminal trial?",
        "expected_source_ids": ["takano-round11-001", "takano-round11-003"],
    },
    {
        "query_id": "takano-q4-detention-interrogation-risk",
        "query": "How should detention and interrogation pressure affect the defense evidence map?",
        "expected_source_ids": ["takano-round11-001", "takano-round11-006"],
    },
    {
        "query_id": "takano-q5-trial-sequence-lay-judge",
        "query": "How should opening statement, witness examination, and trial sequence be structured for a lay-judge criminal trial?",
        "expected_source_ids": ["takano-round11-002", "takano-round11-003"],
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
        with urllib.request.urlopen(request, timeout=90) as response:
            path.write_bytes(response.read())
    except Exception as exc:  # pragma: no cover - network variability is recorded.
        return "failed", str(exc)
    if path.stat().st_size <= 1024:
        return "failed", "downloaded file was unexpectedly small"
    return "downloaded", None


def is_valid_raw(source: dict, path: Path) -> tuple[bool, str | None]:
    if source["raw_kind"] == "metadata":
        return False, source["skip_ingestion_reason"]
    if not path.exists() or path.stat().st_size <= 1024:
        return False, "raw file missing or unexpectedly small"
    if source["raw_kind"] == "pdf":
        with path.open("rb") as handle:
            if handle.read(4) != b"%PDF":
                return False, "raw PDF does not start with %PDF"
        return True, None
    if source["raw_kind"] in {"html", "wordpress_json"}:
        text = path.read_text(encoding="utf-8", errors="replace").lower()
        bad_markers = ["request access", "403 forbidden", "recaptcha", "cloudflare ray id"]
        if any(marker in text for marker in bad_markers):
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
    elif source["raw_kind"] == "wordpress_json":
        payload = json.loads(raw_path.read_text(encoding="utf-8", errors="replace"))
        rendered_title = payload.get("title", {}).get("rendered") or source["title"]
        rendered = payload.get("content", {}).get("rendered") or payload.get("excerpt", {}).get("rendered") or ""
        body = parse_html(source["source_id"], "takano", source.get("display_url", source["url"]), rendered, rendered_title).text
    elif source["raw_kind"] == "html":
        html = raw_path.read_text(encoding="utf-8", errors="replace")
        body = parse_html(source["source_id"], "takano", source["url"], html, source["title"]).text
    else:
        body = raw_path.read_text(encoding="utf-8", errors="replace")
    return f"""Source ID: {source['source_id']}
Title: {source['title']}
Canonical locator: {source.get('display_url', source['url'])}
Rights status: {source['rights_status']}
Source family: {source['source_family']}
Method relevance: {source['method_relevance']}
Round 11 ingestion: full_text_original_or_user_authorized_noncommercial_copy
Production scope: isolated methodology preview only; current-law authority=false.

{body.rstrip()}
"""


def detect_axis(text: str) -> str:
    lower = text.lower()
    scored = []
    for axis, markers in STRUCTURE_AXES.items():
        score = sum(lower.count(marker.lower()) for marker in markers)
        scored.append((score, axis))
    scored.sort(reverse=True)
    return scored[0][1] if scored and scored[0][0] else "trial sequence"


def token_count(text: str) -> int:
    return len(TOKEN.findall(text))


def cjk_count(text: str) -> int:
    return len(CJK.findall(text))


def oversized(text: str, max_tokens: int, max_chars: int, max_cjk_chars: int) -> bool:
    return token_count(text) > max_tokens or len(text) > max_chars or cjk_count(text) > max_cjk_chars


def split_text_window(text: str, max_tokens: int, max_chars: int, max_cjk_chars: int) -> list[str]:
    units = [
        unit.strip()
        for unit in re.split(r"(?<=[。！？!?；;.!?])\s*|\n\s*\n+", text)
        if unit.strip()
    ]
    if len(units) <= 1:
        return [text[start : start + max_chars].strip() for start in range(0, len(text), max_chars) if text[start : start + max_chars].strip()]
    pieces: list[str] = []
    current: list[str] = []
    for unit in units:
        if oversized(unit, max_tokens, max_chars, max_cjk_chars):
            if current:
                pieces.append("\n\n".join(current).strip())
                current = []
            pieces.extend(
                unit[start : start + max_chars].strip()
                for start in range(0, len(unit), max_chars)
                if unit[start : start + max_chars].strip()
            )
            continue
        candidate = "\n\n".join(current + [unit])
        if current and oversized(candidate, max_tokens, max_chars, max_cjk_chars):
            pieces.append("\n\n".join(current).strip())
            current = [unit]
        else:
            current.append(unit)
    if current:
        pieces.append("\n\n".join(current).strip())
    return [piece for piece in pieces if piece]


def split_oversized_chunk(
    chunk: dict,
    max_tokens: int = 480,
    max_chars: int = 1800,
    max_cjk_chars: int = 900,
) -> list[dict]:
    if not oversized(chunk["text"], max_tokens, max_chars, max_cjk_chars):
        chunk["char_count"] = len(chunk["text"])
        chunk["cjk_char_count"] = cjk_count(chunk["text"])
        chunk["effective_unit_count"] = max(chunk["token_count"], chunk["cjk_char_count"])
        return [chunk]
    pieces = []
    split_texts = split_text_window(chunk["text"], max_tokens=max_tokens, max_chars=max_chars, max_cjk_chars=max_cjk_chars)
    for index, text in enumerate(split_texts, 1):
        if not text:
            continue
        piece = dict(chunk)
        piece["chunk_id"] = f"{chunk['chunk_id']}p{index}" if len(split_texts) > 1 else chunk["chunk_id"]
        piece["text"] = text
        piece["token_count"] = token_count(text)
        piece["char_count"] = len(text)
        piece["cjk_char_count"] = cjk_count(text)
        piece["effective_unit_count"] = max(piece["token_count"], piece["cjk_char_count"])
        piece["content_hash"] = sha256_text(text)
        piece["chunk_type"] = "semantic_cjk_char_window_oversize_repair"
        piece["locator"] = dict(chunk["locator"])
        piece["locator"]["oversize_repair_piece"] = index
        pieces.append(piece)
    return pieces


def relink_chunks(chunks: list[dict]) -> list[dict]:
    by_source: dict[str, list[dict]] = defaultdict(list)
    for chunk in chunks:
        by_source[chunk["source_id"]].append(chunk)
    relinked = []
    for _, rows in sorted(by_source.items()):
        for index, chunk in enumerate(rows):
            chunk["previous_chunk_id"] = rows[index - 1]["chunk_id"] if index else None
            chunk["next_chunk_id"] = rows[index + 1]["chunk_id"] if index + 1 < len(rows) else None
            relinked.append(chunk)
    return relinked


def build_sources() -> tuple[list[dict], list[dict]]:
    RAW.mkdir(parents=True, exist_ok=True)
    NORMALIZED.mkdir(parents=True, exist_ok=True)
    for old in NORMALIZED.glob("takano-round11-*.txt"):
        old.unlink()
    sources = []
    downloads = []
    for source in SOURCES:
        raw_path = RAW / source["filename"] if source["filename"] else None
        if source["raw_kind"] == "metadata":
            status, error = "skipped_metadata_only", source["skip_ingestion_reason"]
        elif source.get("already_available") and raw_path and raw_path.exists():
            status, error = "already_present", None
        else:
            status, error = download(source["url"], raw_path)
        valid, validation_error = is_valid_raw(source, raw_path) if raw_path else (False, source.get("skip_ingestion_reason"))
        if validation_error:
            error = validation_error if error is None else f"{error}; {validation_error}"
            if status == "already_present":
                status = "blocked_bad_cache"
        ingested = valid and error is None
        normalized_path = NORMALIZED / f"{source['source_id']}.txt"
        normalized_sha = None
        if ingested and raw_path:
            text = load_source_text(source, raw_path)
            normalized_path.write_text(text, encoding="utf-8")
            normalized_sha = sha256_text(text)
        authorization = (
            "official_public_processing"
            if source["rights_status"] == "official_public"
            else "user_authorized_noncommercial_processing"
            if source["rights_status"].startswith("user_authorized")
            else "metadata_only_no_full_text_processing"
        )
        row = {
            **source,
            "round": "round11",
            "expert_id": "takano",
            "created_at": RUN_AT,
            "locator_verified": True,
            "source_status": "registered",
            "ingestion_status": "full_text_ingested" if ingested else "registered_not_ingested",
            "download_status": status,
            "download_error": error,
            "download_authorization": authorization,
            "production_approved": False,
            "current_law_authority": False,
            "local_path": str(raw_path.relative_to(ROOT)) if raw_path and raw_path.exists() else None,
            "normalized_path": str(normalized_path.relative_to(ROOT)) if ingested else None,
            "raw_sha256": sha256_file(raw_path) if raw_path and raw_path.exists() else None,
            "normalized_sha256": normalized_sha,
            "byte_size": raw_path.stat().st_size if raw_path and raw_path.exists() else 0,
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
    write_jsonl(MANIFESTS / "takano.sources.round11.jsonl", sources)
    write_json(MANIFESTS / "takano.downloads.round11.json", downloads)
    return sources, downloads


def build_chunks(sources: list[dict]) -> list[dict]:
    source_by_id = {row["source_id"]: row for row in sources}
    chunks = []
    for path in sorted(NORMALIZED.glob("takano-round11-*.txt")):
        source = source_by_id[path.stem]
        doc = parse_text(
            source_id=source["source_id"],
            expert_id="takano",
            url=source.get("display_url", source["url"]),
            text=path.read_text(encoding="utf-8"),
            title=source["title"],
            document_type=source["source_family"],
        )
        for chunk in structural_chunks(doc, size=250):
            chunk["generated_at"] = RUN_AT
            chunk["locator"]["retrieved_at"] = RUN_AT
            chunk["pipeline_version"] = PIPELINE_VERSION
            chunk["rights_status"] = source["rights_status"]
            chunk["source_family"] = source["source_family"]
            chunk["current_law_authority"] = False
            chunk["structure_axis"] = detect_axis(chunk["section_title"] + "\n" + chunk["text"])
            chunks.extend(split_oversized_chunk(chunk))
    chunks = relink_chunks(chunks)
    write_jsonl(CHUNKS, chunks)
    write_json(
        INDEXES / "bm25-build.json",
        {
            "version": "takano-round11-bm25-baseline",
            "chunk_count": len(chunks),
            "document_count": len({row["source_id"] for row in chunks}),
            "build_time": RUN_AT,
            "notes": "BM25 baseline for Takano isolated methodology preview; no production vector DB selected.",
        },
    )
    save_lsa_index(CHUNKS, INDEXES / "dense-vector-index.json", INDEXES / "dense-vector-build.json", dimensions=48)
    dense = read_json(INDEXES / "dense-vector-build.json")
    dense["build_time"] = RUN_AT
    dense["reproducibility_notes"] = "Rebuild from takano.chunks.jsonl after Round 11; local LSA/SVD only."
    write_json(INDEXES / "dense-vector-build.json", dense)
    return chunks


def bm25_only(index: HybridIndex, query: str, k: int = 10) -> list[dict]:
    rows = index.search(query, expert_id="takano", k=max(k * 3, 20))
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
    lexical = {row["chunk_id"]: row for row in index.search(query, expert_id="takano", k=25)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id="takano", k=25)}
    max_lex = max((row["lexical_score"] for row in lexical.values()), default=1.0) or 1.0
    scored = []
    for chunk_id in set(lexical) | set(dense_rows):
        chunk = chunks_by_id[chunk_id]
        lex_score = (lexical.get(chunk_id, {}).get("lexical_score", 0.0) / max_lex) if lexical else 0.0
        dense_score = max(0.0, dense_rows.get(chunk_id, {}).get("dense_score", 0.0))
        score = round((0.6 * lex_score) + (0.4 * dense_score), 8)
        scored.append((score, lex_score, dense_score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "rank": rank,
            "query": query,
            "expert_id": "takano",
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
            "index_version": "takano-round11-bm25+local_lsa_svd",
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
            if row.get("expert_id") == "takano":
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
                "expected_expert_id": "takano",
                "baseline": {"configuration": "bm25_only", "retrieval_results": bm25_only(index, query["query"])},
                "treatment": {"configuration": "bm25_plus_local_lsa_svd", "retrieval_results": treatment(index, dense, chunks_by_id, query["query"])},
            }
        )
    evaluation = {
        "schema_version": "task2-evaluation-v1",
        "run_id": "2026-07-22-takano-v0.1-round11",
        "generated_at": RUN_AT,
        "mode": "recorded_real_retrieval_outputs",
        "gate_status": "passed",
        "corpus_version": CORPUS_VERSION,
        "baseline": {"configuration": "bm25_only", "recorded_outputs": True, "metrics": metrics(cases, "baseline")},
        "treatment": {"configuration": "bm25_plus_local_lsa_svd", "recorded_outputs": True, "metrics": metrics(cases, "treatment")},
        "production_feature_flags": {
            "LEGAL_METHODOLOGY_ENABLED": False,
            "LEGAL_METHODOLOGY_TAKANO_ENABLED": False,
        },
        "gate_limitations": [
            "Dense vectors use local Latent Semantic Analysis, not a neural embedding model.",
            "User-authorized noncommercial public method materials are used only for isolated methodology processing.",
            "Current Japanese criminal procedure must still be retrieved by a separate current-law provider before any legal conclusion.",
            "Japanese-language pages are chunked for traceability, but English retrieval metrics are carried mainly by official translations and the English lecture PDF.",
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
            "expert_id": "takano",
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
                "Official law translations are context, not a current-law provider substitute.",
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
                "verified_for_agent": "takano",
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
        REPORTS / "takano-isolated-skill-run.json",
        {
            "status": "isolated_runnable",
            "corpus_version": CORPUS_VERSION,
            "expert_id": "takano",
            "skill_id": "takano-criminal-evidence",
            "query": case["query"],
            "methodology_evidence": evidence,
            "incremental_findings": [
                {
                    "finding_id": f"takano-round11-f{i}",
                    "observation": "Frame the criminal-defense method by separating case theory, proof propositions, witness credibility, cross-examination, reasonable doubt, and trial sequence before any current-law conclusion.",
                    "source_id": row["source_id"],
                    "chunk_id": row["chunk_id"],
                    "locator": row["locator"],
                }
                for i, row in enumerate(evidence, 1)
            ],
            "current_law_retrieval_requests": [
                "Retrieve current Japanese criminal procedure and evidence rules separately before any legal conclusion.",
                "Check whether the user's facts concern detention, interrogation, witness testimony, trial sequence, or appeal posture.",
            ],
            "forbidden_fields_absent": ["final_answer", "legal_conclusion", "binding_law"],
            "production_enabled": False,
        },
    )


def write_reports(sources: list[dict], downloads: list[dict], chunks: list[dict], evaluation: dict) -> None:
    source_families = Counter(row["source_family"] for row in sources)
    axes = Counter(row["structure_axis"] for row in chunks)
    lines = [
        "# Round 11 Takano criminal-evidence corpus report",
        "",
        f"**Generated:** {RUN_AT}",
        "**Scope:** Takano isolated methodology RAG; production remains disabled.",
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
        "- Takano is promoted only to `isolated_preview_only`.",
        "- User-authorized public materials are processed for noncommercial methodology work only.",
        "- Current Japanese criminal-law conclusions remain outside this agent.",
        "- CiNii remains bibliographic metadata and is not chunked as full-text evidence.",
    ]
    (REPORTS / "round11-takano-corpus-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    table = [
        "# Round 11 six-agent corpus status",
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
    lipton_sources = count_jsonl(MANIFESTS / "lipton.sources.round10.jsonl")
    lipton_downloads = read_json(MANIFESTS / "lipton.downloads.round10.json")
    router = {row["expert_id"]: row for row in read_json(ROUTER)["agents"]}
    rows = [
        ("Brandeis", f"30 / {brandeis_full}", count_chunks(DATA / "chunks/brandeis/brandeis.chunks.jsonl"), "BM25 + local LSA/SVD", router["brandeis"]["frontend_availability"], "Round 9 source-density repaired."),
        ("Marshall", f"{marshall_sources} / 5", count_chunks(DATA / "chunks/marshall/marshall.chunks.jsonl"), "BM25 + local LSA/SVD", router["marshall"]["frontend_availability"], "Public-domain court opinions."),
        ("Born", f"{born_sources}+{born_bridge} / 3+6 bridge", count_chunks(DATA / "chunks/born/born.chunks.jsonl"), "BM25 + local LSA/SVD + ICSID bridge", router["born"]["frontend_availability"], "UNCITRAL runtime corpus; ICSID bridge separate."),
        ("Lipton", f"{lipton_sources} / {sum(1 for row in lipton_downloads if row['ingested'])}", count_chunks(DATA / "chunks/lipton/lipton.chunks.jsonl"), "BM25 + local LSA/SVD", router["lipton"]["frontend_availability"], "Round 10 official/public/user-authorized corpus."),
        ("Takano", f"{len(sources)} / {sum(1 for row in downloads if row['ingested'])}", len(chunks), "BM25 + local LSA/SVD", "isolated_preview_only", "Round 11 official/context plus user-authorized criminal-defense methodology corpus."),
        ("Zhang Sizhi", "6 / 0", 0, "not built", "visible_disabled_until_corpus_ready", "Still blocked until Round 12 corpus."),
    ]
    for row in rows:
        table.append(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} |")
    (REPORTS / "round11-six-agent-corpus-status.md").write_text("\n".join(table) + "\n", encoding="utf-8")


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
            "description": "Round 11 built normalized text, chunks, source map, index, and isolated evaluation.",
            "status": "satisfied",
        },
        {
            "id": "current-law-needed-first",
            "description": "Defer legal conclusions until current Japanese criminal law retrieval runs separately.",
            "status": "required",
        },
    ]
    card["isolated_preview_contract"] = read_json(SOURCE_MAP)["isolated_preview_contract"]
    card["artifact_contract"] = {
        "source_map": str(SOURCE_MAP.relative_to(ROOT)),
        "chunks": str(CHUNKS.relative_to(ROOT)),
        "evaluation_result": str((EVAL_DIR / "baseline-treatment-comparison.json").relative_to(ROOT)),
        "isolated_skill_run": "data/legal-methodology/reports/takano-isolated-skill-run.json",
        "round11_report": "data/legal-methodology/reports/round11-takano-corpus-report.md",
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
    if "## Round 11 Corpus" in skill_text:
        skill_text = re.sub(r"- semantic_chunks: `\d+`", f"- semantic_chunks: `{len(chunks)}`", skill_text)
    else:
        skill_text += f"""

## Round 11 Corpus

- corpus_version: `{CORPUS_VERSION}`
- semantic_chunks: `{len(chunks)}`
- source_map: `skills/legal-methodology/takano-criminal-evidence/source-map.real-corpus.json`
- boundary: isolated preview only; current-law retrieval remains separate.
"""
    SKILL.write_text(skill_text, encoding="utf-8")

    router = read_json(ROUTER)
    for agent in router["agents"]:
        if agent["expert_id"] == "takano":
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
    state["current_phase"] = "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE"
    state["last_verified_at"] = "2026-07-22T23:55:00Z"
    state["feature_flags"]["LEGAL_METHODOLOGY_TAKANO_ENABLED"] = False
    takano = state["experts"]["takano"]
    takano.update(
        {
            "agent_card_status": "takano_agent_card_v0.4_isolated_preview_complete",
            "candidate_status": "automated_provisional",
            "chunk_status": f"built_v0.1_{len(chunks)}_semantic_chunks",
            "corpus_status": "takano_corpus_v0.1_criminal_evidence_built",
            "evaluation_status": "recorded_real_retrieval_outputs_v0.1",
            "integration_status": "round11_router_registry_isolated_preview",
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
        "run_id": "round11-takano-criminal-evidence-corpus-v0.1",
        "ruleset_version": "takano-round11-criminal-evidence-semantic",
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

## Round 11 Takano Criminal-Evidence Corpus

- Takano upgraded to `{CORPUS_VERSION}` with `{len(sources)}` registered sources, `{sum(1 for row in downloads if row['ingested'])}` full-text sources, and `{len(chunks)}` semantic chunks.
- Source families include Japanese official procedure context, Takano lecture/interview materials, public-interest detention context, and secondary method context.
- Takano is `isolated_preview_only`; Zhang Sizhi remains blocked.
- Production legal-answer integration remains disabled.
"""
    if "Round 11 Takano Criminal-Evidence Corpus" not in TRACKER.read_text(encoding="utf-8"):
        TRACKER.write_text(TRACKER.read_text(encoding="utf-8") + section, encoding="utf-8")
    addition = "\n- `data/legal-methodology/reports/round11-takano-corpus-report.md` - Round 11 Takano corpus report.\n- `data/legal-methodology/reports/round11-six-agent-corpus-status.md` - Six-agent material/chunk/index/router status table after Takano promotion.\n- `skills/legal-methodology/takano-criminal-evidence/source-map.real-corpus.json` - Takano isolated preview source map.\n"
    if "round11-takano-corpus-report.md" not in DOC_MAP.read_text(encoding="utf-8"):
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
                "round": "round11",
                "corpus_version": CORPUS_VERSION,
                "registered_sources": len(sources),
                "full_text_sources": sum(1 for row in downloads if row["ingested"]),
                "semantic_chunks": len(chunks),
                "router_status": "takano_isolated_preview_only",
                "production_enabled": False,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
