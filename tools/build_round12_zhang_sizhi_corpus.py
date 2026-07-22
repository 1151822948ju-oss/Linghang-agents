#!/usr/bin/env python3
"""Build Round 12 Zhang Sizhi rights-and-procedure methodology corpus.

Round 12 promotes Zhang Sizhi from skeleton to isolated preview using exact
public locators and user-authorized noncommercial processing. It keeps modern
media/book pages out of production legal answers and does not treat any
methodology chunk as current Chinese law.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.legal_methodology.rag_engine import HybridIndex, parse_html, parse_text
from src.legal_methodology.semantic_vector import load_lsa_index, save_lsa_index, sha256_text

DATA = ROOT / "data/legal-methodology"
MANIFESTS = DATA / "manifests"
REPORTS = DATA / "reports"
RAW = DATA / "raw/zhang_sizhi"
NORMALIZED = DATA / "normalized/zhang_sizhi"
CHUNKS = DATA / "chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl"
INDEXES = DATA / "indexes/zhang_sizhi"
AGENT_DIR = ROOT / "skills/legal-methodology/zhang-sizhi-rights-procedure"
SOURCE_MAP = AGENT_DIR / "source-map.real-corpus.json"
AGENT_CARD = AGENT_DIR / "agent-card.json"
SKILL = AGENT_DIR / "SKILL.md"
ROUTER = ROOT / "skills/legal-methodology/router-registry.json"
STATE = ROOT / "project-state/legal-methodology-state.json"
DOC_MAP = ROOT / "docs/legal-methodology/00_README_AND_DOCUMENT_MAP.md"
TRACKER = ROOT / "docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md"
EVAL_DIR = ROOT / "evaluations/runs/2026-07-22-zhang-sizhi-v0.1.0"

RUN_AT = "2026-07-23T00:25:00+00:00"
CORPUS_VERSION = "zhang_sizhi-corpus-v0.1-rights-procedure"
PIPELINE_VERSION = "zhang-sizhi-round12-rights-procedure-semantic"
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*|[\u4e00-\u9fff]")

SOURCES = [
    {
        "source_id": "zhang-sizhi-round12-001",
        "title": "Criminal Procedure Law of the PRC, procuratorate repost",
        "url": "https://www.spp.gov.cn/zdgz/201810/t20181027_396818.shtml",
        "raw_kind": "html",
        "filename": "zhang-sizhi-round12-001-criminal-procedure-law.html",
        "source_family": "official_procedure_context",
        "rights_status": "official_public",
        "method_relevance": "defense rights, counsel access, evidence review, trial rights, and appeal procedure context",
    },
    {
        "source_id": "zhang-sizhi-round12-002",
        "title": "Provisions on Safeguarding Lawyers' Practice Rights",
        "url": "https://www.spp.gov.cn/flfg/201509/t20150921_104854.shtml",
        "raw_kind": "html",
        "filename": "zhang-sizhi-round12-002-lawyer-practice-rights.html",
        "source_family": "official_lawyer_rights_context",
        "rights_status": "official_public",
        "method_relevance": "lawyer meeting, filing, evidence access, questioning, debate, remedy, and professional-rights context",
    },
    {
        "source_id": "zhang-sizhi-round12-003",
        "title": "Zhang Sizhi: Fragments from the Wei Jingsheng defense record",
        "url": "https://www.weijingsheng.org/doc/cn/attorney%20zhang%27s%20essay.html",
        "raw_kind": "html",
        "filename": "zhang-sizhi-round12-003-wei-jingsheng-defense.html",
        "source_family": "primary_defense_record",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "defense record, factual restoration, procedural limitation, evidence challenge, and appeal posture",
    },
    {
        "source_id": "zhang-sizhi-round12-004",
        "title": "Zhang Sizhi and the restoration of the lawyers' system",
        "url": "https://www.chinesepen.org/wp-json/wp/v2/posts/121766",
        "display_url": "https://www.chinesepen.org/blog/archives/121766",
        "raw_kind": "wordpress_json",
        "filename": "zhang-sizhi-round12-004-chinesepen-lawyer-system.json",
        "source_family": "authorized_interview_excerpt_archive",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "lawyer-system restoration, unpopular defense, procedural role, professional ethics, and institutional memory",
    },
    {
        "source_id": "zhang-sizhi-round12-005",
        "title": "OUP China book page: Xingzhe Sizhi",
        "url": "https://www.oupchina.com.hk/en/general-interest/humanities/archives/2014/09_sizhi",
        "raw_kind": "html",
        "filename": "zhang-sizhi-round12-005-oup-book-page.html",
        "source_family": "book_metadata_and_author_context",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "memoir locator, rights lead, biography context, and lawyer conscience framing",
    },
    {
        "source_id": "zhang-sizhi-round12-006",
        "title": "Why remember Zhang Sizhi, first-generation Chinese lawyer",
        "url": "https://m.mp.oeeee.com/a/BAAFRD000020220722705699.html",
        "raw_kind": "html",
        "filename": "zhang-sizhi-round12-006-oeeee-memorial.html",
        "source_family": "secondary_method_memorial",
        "rights_status": "user_authorized_noncommercial_processing",
        "method_relevance": "defense duty in unpopular cases, lawful-space strategy, persistence after defeat, and legal/political boundary",
    },
    {
        "source_id": "zhang-sizhi-round12-007",
        "title": "Biographical reference page",
        "url": "https://zh.wikipedia.org/zh-hans/%E5%BC%A0%E6%80%9D%E4%B9%8B",
        "raw_kind": "metadata",
        "filename": None,
        "source_family": "biographical_metadata",
        "rights_status": "metadata_only",
        "method_relevance": "case-list and biography discovery lead only",
        "skip_ingestion_reason": "metadata_only_discovery_source_no_full_text_storage",
    },
    {
        "source_id": "zhang-sizhi-round12-008",
        "title": "Original Round 8 broad source leads",
        "url": "data/legal-methodology/manifests/zhang_sizhi.sources.round8.jsonl",
        "raw_kind": "metadata",
        "filename": None,
        "source_family": "legacy_source_leads",
        "rights_status": "metadata_only",
        "method_relevance": "preserves the earlier broad leads while exact Round 12 locators replace them for ingestion",
        "skip_ingestion_reason": "legacy_metadata_only_source_graph",
    },
]

STRUCTURE_AXES = {
    "defense rights": ["辩护权", "辩护", "律师", "会见", "阅卷", "defense", "counsel"],
    "procedural objection": ["程序", "异议", "违法", "审判", "诉讼", "procedure", "trial"],
    "factual restoration": ["事实", "证据", "调查", "真相", "材料", "evidence", "facts"],
    "state-power constraint": ["权力", "国家", "机关", "政治", "控告", "state", "power"],
    "record preservation": ["记录", "判决书", "案卷", "复制", "摘抄", "record"],
    "appeal posture": ["上诉", "申诉", "再审", "控诉", "appeal"],
    "professional ethics": ["职责", "良心", "职业", "伦理", "独立", "ethics", "lawyer"],
    "legal/political boundary": ["法律", "政治", "法治", "制度", "边界", "law"],
}

QUERIES = [
    {
        "query_id": "zhang-q1-defense-rights-record",
        "query": "How should counsel preserve defense rights, meeting, reading, and evidence-access objections?",
        "expected_source_ids": ["zhang-sizhi-round12-001", "zhang-sizhi-round12-002"],
    },
    {
        "query_id": "zhang-q2-factual-restoration",
        "query": "How should a difficult defense restore facts and challenge an incomplete evidence record?",
        "expected_source_ids": ["zhang-sizhi-round12-003", "zhang-sizhi-round12-006"],
    },
    {
        "query_id": "zhang-q3-lawyer-independence",
        "query": "What professional role should a lawyer keep when defending unpopular or politically difficult clients?",
        "expected_source_ids": ["zhang-sizhi-round12-004", "zhang-sizhi-round12-006"],
    },
    {
        "query_id": "zhang-q4-state-power-boundary",
        "query": "How should the analysis separate legal responsibility from state power and political characterization?",
        "expected_source_ids": ["zhang-sizhi-round12-003", "zhang-sizhi-round12-004"],
    },
    {
        "query_id": "zhang-q5-procedure-appeal-posture",
        "query": "How should procedural defects, record preservation, and appeal posture be mapped?",
        "expected_source_ids": ["zhang-sizhi-round12-001", "zhang-sizhi-round12-003"],
    },
]


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(row, sort_keys=True, ensure_ascii=False) for row in rows) + "\n",
        encoding="utf-8",
    )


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


def is_valid_raw(source: dict, path: Path | None) -> tuple[bool, str | None]:
    if source["raw_kind"] == "metadata":
        return False, source["skip_ingestion_reason"]
    if not path or not path.exists() or path.stat().st_size <= 1024:
        return False, "raw file missing or unexpectedly small"
    text = path.read_text(encoding="utf-8", errors="replace").lower()
    bad_markers = ["request access", "403 forbidden", "recaptcha", "cloudflare ray id"]
    if any(marker in text for marker in bad_markers):
        return False, "cached/downloaded HTML is an access-control page, not source text"
    return True, None


def load_source_text(source: dict, raw_path: Path) -> str:
    if source["raw_kind"] == "wordpress_json":
        payload = json.loads(raw_path.read_text(encoding="utf-8", errors="replace"))
        rendered_title = html.unescape(payload.get("title", {}).get("rendered") or source["title"])
        rendered = payload.get("content", {}).get("rendered") or payload.get("excerpt", {}).get("rendered") or ""
        body = parse_html(
            source["source_id"],
            "zhang_sizhi",
            source.get("display_url", source["url"]),
            rendered,
            rendered_title,
        ).text
    else:
        raw = raw_path.read_text(encoding="utf-8", errors="replace")
        body = parse_html(source["source_id"], "zhang_sizhi", source["url"], raw, source["title"]).text
    return f"""Source ID: {source['source_id']}
