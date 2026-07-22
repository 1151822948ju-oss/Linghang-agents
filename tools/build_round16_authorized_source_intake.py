#!/usr/bin/env python3
"""Download and ingest Round 16 source-gap leads after explicit user authorization.

This is still isolated-preview methodology intake. It records user authorization,
downloads raw files when reachable, normalizes text, appends semantic chunks, and
rebuilds local indexes. It does not production-approve any source or enable the
runtime methodology agents.
"""
from __future__ import annotations

import hashlib
import html.parser
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.legal_methodology.rag_engine import parse_text, structural_chunks
from src.legal_methodology.semantic_vector import save_lsa_index, sha256_text

DATA = ROOT / "data/legal-methodology"
GAP_MANIFEST = DATA / "manifests/round16.source-gap-intake.jsonl"
AUTHORIZED_MANIFEST = DATA / "manifests/round16.authorized-source-intake.jsonl"
RAW = DATA / "raw"
NORMALIZED = DATA / "normalized"
REPORT_JSON = DATA / "reports/round16-authorized-source-intake.json"
REPORT_MD = DATA / "reports/round16-authorized-source-intake.md"
USER_AGENT = "LinghangLegalMethodologyRound16Authorized/0.1"
RUN_AT = datetime.now(timezone.utc).isoformat()
AUTHORIZATION_BASIS = (
    "User stated on 2026-07-22 that all listed sources have been permissioned "
    "through direct contact and that outputs will be shared with the relevant research association websites."
)

CORPORA = {
    "brandeis": {"path": DATA / "chunks/brandeis/brandeis.chunks.jsonl", "index": DATA / "indexes/brandeis", "dimensions": 64},
    "marshall": {"path": DATA / "chunks/marshall/marshall.chunks.jsonl", "index": DATA / "indexes/marshall", "dimensions": 48},
    "born": {"path": DATA / "chunks/born/born.chunks.jsonl", "index": DATA / "indexes/born", "dimensions": 48},
    "lipton": {"path": DATA / "chunks/lipton/lipton.chunks.jsonl", "index": DATA / "indexes/lipton", "dimensions": 48},
    "takano": {"path": DATA / "chunks/takano/takano.chunks.jsonl", "index": DATA / "indexes/takano", "dimensions": 48},
    "zhang_sizhi": {"path": DATA / "chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl", "index": DATA / "indexes/zhang_sizhi", "dimensions": 48},
}

