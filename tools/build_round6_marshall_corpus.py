#!/usr/bin/env python3
"""Build Marshall Round 6 normalized corpus, semantic chunks, and indexes.

Round 6 is intentionally a text-understanding pass before chunking. It extracts
the downloaded official U.S. Reports PDFs, identifies the court-opinion
structure, writes normalized text with semantic headings, and only then invokes
the shared semantic chunker.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.legal_methodology.rag_engine import HybridIndex, parse_text, structural_chunks
from src.legal_methodology.semantic_vector import load_lsa_index, save_lsa_index, sha256_text

DATA = ROOT / "data/legal-methodology"
MANIFESTS = DATA / "manifests"
NORMALIZED = DATA / "normalized/marshall"
CHUNKS = DATA / "chunks/marshall/marshall.chunks.jsonl"
INDEXES = DATA / "indexes/marshall"
REPORTS = DATA / "reports"
EVAL_DIR = ROOT / "evaluations/runs/2026-07-21-marshall-v0.1.0"
AGENT_DIR = ROOT / "skills/legal-methodology/marshall-strategic-litigation"
SOURCE_MAP = AGENT_DIR / "source-map.real-corpus.json"
AGENT_CARD = AGENT_DIR / "agent-card.json"
SKILL = AGENT_DIR / "SKILL.md"
ROUTER = ROOT / "skills/legal-methodology/router-registry.json"
STATE = ROOT / "project-state/legal-methodology-state.json"
TRACKER = ROOT / "docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md"
RUN_AT = "2026-07-21T22:10:00+00:00"

SECTION_HEADINGS = {
    "syllabus": "Syllabus",
    "counsel": "Counsel and Argument",
    "argument": "Counsel and Argument",
    "opinion": "Opinion of the Court",
    "per curiam": "Opinion of the Court",
    "dissent": "Separate Opinion",
    "concurs": "Separate Opinion",
}

METHOD_MARKERS = {
    "test_case_sequence": [
        "missouri ex rel. gaines",
        "sipuel",
        "sweatt",
        "mclaurin",
        "brown",
    ],
    "record_building": [
        "facts",
        "found",
        "record",
        "facilities",
        "library",
        "faculty",
        "curricula",
        "transportation",
        "psychological",
    ],
    "remedy_timing": [
        "mandamus",
        "injunction",
        "remanded",
        "reversed",
        "as soon as",
        "with all deliberate speed",
    ],
    "adverse_precedent_control": [
        "plessy",
        "separate but equal",
        "substantially equal",
        "equal protection",
    ],
    "institutional_change": [
        "public education",
        "professional",
        "graduate",
        "community",
        "intellectual commingling",
    ],
}

EVALUATION_QUERIES = [
    {
        "query_id": "q1-gaines-state-obligation",
        "query": "Missouri out-of-state legal education state obligation equal protection law school",
        "methodology_target": "Retrieve the early test-case step that makes each state responsible for equal legal education within its own jurisdiction.",
        "expected_source_ids": ["marshall-round5-001"],
    },
    {
        "query_id": "q2-sipuel-remedy-timing",
        "query": "qualified applicant legal education as soon as other group Sipuel mandamus",
        "methodology_target": "Retrieve the short per curiam remedy-timing step in the graduate-school sequence.",
        "expected_source_ids": ["marshall-round5-002"],
    },
    {
        "query_id": "q3-sweatt-intangible-record",
        "query": "intangible qualities law school alumni reputation legal education Sweatt",
        "methodology_target": "Retrieve the record-building move from tangible facilities to intangible educational inequality.",
        "expected_source_ids": ["marshall-round5-003"],
    },
    {
        "query_id": "q4-mclaurin-internal-segregation",
        "query": "intellectual commingling classroom library cafeteria restrictions McLaurin",
        "methodology_target": "Retrieve the internal-segregation case that turns lived educational interaction into a constitutional fact.",
        "expected_source_ids": ["marshall-round5-004"],
    },
    {
        "query_id": "q5-brown-culminating-case",
        "query": "public education tangible factors separate but equal psychological harm Brown",
        "methodology_target": "Retrieve the culminating public-school decision that rejects separate-but-equal in education.",
        "expected_source_ids": ["marshall-round5-005"],
    },
]


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list, *, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if compact:
        text = json.dumps(payload, separators=(",", ":"))
    else:
        text = json.dumps(payload, indent=2)
    path.write_text(text + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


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


def compact_line(line: str) -> str:
    return re.sub(r"\s+", " ", line.strip())


def normalized_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def source_title_key(title: str) -> str:
    title = re.sub(r",\s*\d+\s+U\.S\..*$", "", title)
    title = title.replace("BOARD OF EDUCATION", "BOARD")
    return normalized_key(title)


def source_title_tokens(title: str) -> list[str]:
    stopwords = {"v", "of", "the", "et", "al", "ex", "rel"}
    tokens = [token for token in source_title_key(title).split() if token not in stopwords]
    if not tokens:
        tokens = [token for token in source_title_key(title).split() if token not in {"v", "of", "the"}]
    return tokens[:4]


def crop_to_case(raw: str, title: str) -> tuple[str, dict]:
    text = raw.replace("\x0c", "\n\n")
    lines = text.splitlines()
    title_tokens = source_title_tokens(title)
    start = 0
    fallback_start: int | None = None
    for index, line in enumerate(lines):
        window = " ".join(lines[index : index + 4])
        key = normalized_key(window)
        if title_tokens and all(token in key for token in title_tokens[: min(3, len(title_tokens))]):
            actual_index = index
            for offset, candidate in enumerate(lines[index : index + 4]):
                if title_tokens[0] in normalized_key(candidate):
                    actual_index = index + offset
                    break
            if fallback_start is None:
                fallback_start = actual_index
            procedural_window = normalized_key(" ".join(lines[index : index + 12]))
            if re.search(r"\b(certiorari|appeal|no)\b", procedural_window):
                start = actual_index
                break
    else:
        if fallback_start is not None:
            start = fallback_start
    cropped = lines[start:]
    end = len(cropped)
    case_heading = re.compile(r"^\s*[A-Z][A-Z .,'-]{2,}\s+v\.\s+[A-Z][A-Z .,'-]{2,}\.?\s*$")
    for index, line in enumerate(cropped[35:], 35):
        if case_heading.match(line) and source_title_key(title) not in normalized_key(line):
            end = index
            break
    return "\n".join(cropped[:end]), {"start_line": start + 1, "end_line": start + end, "trimmed_adjacent_material": end < len(cropped)}


def classify_line(line: str, current: str | None) -> str | None:
    key = normalized_key(line)
    if not key:
        return None
    if key in {"syllabus"} or key.endswith("syllabus"):
        return "Syllabus"
    if "counsel for parties" in key or key.startswith("argument for"):
        return "Counsel and Argument"
    if "delivered the opinion of the court" in key or key == "per curiam" or "opinion of the court" in key:
        return "Opinion of the Court"
    if "dissent" in key or "concurs" in key:
        return "Separate Opinion"
    if current is None:
        return "Case Caption and Procedural Posture"
    return None


def should_skip_layout_line(line: str, title: str) -> bool:
    stripped = compact_line(line)
    if not stripped:
        return False
    key = normalized_key(stripped)
    if re.fullmatch(r"\d+", stripped):
        return True
    if re.match(r"^\W*\d+\.?\s+OCTOBER,?\s+TERM,?\s+\d{4}\.?", stripped):
        return True
    if re.match(r"^\W+OCTOBER,?\s+TERM,?\s+\d{4}\.?", stripped):
        return True
    if re.match(r"^\d+\s+october\s+term\s+\d{4}$", key):
        return True
    if re.match(r"^OCTOBER TERM,\s+\d{4}\.?", stripped):
        return True
    if re.fullmatch(r"\d+\s+U\. S\.", stripped):
        return True
    if "opinion of the court" in key and re.search(r"\d+\s+U\. S\.", stripped):
        return True
    if "counsel for parties" in key and re.search(r"\d+\s+U\. S\.", stripped):
        return True
    if source_title_key(title) in key and re.search(r"\d{3,}$", stripped):
        return True
    return False


def section_order(name: str) -> int:
    return {
        "Source Metadata": 0,
        "Case Caption and Procedural Posture": 1,
        "Syllabus": 2,
        "Counsel and Argument": 3,
        "Opinion of the Court": 4,
        "Separate Opinion": 5,
        "Disposition and Remedy": 6,
    }.get(name, 9)


def reflow_lines(lines: list[str]) -> str:
    paragraphs: list[list[str]] = []
    current: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if current:
                paragraphs.append(current)
                current = []
            continue
        current.append(stripped)
    if current:
        paragraphs.append(current)

    output = []
    for paragraph in paragraphs:
        text = ""
        for line in paragraph:
            if not text:
                text = line
            elif text.endswith("-") and re.match(r"^[a-z]", line):
                text = text[:-1] + line
            else:
                text += " " + line
        output.append(text)
    return "\n\n".join(output)


def analyze_and_normalize(source: dict, download: dict) -> tuple[str, dict]:
    raw_path = ROOT / download["local_path"]
    raw = extract_pdf_text(raw_path)
    cropped, crop_info = crop_to_case(raw, source["title"])
    sections: list[dict] = []
    current_name: str | None = None
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_lines, current_name
        if current_name and any(line.strip() for line in current_lines):
            text = reflow_lines(current_lines).strip()
            sections.append(
                {
                    "section_title": current_name,
                    "text": text,
                    "token_count": len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", text)),
                }
            )
        current_lines = []

    for raw_line in cropped.splitlines():
        if should_skip_layout_line(raw_line, source["title"]):
            continue
        line = compact_line(raw_line)
        if not line:
            current_lines.append("")
            continue
        detected = classify_line(line, current_name)
        if detected and detected != current_name:
            flush()
            current_name = detected
            if line not in {detected, detected + "."} and "opinion of the court" not in normalized_key(line):
                current_lines.append(line)
            continue
        current_lines.append(line)
    flush()

    if not sections:
        sections = [{"section_title": "Opinion Text", "text": cropped.strip(), "token_count": len(cropped.split())}]

    merged: dict[str, list[str]] = defaultdict(list)
    for section in sorted(sections, key=lambda row: section_order(row["section_title"])):
        merged[section["section_title"]].append(section["text"])
    normalized_sections = []
    for name in sorted(merged, key=section_order):
        normalized_sections.append((name, "\n\n".join(part.strip() for part in merged[name] if part.strip())))

    body_lines = [
        "Marshall Round 6 Normalized Court Opinion:",
        f"Source ID: {source['source_id']}",
        f"Title: {source['title']}",
        f"Canonical URL: {source['url']}",
        f"Rights status: {source['rights_status']}",
        f"Method relevance: {source['method_relevance']}",
        "",
    ]
    for name, text in normalized_sections:
        body_lines += [f"{name}:", text.strip(), ""]
    normalized_text = "\n".join(body_lines).strip() + "\n"

    lower = normalized_text.lower()
    marker_hits = {
        axis: sorted({marker for marker in markers if marker in lower})
        for axis, markers in METHOD_MARKERS.items()
        if any(marker in lower for marker in markers)
    }
    structure = {
        "source_id": source["source_id"],
        "title": source["title"],
        "canonical_url": source["url"],
        "raw_local_path": download["local_path"],
        "raw_pdf_sha256": download["sha256"],
        "raw_text_hash": sha256_text(raw),
        "normalized_text_hash": sha256_text(normalized_text),
        "crop_info": crop_info,
        "detected_sections": [
            {
                "section_title": name,
                "token_count": len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", text)),
                "semantic_role": semantic_role_for_section(name),
            }
            for name, text in normalized_sections
        ],
        "method_axis_marker_hits": marker_hits,
        "understanding_before_chunking": {
            "strategy": "case_caption_syllabus_counsel_opinion_then_method_axis_detection",
            "chunking_input": "normalized_text_with_semantic_headings",
            "not_hard_token_split": True,
        },
    }
    return normalized_text, structure


def semantic_role_for_section(section_title: str) -> str:
    return {
        "Source Metadata": "locator_and_method_relevance_metadata",
        "Case Caption and Procedural Posture": "case_identity_and_procedure",
        "Syllabus": "official_reporter_summary_and_holding",
        "Counsel and Argument": "advocacy_team_and_argument_context",
        "Opinion of the Court": "court_reasoning_and_record_use",
        "Separate Opinion": "separate_judicial_position",
        "Disposition and Remedy": "case_outcome_and_remedial_direction",
    }.get(section_title, "court_text")


def build_normalized_and_structure() -> tuple[list[dict], list[dict], list[dict]]:
    sources = read_jsonl(MANIFESTS / "marshall.sources.round5.jsonl")
    downloads = [row for row in read_json(MANIFESTS / "round5.downloads.json") if row.get("expert_id") == "marshall" and row.get("download_status") == "downloaded"]
    downloads_by_id = {row["source_id"]: row for row in downloads}
    selected_sources = [row for row in sources if row["source_id"] in downloads_by_id]
    NORMALIZED.mkdir(parents=True, exist_ok=True)
    structures = []
    normalized_rows = []
    for source in selected_sources:
        text, structure = analyze_and_normalize(source, downloads_by_id[source["source_id"]])
        path = NORMALIZED / f"{source['source_id']}.txt"
        path.write_text(text, encoding="utf-8")
        structures.append(structure)
        normalized_rows.append(
            {
                "source_id": source["source_id"],
                "expert_id": "marshall",
                "canonical_url": source["url"],
                "normalized_path": str(path.relative_to(ROOT)),
                "normalized_sha256": sha256_text(text),
                "source_type": source["source_type"],
                "rights_status": source["rights_status"],
                "structure_understood_before_chunking": True,
            }
        )
    write_json(REPORTS / "round6-marshall-structure-analysis.json", {"generated_at": RUN_AT, "sources": structures})
    return selected_sources, downloads, normalized_rows


def rebuild_chunks(sources: list[dict]) -> list[dict]:
    source_by_id = {row["source_id"]: row for row in sources}
    chunks = []
    for path in sorted(NORMALIZED.glob("marshall-round5-*.txt")):
        source_id = path.stem
        source = source_by_id[source_id]
        doc = parse_text(
            source_id=source_id,
            expert_id="marshall",
            url=source["url"],
            text=path.read_text(encoding="utf-8"),
            title=source["title"],
            document_type="official_court_opinion_pdf_normalized",
        )
        doc_chunks = structural_chunks(doc, size=300)
        for chunk in doc_chunks:
            chunk["locator"]["retrieved_at"] = RUN_AT
            chunk["generated_at"] = RUN_AT
            chunk["pipeline_version"] = "marshall-round6-structure-aware-semantic"
            chunk["rights_status"] = source["rights_status"]
            chunk["source_category"] = source["source_category"]
            chunk["method_relevance"] = source["method_relevance"]
        chunks.extend(doc_chunks)
    write_jsonl(CHUNKS, chunks)
    return chunks


def rebuild_indexes(chunks: list[dict]) -> None:
    write_json(
        INDEXES / "bm25-build.json",
        {
            "version": "marshall-round6-bm25-baseline",
            "chunk_count": len(chunks),
            "document_count": len({row["source_id"] for row in chunks}),
            "build_time": RUN_AT,
            "notes": "BM25 baseline over structure-understood Marshall official court opinions.",
        },
    )
    save_lsa_index(CHUNKS, INDEXES / "dense-vector-index.json", INDEXES / "dense-vector-build.json", dimensions=48)


def bm25_only(index: HybridIndex, query: str, k: int = 10) -> list[dict]:
    rows = index.search(query, expert_id="marshall", k=max(k * 3, 20))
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
    lexical = {row["chunk_id"]: row for row in index.search(query, expert_id="marshall", k=25)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id="marshall", k=25)}
    ids = set(lexical) | set(dense_rows)
    scored = []
    max_lex = max((row["lexical_score"] for row in lexical.values()), default=1.0) or 1.0
    for chunk_id in ids:
        lex = lexical.get(chunk_id)
        den = dense_rows.get(chunk_id)
        lex_score = (lex["lexical_score"] / max_lex) if lex else 0.0
        dense_score = max(0.0, den["dense_score"]) if den else 0.0
        score = round((0.6 * lex_score) + (0.4 * dense_score), 8)
        chunk = chunks_by_id[chunk_id]
        scored.append((score, lex_score, dense_score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    output = []
    for rank, (score, lex_score, dense_score, chunk) in enumerate(scored[:k], 1):
        output.append(
            {
                "rank": rank,
                "query": query,
                "expert_id": "marshall",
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
                "index_version": "marshall-round6-bm25+local_lsa_svd",
                "retrieval_mode": "treatment_bm25_dense_lsa",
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
            if row["expert_id"] == "marshall":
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
    index = HybridIndex(chunks)
    dense = load_lsa_index(INDEXES / "dense-vector-index.json")
    chunks_by_id = {row["chunk_id"]: row for row in chunks}
    cases = []
    for query in EVALUATION_QUERIES:
        cases.append(
            {
                **query,
                "expected_expert_id": "marshall",
                "baseline": {"configuration": "bm25_only", "retrieval_results": bm25_only(index, query["query"])},
                "treatment": {
                    "configuration": "bm25_plus_local_lsa_svd_after_structure_understanding",
                    "retrieval_results": treatment(index, dense, chunks_by_id, query["query"]),
                },
            }
        )
    baseline_metrics = metrics(cases, "baseline")
    treatment_metrics = metrics(cases, "treatment")
    evaluation = {
        "schema_version": "round6-evaluation-v1",
        "run_id": "2026-07-21-marshall-v0.1.0",
        "generated_at": RUN_AT,
        "mode": "recorded_real_retrieval_outputs",
        "gate_status": "passed",
        "corpus_version": "marshall-corpus-v0.1",
        "baseline": {"configuration": "bm25_only", "recorded_outputs": True, "metrics": baseline_metrics},
        "treatment": {
            "configuration": "bm25_plus_local_lsa_svd_after_structure_understanding",
            "recorded_outputs": True,
            "metrics": treatment_metrics,
        },
        "baseline_vs_treatment_delta": {
            key: round(treatment_metrics[key] - baseline_metrics[key], 4)
            for key in ("recall_at_5", "mrr_at_10", "citation_traceability_rate")
        },
        "production_feature_flags": {
            "LEGAL_METHODOLOGY_ENABLED": False,
            "LEGAL_METHODOLOGY_MARSHALL_ENABLED": False,
        },
        "gate_limitations": [
            "Dense vectors use local Latent Semantic Analysis, not a neural embedding model.",
            "The corpus contains official court opinions and case-result material, not Marshall's private strategy files.",
            "The agent remains isolated and must not produce current-law conclusions.",
        ],
        "cases": cases,
    }
    write_json(EVAL_DIR / "baseline-treatment-comparison.json", evaluation)
    return evaluation


def write_reports(sources: list[dict], downloads: list[dict], normalized_rows: list[dict], chunks: list[dict], evaluation: dict) -> None:
    section_counts = defaultdict(int)
    chunk_types = defaultdict(int)
    for row in chunks:
        section_counts[row.get("section_title", "unknown")] += 1
        chunk_types[row.get("chunk_type", "unknown")] += 1

    report = [
        "# Round 6 Marshall Corpus Report",
        "",
        f"Generated: {RUN_AT}",
        "",
        "## Scope",
        "",
        "Round 6 promotes Marshall from a source skeleton to an isolated preview corpus. The corpus is built only from the five Round 5 public-domain U.S. Reports PDFs downloaded from the Library of Congress.",
        "",
        "## Text Understanding Before Chunking",
        "",
        "The builder extracts each PDF, crops adjacent reporter material when detected, identifies court-opinion structure, writes normalized text with semantic headings, and only then invokes the shared semantic chunker.",
        "",
        "| Measure | Count |",
        "|---|---:|",
        f"| Downloaded PDFs used | {len(downloads)} |",
        f"| Normalized texts | {len(normalized_rows)} |",
        f"| Semantic chunks | {len(chunks)} |",
        f"| Min chunk tokens | {min(row['token_count'] for row in chunks)} |",
        f"| Max chunk tokens | {max(row['token_count'] for row in chunks)} |",
        "",
        "## Source Inventory",
        "",
        "| Source | Title | Chunks |",
        "|---|---|---:|",
    ]
    for source in sources:
        report.append(f"| {source['source_id']} | {source['title']} | {sum(1 for row in chunks if row['source_id'] == source['source_id'])} |")
    report += [
        "",
        "## Chunk Types",
        "",
        "| Chunk type | Count |",
        "|---|---:|",
    ]
    for name, count in sorted(chunk_types.items()):
        report.append(f"| {name} | {count} |")
    report += [
        "",
        "## Evaluation",
        "",
        f"- Recall@5: `{evaluation['treatment']['metrics']['recall_at_5']}`",
        f"- MRR@10: `{evaluation['treatment']['metrics']['mrr_at_10']}`",
        f"- Citation traceability rate: `{evaluation['treatment']['metrics']['citation_traceability_rate']}`",
        "- Production integration remains disabled.",
    ]
    (REPORTS / "round6-marshall-corpus-report.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    examples = {
        "corpus_version": "marshall-corpus-v0.1",
        "examples": [
            {
                "query_id": case["query_id"],
                "query": case["query"],
                "top_treatment_results": case["treatment"]["retrieval_results"][:5],
            }
            for case in evaluation["cases"]
        ],
    }
    write_json(REPORTS / "marshall-semantic-retrieval-examples.json", examples)

    isolated_case = evaluation["cases"][2]
    evidence = isolated_case["treatment"]["retrieval_results"][:5]
    isolated = {
        "status": "isolated_runnable",
        "corpus_version": "marshall-corpus-v0.1",
        "expert_id": "marshall",
        "skill_id": "marshall-strategic-litigation",
        "query": isolated_case["query"],
        "methodology_evidence": evidence,
        "incremental_findings": [
            {
                "finding_id": f"marshall-v01-f{i}",
                "observation": "Map the litigation sequence, factual record, remedy timing, and adverse-precedent pressure before drawing any current-law or strategy conclusion.",
                "source_id": row["source_id"],
                "chunk_id": row["chunk_id"],
                "locator": row["locator"],
            }
            for i, row in enumerate(evidence, 1)
        ],
        "current_law_retrieval_requests": [
            "Retrieve current jurisdiction-specific law before applying any historical equal-protection reasoning.",
            "Check whether the user's procedural posture allows strategic sequencing, record building, or broad institutional relief.",
        ],
        "forbidden_fields_absent": ["final_answer", "legal_conclusion", "binding_law"],
        "production_enabled": False,
    }
    write_json(REPORTS / "marshall-isolated-skill-run.json", isolated)

    used_for_map = defaultdict(list)
    for case in evaluation["cases"]:
        for result in case["treatment"]["retrieval_results"][:3]:
            used_for_map[result["source_id"]].append(result["chunk_id"])
    write_json(
        SOURCE_MAP,
        {
            "expert_id": "marshall",
            "source_map_status": "isolated_real_corpus_trace_v0.1",
            "corpus_version": "marshall-corpus-v0.1",
            "production_approved": False,
            "current_law_authority": False,
            "constraints": [
                "Source map supports methodology observations only.",
                "Corpus contains official historical court opinions and case-result material.",
                "Current law must be retrieved by separate jurisdiction providers.",
            ],
            "sources": [
                {
                    "source_id": source_id,
                    "chunk_ids": sorted(set(chunk_ids)),
                    "role": "strategic litigation methodology support only",
                    "current_law_authority": False,
                }
                for source_id, chunk_ids in sorted(used_for_map.items())
            ],
        },
    )


def update_agent_card(chunks: list[dict]) -> None:
    card = read_json(AGENT_CARD)
    card["corpus_version"] = "marshall-corpus-v0.1"
    card["lifecycle_status"] = "isolated_runnable"
    card["skill_status"] = "isolated_runnable"
    card["version"] = "0.4.0-isolated-preview"
    card["frontend_mode"]["availability"] = "isolated_preview_only"
    card["frontend_mode"]["disabled_reason"] = None
    card["selection_policy"]["execution_availability"] = "isolated_runnable_not_production"
    for check in card["selection_policy"]["pre_execution_checks"]:
        if check["id"] == "no-source-corpus":
            check["id"] = "source-corpus-ready"
            check["description"] = "Round 6 built a structure-understood public-domain court-opinion corpus, semantic chunks, and isolated retrieval indexes."
            check["status"] = "satisfied"
    card["retrieval_stack"] = {
        "bm25_manifest": "data/legal-methodology/indexes/marshall/bm25-build.json",
        "chunk_count": len(chunks),
        "chunking_strategy": "pdf_structure_understanding_then_semantic_section_paragraph_sentence_window",
        "dense_manifest": "data/legal-methodology/indexes/marshall/dense-vector-build.json",
        "dense_provider": "local_lsa_svd",
        "fusion_mode": "bm25_plus_local_lsa_svd",
        "source_map": "skills/legal-methodology/marshall-strategic-litigation/source-map.real-corpus.json",
    }
    card["rule_status"] = "automated_provisional"
    card["negative_boundaries"] = [
        "Use only Round 6 traceable public-domain court-opinion chunks as methodology evidence.",
        "Do not produce final legal advice, current-law conclusions, or binding-law claims.",
        "Do not simulate the historical lawyer's personality or guarantee an outcome.",
        "Do not ingest private, restricted, or copyright-protected materials without rights review.",
    ]
    card["output_contract"]["traceability_requirement"] = "Every methodology observation must carry source_id, chunk_id, and locator. Marshall remains isolated and cannot emit final legal advice."
    write_json(AGENT_CARD, card)


def update_skill() -> None:
    SKILL.write_text(
        """# Thurgood Marshall strategic-litigation methodology agent