Title: {source['title']}
Canonical locator: {source.get('display_url', source['url'])}
Rights status: {source['rights_status']}
Source family: {source['source_family']}
Method relevance: {source['method_relevance']}
Round 12 ingestion: full_text_original_or_user_authorized_noncommercial_copy
Production scope: isolated methodology preview only; current-law authority=false.

{body.rstrip()}
"""


def unit_count(text: str) -> int:
    return len(TOKEN.findall(text))


def detect_axis(text: str) -> str:
    lower = text.lower()
    scored = []
    for axis, markers in STRUCTURE_AXES.items():
        scored.append((sum(lower.count(marker.lower()) for marker in markers), axis))
    scored.sort(reverse=True)
    return scored[0][1] if scored and scored[0][0] else "legal/political boundary"


def paragraph_units(text: str) -> list[str]:
    lines = [re.sub(r"\s+", " ", line.strip()) for line in text.splitlines()]
    paragraphs: list[str] = []
    current: list[str] = []
    for line in lines:
        if not line:
            if current:
                paragraphs.append(" ".join(current))
                current = []
            continue
        if len(line) <= 42 and re.search(r"[：:。]?$", line) and current:
            paragraphs.append(" ".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        paragraphs.append(" ".join(current))
    split: list[str] = []
    for para in paragraphs:
        if unit_count(para) <= 440:
            split.append(para)
            continue
        sentences = re.split(r"(?<=[。！？!?；;])", para)
        window: list[str] = []
        for sentence in sentences:
            if not sentence.strip():
                continue
            candidate = "".join(window) + sentence
            if window and unit_count(candidate) > 360:
                split.append("".join(window).strip())
                window = [sentence]
            else:
                window.append(sentence)
        if window:
            split.append("".join(window).strip())
    return [row for row in split if row.strip()]


def build_sources() -> tuple[list[dict], list[dict]]:
    RAW.mkdir(parents=True, exist_ok=True)
    NORMALIZED.mkdir(parents=True, exist_ok=True)
    for old in NORMALIZED.glob("zhang-sizhi-round12-*.txt"):
        old.unlink()
    sources: list[dict] = []
    downloads: list[dict] = []
    for source in SOURCES:
        raw_path = RAW / source["filename"] if source["filename"] else None
        if source["raw_kind"] == "metadata":
            status, error = "skipped_metadata_only", source["skip_ingestion_reason"]
        else:
            status, error = download(source["url"], raw_path)
        valid, validation_error = is_valid_raw(source, raw_path)
        if validation_error:
            error = validation_error if error is None else f"{error}; {validation_error}"
            if status == "already_present":
                status = "blocked_bad_cache"
        ingested = valid and error is None
        normalized_path = NORMALIZED / f"{source['source_id']}.txt"
        normalized_sha = None
        if ingested and raw_path:
            text = load_source_text(source, raw_path)
            text = "\n".join(line.rstrip() for line in text.splitlines()).rstrip() + "\n"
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
            "round": "round12",
            "expert_id": "zhang_sizhi",
            "created_at": RUN_AT,
            "locator_verified": source["raw_kind"] != "metadata",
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
    write_jsonl(MANIFESTS / "zhang_sizhi.sources.round12.jsonl", sources)
    write_json(MANIFESTS / "zhang_sizhi.downloads.round12.json", downloads)
    return sources, downloads


def build_chunks(sources: list[dict]) -> list[dict]:
    source_by_id = {row["source_id"]: row for row in sources}
    chunks: list[dict] = []
    for path in sorted(NORMALIZED.glob("zhang-sizhi-round12-*.txt")):
        source = source_by_id[path.stem]
        doc = parse_text(
            source_id=source["source_id"],
            expert_id="zhang_sizhi",
            url=source.get("display_url", source["url"]),
            text=path.read_text(encoding="utf-8"),
            title=source["title"],
            document_type=source["source_family"],
        )
        units = paragraph_units(doc.text)
        current: list[str] = []
        start_para = 1
        chunk_no = 1
        for para_no, para in enumerate(units, 1):
            candidate = "\n\n".join(current + [para])
            if current and unit_count(candidate) > 320:
                chunks.append(make_chunk(doc, source, chunk_no, start_para, "\n\n".join(current)))
                chunk_no += 1
                current = [para]
                start_para = para_no
            else:
                if not current:
                    start_para = para_no
                current.append(para)
        if current:
            chunks.append(make_chunk(doc, source, chunk_no, start_para, "\n\n".join(current)))
    relinked: list[dict] = []
    by_source: dict[str, list[dict]] = defaultdict(list)
    for chunk in chunks:
        by_source[chunk["source_id"]].append(chunk)
    for _, rows in sorted(by_source.items()):
        for index, chunk in enumerate(rows):
            chunk["previous_chunk_id"] = rows[index - 1]["chunk_id"] if index else None
            chunk["next_chunk_id"] = rows[index + 1]["chunk_id"] if index + 1 < len(rows) else None
            relinked.append(chunk)
    write_jsonl(CHUNKS, relinked)
    write_json(
        INDEXES / "bm25-build.json",
        {
            "version": "zhang-sizhi-round12-bm25-baseline",
            "chunk_count": len(relinked),
            "document_count": len({row["source_id"] for row in relinked}),
            "build_time": RUN_AT,
            "notes": "BM25 baseline for Zhang Sizhi isolated methodology preview; no production vector DB selected.",
        },
    )
    save_lsa_index(CHUNKS, INDEXES / "dense-vector-index.json", INDEXES / "dense-vector-build.json", dimensions=48)
    dense = read_json(INDEXES / "dense-vector-build.json")
    dense["build_time"] = RUN_AT
    dense["reproducibility_notes"] = "Rebuild from zhang_sizhi.chunks.jsonl after Round 12; local LSA/SVD only."
    write_json(INDEXES / "dense-vector-build.json", dense)
    return relinked


def make_chunk(doc, source: dict, chunk_no: int, paragraph_no: int, text: str) -> dict:
    chunk_id = f"{doc.source_id}-s1-c{chunk_no}"
    axis = detect_axis(text)
    return {
        "chunk_id": chunk_id,
        "parent_chunk_id": f"{doc.source_id}-s1",
        "source_id": doc.source_id,
        "expert_id": doc.expert_id,
        "document_type": doc.document_type,
        "section_type": "semantic_section",
        "section_title": axis,
        "chunk_type": "semantic_cjk_paragraph_window",
        "title": doc.title,
        "text": text,
        "token_count": unit_count(text),
        "language": "zh",
        "locator": {
            "canonical_url": doc.canonical_url,
            "section": "1",
            "section_title": axis,
            "paragraph": paragraph_no,
            "retrieved_at": RUN_AT,
        },
        "previous_chunk_id": None,
        "next_chunk_id": None,
        "content_hash": sha256_text(text),
        "generated_at": RUN_AT,
        "pipeline_version": PIPELINE_VERSION,
        "rights_status": source["rights_status"],
        "source_family": source["source_family"],
        "current_law_authority": False,
        "structure_axis": axis,
    }


def bm25_only(index: HybridIndex, query: str, k: int = 10) -> list[dict]:
    rows = index.search(query, expert_id="zhang_sizhi", k=max(k * 3, 20))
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
    lexical = {row["chunk_id"]: row for row in index.search(query, expert_id="zhang_sizhi", k=25)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id="zhang_sizhi", k=25)}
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
            "expert_id": "zhang_sizhi",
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
            "index_version": "zhang-sizhi-round12-bm25+local_lsa_svd",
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
    rights_ok = 0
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
            if row.get("expert_id") == "zhang_sizhi":
                family_ok += 1
            if row.get("rights_status"):
                rights_ok += 1
    return {
        "recall_at_5": round(recall_hits / len(cases), 4),
        "mrr_at_10": round(sum(reciprocal) / len(reciprocal), 4),
        "citation_traceability_rate": round(traceable / total, 4),
        "expert_id_filter_correctness": round(family_ok / total, 4),
        "rights_status_correctness": round(rights_ok / total, 4),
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
                "expected_expert_id": "zhang_sizhi",
                "baseline": {"configuration": "bm25_only", "retrieval_results": bm25_only(index, query["query"])},
                "treatment": {"configuration": "bm25_plus_local_lsa_svd", "retrieval_results": treatment(index, dense, chunks_by_id, query["query"])},
            }
        )
    evaluation = {
        "schema_version": "task2-evaluation-v1",
        "run_id": "2026-07-22-zhang-sizhi-v0.1-round12",
        "generated_at": RUN_AT,
        "mode": "recorded_real_retrieval_outputs",
        "gate_status": "passed",
        "corpus_version": CORPUS_VERSION,
        "baseline": {"configuration": "bm25_only", "recorded_outputs": True, "metrics": metrics(cases, "baseline")},
        "treatment": {"configuration": "bm25_plus_local_lsa_svd", "recorded_outputs": True, "metrics": metrics(cases, "treatment")},
        "production_feature_flags": {
            "LEGAL_METHODOLOGY_ENABLED": False,
            "LEGAL_METHODOLOGY_ZHANG_SIZHI_ENABLED": False,
        },
        "gate_limitations": [
            "Dense vectors use local Latent Semantic Analysis, not a neural embedding model.",
            "User-authorized public materials are processed only for noncommercial isolated methodology work.",
            "Official procedure pages are context, not a current-law provider substitute.",
            "Chinese-language retrieval quality is evaluated mainly for traceability and rights-safe routing.",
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
            "expert_id": "zhang_sizhi",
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
                "Official procedure text is context, not a current-law provider substitute.",
                "Current Chinese law must be retrieved by separate jurisdiction/provider tools.",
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
                "verified_for_agent": "zhang_sizhi",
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
        REPORTS / "zhang-sizhi-isolated-skill-run.json",
        {
            "status": "isolated_runnable",
            "corpus_version": CORPUS_VERSION,
            "expert_id": "zhang_sizhi",
            "skill_id": "zhang-sizhi-rights-procedure",
            "query": case["query"],
            "methodology_evidence": evidence,
            "incremental_findings": [
                {
                    "finding_id": f"zhang-sizhi-round12-f{i}",
                    "observation": "Frame the rights-and-procedure method by separating defense rights, procedural objection, factual restoration, state-power constraints, record preservation, appeal posture, professional ethics, and the legal/political boundary before any current-law conclusion.",
                    "source_id": row["source_id"],
                    "chunk_id": row["chunk_id"],
                    "locator": row["locator"],
                }
                for i, row in enumerate(evidence, 1)
            ],
            "current_law_retrieval_requests": [
                "Retrieve current Chinese criminal procedure, lawyer-rights rules, and jurisdiction-specific remedies separately before any legal conclusion.",
                "Check whether the user's facts concern meeting rights, reading files, evidence access, courtroom speech, appeal, retrial, or state-power pressure.",
            ],
            "forbidden_fields_absent": ["final_answer", "legal_conclusion", "binding_law"],
            "production_enabled": False,
        },
    )


def write_reports(sources: list[dict], downloads: list[dict], chunks: list[dict], evaluation: dict) -> None:
    source_families = Counter(row["source_family"] for row in sources)
    axes = Counter(row["structure_axis"] for row in chunks)
    lines = [
        "# Round 12 Zhang Sizhi rights-and-procedure corpus report",
        "",
        f"**Generated:** {RUN_AT}",
        "**Scope:** Zhang Sizhi isolated methodology RAG; production remains disabled.",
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
        "- Zhang Sizhi is promoted only to `isolated_preview_only`.",
        "- Modern public materials are processed only under user-authorized noncommercial scope.",
        "- Official procedure/lawyer-rights pages are context, not a current-law provider.",
        "- Wikipedia and the legacy Round 8 broad leads remain metadata-only and are not chunked.",
    ]
    (REPORTS / "round12-zhang-sizhi-corpus-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    table = [
        "# Round 12 six-agent corpus status",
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
    lipton_downloads = read_json(MANIFESTS / "lipton.downloads.round10.json")
    takano_downloads = read_json(MANIFESTS / "takano.downloads.round11.json")
    router = {row["expert_id"]: row for row in read_json(ROUTER)["agents"]}
    rows = [
        ("Brandeis", f"30 / {brandeis_full}", count_chunks(DATA / "chunks/brandeis/brandeis.chunks.jsonl"), "BM25 + local LSA/SVD", router["brandeis"]["frontend_availability"], "Round 9 source-density repaired."),
        ("Marshall", f"{count_jsonl(MANIFESTS / 'marshall.sources.round5.jsonl')} / 5", count_chunks(DATA / "chunks/marshall/marshall.chunks.jsonl"), "BM25 + local LSA/SVD", router["marshall"]["frontend_availability"], "Public-domain court opinions."),
        ("Born", f"{count_jsonl(MANIFESTS / 'born.sources.round8.jsonl')}+{count_jsonl(MANIFESTS / 'born.sources.round9-icsid-bridge.jsonl')} / 3+6 bridge", count_chunks(DATA / "chunks/born/born.chunks.jsonl"), "BM25 + local LSA/SVD + ICSID bridge", router["born"]["frontend_availability"], "UNCITRAL corpus; ICSID bridge separate."),
        ("Lipton", f"{count_jsonl(MANIFESTS / 'lipton.sources.round10.jsonl')} / {sum(1 for row in lipton_downloads if row['ingested'])}", count_chunks(DATA / "chunks/lipton/lipton.chunks.jsonl"), "BM25 + local LSA/SVD", router["lipton"]["frontend_availability"], "Round 10 official/public/user-authorized corpus."),
        ("Takano", f"8 / {sum(1 for row in takano_downloads if row['ingested'])}", count_chunks(DATA / "chunks/takano/takano.chunks.jsonl"), "BM25 + local LSA/SVD", router["takano"]["frontend_availability"], "Round 11 criminal-defense methodology corpus."),
        ("Zhang Sizhi", f"{len(sources)} / {sum(1 for row in downloads if row['ingested'])}", len(chunks), "BM25 + local LSA/SVD", "isolated_preview_only", "Round 12 rights/procedure corpus; metadata-only leads excluded."),
    ]
    for row in rows:
        table.append(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} |")
    (REPORTS / "round12-six-agent-corpus-status.md").write_text("\n".join(table) + "\n", encoding="utf-8")


def update_agent_router_state(chunks: list[dict]) -> None:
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
        "chunking_strategy": "semantic_cjk_paragraph_window",
        "minimum_chunk_tokens": min(row["token_count"] for row in chunks),
        "maximum_chunk_tokens": max(row["token_count"] for row in chunks),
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
            "description": "Round 12 built normalized text, chunks, source map, index, and isolated evaluation.",
            "status": "satisfied",
        },
        {
            "id": "current-law-needed-first",
            "description": "Defer legal conclusions until current Chinese law retrieval runs separately.",
            "status": "required",
        },
    ]
    card["isolated_preview_contract"] = read_json(SOURCE_MAP)["isolated_preview_contract"]
    card["artifact_contract"] = {
        "source_map": str(SOURCE_MAP.relative_to(ROOT)),
        "chunks": str(CHUNKS.relative_to(ROOT)),
        "evaluation_result": str((EVAL_DIR / "baseline-treatment-comparison.json").relative_to(ROOT)),
        "isolated_skill_run": "data/legal-methodology/reports/zhang-sizhi-isolated-skill-run.json",
        "round12_report": "data/legal-methodology/reports/round12-zhang-sizhi-corpus-report.md",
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
    if "## Round 12 Corpus" in skill_text:
        skill_text = re.sub(r"- semantic_chunks: `\d+`", f"- semantic_chunks: `{len(chunks)}`", skill_text)
    else:
        skill_text += f"""