SOURCE_METADATA = {
    "marshall-round16-lead-001": {
        "axis": "strategic_litigation_institutional_history",
        "layer": "secondary_method_context",
        "terms": ["LDF strategy", "public interest litigation", "civil rights litigation", "institutional strategy"],
    },
    "marshall-round16-lead-002": {
        "axis": "test_case_sequence",
        "layer": "official_context_not_authority",
        "terms": ["Brown re-enactment", "Thurgood Marshall profile", "test case", "school desegregation"],
    },
    "marshall-round16-lead-003": {
        "axis": "test_case_sequence",
        "layer": "official_context_not_authority",
        "terms": ["Houston strategy", "Marshall litigation strategy", "civil rights test case", "separate but equal"],
    },
    "marshall-round16-lead-004": {
        "axis": "test_case_sequence",
        "layer": "secondary_method_context",
        "terms": ["Marshall advocate", "case selection", "oral advocacy", "record building", "legal principle vehicle"],
    },
    "marshall-round16-lead-005": {
        "axis": "record_building_intangible_harm",
        "layer": "primary_defense_record",
        "terms": ["Brown brief", "social science evidence", "intangible harm", "segregation effects", "record appendix"],
    },
    "marshall-round16-lead-006": {
        "axis": "record_building_social_interaction",
        "layer": "primary_defense_record",
        "terms": ["Brown transcript", "oral argument", "rebuttal", "clarify position", "Supreme Court advocacy"],
    },
    "born-round16-lead-001": {
        "axis": "born_publication_method_map",
        "layer": "primary_method_metadata",
        "terms": ["Gary Born publications", "international arbitration method", "author bibliography"],
    },
    "born-round16-lead-002": {
        "axis": "arbitration_clause_drafting",
        "layer": "primary_method_metadata",
        "terms": ["forum selection", "arbitration clause drafting", "drafting and enforcing"],
    },
    "born-round16-lead-003": {
        "axis": "procedure_case_management",
        "layer": "primary_method_material",
        "terms": ["Gary Born interview", "weak issues", "advocacy discipline", "arbitration practice", "case preparation"],
    },
    "born-round16-lead-004": {
        "axis": "recognition_enforcement",
        "layer": "primary_method_article",
        "terms": ["global trends", "international arbitration", "enforceable dispute resolution", "institutional resistance"],
    },
    "born-round16-lead-005": {
        "axis": "arbitration_agreement_referral",
        "layer": "primary_method_material",
        "terms": ["Gary Born lecture", "international arbitration objectives", "arbitration definition", "dispute resolution planning"],
    },
    "born-round16-lead-006": {
        "axis": "procedure_case_management",
        "layer": "primary_method_metadata",
        "terms": ["cases and materials", "arbitration learning sequence", "Born casebook", "procedure and doctrine"],
    },
    "born-round16-lead-007": {
        "axis": "recognition_enforcement",
        "layer": "primary_method_metadata",
        "terms": ["International Commercial Arbitration", "agreement procedure award enforcement", "treatise method map"],
    },
    "lipton-round16-lead-001": {
        "axis": "takeover_threat_and_board_leverage",
        "layer": "primary_deal_strategy_method",
        "terms": ["poison pill", "takeover era", "board leverage", "anti-coercion"],
    },
    "lipton-round16-lead-002": {
        "axis": "poison_pill_method_reflection",
        "layer": "primary_method_metadata",
        "terms": ["Pills Polls and Professors", "poison pill reflection", "corporate governance method"],
    },
    "takano-round16-lead-001": {
        "axis": "lay_judge_trial_advocacy",
        "layer": "secondary_method_context",
        "terms": ["lay judge", "trial advocacy", "Japanese criminal justice", "defense lawyer"],
    },
    "takano-round16-lead-002": {
        "axis": "detention and counsel access",
        "layer": "secondary_method_context",
        "terms": ["hostage justice", "bail denial", "coerced confession", "counsel access", "pretrial detention"],
    },
    "takano-round16-lead-003": {
        "axis": "detention and counsel access",
        "layer": "primary_method_material",
        "terms": ["Takashi Takano", "hostage justice", "judicial challenge", "detention", "bail"],
    },
    "takano-round16-lead-004": {
        "axis": "detention and counsel access",
        "layer": "primary_method_material",
        "terms": ["取調べ拒否権", "高野隆", "黙秘権", "取調べ", "Right Against Interrogation"],
    },
    "takano-round16-lead-005": {
        "axis": "detention and counsel access",
        "layer": "primary_method_material",
        "terms": ["取調べ拒否権を実現する会", "黙秘", "被疑者", "精神的圧迫", "刑事弁護"],
    },
    "takano-round16-lead-007": {
        "axis": "proof proposition",
        "layer": "secondary_method_context",
        "terms": ["取調べ可視化", "弁護人立会い", "憲法38条", "供述", "interrogation recording"],
    },
    "takano-round16-lead-008": {
        "axis": "detention and counsel access",
        "layer": "primary_method_material",
        "terms": ["実践マニュアル", "取調べ拒否権", "弁護人", "依頼人の最善の利益", "黙秘権"],
    },
    "takano-round16-lead-009": {
        "axis": "trial sequence",
        "layer": "primary_method_material",
        "terms": ["高野隆", "設立趣旨", "実践マニュアル", "刑事弁護フォーラム", "RAIS seminar"],
    },
    "takano-round16-lead-010": {
        "axis": "case theory",
        "layer": "primary_method_material",
        "terms": ["高野イズム", "依頼人を一人の人間", "最高の弁護", "人質司法", "client dignity"],
    },
    "takano-round16-lead-011": {
        "axis": "detention and counsel access",
        "layer": "primary_method_material",
        "terms": ["RAIS launch", "黙秘権", "取調べ受忍義務", "録音録画", "人質司法"],
    },
    "takano-round16-lead-012": {
        "axis": "detention and counsel access",
        "layer": "primary_method_material",
        "terms": ["FCCJ", "高野隆", "取調べ拒否権", "黙秘権", "人質司法"],
    },
    "takano-round16-lead-013": {
        "axis": "case theory",
        "layer": "secondary_method_context",
        "terms": ["高野隆法律事務所", "最高の弁護", "被告人をさん付け", "client dignity", "RAIS practice"],
    },
    "takano-round16-lead-014": {
        "axis": "detention and counsel access",
        "layer": "primary_defense_record",
        "terms": ["原告準備書面", "黙秘権保障", "取調べ受忍義務", "憲法", "hostage justice pleading"],
    },
    "zhang-sizhi-round16-lead-001": {
        "axis": "legal/political boundary",
        "layer": "primary_method_material",
        "terms": ["张思之", "律师意味着什么", "法律政治边界", "程序权利", "Zhang Sizhi interview"],
    },
    "zhang-sizhi-round16-lead-003": {
        "axis": "legal/political boundary",
        "layer": "primary_method_material",
        "terms": ["张思之", "律师何为", "公权力的对抗力量", "事实为依据", "原则问题"],
    },
    "zhang-sizhi-round16-lead-004": {
        "axis": "professional ethics",
        "layer": "secondary_method_context",
        "terms": ["张思之", "边鼓论", "律师制度恢复", "有限辩护", "职业伦理"],
    },
    "brandeis-round16-lead-001": {
        "axis": "brandeis_brief_social_facts",
        "layer": "primary_public_interest_method",
        "terms": ["Brandeis Brief", "social facts", "economic evidence", "Muller v Oregon"],
    },
    "brandeis-round16-lead-002": {
        "axis": "brandeis_brief_method_history",
        "layer": "secondary_method_context",
        "terms": ["Brandeis Brief history", "method limits", "social economic evidence"],
    },
}


class MainTextParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.skip = 0
        self.in_title = False
        self.title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in {"script", "style", "nav", "footer", "aside", "noscript", "svg"}:
            self.skip += 1
        if tag == "title":
            self.in_title = True
        if tag in {"p", "div", "section", "article", "h1", "h2", "h3", "li", "br"} and not self.skip:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "nav", "footer", "aside", "noscript", "svg"} and self.skip:
            self.skip -= 1
        if tag == "title":
            self.in_title = False
        if tag in {"p", "div", "section", "article", "h1", "h2", "h3", "li"} and not self.skip:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data.strip())
        if not self.skip:
            text = re.sub(r"\s+", " ", data.strip())
            if text:
                self.parts.append(text)


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def extension_for(url: str, content_type: str | None) -> str:
    lower = url.lower()
    if lower.endswith(".pdf") or "application/pdf" in (content_type or "").lower():
        return ".pdf"
    if lower.endswith(".html") or "text/html" in (content_type or "").lower():
        return ".html"
    if content_type:
        guessed = mimetypes.guess_extension(content_type.split(";")[0].strip())
        if guessed:
            return guessed
    return ".bin"


def authorize_rows(rows: list[dict]) -> list[dict]:
    authorized = []
    for row in rows:
        item = dict(row)
        item["original_download_authorization"] = item.get("download_authorization")
        item["original_rights_status"] = item.get("rights_status")
        item["download_authorization"] = "approved_for_download"
        item["rights_status"] = "user_authorized_research_association_full_text_intake"
        item["user_authorization_basis"] = AUTHORIZATION_BASIS
        item["production_approved"] = False
        authorized.append(item)
    return authorized


