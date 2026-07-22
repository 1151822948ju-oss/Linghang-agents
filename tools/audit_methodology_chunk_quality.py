#!/usr/bin/env python3
"""Audit methodology RAG chunk quality and write next-round priorities."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/legal-methodology"
RUN_AT = "2026-07-23T01:10:00+00:00"
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
REQUIRED_V2 = {
    "source_id",
    "chunk_id",
    "expert_id",
    "source_family",
    "rights_status",
    "structure_axis",
    "section_title",
    "locator",
    "normalized_sha256",
    "raw_sha256",
    "current_law_authority",
    "contract_v2",
}

CORPORA = {
    "brandeis": DATA / "chunks/brandeis/brandeis.chunks.jsonl",
    "marshall": DATA / "chunks/marshall/marshall.chunks.jsonl",
    "born": DATA / "chunks/born/born.chunks.jsonl",
    "born_icsid_bridge": DATA / "chunks/born/born-icsid-bridge.chunks.jsonl",
    "lipton": DATA / "chunks/lipton/lipton.chunks.jsonl",
    "takano": DATA / "chunks/takano/takano.chunks.jsonl",
    "zhang_sizhi": DATA / "chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl",
}


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def unit_stats(row: dict) -> dict:
    text = row.get("text", "")
    return {
        "char_count": len(text),
        "english_token_count": len(TOKEN.findall(text)),
        "cjk_char_count": len(CJK.findall(text)),
        "effective_unit_count": max(len(TOKEN.findall(text)), len(CJK.findall(text))),
    }


def percentile(values: list[int], pct: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    index = min(len(ordered) - 1, round((len(ordered) - 1) * pct))
    return ordered[index]


def audit_corpus(name: str, path: Path) -> dict:
    rows = load_jsonl(path)
    stats = [unit_stats(row) for row in rows]
    missing_v2 = [
        row["chunk_id"]
        for row in rows
        if REQUIRED_V2 - set(row) or row.get("current_law_authority") is not False
    ]
    long_cjk = [
        row["chunk_id"]
        for row, stat in zip(rows, stats)
        if stat["cjk_char_count"] > 900 or (stat["cjk_char_count"] > 450 and stat["char_count"] > 1800)
    ]
    long_english = [
        row["chunk_id"]
        for row, stat in zip(rows, stats)
        if not stat["cjk_char_count"] and stat["english_token_count"] > 500
    ]
    axis_counts = Counter(row.get("structure_axis", "missing") for row in rows)
    source_counts = Counter(row.get("source_id", "missing") for row in rows)
    quality_flags = []
    if missing_v2:
        quality_flags.append("v2_schema_incomplete")
    if long_cjk:
        quality_flags.append("cjk_oversized_chunks")
    if long_english:
        quality_flags.append("english_token_oversized_chunks")
    if name == "brandeis" and len(axis_counts) > 120:
        quality_flags.append("structure_axis_over_fragmented")
    if name == "zhang_sizhi":
        dense = json.loads((DATA / "indexes/zhang_sizhi/dense-vector-build.json").read_text(encoding="utf-8"))
        if dense.get("vocabulary_size", 0) < 100:
            quality_flags.append("cjk_dense_vocabulary_too_small")
    return {
        "corpus": name,
        "chunk_path": str(path.relative_to(ROOT)),
        "chunk_count": len(rows),
        "source_count": len(source_counts),
        "structure_axis_count": len(axis_counts),
        "top_structure_axes": dict(axis_counts.most_common(8)),
        "top_sources_by_chunk_count": dict(source_counts.most_common(8)),
        "max_char_count": max((stat["char_count"] for stat in stats), default=0),
        "p95_char_count": percentile([stat["char_count"] for stat in stats], 0.95),
        "max_english_token_count": max((stat["english_token_count"] for stat in stats), default=0),
        "max_cjk_char_count": max((stat["cjk_char_count"] for stat in stats), default=0),
        "p95_effective_unit_count": percentile([stat["effective_unit_count"] for stat in stats], 0.95),
        "missing_v2_count": len(missing_v2),
        "long_cjk_count": len(long_cjk),
        "long_english_count": len(long_english),
        "quality_flags": quality_flags,
        "sample_flagged_chunk_ids": (missing_v2 + long_cjk + long_english)[:12],
    }


def next_priorities(audits: list[dict]) -> list[dict]:
    priorities = []
    for audit in audits:
        flags = set(audit["quality_flags"])
        if "cjk_oversized_chunks" in flags:
            priorities.append(
                {
                    "corpus": audit["corpus"],
                    "priority": "high",
                    "action": "rebuild with CJK sentence or character windows before retrieval evaluation",
                }
            )
        if "v2_schema_incomplete" in flags:
            priorities.append(
                {
                    "corpus": audit["corpus"],
                    "priority": "high",
                    "action": "enrich bridge or auxiliary chunks with V2 traceability fields",
                }
            )
        if "structure_axis_over_fragmented" in flags:
            priorities.append(
                {
                    "corpus": audit["corpus"],
                    "priority": "medium",
                    "action": "map raw section titles into a smaller controlled methodology-axis vocabulary",
                }
            )
        if "cjk_dense_vocabulary_too_small" in flags:
            priorities.append(
                {
                    "corpus": audit["corpus"],
                    "priority": "medium",
                    "action": "replace English-only LSA tokenization with CJK-aware segmentation or external embeddings",
                }
            )
    priorities.append(
        {
            "corpus": "all",
            "priority": "medium",
            "action": "add query-level retrieval eval sets that assert which source family and structure_axis should appear for each question type",
        }
    )
    return priorities


def write_markdown(report: dict) -> None:
    lines = [
        "# Round 14 methodology chunk quality audit",
        "",
        f"**Generated:** {RUN_AT}",
        "",
        "| Corpus | Chunks | Sources | Axes | Max chars | Max CJK | Missing V2 | Flags |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for audit in report["corpora"]:
        flags = ", ".join(audit["quality_flags"]) if audit["quality_flags"] else "none"
        lines.append(
            f"| {audit['corpus']} | {audit['chunk_count']} | {audit['source_count']} | "
            f"{audit['structure_axis_count']} | {audit['max_char_count']} | {audit['max_cjk_char_count']} | "
            f"{audit['missing_v2_count']} | {flags} |"
        )
    lines += ["", "## Next Round Priorities", ""]
    for item in report["next_round_priorities"]:
        lines.append(f"- **{item['priority']} / {item['corpus']}**: {item['action']}")
    (DATA / "reports/round14-methodology-chunk-quality-audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    audits = [audit_corpus(name, path) for name, path in CORPORA.items()]
    report = {
        "round": "round14-prep",
        "generated_at": RUN_AT,
        "purpose": "chunk_quality_audit_after_round13_contract_v2",
        "production_integration": False,
        "corpora": audits,
        "next_round_priorities": next_priorities(audits),
    }
    write_json(DATA / "reports/round14-methodology-chunk-quality-audit.json", report)
    write_markdown(report)
    print(json.dumps({"audited_corpora": len(audits), "production_integration": False}, sort_keys=True))


if __name__ == "__main__":
    main()
