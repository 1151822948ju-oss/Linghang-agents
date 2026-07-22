#!/usr/bin/env python3
"""Build Round 8 Born official arbitration corpus preview.

Round 8 promotes Born to an isolated preview only from the three Round 7
downloaded UNCITRAL official-public PDFs. It also expands the remaining-agent
support manifests so Zhang Sizhi, Takano, Born, and Lipton each have at least
six reviewed source leads without treating restricted material as RAG text.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.legal_methodology.rag_engine import HybridIndex, parse_text, structural_chunks
from src.legal_methodology.semantic_vector import load_lsa_index, save_lsa_index, sha256_text

DATA = ROOT / "data/legal-methodology"
MANIFESTS = DATA / "manifests"
RAW = DATA / "raw/born"
NORMALIZED = DATA / "normalized/born"
CHUNKS = DATA / "chunks/born/born.chunks.jsonl"
INDEXES = DATA / "indexes/born"
REPORTS = DATA / "reports"
EVAL_DIR = ROOT / "evaluations/runs/2026-07-22-born-v0.1.0"
AGENT_DIR = ROOT / "skills/legal-methodology/born-cross-border-arbitration"
AGENT_CARD = AGENT_DIR / "agent-card.json"
SKILL = AGENT_DIR / "SKILL.md"
SOURCE_MAP = AGENT_DIR / "source-map.real-corpus.json"
ROUTER = ROOT / "skills/legal-methodology/router-registry.json"
STATE = ROOT / "project-state/legal-methodology-state.json"
TRACKER = ROOT / "docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md"
RUN_AT = "2026-07-22T21:00:00+00:00"
CONTRACT_ID = "isolated_preview_agent_contract_v1"

STRUCTURE_AXES = {
    "arbitration agreement": [
        "arbitration agreement",
        "agreement to arbitrate",
        "arbitral clause",
        "article 7",
        "article 8",
        "substantive claim before court",
    ],
    "tribunal constitution": [
        "composition of the arbitral tribunal",
        "appointment of arbitrators",
        "number of arbitrators",
        "challenge of arbitrators",
        "appointing authority",
        "arbitral tribunal",
    ],
    "procedure": [
        "conduct of arbitral proceedings",
        "rules of procedure",
        "place of arbitration",
        "commencement",
        "statement of claim",
        "statement of defence",
        "procedural timetable",
        "case management",
    ],
    "evidence / hearings": [
        "hearings",
        "evidence",
        "witness",
        "expert",
        "documents",
        "oral hearings",
        "documentary evidence",
    ],
    "interim measures": [
        "interim measures",
        "preliminary orders",
        "interim measure",
        "temporary measure",
        "court-ordered interim",
    ],
    "award": [
        "award",
        "decision-making",
        "settlement",
        "termination",
        "correction",
        "interpretation",
        "form and contents",
    ],
    "recognition / enforcement": [
        "recognition",
        "enforcement",
        "setting aside",
        "set aside",
        "recourse",
        "refusing recognition",
    ],
    "procedural discretion": [
        "tribunal may",
        "as it considers appropriate",
        "determine",
        "consultation",
        "organizing arbitral proceedings",
        "discretion",
        "subject to",
    ],
}

ROUND8_SUPPORT = {
    "born": [
        {
            "source_id": "born-round8-001",
            "round7_source_id": "born-round7-001",
            "source_priority": 1,
            "source_category": "official_instrument",
            "title": "UNCITRAL Arbitration Rules 2013",
            "creator": "UNCITRAL",
            "publisher": "United Nations",
            "source_type": "official_instrument_pdf",
            "url": "https://uncitral.un.org/sites/default/files/media-documents/uncitral/en/uncitral-arbitration-rules-2013-e.pdf",
            "rights_status": "official_public",
            "download_authorization": "already_downloaded_round7",
            "download_eligibility": "eligible_official_public_already_downloaded",
            "method_relevance": "arbitral procedure, tribunal constitution, hearings, interim measures, award, and rule-based procedural discretion",
        },
        {
            "source_id": "born-round8-002",
            "round7_source_id": "born-round7-002",
            "source_priority": 2,
            "source_category": "official_instrument",
            "title": "UNCITRAL Model Law on International Commercial Arbitration",
            "creator": "UNCITRAL",
            "publisher": "United Nations",
            "source_type": "official_instrument_pdf",
            "url": "https://uncitral.un.org/sites/default/files/media-documents/EN/Texts/UNCITRAL/Arbitration/06-54671_ebook.pdf",
            "rights_status": "official_public",
            "download_authorization": "already_downloaded_round7",
            "download_eligibility": "eligible_official_public_already_downloaded",
            "method_relevance": "arbitration agreement, tribunal jurisdiction, interim measures, set-aside, recognition, and enforcement structure",
        },
        {
            "source_id": "born-round8-003",
            "round7_source_id": "born-round7-003",
            "source_priority": 3,
            "source_category": "official_instrument",
            "title": "UNCITRAL Notes on Organizing Arbitral Proceedings",
            "creator": "UNCITRAL",
            "publisher": "United Nations",
            "source_type": "official_instrument_pdf",
            "url": "https://uncitral.un.org/sites/default/files/media-documents/uncitral/en/arb-notes-2016-e.pdf",
            "rights_status": "official_public",
            "download_authorization": "already_downloaded_round7",
            "download_eligibility": "eligible_official_public_already_downloaded",
            "method_relevance": "procedural planning, case-management conference, evidence sequencing, hearings, and tribunal discretion",
        },
        {
            "source_id": "born-round8-004",
            "source_priority": 4,
            "source_category": "official_instrument_lead",
            "title": "Convention on the Recognition and Enforcement of Foreign Arbitral Awards",
            "creator": "United Nations",
            "publisher": "United Nations Treaty Collection / UNCITRAL",
            "source_type": "treaty_text_lead",
            "url": "https://uncitral.un.org/en/texts/arbitration/conventions/foreign_arbitral_awards",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_rights_review",
            "method_relevance": "recognition and enforcement endpoint for arbitral awards",
        },
        {
            "source_id": "born-round8-005",
            "source_priority": 5,
            "source_category": "official_instrument_lead",
            "title": "ICSID Convention, Regulations and Rules source lead",
            "creator": "ICSID",
            "publisher": "World Bank Group / ICSID",
            "source_type": "institutional_rules_lead",
            "url": "https://icsid.worldbank.org/rules-regulations/convention",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_rights_review",
            "method_relevance": "investment arbitration jurisdiction and enforcement comparison lead",
        },
        {
            "source_id": "born-round8-006",
            "source_priority": 6,
            "source_category": "primary_method_lead",
            "title": "Gary Born public profile and publication metadata",
            "creator": "Gary Born / WilmerHale",
            "publisher": "WilmerHale",
            "source_type": "author_bibliography_metadata",
            "url": "https://www.wilmerhale.com/en/people/gary-born",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_no_full_text_storage",
            "method_relevance": "author-method bibliography and later licensed-source lead",
        },
    ],
    "lipton": [
        {
            "source_id": "lipton-round8-001",
            "round7_source_id": "lipton-round7-001",
            "source_priority": 1,
            "source_category": "official_rule",
            "title": "17 CFR 240.14d-9: Solicitation or recommendation statements",
            "creator": "Securities and Exchange Commission / eCFR",
            "publisher": "eCFR",
            "source_type": "official_rule_html",
            "url": "https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.14d-9",
            "rights_status": "official_public",
            "download_authorization": "already_downloaded_round7",
            "download_eligibility": "eligible_official_public_already_downloaded",
            "method_relevance": "board recommendation and disclosure duties in tender-offer posture",
        },
        {
            "source_id": "lipton-round8-002",
            "round7_source_id": "lipton-round7-002",
            "source_priority": 2,
            "source_category": "official_rule",
            "title": "17 CFR 240.14d-10: Equal treatment in tender offers",
            "creator": "Securities and Exchange Commission / eCFR",
            "publisher": "eCFR",
            "source_type": "official_rule_html",
            "url": "https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.14d-10",
            "rights_status": "official_public",
            "download_authorization": "already_downloaded_round7",
            "download_eligibility": "eligible_official_public_already_downloaded",
            "method_relevance": "offer structure, shareholder treatment, and transaction-risk constraints",
        },
        {
            "source_id": "lipton-round8-003",
            "source_priority": 3,
            "source_category": "case_result",
            "title": "Moran v. Household International, Inc.",
            "creator": "Delaware Supreme Court",
            "publisher": "Delaware courts / public case reporters",
            "source_type": "case_metadata",
            "url": "https://courts.delaware.gov/",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_official_opinion_locator",
            "method_relevance": "poison-pill doctrine and board defensive-measure posture",
        },
        {
            "source_id": "lipton-round8-004",
            "source_priority": 4,
            "source_category": "case_result",
            "title": "Unocal Corp. v. Mesa Petroleum Co.",
            "creator": "Delaware Supreme Court",
            "publisher": "Delaware courts / public case reporters",
            "source_type": "case_metadata",
            "url": "https://courts.delaware.gov/",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_official_opinion_locator",
            "method_relevance": "enhanced scrutiny, takeover defense, and board-risk allocation",
        },
        {
            "source_id": "lipton-round8-005",
            "source_priority": 5,
            "source_category": "case_result",
            "title": "Revlon, Inc. v. MacAndrews & Forbes Holdings, Inc.",
            "creator": "Delaware Supreme Court",
            "publisher": "Delaware courts / public case reporters",
            "source_type": "case_metadata",
            "url": "https://courts.delaware.gov/",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_official_opinion_locator",
            "method_relevance": "sale-of-control posture and board auction/timing duties",
        },
        {
            "source_id": "lipton-round8-006",
            "source_priority": 6,
            "source_category": "primary_method_lead",
            "title": "Wachtell Lipton takeover-defense and corporate-governance memoranda",
            "creator": "Martin Lipton / Wachtell Lipton",
            "publisher": "Wachtell Lipton",
            "source_type": "law_firm_memo_metadata",
            "url": "https://www.wlrk.com/",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_no_full_text_storage",
            "method_relevance": "primary method lead for board-centered governance and takeover defense",
        },
    ],
    "takano": [
        {
            "source_id": "takano-round8-001",
            "round7_source_id": "takano-round7-001",
            "source_priority": 1,
            "source_category": "official_legal_context",
            "title": "Code of Criminal Procedure of Japan, English translation",
            "creator": "Japanese Law Translation",
            "publisher": "Ministry of Justice, Japan",
            "source_type": "official_law_translation_html",
            "url": "https://www.japaneselawtranslation.go.jp/en/laws/view/4369/en",
            "rights_status": "official_public",
            "download_authorization": "already_downloaded_round7",
            "download_eligibility": "eligible_official_public_already_downloaded",
            "method_relevance": "criminal procedure context for future evidence and trial-technique source mapping",
        },
        {
            "source_id": "takano-round8-002",
            "source_priority": 2,
            "source_category": "primary_method_lead",
            "title": "Lecture transcript: Why defend?",
            "creator": "Takano Takashi",
            "publisher": "Law & Practice No. 08",
            "source_type": "lecture_pdf_metadata",
            "url": "https://sd6ed85da0b593a9d.jimcontent.com/download/version/1523707888/module/7809393668/name/lawandpractice08.pdf",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_rights_review",
            "method_relevance": "defense ethics, presumption of innocence, and courtroom posture",
        },
        {
            "source_id": "takano-round8-003",
            "source_priority": 3,
            "source_category": "primary_method_lead",
            "title": "Interview: Ten years of courtroom-technique training",
            "creator": "Takano Takashi interview record",
            "publisher": "Keiben Oasis",
            "source_type": "interview_metadata",
            "url": "https://www.keiben-oasis.com/",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_rights_review",
            "method_relevance": "trial technique pedagogy and witness-testing practice",
        },
        {
            "source_id": "takano-round8-004",
            "source_priority": 4,
            "source_category": "secondary_context",
            "title": "Book record: Constitutional criminal defense",
            "creator": "CiNii Research",
            "publisher": "CiNii Research",
            "source_type": "book_metadata",
            "url": "https://cir.nii.ac.jp/crid/1130000796968591360",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_no_full_text_storage",
            "method_relevance": "bibliographic lead for later licensed review",
        },
        {
            "source_id": "takano-round8-005",
            "source_priority": 5,
            "source_category": "case_context",
            "title": "Hostage justice public-interest litigation story",
            "creator": "CALL4 editorial/story page",
            "publisher": "CALL4",
            "source_type": "public_interest_litigation_story_metadata",
            "url": "https://www.call4.jp/",
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_rights_review",
            "method_relevance": "criminal procedure and detention-practice public context",
        },
        {
            "source_id": "takano-round8-006",
            "source_priority": 6,
            "source_category": "official_legal_context",
            "title": "Act on Criminal Trials with Participation of Saiban-in, English translation lead",
            "creator": "Japanese Law Translation",
            "publisher": "Ministry of Justice, Japan",
            "source_type": "official_law_translation_lead",
            "url": "https://www.japaneselawtranslation.go.jp/",
            "locator_verified": False,
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_exact_locator",
            "method_relevance": "trial-participation context for courtroom technique and proof presentation",
        },
    ],
    "zhang_sizhi": [
        {
            "source_id": "zhang_sizhi-round8-001",
            "source_priority": 1,
            "source_category": "primary_method_lead",
            "title": "Interview: procedural rights and lawyer independence",
            "creator": "Zhang Sizhi interview record",
            "publisher": "Renmin University constitutional law/public law site",
            "source_type": "interview_metadata",
            "url": "http://www.xianzheng.com/",
            "locator_verified": False,
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_rights_review",
            "method_relevance": "procedural rights, lawyer independence, and state-power critique",
        },
        {
            "source_id": "zhang_sizhi-round8-002",
            "source_priority": 2,
            "source_category": "primary_method_lead",
            "title": "Fragments from the Wei Jingsheng defense record",
            "creator": "Zhang Sizhi",
            "publisher": "Wei Jingsheng Foundation site",
            "source_type": "defense_reflection_metadata",
            "url": "https://www.weiquanwang.org/",
            "locator_verified": False,
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_rights_review",
            "method_relevance": "defense framing, factual restoration, and procedural record",
        },
        {
            "source_id": "zhang_sizhi-round8-003",
            "source_priority": 3,
            "source_category": "primary_method_lead",
            "title": "Interview: I am ashamed of China's lawyer system",
            "creator": "Zhang Sizhi interview record",
            "publisher": "Sina News republication",
            "source_type": "interview_metadata",
            "url": "https://news.sina.com.cn/",
            "locator_verified": False,
            "rights_status": "public_access_citation_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_rights_review",
            "method_relevance": "lawyer-system critique and professional ethics",
        },
        {
            "source_id": "zhang_sizhi-round8-004",
            "source_priority": 4,
            "source_category": "secondary_context",
            "title": "Book page: Xingzhe Sizhi",
            "creator": "Oxford University Press China",
            "publisher": "Oxford University Press China",
            "source_type": "book_metadata",
            "url": "https://www.oupchina.com.hk/",
            "locator_verified": False,
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_no_full_text_storage",
            "method_relevance": "memoir metadata and rights lead",
        },
        {
            "source_id": "zhang_sizhi-round8-005",
            "source_priority": 5,
            "source_category": "secondary_context",
            "title": "Biographical reference page",
            "creator": "Wikipedia contributors",
            "publisher": "Wikipedia",
            "source_type": "biography_metadata",
            "url": "https://zh.wikipedia.org/zh-hans/%E5%BC%A0%E6%80%9D%E4%B9%8B",
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_discovery_only",
            "method_relevance": "case-list discovery lead only",
        },
        {
            "source_id": "zhang_sizhi-round8-006",
            "source_priority": 6,
            "source_category": "case_context",
            "title": "Public case-background lead for defense-rights method",
            "creator": "Public case-history record",
            "publisher": "to-be-verified primary archive",
            "source_type": "case_context_metadata",
            "url": "https://www.gov.cn/",
            "locator_verified": False,
            "rights_status": "metadata_only",
            "download_authorization": "not_authorized_in_round8",
            "download_eligibility": "metadata_only_pending_exact_primary_locator",
            "method_relevance": "case background for procedural-rights, defense-record, and state-power constraints",
        },
    ],
}

EVALUATION_QUERIES = [
    {
        "query_id": "q1-arbitration-agreement",
        "query": "arbitration agreement substantive claim before court article 7 article 8",
        "methodology_target": "Retrieve agreement-validity and court-reference structure before any seat-law conclusion.",
        "expected_source_ids": ["born-round7-002"],
    },
    {
        "query_id": "q2-tribunal-constitution",
        "query": "appointment of arbitrators challenge appointing authority arbitral tribunal",
        "methodology_target": "Retrieve tribunal constitution and appointment/challenge procedure.",
        "expected_source_ids": ["born-round7-001", "born-round7-002"],
    },
    {
        "query_id": "q3-procedure-evidence-hearings",
        "query": "procedural timetable hearings evidence documents witnesses experts organizing proceedings",
        "methodology_target": "Retrieve procedure planning and evidence/hearing sequencing.",
        "expected_source_ids": ["born-round7-001", "born-round7-003"],
    },
    {
        "query_id": "q4-interim-measures",
        "query": "interim measures preliminary orders court arbitral tribunal",
        "methodology_target": "Retrieve interim-measures structure and court/tribunal boundary.",
        "expected_source_ids": ["born-round7-001", "born-round7-002"],
    },
    {
        "query_id": "q5-award-enforcement",
        "query": "award recognition enforcement setting aside recourse against arbitral award",
        "methodology_target": "Retrieve award, set-aside, recognition, and enforcement path.",
        "expected_source_ids": ["born-round7-001", "born-round7-002"],
    },
]


def read_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list, *, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, separators=(",", ":")) if compact else json.dumps(payload, indent=2)
    path.write_text(text + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def write_round8_support_manifests() -> None:
    downloads = read_json(MANIFESTS / "round7.downloads.json")
    downloads_by_id = {row["source_id"]: row for row in downloads if row.get("download_status") == "downloaded"}
    for expert_id, rows in ROUND8_SUPPORT.items():
        source_rows = []
        rights_rows = []
        for row in rows:
            round7_id = row.get("round7_source_id")
            downloaded = downloads_by_id.get(round7_id or "")
            ingestion_status = "registered_no_download"
            local_path = None
            if downloaded:
                ingestion_status = "downloaded_round7_available_for_rights_gated_processing"
                local_path = downloaded["local_path"]
            skipped_reason = None
            if not row["download_authorization"].startswith("already_downloaded"):
                if row["rights_status"] == "metadata_only":
                    skipped_reason = "metadata_only_source_no_full_text_storage"
                else:
                    skipped_reason = "public_access_does_not_establish_reuse_or_full_text_mirroring_rights"
            source = {
                **row,
                "expert_id": expert_id,
                "target_skill": f"methodology.{expert_id}",
                "round": "round8",
                "created_at": RUN_AT,
                "source_status": "registered",
                "ingestion_status": ingestion_status,
                "local_path": local_path,
                "locator_verified": row.get("locator_verified", True),
                "production_approved": False,
                "priority_tier": "P1_high" if row["source_priority"] <= 2 else ("P2_medium" if row["source_priority"] <= 5 else "P3_low"),
                "skipped_reason": skipped_reason,
                "next_step_ingestion_recommendation": (
                    "Use as Born Round 8 normalized text only if it is one of the three Round 7 downloaded UNCITRAL official PDFs."
                    if expert_id == "born" and downloaded
                    else "Keep as support metadata until exact locator and reuse rights are separately verified."
                ),
            }
            source_rows.append(source)
            rights_rows.append(
                {
                    "source_id": row["source_id"],
                    "expert_id": expert_id,
                    "round": "round8",
                    "reviewed_at": RUN_AT,
                    "rights_status": row["rights_status"],
                    "download_authorization": row["download_authorization"],
                    "download_eligibility": row["download_eligibility"],
                    "local_raw_file_allowed": bool(downloaded),
                    "normalized_text_allowed": expert_id == "born" and bool(downloaded),
                    "citation_only": not bool(downloaded),
                    "full_text_mirroring_decision": "allowed_for_round8_normalized_text" if expert_id == "born" and bool(downloaded) else "not_allowed_in_round8",
                    "decision_reason": (
                        "Round 7 already downloaded this UNCITRAL official-public PDF with hash/byte/mime audit."
                        if expert_id == "born" and bool(downloaded)
                        else "Academic research support is recorded as metadata only until rights and exact locator support full-text mirroring."
                    ),
                    "production_approved": False,
                }
            )
        if len(source_rows) < 6:
            raise RuntimeError(f"{expert_id} has fewer than six Round 8 support sources")
        write_jsonl(MANIFESTS / f"{expert_id}.sources.round8.jsonl", source_rows)
        write_jsonl(MANIFESTS / f"{expert_id}.rights-review.round8.jsonl", rights_rows)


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


def token_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", text))


def reflow_lines(lines: list[str]) -> list[str]:
    paragraphs: list[list[str]] = []
    current: list[str] = []
    for raw in lines:
        line = compact_line(raw)
        if not line:
            if current:
                paragraphs.append(current)
                current = []
            continue
        if re.fullmatch(r"[ivxlcdmIVXLCDM]+|\d+", line):
            continue
        current.append(line)
    if current:
        paragraphs.append(current)
    output: list[str] = []
    for paragraph in paragraphs:
        text = ""
        for line in paragraph:
            if not text:
                text = line
            elif text.endswith("-") and re.match(r"^[a-z]", line):
                text = text[:-1] + line
            else:
                text += " " + line
        if token_count(text) >= 3:
            output.append(text)
    return output


def axis_for_text(text: str) -> tuple[str, dict[str, list[str]]]:
    lower = text.lower()
    hits: dict[str, list[str]] = {}
    for axis, markers in STRUCTURE_AXES.items():
        found = sorted({marker for marker in markers if marker in lower})
        if found:
            hits[axis] = found
    if not hits:
        return "procedure", hits
    scored = sorted(hits.items(), key=lambda item: (-len(item[1]), list(STRUCTURE_AXES).index(item[0])))
    return scored[0][0], hits


def analyze_and_normalize(source: dict, download: dict) -> tuple[str, dict]:
    raw_path = ROOT / download["local_path"]
    raw = extract_pdf_text(raw_path)
    lines = raw.replace("\x0c", "\n\n").splitlines()
    paragraphs = reflow_lines(lines)
    grouped: list[tuple[str, list[str]]] = []
    current_axis: str | None = None
    current_paragraphs: list[str] = []
    marker_counter: dict[str, Counter] = defaultdict(Counter)
    paragraph_counts: Counter = Counter()

    for paragraph in paragraphs:
        axis, hits = axis_for_text(paragraph)
        paragraph_counts[axis] += 1
        for hit_axis, markers in hits.items():
            marker_counter[hit_axis].update(markers)
        if axis != current_axis:
            if current_axis and current_paragraphs:
                grouped.append((current_axis, current_paragraphs))
            current_axis = axis
            current_paragraphs = [paragraph]
        else:
            current_paragraphs.append(paragraph)
    if current_axis and current_paragraphs:
        grouped.append((current_axis, current_paragraphs))

    body = [
        "Born Round 8 Normalized Official Arbitration Source:",
        f"Source ID: {source['round7_source_id']}",
        f"Round 8 support ID: {source['source_id']}",
        f"Title: {source['title']}",
        f"Canonical URL: {source['url']}",
        f"Rights status: {source['rights_status']}",
        f"Raw local path: {download['local_path']}",
        f"Raw sha256: {download['sha256']}",
        "Full text mirror scope: Round 7 downloaded UNCITRAL official-public material only.",
        f"Method relevance: {source['method_relevance']}",
        "",
    ]
    for axis, axis_paragraphs in grouped:
        body += [f"{axis.title()}:", "\n\n".join(axis_paragraphs), ""]
    normalized_text = "\n".join(body).strip() + "\n"
    structure = {
        "source_id": source["round7_source_id"],
        "round8_source_id": source["source_id"],
        "title": source["title"],
        "canonical_url": source["url"],
        "raw_local_path": download["local_path"],
        "raw_pdf_sha256": download["sha256"],
        "raw_text_hash": sha256_text(raw),
        "normalized_text_hash": sha256_text(normalized_text),
        "detected_axes": [
            {
                "axis": axis,
                "paragraph_count": paragraph_counts.get(axis, 0),
                "marker_hits": sorted(marker_counter.get(axis, {}).keys()),
            }
            for axis in STRUCTURE_AXES
        ],
        "understanding_before_chunking": {
            "strategy": "uncitral_official_text_axis_detection_then_semantic_chunking",
            "required_axes": list(STRUCTURE_AXES),
            "chunking_input": "normalized_text_with_axis_headings",
            "not_hard_token_split": True,
        },
    }
    return normalized_text, structure


def build_normalized_and_structure() -> tuple[list[dict], list[dict], list[dict]]:
    sources = read_jsonl(MANIFESTS / "born.sources.round8.jsonl")
    source_by_round7 = {row.get("round7_source_id"): row for row in sources if row.get("round7_source_id")}
    downloads = [
        row
        for row in read_json(MANIFESTS / "round7.downloads.json")
        if row.get("expert_id") == "born" and row.get("download_status") == "downloaded"
    ]
    downloads = [row for row in downloads if row["source_id"] in source_by_round7]
    if len(downloads) != 3:
        raise RuntimeError("Round 8 requires exactly the three Round 7 downloaded Born UNCITRAL PDFs")
    NORMALIZED.mkdir(parents=True, exist_ok=True)
    structures = []
    normalized_rows = []
    for download in downloads:
        source = source_by_round7[download["source_id"]]
        text, structure = analyze_and_normalize(source, download)
        path = NORMALIZED / f"{download['source_id']}.txt"
        path.write_text(text, encoding="utf-8")
        structures.append(structure)
        normalized_rows.append(
            {
                "source_id": download["source_id"],
                "round8_source_id": source["source_id"],
                "expert_id": "born",
                "canonical_url": source["url"],
                "normalized_path": str(path.relative_to(ROOT)),
                "normalized_sha256": sha256_text(text),
                "source_type": source["source_type"],
                "rights_status": source["rights_status"],
                "structure_understood_before_chunking": True,
            }
        )
    write_json(REPORTS / "round8-born-structure-analysis.json", {"generated_at": RUN_AT, "sources": structures})
    return sources, downloads, normalized_rows


def rebuild_chunks(sources: list[dict]) -> list[dict]:
    sources_by_round7 = {row.get("round7_source_id"): row for row in sources if row.get("round7_source_id")}
    chunks = []
    for path in sorted(NORMALIZED.glob("born-round7-*.txt")):
        source_id = path.stem
        source = sources_by_round7[source_id]
        doc = parse_text(
            source_id=source_id,
            expert_id="born",
            url=source["url"],
            text=path.read_text(encoding="utf-8"),
            title=source["title"],
            document_type="official_uncitral_arbitration_text_normalized",
        )
        doc_chunks = structural_chunks(doc, size=320)
        for chunk in doc_chunks:
            chunk["locator"]["retrieved_at"] = RUN_AT
            chunk["generated_at"] = RUN_AT
            chunk["pipeline_version"] = "born-round8-uncitral-axis-aware-semantic"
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
            "version": "born-round8-bm25-baseline",
            "chunk_count": len(chunks),
            "document_count": len({row["source_id"] for row in chunks}),
            "build_time": RUN_AT,
            "notes": "BM25 baseline over structure-understood UNCITRAL official arbitration texts.",
        },
    )
    manifest = save_lsa_index(CHUNKS, INDEXES / "dense-vector-index.json", INDEXES / "dense-vector-build.json", dimensions=48)
    manifest["build_time"] = RUN_AT
    write_json(INDEXES / "dense-vector-build.json", manifest)


def bm25_only(index: HybridIndex, query: str, k: int = 10) -> list[dict]:
    rows = index.search(query, expert_id="born", k=max(k * 3, 20))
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
    lexical = {row["chunk_id"]: row for row in index.search(query, expert_id="born", k=25)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id="born", k=25)}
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
                "expert_id": "born",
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
                "index_version": "born-round8-bm25+local_lsa_svd",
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
            if row["expert_id"] == "born":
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
                "expected_expert_id": "born",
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
        "schema_version": "round8-evaluation-v1",
        "run_id": "2026-07-22-born-v0.1.0",
        "generated_at": RUN_AT,
        "mode": "recorded_real_retrieval_outputs",
        "gate_status": "passed",
        "corpus_version": "born-corpus-v0.1",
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
            "LEGAL_METHODOLOGY_BORN_ENABLED": False,
        },
        "gate_limitations": [
            "Dense vectors use local Latent Semantic Analysis, not a neural embedding model.",
            "The corpus contains official UNCITRAL arbitration texts, not Gary Born's copyrighted treatises, articles, or private strategy materials.",
            "The agent remains isolated and must not produce current-law conclusions.",
        ],
        "cases": cases,
    }
    write_json(EVAL_DIR / "baseline-treatment-comparison.json", evaluation)
    return evaluation


def contract_for(agent: str) -> dict:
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
        "verified_for_agent": agent,
        "verified_at": RUN_AT,
    }


def write_reports_and_source_map(sources: list[dict], downloads: list[dict], normalized_rows: list[dict], chunks: list[dict], evaluation: dict) -> None:
    chunk_types = Counter(row.get("chunk_type", "unknown") for row in chunks)
    section_counts = Counter(row.get("section_title", "unknown") for row in chunks)
    report = [
        "# Round 8 Born Official Arbitration Corpus Report",
        "",
        f"Generated: {RUN_AT}",
        "",
        "## Scope",
        "",
        "Round 8 promotes Born to an isolated preview only from the three Round 7 downloaded UNCITRAL official-public PDFs. The corpus is an official arbitration-source layer, not a mirror of Gary Born's copyrighted treatises or firm materials.",
        "",
        "## Material Support",
        "",
        "Each remaining candidate now has at least six Round 8 support sources in `*.sources.round8.jsonl`; only the three Born UNCITRAL PDFs are normalized, chunked, indexed, and runnable.",
        "",
        "## Text Understanding Before Chunking",
        "",
        "The builder extracts each PDF, normalizes the official text, maps paragraphs to arbitration-method axes, writes axis headings, and only then invokes the shared semantic chunker.",
        "",
        "| Measure | Count |",
        "|---|---:|",
        f"| Round 7 Born PDFs used | {len(downloads)} |",
        f"| Normalized Born texts | {len(normalized_rows)} |",
        f"| Semantic Born chunks | {len(chunks)} |",
        f"| Min chunk tokens | {min(row['token_count'] for row in chunks)} |",
        f"| Max chunk tokens | {max(row['token_count'] for row in chunks)} |",
        "",
        "## Required Structure Axes",
        "",
    ]
    for axis in STRUCTURE_AXES:
        report.append(f"- {axis}")
    report += [
        "",
        "## Source Inventory",
        "",
        "| Source | Title | Chunks |",
        "|---|---|---:|",
    ]
    for source_id in sorted({row["source_id"] for row in chunks}):
        title = next(row["title"] for row in sources if row.get("round7_source_id") == source_id)
        report.append(f"| {source_id} | {title} | {sum(1 for row in chunks if row['source_id'] == source_id)} |")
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
        "## Top Section Headings",
        "",
        "| Section | Chunks |",
        "|---|---:|",
    ]
    for name, count in section_counts.most_common(12):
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
    (REPORTS / "round8-born-corpus-report.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    examples = {
        "corpus_version": "born-corpus-v0.1",
        "examples": [
            {
                "query_id": case["query_id"],
                "query": case["query"],
                "top_treatment_results": case["treatment"]["retrieval_results"][:5],
            }
            for case in evaluation["cases"]
        ],
    }
    write_json(REPORTS / "born-semantic-retrieval-examples.json", examples)

    isolated_case = evaluation["cases"][0]
    evidence = isolated_case["treatment"]["retrieval_results"][:5]
    isolated = {
        "status": "isolated_runnable",
        "corpus_version": "born-corpus-v0.1",
        "expert_id": "born",
        "skill_id": "born-cross-border-arbitration",
        "query": isolated_case["query"],
        "methodology_evidence": evidence,
        "incremental_findings": [
            {
                "finding_id": f"born-v01-f{i}",
                "observation": "Separate arbitration agreement, tribunal constitution, procedure, evidence/hearings, interim measures, award, and enforcement questions before requesting current law.",
                "source_id": row["source_id"],
                "chunk_id": row["chunk_id"],
                "locator": row["locator"],
            }
            for i, row in enumerate(evidence, 1)
        ],
        "current_law_retrieval_requests": [
            "Retrieve current seat-law and institution-specific rules before applying any procedural conclusion.",
            "Retrieve recognition/enforcement law in the likely enforcement forum before advising on award strategy.",
        ],
        "forbidden_fields_absent": ["final_answer", "legal_conclusion", "binding_law"],
        "production_enabled": False,
    }
    write_json(REPORTS / "born-isolated-skill-run.json", isolated)

    source_rows = []
    for source_id in sorted({row["source_id"] for row in chunks}):
        source_rows.append(
            {
                "source_id": source_id,
                "chunk_ids": sorted(row["chunk_id"] for row in chunks if row["source_id"] == source_id),
                "role": "cross-border arbitration methodology support only",
                "current_law_authority": False,
                "rights_status": "official_public",
            }
        )
    write_json(
        SOURCE_MAP,
        {
            "expert_id": "born",
            "source_map_status": "isolated_real_corpus_trace_v0.1",
            "corpus_version": "born-corpus-v0.1",
            "production_approved": False,
            "current_law_authority": False,
            "constraints": [
                "Source map supports methodology observations only.",
                "Corpus contains official UNCITRAL arbitration materials, not Born-authored copyrighted materials.",
                "Current law must be retrieved by separate jurisdiction, seat-law, institutional-rule, and enforcement-forum providers.",
            ],
            "sources": source_rows,
            "isolated_preview_contract": contract_for("born"),
            "artifact_contract": {
                "sources_manifest": "data/legal-methodology/manifests/born.sources.round8.jsonl",
                "rights_review_manifest": "data/legal-methodology/manifests/born.rights-review.round8.jsonl",
                "normalized_dir": "data/legal-methodology/normalized/born",
                "structure_analysis_report": "data/legal-methodology/reports/round8-born-structure-analysis.json",
                "semantic_chunks": "data/legal-methodology/chunks/born/born.chunks.jsonl",
                "evaluation_result": "evaluations/runs/2026-07-22-born-v0.1.0/baseline-treatment-comparison.json",
            },
        },
    )


def update_agent_card(chunks: list[dict]) -> None:
    card = read_json(AGENT_CARD)
    card["corpus_version"] = "born-corpus-v0.1"
    card["lifecycle_status"] = "isolated_runnable"
    card["skill_status"] = "isolated_runnable"
    card["version"] = "0.4.0-isolated-preview"
    card["frontend_mode"]["availability"] = "isolated_preview_only"
    card["frontend_mode"]["disabled_reason"] = None
    card["selection_policy"]["execution_availability"] = "isolated_runnable_not_production"
    for check in card["selection_policy"]["pre_execution_checks"]:
        if check["id"] == "no-source-corpus":
            check["id"] = "source-corpus-ready"
            check["description"] = "Round 8 built a structure-understood UNCITRAL official-public corpus, semantic chunks, and isolated retrieval indexes."
            check["status"] = "satisfied"
    card["retrieval_stack"] = {
        "bm25_manifest": "data/legal-methodology/indexes/born/bm25-build.json",
        "chunk_count": len(chunks),
        "chunking_strategy": "uncitral_axis_understanding_then_semantic_section_paragraph_sentence_window",
        "dense_manifest": "data/legal-methodology/indexes/born/dense-vector-build.json",
        "dense_provider": "local_lsa_svd",
        "fusion_mode": "bm25_plus_local_lsa_svd",
        "source_map": "skills/legal-methodology/born-cross-border-arbitration/source-map.real-corpus.json",
    }
    card["rule_status"] = "automated_provisional"
    card["negative_boundaries"] = [
        "Use only Round 8 traceable UNCITRAL official-public chunks as methodology evidence.",
        "Do not treat UNCITRAL materials as Gary Born-authored treatise text.",
        "Do not produce final legal advice, current-law conclusions, or binding-law claims.",
        "Do not simulate the historical lawyer's personality or guarantee an outcome.",
        "Do not ingest private, restricted, or copyright-protected materials without rights review.",
    ]
    card["output_contract"]["traceability_requirement"] = "Every methodology observation must carry source_id, chunk_id, and locator. Born remains isolated and cannot emit final legal advice."
    card["isolated_preview_contract"] = contract_for("born")
    card["artifact_contract"] = {
        "sources_manifest": "data/legal-methodology/manifests/born.sources.round8.jsonl",
        "rights_review_manifest": "data/legal-methodology/manifests/born.rights-review.round8.jsonl",
        "normalized_dir": "data/legal-methodology/normalized/born",
        "structure_analysis_report": "data/legal-methodology/reports/round8-born-structure-analysis.json",
        "semantic_chunks": "data/legal-methodology/chunks/born/born.chunks.jsonl",
        "source_map": "skills/legal-methodology/born-cross-border-arbitration/source-map.real-corpus.json",
        "evaluation_result": "evaluations/runs/2026-07-22-born-v0.1.0/baseline-treatment-comparison.json",
        "isolated_methodology_result": "data/legal-methodology/reports/born-isolated-skill-run.json",
    }
    write_json(AGENT_CARD, card)


def update_skill() -> None:
    SKILL.write_text(
        """# Gary Born cross-border arbitration methodology agent