def fetch(row: dict) -> dict:
    started = datetime.now(timezone.utc).isoformat()
    existing = sorted((RAW / row["expert_id"]).glob(f"{row['source_id']}.*"))
    if existing:
        local = existing[0]
        payload = local.read_bytes()
        return {
            **row,
            "download_status": "loaded_existing_raw",
            "retrieved_at": started,
            "byte_size": len(payload),
            "content_type": mimetypes.guess_type(local.name)[0],
            "raw_path": str(local.relative_to(ROOT)),
            "raw_sha256": sha256_bytes(payload),
        }
    request = urllib.request.Request(row["url"], headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = response.read()
            content_type = response.headers.get("content-type")
            ext = extension_for(row["url"], content_type)
            if ext == ".pdf" and not payload.startswith(b"%PDF"):
                raise ValueError("PDF response did not start with %PDF")
            if ext == ".html" and b"<html" not in payload[:5000].lower() and b"<!doctype html" not in payload[:5000].lower():
                raise ValueError("HTML response did not contain an HTML marker")
            output = RAW / row["expert_id"] / f"{row['source_id']}{ext}"
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(payload)
            return {
                **row,
                "download_status": "downloaded",
                "retrieved_at": started,
                "byte_size": len(payload),
                "content_type": content_type,
                "raw_path": str(output.relative_to(ROOT)),
                "raw_sha256": sha256_bytes(payload),
            }
    except Exception as exc:  # noqa: BLE001 - the audit should capture all fetch blockers.
        return {
            **row,
            "download_status": "failed_network_or_payload",
            "retrieved_at": started,
            "error": str(exc),
        }


def decode_bytes(payload: bytes, content_type: str | None) -> str:
    encodings = []
    if content_type and "charset=" in content_type.lower():
        encodings.append(content_type.lower().split("charset=", 1)[1].split(";", 1)[0].strip())
    encodings += ["utf-8", "utf-16", "latin-1"]
    for encoding in encodings:
        try:
            return payload.decode(encoding)
        except (LookupError, UnicodeDecodeError):
            continue
    return payload.decode("utf-8", errors="replace")


def html_to_text(html: str) -> tuple[str, str]:
    parser = MainTextParser()
    parser.feed(html)
    raw_title = " ".join(part for part in parser.title_parts if part).strip()
    text = "\n".join(part.strip() for part in parser.parts if part.strip())
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    lines = []
    seen_boilerplate: set[str] = set()
    for line in text.splitlines():
        compact = line.strip()
        if not compact:
            continue
        key = compact.lower()
        if len(compact) < 120 and key in seen_boilerplate:
            continue
        seen_boilerplate.add(key)
        lines.append(compact)
    return "\n\n".join(lines), raw_title


def pdf_to_text(path: Path) -> str:
    if shutil.which("pdftotext"):
        result = subprocess.run(
            ["pdftotext", "-layout", str(path), "-"],
            cwd=ROOT,
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        return result.stdout
    from pypdf import PdfReader

    return "\n\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)


def normalize_download(row: dict) -> dict:
    if row["download_status"] not in {"downloaded", "loaded_existing_raw"}:
        return row
    raw_path = ROOT / row["raw_path"]
    payload = raw_path.read_bytes()
    if raw_path.suffix == ".pdf":
        text = pdf_to_text(raw_path)
        parsed_title = ""
        document_type = "authorized_pdf_normalized"
    elif raw_path.suffix == ".html":
        text, parsed_title = html_to_text(decode_bytes(payload, row.get("content_type")))
        document_type = "authorized_html_normalized"
    else:
        text = decode_bytes(payload, row.get("content_type"))
        parsed_title = ""
        document_type = "authorized_text_normalized"
    title = row.get("title") or parsed_title or row["source_id"]
    header = (
        f"Source ID: {row['source_id']}\n"
        f"Title: {title}\n"
        f"Canonical URL: {row['url']}\n"
        f"Rights status: {row['rights_status']}\n"
        f"Authorization basis: {row['user_authorization_basis']}\n"
        f"Method relevance: {row['fills_gap']}\n\n"
    )
    normalized_text = parse_text(row["source_id"], row["expert_id"], row["url"], header + text, title, document_type).text
    output = NORMALIZED / row["expert_id"] / f"{row['source_id']}.txt"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(normalized_text + "\n", encoding="utf-8")
    return {
        **row,
        "normalize_status": "normalized",
        "normalized_path": str(output.relative_to(ROOT)),
        "normalized_sha256": sha256_text(normalized_text),
        "normalized_char_count": len(normalized_text),
        "document_type": document_type,
    }


def enrich_chunk(row: dict, source: dict, raw_sha: str, normalized_sha: str) -> dict:
    meta = SOURCE_METADATA[source["source_id"]]
    item = dict(row)
    item["expert_id"] = source["expert_id"]
    item["source_family"] = source["source_family"]
    item["source_category"] = source["source_family"]
    item["rights_status"] = source["rights_status"]
    item["original_rights_status"] = source["original_rights_status"]
    item["download_authorization"] = source["download_authorization"]
    item["production_approved"] = False
    item["current_law_authority"] = False
    item["structure_axis"] = meta["axis"]
    item["method_layer"] = meta["layer"]
    item["method_relevance"] = source["fills_gap"]
    item["raw_sha256"] = raw_sha
    item["normalized_sha256"] = normalized_sha
    item["contract_v2"] = "isolated_preview_agent_contract_v2"
    item["contract_v2_verified_at"] = RUN_AT
    item["pipeline_version"] = "round16-authorized-source-intake-v1"
    item["round16_authorized_intake"] = {
        "generated_at": RUN_AT,
        "production_integration": False,
        "authorization_basis": source["user_authorization_basis"],
        "original_download_authorization": source["original_download_authorization"],
    }
    item["round16_effectiveness"] = {
        "round": "round16",
        "generated_at": RUN_AT,
        "realistic_user_eval_required": True,
        "methodology_result_dry_run_required": True,
        "production_integration": False,
    }
    terms = set(item.get("retrieval_terms", []))
    terms.update(meta["terms"])
    terms.update([source["title"], source["source_family"], meta["axis"], meta["layer"], source["fills_gap"]])
    item["retrieval_terms"] = sorted(term for term in terms if term)
    item["locator"]["canonical_url"] = source["url"]
    item["locator"]["structure_axis"] = meta["axis"]
    item["locator"]["section_title"] = item.get("section_title")
    item["locator"]["retrieved_at"] = source["retrieved_at"]
    return item


def chunk_source(row: dict) -> list[dict]:
    normalized_path = ROOT / row["normalized_path"]
    text = normalized_path.read_text(encoding="utf-8")
    doc = parse_text(row["source_id"], row["expert_id"], row["url"], text, row["title"], row["document_type"])
    chunks = structural_chunks(doc, size=280)
    return [enrich_chunk(chunk, row, row["raw_sha256"], row["normalized_sha256"]) for chunk in chunks]


def append_chunks(rows: list[dict]) -> dict:
    by_corpus: dict[str, list[dict]] = {name: [] for name in CORPORA}
    for row in rows:
        if row.get("normalize_status") == "normalized":
            by_corpus[row["expert_id"]].extend(chunk_source(row))
    counts = {}
    for expert_id, new_chunks in by_corpus.items():
        if not new_chunks:
            counts[expert_id] = 0
            continue
        path = CORPORA[expert_id]["path"]
        existing = read_jsonl(path)
        source_ids = {chunk["source_id"] for chunk in new_chunks}
        merged = [chunk for chunk in existing if chunk["source_id"] not in source_ids] + new_chunks
        write_jsonl(path, merged)
        counts[expert_id] = len(new_chunks)
    return counts


def rebuild_indexes(changed_counts: dict[str, int]) -> dict:
    manifests = {}
    for expert_id, count in changed_counts.items():
        if count <= 0:
            continue
        config = CORPORA[expert_id]
        chunks = read_jsonl(config["path"])
        write_json(
            config["index"] / "bm25-build.json",
            {
                "version": "round16-authorized-source-intake-bm25",
                "chunk_count": len(chunks),
                "document_count": len({row["source_id"] for row in chunks}),
                "build_time": RUN_AT,
                "indexed_fields": ["text", "title", "section_title", "structure_axis", "source_family", "method_layer", "retrieval_terms"],
                "cjk_aware_lexical_terms": True,
                "production_vector_database_selected": False,
                "notes": f"Round 16 authorized source intake rebuild for {expert_id}; isolated preview only.",
            },
        )
        manifest = save_lsa_index(
            config["path"],
            config["index"] / "dense-vector-index.json",
            config["index"] / "dense-vector-build.json",
            dimensions=config["dimensions"],
        )
        manifest["build_time"] = RUN_AT
        manifest["reproducibility_notes"] = "Round 16 authorized source intake rebuild; no production vector DB selected."
        write_json(config["index"] / "dense-vector-build.json", manifest)
        manifests[expert_id] = manifest
    return manifests


def update_source_maps(processed: list[dict], changed_counts: dict[str, int]) -> None:
    map_paths = {
        "marshall": ROOT / "skills/legal-methodology/marshall-strategic-litigation/source-map.real-corpus.json",
        "born": ROOT / "skills/legal-methodology/born-cross-border-arbitration/source-map.real-corpus.json",
        "lipton": ROOT / "skills/legal-methodology/lipton-corporate-governance/source-map.real-corpus.json",
        "takano": ROOT / "skills/legal-methodology/takano-criminal-evidence/source-map.real-corpus.json",
        "zhang_sizhi": ROOT / "skills/legal-methodology/zhang-sizhi-rights-procedure/source-map.real-corpus.json",
        "brandeis": ROOT / "skills/legal-methodology/brandeis-empirical-analysis/source-map.real-corpus.json",
    }
    for expert_id, path in map_paths.items():
        if not path.exists():
            continue
        source_map = read_json(path)
        source_map["round16_authorized_source_intake"] = {
            "status": "applied" if changed_counts.get(expert_id) else "no_downloaded_sources",
            "generated_at": RUN_AT,
            "production_approved": False,
            "chunk_count_added": changed_counts.get(expert_id, 0),
            "sources": [
                {
                    "source_id": row["source_id"],
                    "download_status": row["download_status"],
                    "normalize_status": row.get("normalize_status"),
                    "role": "authorized methodology context for isolated preview only",
                    "current_law_authority": False,
                }
                for row in processed
                if row["expert_id"] == expert_id
            ],
        }
        if "isolated_preview_contract_v2" in source_map:
            chunks = read_jsonl(CORPORA[expert_id]["path"])
            source_map["isolated_preview_contract_v2"]["chunk_count"] = len(chunks)
            source_map["isolated_preview_contract_v2"]["source_count"] = len({row["source_id"] for row in chunks})
        write_json(path, source_map)


def write_report(payload: dict) -> None:
    rows = payload["rows"]
    lines = [
        "# Round 16 authorized source intake",
        "",
        f"**Generated:** {payload['generated_at']}",
        "**Scope:** isolated preview only; production integration remains disabled.",
        "",
        f"- Authorized rows: {len(rows)}",
        f"- Downloaded: {sum(row['download_status'] == 'downloaded' for row in rows)}",
        f"- Loaded existing raw: {sum(row['download_status'] == 'loaded_existing_raw' for row in rows)}",
        f"- Normalized: {sum(row.get('normalize_status') == 'normalized' for row in rows)}",
        f"- Failed: {sum(row['download_status'].startswith('failed') for row in rows)}",
        f"- Added chunks: {sum(payload['chunks_added_by_agent'].values())}",
        "",
        "| Agent | Source | Download | Normalize | Chunks | Note |",
        "|---|---|---|---|---:|---|",
    ]
    for row in rows:
        note = row.get("error") or row.get("content_type") or row["url"]
        lines.append(
            f"| {row['expert_id']} | {row['source_id']} | {row['download_status']} | "
            f"{row.get('normalize_status', '')} | {payload['chunks_added_by_source'].get(row['source_id'], 0)} | {note} |"
        )
    REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    source_rows = read_jsonl(GAP_MANIFEST)
    authorized_rows = authorize_rows(source_rows)
    write_jsonl(AUTHORIZED_MANIFEST, authorized_rows)
    fetched = [fetch(row) for row in authorized_rows]
    processed = [normalize_download(row) for row in fetched]
    chunks_added_by_agent = append_chunks(processed)
    chunks_added_by_source = {}
    for row in processed:
        if row.get("normalize_status") == "normalized":
            chunks_added_by_source[row["source_id"]] = len([chunk for chunk in read_jsonl(CORPORA[row["expert_id"]]["path"]) if chunk["source_id"] == row["source_id"]])
        else:
            chunks_added_by_source[row["source_id"]] = 0
    dense_manifests = rebuild_indexes(chunks_added_by_agent)
    update_source_maps(processed, chunks_added_by_agent)
    payload = {
        "round": "round16",
        "generated_at": RUN_AT,
        "production_integration": False,
        "authorization_basis": AUTHORIZATION_BASIS,
        "authorized_manifest": str(AUTHORIZED_MANIFEST.relative_to(ROOT)),
        "rows": processed,
        "chunks_added_by_agent": chunks_added_by_agent,
        "chunks_added_by_source": chunks_added_by_source,
        "dense_manifests": dense_manifests,
    }
    write_json(REPORT_JSON, payload)
    write_report(payload)
    print(
        json.dumps(
            {
                "authorized": len(authorized_rows),
                "downloaded": sum(row["download_status"] == "downloaded" for row in processed),
                "loaded_existing_raw": sum(row["download_status"] == "loaded_existing_raw" for row in processed),
                "normalized": sum(row.get("normalize_status") == "normalized" for row in processed),
                "chunks_added": sum(chunks_added_by_agent.values()),
                "failed": sum(row["download_status"].startswith("failed") for row in processed),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
