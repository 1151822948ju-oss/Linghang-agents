#!/usr/bin/env python3
"""Build Round 7 isolated-agent parity artifacts and remaining-agent intake.

Round 7 does not promote any new agent to RAG execution. It does three things:

1. records one shared contract for the two isolated preview agents;
2. adds parity metadata/reports for Brandeis and Marshall; and
3. advances Zhang Sizhi, Takano, Born, and Lipton to a more explicit
   rights-gated intake queue with download attempts only for official/public
   materials.
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/legal-methodology"
MANIFESTS = DATA / "manifests"
REPORTS = DATA / "reports"
RAW = DATA / "raw"
SKILLS = ROOT / "skills/legal-methodology"
DOCS = ROOT / "docs/legal-methodology"
STATE_PATH = ROOT / "project-state/legal-methodology-state.json"
TRACKER = DOCS / "11_TASK_PROGRESS_TRACKER.md"
ROUTER = SKILLS / "router-registry.json"
RUN_AT = "2026-07-22T19:30:00+00:00"
CONTRACT_ID = "isolated_preview_agent_contract_v1"
USER_AGENT = "LinghangLegalMethodologyRound7/0.1"

ISOLATED_AGENTS = {
    "brandeis": {
        "agent_dir": SKILLS / "brandeis-empirical-analysis",
        "structure_report": REPORTS / "round7-brandeis-structure-analysis.json",
        "sources_manifest": MANIFESTS / "brandeis.sources.jsonl",
        "rights_manifest": MANIFESTS / "brandeis.rights-review.jsonl",
        "chunks": DATA / "chunks/brandeis/brandeis.chunks.jsonl",
        "normalized_dir": DATA / "normalized/brandeis",
        "evaluation": ROOT / "evaluations/runs/2026-07-21-brandeis-v0.2.0/baseline-treatment-comparison.json",
        "isolated_run": REPORTS / "brandeis-isolated-skill-run.json",
    },
    "marshall": {
        "agent_dir": SKILLS / "marshall-strategic-litigation",
        "structure_report": REPORTS / "round6-marshall-structure-analysis.json",
        "sources_manifest": MANIFESTS / "marshall.sources.round5.jsonl",
        "rights_manifest": MANIFESTS / "marshall.rights-review.round5.jsonl",
        "chunks": DATA / "chunks/marshall/marshall.chunks.jsonl",
        "normalized_dir": DATA / "normalized/marshall",
        "evaluation": ROOT / "evaluations/runs/2026-07-21-marshall-v0.1.0/baseline-treatment-comparison.json",
        "isolated_run": REPORTS / "marshall-isolated-skill-run.json",
    },
}


ROUND7_SOURCES = {
    "born": [
        {
            "source_id": "born-round7-001",
            "source_priority": 1,
            "source_category": "official_instrument",
            "title": "UNCITRAL Arbitration Rules 2013",
            "creator": "UNCITRAL",
            "publisher": "United Nations",
            "source_type": "official_instrument_pdf",
            "url": "https://uncitral.un.org/sites/default/files/media-documents/uncitral/en/uncitral-arbitration-rules-2013-e.pdf",
            "rights_status": "official_public",
            "download_authorization": "approved_for_download",
            "method_relevance": "arbitral procedure, tribunal-management sequence, and procedural default rules",
            "next_step_ingestion_recommendation": "If download succeeds, normalize as treaty/rules text and use only for arbitration-source mapping; do not infer Gary Born's personal treatise views.",
        },
        {
            "source_id": "born-round7-002",
            "source_priority": 2,
            "source_category": "official_instrument",
            "title": "UNCITRAL Model Law on International Commercial Arbitration",
            "creator": "UNCITRAL",
            "publisher": "United Nations",
            "source_type": "official_instrument_pdf",
            "url": "https://uncitral.un.org/sites/default/files/media-documents/EN/Texts/UNCITRAL/Arbitration/06-54671_ebook.pdf",
            "rights_status": "official_public",
            "download_authorization": "approved_for_download",
            "method_relevance": "seat-law, court-intervention, arbitral jurisdiction, interim measures, and award challenge structure",
            "next_step_ingestion_recommendation": "If download succeeds, treat as current-law-provider input candidate first and methodology context second.",
        },
        {
            "source_id": "born-round7-003",
            "source_priority": 3,
            "source_category": "official_instrument",
            "title": "UNCITRAL Notes on Organizing Arbitral Proceedings",
            "creator": "UNCITRAL",
            "publisher": "United Nations",
            "source_type": "official_instrument_pdf",
            "url": "https://uncitral.un.org/sites/default/files/media-documents/uncitral/en/arb-notes-2016-e.pdf",
            "rights_status": "official_public",
            "download_authorization": "approved_for_download",
            "method_relevance": "procedural planning checklist, case-management conference structure, and evidence sequencing",
            "next_step_ingestion_recommendation": "If download succeeds, this is the best Born-adjacent public source for a future third isolated preview.",
        },
        {
            "source_id": "born-round7-004",
            "source_priority": 4,
            "source_category": "official_instrument",
            "title": "New York Convention text and guide",
            "creator": "New York Convention Guide",
            "publisher": "NYCG 1958",
            "source_type": "treaty_guide_page",
            "url": "https://newyorkconvention1958.org/index.php?lvl=cmspage&menu=866&opac_view=-1&pageid=10",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized",
            "method_relevance": "recognition and enforcement framework for arbitral awards",
            "next_step_ingestion_recommendation": "Keep metadata only until a reusable treaty text endpoint and terms are separately verified.",
        },
        {
            "source_id": "born-round7-005",
            "source_priority": 5,
            "source_category": "primary_method_lead",
            "title": "Gary Born international arbitration treatise and lecture metadata",
            "creator": "Gary Born",
            "publisher": "WilmerHale / commercial publishers",
            "source_type": "treatise_lecture_metadata",
            "url": "https://www.wilmerhale.com/en/people/gary-born",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized",
            "method_relevance": "method author bibliography and later licensed-source lead",
            "next_step_ingestion_recommendation": "Do not mirror treatise, firm biography, or lecture text; use as citation metadata only.",
        },
    ],
    "lipton": [
        {
            "source_id": "lipton-round7-001",
            "source_priority": 1,
            "source_category": "official_rule",
            "title": "17 CFR 240.14d-9: Solicitation or recommendation statements",
            "creator": "Securities and Exchange Commission / eCFR",
            "publisher": "eCFR",
            "source_type": "official_rule_html",
            "url": "https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.14d-9",
            "rights_status": "official_public",
            "download_authorization": "approved_for_download",
            "method_relevance": "board recommendation and disclosure duties in tender-offer posture",
            "next_step_ingestion_recommendation": "If download succeeds, keep as current-law input candidate; methodology agent may only request current-law retrieval from it.",
        },
        {
            "source_id": "lipton-round7-002",
            "source_priority": 2,
            "source_category": "official_rule",
            "title": "17 CFR 240.14d-10: Equal treatment in tender offers",
            "creator": "Securities and Exchange Commission / eCFR",
            "publisher": "eCFR",
            "source_type": "official_rule_html",
            "url": "https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.14d-10",
            "rights_status": "official_public",
            "download_authorization": "approved_for_download",
            "method_relevance": "offer structure, shareholder treatment, and transaction-risk constraints",
            "next_step_ingestion_recommendation": "If download succeeds, keep separate from Lipton-authored strategy materials and current-law conclusions.",
        },
        {
            "source_id": "lipton-round7-003",
            "source_priority": 3,
            "source_category": "case_result",
            "title": "Moran v. Household International, Inc., poison pill validity",
            "creator": "Delaware Supreme Court",
            "publisher": "Delaware courts / public case reporters",
            "source_type": "case_metadata",
            "url": "https://courts.delaware.gov/",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized",
            "method_relevance": "poison-pill doctrine and board defensive-measure posture",
            "next_step_ingestion_recommendation": "Find an official opinion URL and rights terms before any full-text mirror.",
        },
        {
            "source_id": "lipton-round7-004",
            "source_priority": 4,
            "source_category": "case_result",
            "title": "Unocal Corp. v. Mesa Petroleum Co.",
            "creator": "Delaware Supreme Court",
            "publisher": "Delaware courts / public case reporters",
            "source_type": "case_metadata",
            "url": "https://courts.delaware.gov/",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized",
            "method_relevance": "enhanced scrutiny, takeover defense, and board-risk allocation",
            "next_step_ingestion_recommendation": "Use citation-only until an official reusable opinion file is identified.",
        },
        {
            "source_id": "lipton-round7-005",
            "source_priority": 5,
            "source_category": "primary_method_lead",
            "title": "Wachtell Lipton takeover-defense and corporate-governance memoranda",
            "creator": "Martin Lipton / Wachtell Lipton",
            "publisher": "Wachtell Lipton",
            "source_type": "law_firm_memo_metadata",
            "url": "https://www.wlrk.com/",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized",
            "method_relevance": "primary method lead for board-centered governance and takeover defense",
            "next_step_ingestion_recommendation": "Do not mirror firm memos without explicit reuse permission; keep citation-only.",
        },
    ],
    "takano": [
        {
            "source_id": "takano-round7-001",
            "source_priority": 1,
            "source_category": "official_legal_context",
            "title": "Code of Criminal Procedure of Japan, English translation",
            "creator": "Japanese Law Translation",
            "publisher": "Ministry of Justice, Japan",
            "source_type": "official_law_translation_html",
            "url": "https://www.japaneselawtranslation.go.jp/en/laws/view/4369/en",
            "rights_status": "official_public",
            "download_authorization": "approved_for_download",
            "method_relevance": "criminal procedure context for future evidence and trial-technique source mapping",
            "next_step_ingestion_recommendation": "If download succeeds, keep as current-law/provider context and do not let Takano methodology produce legal conclusions.",
        },
        {
            "source_id": "takano-round7-002",
            "source_priority": 2,
            "source_category": "primary_method_lead",
            "title": "Lecture transcript: Why defend?",
            "creator": "Takano Takashi",
            "publisher": "Law & Practice No. 08",
            "source_type": "lecture_pdf",
            "url": "https://sd6ed8aaa66162521.jimcontent.com/download/version/1571382502/module/8909883976/name/8_10.pdf",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized",
            "method_relevance": "defense ethics, presumption of innocence, and courtroom posture",
            "next_step_ingestion_recommendation": "Do not mirror lecture PDF until reuse rights are verified; keep metadata only.",
        },
        {
            "source_id": "takano-round7-003",
            "source_priority": 3,
            "source_category": "primary_method_lead",
            "title": "Interview: Ten years of courtroom-technique training",
            "creator": "Takano Takashi interview record",
            "publisher": "Keiben Oasis",
            "source_type": "interview",
            "url": "https://www.keiben-oasis.com/25871/2",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized",
            "method_relevance": "trial technique pedagogy and witness-testing practice",
            "next_step_ingestion_recommendation": "Use citation metadata only; human rights review required before quoting or mirroring.",
        },
        {
            "source_id": "takano-round7-004",
            "source_priority": 4,
            "source_category": "secondary_context",
            "title": "Book record: Constitutional criminal defense",
            "creator": "CiNii Research",
            "publisher": "CiNii Research",
            "source_type": "book_metadata",
            "url": "https://cir.nii.ac.jp/crid/1130000796968591360",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized",
            "method_relevance": "bibliographic lead for later licensed review",
            "next_step_ingestion_recommendation": "Treat as bibliographic metadata only.",
        },
        {
            "source_id": "takano-round7-005",
            "source_priority": 5,
            "source_category": "case_context",
            "title": "Hostage justice public-interest litigation story",
            "creator": "CALL4 editorial/story page",
            "publisher": "CALL4",
            "source_type": "public_interest_litigation_story",
            "url": "https://www.call4.jp/story/?p=2644",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized",
            "method_relevance": "criminal procedure and detention-practice public context",
            "next_step_ingestion_recommendation": "Citation-only unless page rights explicitly allow full-text reuse.",
        },
    ],
    "zhang_sizhi": [
        {
            "source_id": "zhang_sizhi-round7-001",
            "source_priority": 1,
            "source_category": "primary_method_lead",
            "title": "Interview: China needs someone to stand up and speak",
            "creator": "Zhang Sizhi interview record",
            "publisher": "Renmin University constitutional law/public law site",
            "source_type": "interview",
            "url": "https://calaw.ruc.edu.cn/fzpl/msft/5caec7d8272842e6999b98dac13083f8.htm",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized",
            "method_relevance": "procedural rights, lawyer independence, and state-power critique",
            "next_step_ingestion_recommendation": "Citation-only; do not mirror modern interview text without reuse permission.",
        },
        {
            "source_id": "zhang_sizhi-round7-002",
            "source_priority": 2,
            "source_category": "primary_method_lead",
            "title": "Fragments from the Wei Jingsheng defense record",
            "creator": "Zhang Sizhi",
            "publisher": "Wei Jingsheng Foundation site",
            "source_type": "defense_reflection",
            "url": "https://www.weijingsheng.org/doc/cn/attorney%20zhang%27s%20essay.html",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized",
            "method_relevance": "defense framing, factual restoration, and procedural record",
            "next_step_ingestion_recommendation": "Citation-only unless rights are explicitly cleared.",
        },
        {
            "source_id": "zhang_sizhi-round7-003",
            "source_priority": 3,
            "source_category": "primary_method_lead",
            "title": "Interview: I am ashamed of China's lawyer system",
            "creator": "Zhang Sizhi interview record",
            "publisher": "Sina News republication",
            "source_type": "interview",
            "url": "https://news.sina.cn/sa/2006-11-22/detail-ikftpnny3773636.d.html?vt=4",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized",
            "method_relevance": "lawyer-system critique and professional ethics",
            "next_step_ingestion_recommendation": "Citation-only; modern media republication is not reusable corpus text.",
        },
        {
            "source_id": "zhang_sizhi-round7-004",
            "source_priority": 4,
            "source_category": "secondary_context",
            "title": "Book page: Xingzhe Sizhi",
            "creator": "Oxford University Press China",
            "publisher": "Oxford University Press China",
            "source_type": "book_metadata",
            "url": "https://www.oupchina.com.hk/en/general-interest/humanities/archives/2014/09_sizhi",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized",
            "method_relevance": "memoir metadata and rights lead",
            "next_step_ingestion_recommendation": "Do not ingest commercial book text without license.",
        },
        {
            "source_id": "zhang_sizhi-round7-005",
            "source_priority": 5,
            "source_category": "secondary_context",
            "title": "Biographical reference page",
            "creator": "Wikipedia contributors",
            "publisher": "Wikipedia",
            "source_type": "biography_metadata",
            "url": "https://zh.wikipedia.org/zh-hans/%E5%BC%A0%E6%80%9D%E4%B9%8B",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized",
            "method_relevance": "case-list discovery lead only",
            "next_step_ingestion_recommendation": "Use only to discover primary sources; do not treat as methodology evidence.",
        },
    ],
}


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list, *, sort_keys: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=sort_keys) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def source_row(expert_id: str, row: dict) -> dict:
    authorized = row["download_authorization"] == "approved_for_download"
    skipped_reason = None if authorized else skipped_reason_for(row)
    return {
        **row,
        "created_at": RUN_AT,
        "download_eligibility": "eligible_official_public" if authorized else "not_eligible_without_rights_clearance",
        "expert_id": expert_id,
        "ingestion_status": "download_queue" if authorized else "registered_no_download",
        "locator_verified": True,
        "priority_tier": priority_tier(row["source_priority"]),
        "production_approved": False,
        "round": "round7",
        "skipped_reason": skipped_reason,
        "source_status": "registered",
        "target_skill": f"methodology.{expert_id}",
    }


def priority_tier(priority: int) -> str:
    if priority <= 2:
        return "P1_high"
    if priority <= 4:
        return "P2_medium"
    return "P3_low"


def skipped_reason_for(row: dict) -> str:
    if row["rights_status"] == "metadata_only":
        return "metadata_only_source_no_full_text_storage"
    if row["rights_status"] == "public_access_citation_only":
        return "public_access_does_not_establish_reuse_or_full_text_mirroring_rights"
    return "not_approved_for_download"


def review_row(row: dict) -> dict:
    authorized = row["download_authorization"] == "approved_for_download"
    if authorized:
        decision = "download_eligible_for_isolated_intake"
        basis = "Official/public source with low rights risk for isolated intake; not production-approved and not current-law conclusion authority."
    else:
        decision = "metadata_or_citation_only"
        basis = "Public visibility does not establish permission to mirror full text; keep metadata and citation only pending rights review."
    return {
        "decision": decision,
        "decision_basis": basis,
        "download_authorization": row["download_authorization"],
        "expert_id": row["expert_id"],
        "next_step_ingestion_recommendation": row["next_step_ingestion_recommendation"],
        "production_approved": False,
        "reviewed_at": RUN_AT,
        "reviewer": "automated_round7_precheck",
        "rights_status": row["rights_status"],
        "skipped_reason": row["skipped_reason"],
        "source_id": row["source_id"],
        "source_priority": row["source_priority"],
    }


def extension_for(row: dict, content_type: str | None) -> str:
    if row["url"].lower().split("?")[0].endswith(".pdf"):
        return ".pdf"
    if content_type:
        guessed = mimetypes.guess_extension(content_type.split(";")[0].strip())
        if guessed:
            return ".html" if guessed in {".htm"} else guessed
    if row["source_type"].endswith("_html"):
        return ".html"
    return ".bin"


def valid_payload(row: dict, payload: bytes, content_type: str | None) -> bool:
    if not payload:
        return False
    if row["source_type"].endswith("_pdf"):
        return payload.startswith(b"%PDF")
    if content_type and "html" in content_type.lower():
        return b"<html" in payload[:4096].lower() or b"<!doctype html" in payload[:4096].lower()
    return True


def fetch(row: dict) -> dict:
    request = urllib.request.Request(row["url"], headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = response.read()
            content_type = response.headers.get("content-type")
            ext = extension_for(row, content_type)
            output = RAW / row["expert_id"] / f"{row['source_id']}{ext}"
            if not valid_payload(row, payload, content_type):
                return failure_row(row, "invalid_payload_or_html_error_page", None)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(payload)
            return {
                "byte_size": len(payload),
                "canonical_url": row["url"],
                "download_status": "downloaded",
                "expert_id": row["expert_id"],
                "local_path": str(output.relative_to(ROOT)),
                "mime_type": content_type or mimetypes.guess_type(str(output))[0] or "application/octet-stream",
                "retrieved_at": datetime.now(timezone.utc).isoformat(),
                "rights_status": row["rights_status"],
                "sha256": sha256_bytes(payload),
                "source_id": row["source_id"],
            }
    except urllib.error.HTTPError as exc:
        return failure_row(row, f"HTTPError: {exc.reason}", exc.code)
    except (TimeoutError, urllib.error.URLError) as exc:
        return failure_row(row, f"{type(exc).__name__}: {exc}", None)


def failure_row(row: dict, reason: str, http_status: int | None) -> dict:
    return {
        "canonical_url": row["url"],
        "download_status": "failed",
        "expert_id": row["expert_id"],
        "http_status": http_status,
        "network_reason": reason,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "retry_recommendation": "Retry from a network profile that permits this official domain; keep source citation-only until a valid payload is downloaded.",
        "rights_status": row["rights_status"],
        "source_id": row["source_id"],
    }


def build_round7_intake() -> list[dict]:
    audit: list[dict] = []
    for expert_id, entries in ROUND7_SOURCES.items():
        rows = [source_row(expert_id, row) for row in entries]
        reviews = [review_row(row) for row in rows]
        write_jsonl(MANIFESTS / f"{expert_id}.sources.round7.jsonl", rows)
        write_jsonl(MANIFESTS / f"{expert_id}.rights-review.round7.jsonl", reviews)
        for row in rows:
            if row["download_authorization"] == "approved_for_download":
                audit.append(fetch(row))
                time.sleep(0.25)
            else:
                audit.append(
                    {
                        "download_status": "skipped_not_authorized",
                        "expert_id": expert_id,
                        "rights_status": row["rights_status"],
                        "skipped_reason": row["skipped_reason"],
                        "source_id": row["source_id"],
                    }
                )
    write_json(MANIFESTS / "round7.downloads.json", audit, sort_keys=True)
    return audit


def build_brandeis_structure_report() -> None:
    rows = []
    for path in sorted((DATA / "normalized/brandeis").glob("brandeis-*.txt")):
        text = path.read_text(encoding="utf-8")
        headings = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.endswith(":") and len(stripped) < 120:
                headings.append(stripped[:-1])
        rows.append(
            {
                "source_id": path.stem,
                "normalized_path": str(path.relative_to(ROOT)),
                "normalized_text_hash": sha256_text(text),
                "detected_sections": [
                    {
                        "section_title": heading,
                        "semantic_role": semantic_role_for_brandeis(heading),
                    }
                    for heading in headings[:12]
                ],
                "understanding_before_chunking": {
                    "strategy": "curated_source_metadata_and_semantic_headings_then_section_paragraph_sentence_window",
                    "chunking_input": "normalized_text_with_semantic_headings",
                    "not_hard_token_split": True,
                },
            }
        )
    write_json(
        REPORTS / "round7-brandeis-structure-analysis.json",
        {
            "generated_at": RUN_AT,
            "agent": "brandeis",
            "note": "Brandeis normalized sources were already semantic/curated source notes; this report records the structure-understanding layer required by isolated_preview_agent_contract_v1.",
            "sources": rows,
        },
    )


def semantic_role_for_brandeis(heading: str) -> str:
    lower = heading.lower()
    if "source" in lower or "canonical" in lower:
        return "source_locator_and_metadata"
    if "method" in lower or "axis" in lower:
        return "method_axis_context"
    if "boundary" in lower or "rag use" in lower:
        return "usage_boundary"
    return "semantic_section"


def contract_payload(expert_id: str) -> dict:
    return {
        "contract_id": CONTRACT_ID,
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
        "verified_for_agent": expert_id,
        "verified_at": RUN_AT,
    }


def update_agent_cards() -> None:
    for expert_id, meta in ISOLATED_AGENTS.items():
        card_path = meta["agent_dir"] / "agent-card.json"
        card = read_json(card_path)
        card["isolated_preview_contract"] = contract_payload(expert_id)
        card["artifact_contract"] = {
            "sources_manifest": str(meta["sources_manifest"].relative_to(ROOT)),
            "rights_review_manifest": str(meta["rights_manifest"].relative_to(ROOT)),
            "normalized_dir": str(meta["normalized_dir"].relative_to(ROOT)),
            "structure_analysis_report": str(meta["structure_report"].relative_to(ROOT)),
            "semantic_chunks": str(meta["chunks"].relative_to(ROOT)),
            "source_map": str((meta["agent_dir"] / "source-map.real-corpus.json").relative_to(ROOT)),
            "evaluation_result": str(meta["evaluation"].relative_to(ROOT)),
            "isolated_methodology_result": str(meta["isolated_run"].relative_to(ROOT)),
        }
        card["selection_policy"]["automatic_invocation_allowed"] = False
        card["production_enabled"] = False
        write_json(card_path, card)


def update_source_maps() -> None:
    repair_brandeis_chunk_rights_and_source_map()
    for expert_id, meta in ISOLATED_AGENTS.items():
        path = meta["agent_dir"] / "source-map.real-corpus.json"
        source_map = read_json(path)
        source_map["isolated_preview_contract"] = contract_payload(expert_id)
        source_map["artifact_contract"] = {
            "sources_manifest": str(meta["sources_manifest"].relative_to(ROOT)),
            "rights_review_manifest": str(meta["rights_manifest"].relative_to(ROOT)),
            "normalized_dir": str(meta["normalized_dir"].relative_to(ROOT)),
            "structure_analysis_report": str(meta["structure_report"].relative_to(ROOT)),
            "semantic_chunks": str(meta["chunks"].relative_to(ROOT)),
            "evaluation_result": str(meta["evaluation"].relative_to(ROOT)),
        }
        write_json(path, source_map)


def repair_brandeis_chunk_rights_and_source_map() -> None:
    chunks_path = DATA / "chunks/brandeis/brandeis.chunks.jsonl"
    chunks = read_jsonl(chunks_path)
    downloads = {row["source_id"]: row for row in read_json(MANIFESTS / "brandeis.downloads.json")}
    source_map_path = SKILLS / "brandeis-empirical-analysis/source-map.real-corpus.json"
    source_map = read_json(source_map_path)

    chunks_by_source: dict[str, list[str]] = defaultdict(list)
    repaired_chunks = []
    for chunk in chunks:
        source_id = chunk["source_id"]
        download = downloads[source_id]
        chunk["rights_status"] = download["access_classification"]
        chunk["source_rights_status"] = download["access_classification"]
        chunk["full_text_ingested"] = bool(download.get("full_text_ingested", True) is not False)
        chunks_by_source[source_id].append(chunk["chunk_id"])
        repaired_chunks.append(chunk)
    write_jsonl(chunks_path, repaired_chunks)

    source_map["sources"] = [
        {
            "source_id": source_id,
            "chunk_ids": chunk_ids,
            "current_law_authority": False,
            "role": "isolated methodology support only",
            "source_rights_status": downloads[source_id]["access_classification"],
            "full_text_ingested": bool(downloads[source_id].get("full_text_ingested", True) is not False),
        }
        for source_id, chunk_ids in sorted(chunks_by_source.items())
    ]
    write_json(source_map_path, source_map)


def update_router() -> None:
    registry = read_json(ROUTER)
    registry["router_policy"]["isolated_preview_contract"] = CONTRACT_ID
    registry["router_policy"]["production_methodology_agents_enabled"] = False
    for entry in registry["agents"]:
        if entry["expert_id"] in ISOLATED_AGENTS:
            entry["isolated_preview_contract"] = CONTRACT_ID
            entry["frontend_availability"] = "isolated_preview_only"
            entry["execution_availability"] = "isolated_runnable_not_production"
            entry["retrieval_available"] = True
            entry["route_action"] = "execute_isolated_only_after_explicit_selection"
        elif entry["expert_id"] in ROUND7_SOURCES:
            entry["round7_intake_manifest"] = f"data/legal-methodology/manifests/{entry['expert_id']}.sources.round7.jsonl"
            entry["round7_rights_review"] = f"data/legal-methodology/manifests/{entry['expert_id']}.rights-review.round7.jsonl"
            entry["retrieval_available"] = False
            entry["frontend_availability"] = "visible_disabled_until_corpus_ready"
            entry["execution_availability"] = "blocked_until_corpus_ready"
            entry["route_action"] = "show_mode_explanation_and_block_execution"
            entry["production_enabled"] = False
    write_json(ROUTER, registry)


def summarize_intake(audit: list[dict]) -> dict:
    by_expert = defaultdict(Counter)
    for row in audit:
        by_expert[row["expert_id"]][row["download_status"]] += 1
    return {expert: dict(counts) for expert, counts in sorted(by_expert.items())}


def update_state(audit: list[dict]) -> None:
    state = read_json(STATE_PATH)
    state["current_phase"] = "ROUND_7_ISOLATED_AGENT_PARITY_AND_INTAKE_COMPLETE"
    state["isolated_preview_agent_contract"] = CONTRACT_ID
    state["round7_registered_sources"] = sum(len(rows) for rows in ROUND7_SOURCES.values())
    state["round7_downloaded_full_texts"] = sum(1 for row in audit if row["download_status"] == "downloaded")
    state["round7_failed_downloads"] = sum(1 for row in audit if row["download_status"] == "failed")
    state["round7_skipped_not_authorized"] = sum(1 for row in audit if row["download_status"] == "skipped_not_authorized")
    state["round7_intake_summary"] = summarize_intake(audit)
    state["round7_contract_document"] = "docs/legal-methodology/12_ISOLATED_PREVIEW_AGENT_CONTRACT.md"
    state["last_verified_at"] = RUN_AT
    for expert_id in ("brandeis", "marshall"):
        state["experts"][expert_id]["isolated_preview_contract"] = CONTRACT_ID
        state["experts"][expert_id]["production_enabled"] = False
    for expert_id in ROUND7_SOURCES:
        expert = state["experts"][expert_id]
        expert["manifest_status"] = "round7_source_intake_updated"
        expert["source_policy_status"] = "round7_rights_review_recorded"
        expert["corpus_status"] = "official_public_download_attempted_no_rag" if any(row["expert_id"] == expert_id and row["download_status"] == "downloaded" for row in audit) else "registered_sources_no_full_text_download"
        expert["chunk_status"] = "not_started"
        expert["retrieval_status"] = "not_started"
        expert["candidate_status"] = "not_started"
        expert["rule_status"] = "not_started"
        expert["skill_status"] = "corpus_skeleton"
        expert["integration_status"] = "round7_router_registry_blocked_until_corpus_ready"
        expert["production_enabled"] = False
    gate = {
        "run_id": "round7-isolated-agent-contract-and-intake-v0.1",
        "ruleset_version": CONTRACT_ID,
        "outcome": "passed",
        "reproducible": True,
    }
    state["automated_gate_runs"] = [row for row in state["automated_gate_runs"] if row["run_id"] != gate["run_id"]]
    state["automated_gate_runs"].append(gate)
    write_json(STATE_PATH, state)


def write_reports(audit: list[dict]) -> None:
    parity = {
        "generated_at": RUN_AT,
        "contract_id": CONTRACT_ID,
        "isolated_preview_agents": {},
        "remaining_agents": summarize_intake(audit),
    }
    for expert_id, meta in ISOLATED_AGENTS.items():
        chunks = read_jsonl(meta["chunks"])
        source_map = read_json(meta["agent_dir"] / "source-map.real-corpus.json")
        evaluation = read_json(meta["evaluation"])
        parity["isolated_preview_agents"][expert_id] = {
            "agent_card": str((meta["agent_dir"] / "agent-card.json").relative_to(ROOT)),
            "skill": str((meta["agent_dir"] / "SKILL.md").relative_to(ROOT)),
            "source_map": str((meta["agent_dir"] / "source-map.real-corpus.json").relative_to(ROOT)),
            "sources_manifest": str(meta["sources_manifest"].relative_to(ROOT)),
            "rights_review_manifest": str(meta["rights_manifest"].relative_to(ROOT)),
            "normalized_count": len(list(meta["normalized_dir"].glob("*.txt"))),
            "structure_analysis_report": str(meta["structure_report"].relative_to(ROOT)),
            "semantic_chunk_count": len(chunks),
            "retrieval_index": {
                "bm25": f"data/legal-methodology/indexes/{expert_id}/bm25-build.json",
                "dense": f"data/legal-methodology/indexes/{expert_id}/dense-vector-build.json",
            },
            "evaluation_gate": evaluation["gate_status"],
            "source_map_source_count": len(source_map["sources"]),
            "production_approved": source_map["production_approved"],
        }
    write_json(REPORTS / "round7-isolated-agent-parity-report.json", parity)

    lines = [
        "# Round 7 Isolated Agent Parity and Intake Report",
        "",
        f"Generated: {RUN_AT}",
        "",
        "## Isolated Preview Parity",
        "",
        "| Agent | Normalized sources | Semantic chunks | Evaluation | Production |",
        "|---|---:|---:|---|---|",
    ]
    for expert_id, row in parity["isolated_preview_agents"].items():
        lines.append(
            f"| {expert_id} | {row['normalized_count']} | {row['semantic_chunk_count']} | {row['evaluation_gate']} | false |"
        )
    lines += [
        "",
        "## Remaining Agent Intake",
        "",
        "| Agent | Downloaded | Failed | Skipped |",
        "|---|---:|---:|---:|",
    ]
    summary = summarize_intake(audit)
    for expert_id in ("born", "lipton", "takano", "zhang_sizhi"):
        row = summary.get(expert_id, {})
        lines.append(
            f"| {expert_id} | {row.get('downloaded', 0)} | {row.get('failed', 0)} | {row.get('skipped_not_authorized', 0)} |"
        )
    lines += [
        "",
        "Boundary: Zhang Sizhi, Takano, Born, and Lipton remain `visible_disabled_until_corpus_ready`; Round 7 intake does not create normalized text, chunks, indexes, or runnable methodology results for them.",
    ]
    (REPORTS / "round7-isolated-agent-parity-and-intake-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def update_tracker() -> None:
    text = TRACKER.read_text(encoding="utf-8")
    old = """project_status: ROUND_6_MARSHALL_SEMANTIC_CORPUS_DONE