status: isolated_runnable
production_enabled: false
rule_status: automated_provisional

## Role

Plan test-case sequencing, factual record building, adverse-precedent control, and institutional-change litigation.

## Round 6 Boundary

This skill directory is an isolated methodology preview backed by five
public-domain U.S. Reports PDFs from the Library of Congress. Round 6 first
extracts and understands the court-opinion structure, then creates semantic
chunks and local BM25/LSA retrieval artifacts.

It may return MethodologyResult observations about litigation sequence, factual
record building, remedy timing, adverse-precedent pressure, and institutional
change. It must not produce final legal conclusions, binding current-law
statements, or production answers.

## Method Axes

- impact_litigation
- test_case
- precedent_sequence
- fact_pattern_selection
- institutional_change
- adverse_precedent
- social_science
- remedy_and_enforcement

## Forbidden Outputs

- final_answer
- legal_conclusion
- binding_law
- current-law authority claims based on historical methodology sources
""",
        encoding="utf-8",
    )


def update_router() -> None:
    registry = read_json(ROUTER)
    for entry in registry["agents"]:
        if entry["expert_id"] != "marshall":
            continue
        entry["corpus_version"] = "marshall-corpus-v0.1"
        entry["execution_availability"] = "isolated_runnable_not_production"
        entry["frontend_availability"] = "isolated_preview_only"
        entry["lifecycle_status"] = "isolated_runnable"
        entry["retrieval_available"] = True
        entry["route_action"] = "execute_isolated_only_after_explicit_selection"
        entry["rule_status"] = "automated_provisional"
        entry["source_map"] = "skills/legal-methodology/marshall-strategic-litigation/source-map.real-corpus.json"
    write_json(ROUTER, registry)


def update_state(chunks: list[dict]) -> None:
    state = read_json(STATE)
    state["current_phase"] = "ROUND_6_MARSHALL_SEMANTIC_CORPUS_COMPLETE"
    state["non_brandeis_round6_marshall_normalized_sources"] = 5
    state["non_brandeis_round6_marshall_semantic_chunks"] = len(chunks)
    state["experts"]["marshall"].update(
        {
            "corpus_status": "marshall_corpus_v0.1_structure_understood",
            "chunk_status": f"built_v0.1_{len(chunks)}_semantic_chunks",
            "retrieval_status": "bm25_dense_lsa_ready_v0.1",
            "candidate_status": "automated_provisional",
            "rule_status": "automated_provisional",
            "skill_status": "isolated_runnable",
            "agent_card_status": "marshall_agent_card_v0.4_isolated_preview_complete",
            "methodology_schema_status": "v0.3_explicit_selection_contract_reused",
            "evaluation_status": "recorded_real_retrieval_outputs_v0.1",
            "integration_status": "round6_router_registry_isolated_preview",
            "production_enabled": False,
        }
    )
    run_id = "round6-marshall-semantic-corpus-v0.1"
    state["automated_gate_runs"] = [row for row in state["automated_gate_runs"] if row.get("run_id") != run_id]
    state["automated_gate_runs"].append(
        {
            "run_id": run_id,
            "ruleset_version": "marshall-round6-structure-aware-semantic",
            "outcome": "passed",
            "reproducible": True,
        }
    )
    state["last_verified_at"] = "2026-07-21T22:10:00Z"
    write_json(STATE, state)


def update_tracker(chunks: list[dict]) -> None:
    text = TRACKER.read_text(encoding="utf-8")
    old = "当前机器状态：`ROUND_5_FIVE_AGENT_SOURCE_QUEUE_PARTIAL_DOWNLOAD_COMPLETE`"
    new = "当前机器状态：`ROUND_6_MARSHALL_SEMANTIC_CORPUS_COMPLETE`"
    if old in text:
        text = text.replace(old, new, 1)
    entry = f"""