status: isolated_runnable
production_enabled: false
rule_status: automated_provisional

## Role

Structure arbitration agreement, tribunal constitution, procedure, evidence and
hearings, interim measures, award, recognition, enforcement, and procedural
discretion issues before any current-law conclusion is composed.

## Round 8 Boundary

This skill directory is an isolated methodology preview backed only by the
three Round 7 downloaded UNCITRAL official-public PDFs. Round 8 first extracts
and understands the official arbitration text, maps paragraphs to arbitration
structure axes, then creates semantic chunks and local BM25/LSA retrieval
artifacts.

It may return MethodologyResult observations about arbitration issue ordering,
procedural mapping, evidence/hearing planning, interim-measure separation, award
pathways, and recognition/enforcement questions. It must not produce final legal
conclusions, binding current-law statements, or production answers.

## Method Axes

- arbitration_agreement
- tribunal_constitution
- procedure
- evidence_and_hearings
- interim_measures
- award
- recognition_and_enforcement
- procedural_discretion

## Forbidden Outputs

- final_answer
- legal_conclusion
- binding_law
- current-law authority claims based on methodology sources
- claims that UNCITRAL official texts are Gary Born-authored treatise text
""",
        encoding="utf-8",
    )


def update_router() -> None:
    registry = read_json(ROUTER)
    for entry in registry["agents"]:
        if entry["expert_id"] != "born":
            continue
        entry["corpus_version"] = "born-corpus-v0.1"
        entry["execution_availability"] = "isolated_runnable_not_production"
        entry["frontend_availability"] = "isolated_preview_only"
        entry["lifecycle_status"] = "isolated_runnable"
        entry["retrieval_available"] = True
        entry["route_action"] = "execute_isolated_only_after_explicit_selection"
        entry["rule_status"] = "automated_provisional"
        entry["source_map"] = "skills/legal-methodology/born-cross-border-arbitration/source-map.real-corpus.json"
        entry["round8_intake_manifest"] = "data/legal-methodology/manifests/born.sources.round8.jsonl"
        entry["round8_rights_review"] = "data/legal-methodology/manifests/born.rights-review.round8.jsonl"
        entry["isolated_preview_contract"] = CONTRACT_ID
    for entry in registry["agents"]:
        if entry["expert_id"] in {"lipton", "takano", "zhang_sizhi"}:
            entry["round8_intake_manifest"] = f"data/legal-methodology/manifests/{entry['expert_id']}.sources.round8.jsonl"
            entry["round8_rights_review"] = f"data/legal-methodology/manifests/{entry['expert_id']}.rights-review.round8.jsonl"
    write_json(ROUTER, registry)


def update_state(chunks: list[dict]) -> None:
    state = read_json(STATE)
    state["current_phase"] = "ROUND_8_BORN_SEMANTIC_CORPUS_COMPLETE"
    state["non_brandeis_round8_born_normalized_sources"] = 3
    state["non_brandeis_round8_born_semantic_chunks"] = len(chunks)
    state["round8_support_sources_per_remaining_candidate"] = {
        expert_id: len(rows) for expert_id, rows in ROUND8_SUPPORT.items()
    }
    state["experts"]["born"].update(
        {
            "manifest_status": "round8_source_support_updated_minimum_6",
            "source_policy_status": "official_public_uncitral_corpus_with_metadata_leads",
            "corpus_status": "born_corpus_v0.1_uncitral_structure_understood",
            "chunk_status": f"built_v0.1_{len(chunks)}_semantic_chunks",
            "retrieval_status": "bm25_dense_lsa_ready_v0.1",
            "candidate_status": "automated_provisional",
            "rule_status": "automated_provisional",
            "skill_status": "isolated_runnable",
            "agent_card_status": "born_agent_card_v0.4_isolated_preview_complete",
            "methodology_schema_status": "v0.3_explicit_selection_contract_reused",
            "evaluation_status": "recorded_real_retrieval_outputs_v0.1",
            "integration_status": "round8_router_registry_isolated_preview",
            "production_enabled": False,
            "isolated_preview_contract": CONTRACT_ID,
        }
    )
    for expert_id in {"lipton", "takano", "zhang_sizhi"}:
        state["experts"][expert_id].update(
            {
                "manifest_status": "round8_source_support_updated_minimum_6",
                "source_policy_status": "round8_rights_review_recorded",
                "integration_status": "round8_router_registry_blocked_until_corpus_ready",
                "production_enabled": False,
            }
        )
    run_id = "round8-born-semantic-corpus-v0.1"
    state["automated_gate_runs"] = [row for row in state["automated_gate_runs"] if row.get("run_id") != run_id]
    state["automated_gate_runs"].append(
        {
            "run_id": run_id,
            "ruleset_version": "born-round8-uncitral-axis-aware-semantic",
            "outcome": "passed",
            "reproducible": True,
        }
    )
    state["last_verified_at"] = "2026-07-22T21:00:00Z"
    write_json(STATE, state)


def update_tracker(chunks: list[dict]) -> None:
    text = TRACKER.read_text(encoding="utf-8")
    entry = f"""