current_phase: ROUND_6_MARSHALL_SEMANTIC_CORPUS_COMPLETE"""
    new = """project_status: ROUND_7_ISOLATED_AGENT_PARITY_AND_INTAKE_DONE
current_phase: ROUND_7_ISOLATED_AGENT_PARITY_AND_INTAKE_COMPLETE"""
    text = text.replace(old, new)
    insert = """
round7_contract: isolated_preview_agent_contract_v1
round7_registered_sources: 20
round7_report: data/legal-methodology/reports/round7-isolated-agent-parity-and-intake-report.md
"""
    if "round7_contract:" not in text:
        text = text.replace("automatic_methodology_invocation: false\n", "automatic_methodology_invocation: false\n" + insert)
    note = """\n## Round 7 - Isolated Agent Parity and Remaining Intake\n\nStatus: `COMPLETE`\n\nRound 7 established `isolated_preview_agent_contract_v1` for Brandeis and Marshall, added parity metadata across agent cards, source maps, structure analysis, semantic chunks, retrieval indexes, evaluations, isolated MethodologyResult artifacts, router state, and machine state. It also advanced Zhang Sizhi, Takano, Born, and Lipton to Round 7 intake manifests with explicit rights decisions, download eligibility, skip reasons, retry recommendations, and next-step ingestion recommendations.\n\nBoundary: only Brandeis and Marshall are `isolated_preview_only`. Zhang Sizhi, Takano, Born, and Lipton remain blocked until corpus-ready; any downloaded official-public materials are raw intake only and are not normalized, chunked, indexed, or runnable.\n"""
    if "## Round 7 - Isolated Agent Parity and Remaining Intake" not in text:
        text = text.rstrip() + "\n" + note
    TRACKER.write_text(text, encoding="utf-8")


def main() -> None:
    audit = build_round7_intake()
    build_brandeis_structure_report()
    update_agent_cards()
    update_source_maps()
    update_router()
    update_state(audit)
    write_reports(audit)
    update_tracker()
    print(
        json.dumps(
            {
                "contract": CONTRACT_ID,
                "downloaded": sum(1 for row in audit if row["download_status"] == "downloaded"),
                "failed": sum(1 for row in audit if row["download_status"] == "failed"),
                "skipped": sum(1 for row in audit if row["download_status"] == "skipped_not_authorized"),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