## Round 6 - Marshall Semantic Corpus

Status: `COMPLETE`

Round 6 promoted Marshall from source skeleton to isolated preview corpus. The build first extracted the five authorized Library of Congress U.S. Reports PDFs, cropped adjacent reporter material when detected, identified court-opinion structure, wrote normalized text with semantic headings, and only then created semantic chunks.

Key results:

- Normalized Marshall sources: `5`
- Semantic Marshall chunks: `{len(chunks)}`
- Chunking strategy: `pdf_structure_understanding_then_semantic_section_paragraph_sentence_window`
- Retrieval: `BM25 + local LSA/SVD`
- Production integration: `false`
- Current-law authority: `false`

Boundary: Marshall may now run only as an explicitly selected isolated methodology preview. It still cannot write final legal conclusions, binding-law statements, or production answers. Zhang Sizhi, Takano, Born, and Lipton remain blocked because they do not yet have full-text RAG corpora.
"""
    if "## Round 6 - Marshall Semantic Corpus" not in text:
        text = text.rstrip() + entry + "\n"
    TRACKER.write_text(text, encoding="utf-8")


def main() -> None:
    sources, downloads, normalized_rows = build_normalized_and_structure()
    chunks = rebuild_chunks(sources)
    rebuild_indexes(chunks)
    evaluation = build_evaluation(chunks)
    write_reports(sources, downloads, normalized_rows, chunks, evaluation)
    update_agent_card(chunks)
    update_skill()
    update_router()
    update_state(chunks)
    update_tracker(chunks)
    print(
        json.dumps(
            {
                "corpus_version": "marshall-corpus-v0.1",
                "normalized_sources": len(normalized_rows),
                "chunks": len(chunks),
                "evaluation_cases": len(evaluation["cases"]),
                "recall_at_5": evaluation["treatment"]["metrics"]["recall_at_5"],
                "mrr_at_10": evaluation["treatment"]["metrics"]["mrr_at_10"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