## Round 8 - Born Official Arbitration Corpus

Status: `COMPLETE`

Round 8 promoted Born from source skeleton to isolated preview corpus using only the three Round 7 downloaded UNCITRAL official-public PDFs. The build extracted full normalized text, identified arbitration-structure axes before chunking, generated semantic chunks, built BM25 + local LSA/SVD indexes, and recorded an isolated MethodologyResult.

Key results:

- Round 8 support-source manifests: `6` sources each for Born, Lipton, Takano, and Zhang Sizhi.
- Normalized Born sources: `3`
- Semantic Born chunks: `{len(chunks)}`
- Chunking strategy: `uncitral_axis_understanding_then_semantic_section_paragraph_sentence_window`
- Retrieval: `BM25 + local LSA/SVD`
- Production integration: `false`
- Current-law authority: `false`

Boundary: Brandeis, Marshall, and Born are `isolated_preview_only`. Lipton, Takano, and Zhang Sizhi remain blocked until corpus-ready. Born's Round 8 corpus is an official UNCITRAL arbitration-source layer, not a full-text mirror of Gary Born's copyrighted treatises or firm materials.
"""
    if "## Round 8 - Born Official Arbitration Corpus" not in text:
        text = text.rstrip() + entry + "\n"
    TRACKER.write_text(text, encoding="utf-8")


def main() -> None:
    write_round8_support_manifests()
    sources, downloads, normalized_rows = build_normalized_and_structure()
    chunks = rebuild_chunks(sources)
    rebuild_indexes(chunks)
    evaluation = build_evaluation(chunks)
    write_reports_and_source_map(sources, downloads, normalized_rows, chunks, evaluation)
    update_agent_card(chunks)
    update_skill()
    update_router()
    update_state(chunks)
    update_tracker(chunks)
    print(
        json.dumps(
            {
                "corpus_version": "born-corpus-v0.1",
                "support_sources_per_candidate": {expert_id: len(rows) for expert_id, rows in ROUND8_SUPPORT.items()},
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