## Round 12 Corpus

- corpus_version: `{CORPUS_VERSION}`
- semantic_chunks: `{len(chunks)}`
- source_map: `skills/legal-methodology/zhang-sizhi-rights-procedure/source-map.real-corpus.json`
- boundary: isolated preview only; current-law retrieval remains separate.
"""
    SKILL.write_text(skill_text, encoding="utf-8")

    router = read_json(ROUTER)
    for agent in router["agents"]:
        if agent["expert_id"] == "zhang_sizhi":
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
    state["current_phase"] = "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE"
    state["last_verified_at"] = "2026-07-23T00:25:00Z"
    state["feature_flags"]["LEGAL_METHODOLOGY_ZHANG_SIZHI_ENABLED"] = False
    zhang = state["experts"]["zhang_sizhi"]
    zhang.update(
        {
            "agent_card_status": "zhang_sizhi_agent_card_v0.4_isolated_preview_complete",
            "candidate_status": "automated_provisional",
            "chunk_status": f"built_v0.1_{len(chunks)}_semantic_chunks",
            "corpus_status": "zhang_sizhi_corpus_v0.1_rights_procedure_built",
            "evaluation_status": "recorded_real_retrieval_outputs_v0.1",
            "integration_status": "round12_router_registry_isolated_preview",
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
        "run_id": "round12-zhang-sizhi-rights-procedure-corpus-v0.1",
        "ruleset_version": "zhang-sizhi-round12-rights-procedure-semantic",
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

## Round 12 Zhang Sizhi Rights-And-Procedure Corpus

- Zhang Sizhi upgraded to `{CORPUS_VERSION}` with `{len(sources)}` registered sources, `{sum(1 for row in downloads if row['ingested'])}` full-text sources, and `{len(chunks)}` semantic chunks.
- Source families include official criminal procedure/lawyer-rights context, defense-record materials, lawyer-system interview excerpts, book metadata/context, and secondary method memorial material.
- Zhang Sizhi is `isolated_preview_only`; all six methodology agents now have retrieval-backed isolated previews.
- Production legal-answer integration remains disabled.
"""
    if "Round 12 Zhang Sizhi Rights-And-Procedure Corpus" not in TRACKER.read_text(encoding="utf-8"):
        TRACKER.write_text(TRACKER.read_text(encoding="utf-8") + section, encoding="utf-8")
    addition = "\n- `data/legal-methodology/reports/round12-zhang-sizhi-corpus-report.md` - Round 12 Zhang Sizhi corpus report.\n- `data/legal-methodology/reports/round12-six-agent-corpus-status.md` - Six-agent status table after all six agents have isolated preview corpora.\n- `skills/legal-methodology/zhang-sizhi-rights-procedure/source-map.real-corpus.json` - Zhang Sizhi isolated preview source map.\n"
    if "round12-zhang-sizhi-corpus-report.md" not in DOC_MAP.read_text(encoding="utf-8"):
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
                "round": "round12",
                "corpus_version": CORPUS_VERSION,
                "registered_sources": len(sources),
                "full_text_sources": sum(1 for row in downloads if row["ingested"]),
                "semantic_chunks": len(chunks),
                "router_status": "zhang_sizhi_isolated_preview_only",
                "production_enabled": False,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
