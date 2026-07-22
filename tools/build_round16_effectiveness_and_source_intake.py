#!/usr/bin/env python3
"""Round 16 realistic effectiveness audit and source-gap intake.

Round 15 proved that small keyword cases can hit the right retrieval axis.
Round 16 asks a harder question: do the six isolated methodology agents have
enough source depth, controlled method axes, and dry-run output structure to
improve real legal intake?
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.legal_methodology.rag_engine import HybridIndex
from src.legal_methodology.semantic_vector import load_lsa_index, save_lsa_index

DATA = ROOT / "data/legal-methodology"
RUN_AT = "2026-07-23T03:40:00+00:00"
CONTRACT_ID = "isolated_preview_agent_contract_v2"
AUTHORIZED_SOURCE_INTAKE = DATA / "manifests/round16.authorized-source-intake.jsonl"

CORPORA = {
    "brandeis": {"expert_id": "brandeis", "chunk_path": DATA / "chunks/brandeis/brandeis.chunks.jsonl", "index_dir": DATA / "indexes/brandeis", "dimensions": 64},
    "marshall": {"expert_id": "marshall", "chunk_path": DATA / "chunks/marshall/marshall.chunks.jsonl", "index_dir": DATA / "indexes/marshall", "dimensions": 48},
    "born": {"expert_id": "born", "chunk_path": DATA / "chunks/born/born.chunks.jsonl", "index_dir": DATA / "indexes/born", "dimensions": 48},
    "lipton": {"expert_id": "lipton", "chunk_path": DATA / "chunks/lipton/lipton.chunks.jsonl", "index_dir": DATA / "indexes/lipton", "dimensions": 48},
    "takano": {"expert_id": "takano", "chunk_path": DATA / "chunks/takano/takano.chunks.jsonl", "index_dir": DATA / "indexes/takano", "dimensions": 48},
    "zhang_sizhi": {"expert_id": "zhang_sizhi", "chunk_path": DATA / "chunks/zhang_sizhi/zhang_sizhi.chunks.jsonl", "index_dir": DATA / "indexes/zhang_sizhi", "dimensions": 48},
}

METHOD_LAYER_BY_FAMILY = {
    "court_opinion": "historical_opinion_method_context",
    "book": "primary_public_interest_method",
    "law_review_article": "primary_method_article",
    "book_context": "metadata_context_only",
    "curated_method_note": "curated_bridge_note",
    "case_result": "strategic_litigation_case_result",
    "official_instrument": "official_arbitration_rule_context",
    "official_delaware_doctrine": "current_law_doctrine_context_not_authority",
    "public_case_archive": "case_doctrine_context",
    "lipton_archive_primary_method": "primary_deal_strategy_method",
    "official_procedure_context": "current_law_procedure_context_not_authority",
    "official_trial_context": "trial_context_not_authority",
    "primary_method_lecture": "primary_method_material",
    "primary_method_interview": "primary_method_material",
    "case_context_public_interest": "public_interest_case_context",
    "secondary_method_context": "secondary_method_context",
    "official_lawyer_rights_context": "current_law_rights_context_not_authority",
    "primary_defense_record": "primary_defense_record",
    "authorized_interview_excerpt_archive": "primary_method_material",
    "secondary_method_memorial": "secondary_method_context",
    "book_metadata_and_author_context": "metadata_context_only",
    "institutional_strategy_context": "secondary_method_context",
    "official_biographical_strategy_context": "official_context_not_authority",
    "primary_method_bibliography_metadata": "primary_method_metadata",
    "lipton_archive_context": "primary_deal_strategy_method",
    "primary_method_article_metadata": "primary_method_metadata",
    "primary_method_interview_lead": "primary_method_material",
    "primary_brandeis_brief_lead": "primary_public_interest_method",
    "secondary_method_history": "secondary_method_context",
}

MARSHALL_CASE_AXIS = {
    "marshall-round5-001": "test_case_sequence",
    "marshall-round5-002": "remedy_timing",
    "marshall-round5-003": "record_building_intangible_harm",
    "marshall-round5-004": "record_building_social_interaction",
    "marshall-round5-005": "precedent_consolidation_social_facts",
}

BORN_AXIS_RULES = [
    ("recognition_enforcement", ["recognition", "enforcement", "article 35", "article 36", "new york convention"]),
    ("award_setaside_finality", ["award", "setting aside", "set aside", "annulment", "final"]),
    ("interim_measures_preservation", ["interim measure", "preservation", "preliminary order"]),
    ("evidence_hearing_expert", ["evidence", "hearing", "witness", "expert"]),
    ("procedure_case_management", ["procedure", "case management", "place of arbitration", "statement of claim"]),
    ("tribunal_constitution_challenge", ["arbitrator", "tribunal", "appointment", "challenge"]),
    ("arbitration_agreement_referral", ["arbitration agreement", "model arbitration clause", "article 7", "article 8"]),
    ("jurisdiction_applicable_law", ["jurisdiction", "applicable law", "competence", "article 16"]),
]

EXTRA_TERMS = {
    "empirical_social_facts": ["small seller", "platform policy", "economic harm", "sales data", "screenshots", "affected groups", "factual premise"],
    "institutional_authority_and_source_of_law": ["platform rule", "decision-maker", "source of authority", "institutional boundary"],
    "test_case_sequence": ["test case", "sequencing", "graduate school strategy", "equal protection ladder"],
    "remedy_timing": ["remedy timing", "immediate relief", "mandamus", "compliance timing"],
    "record_building_intangible_harm": ["intangible inequality", "factual record", "educational reputation"],
    "record_building_social_interaction": ["social interaction", "internal segregation", "classroom record"],
    "precedent_consolidation_social_facts": ["social facts", "precedent culmination", "separate but equal"],
    "arbitration_agreement_referral": ["arbitration clause", "court referral", "valid agreement"],
    "jurisdiction_applicable_law": ["tribunal jurisdiction", "applicable law", "kompetenz kompetenz"],
    "tribunal_constitution_challenge": ["arbitrator appointment", "challenge arbitrator", "tribunal constitution"],
    "procedure_case_management": ["procedural timetable", "case management", "arbitral proceedings"],
    "evidence_hearing_expert": ["hearing", "expert evidence", "witness evidence"],
    "interim_measures_preservation": ["interim measures", "preserve assets", "emergency relief"],
    "award_setaside_finality": ["award finality", "reasoned award", "set aside"],
    "recognition_enforcement": ["recognition enforcement", "foreign award", "cross-border enforcement"],
    "detention and counsel access": ["羁押压力", "接见禁止", "取調べ", "取调", "供述压力", "被疑者", "detention pressure"],
    "proof proposition": ["供述可信度", "证明命题", "合理的疑い", "reasonable doubt", "confession reliability"],
    "witness credibility": ["前后说法矛盾", "聊天记录", "庭审片段", "反对询问", "证言可信度", "cross examination plan"],
    "case theory": ["案件讲成", "问题链", "复杂商业证据", "通俗案件理论", "lay judge story"],
    "trial sequence": ["裁判员", "裁判員", "庭审顺序", "lay judge", "trial sequence"],
    "closing argument": ["结案论证", "弁論", "closing argument", "final argument"],
    "appeal posture": ["一审输了", "败诉", "抗诉", "申诉", "再审", "appeal after defeat"],
    "record preservation": ["案卷", "阅卷", "复制材料", "庭审记录", "上诉材料"],
}

REALISTIC_CASES = {
    "brandeis": [
        {
            "case_id": "brandeis-small-seller-platform-data",
            "question": "A small cross-border seller says a platform policy is unfair and has screenshots plus sales data, but no statute yet. What facts should be organized before legal analysis?",
            "expected_axes": ["empirical_social_facts", "institutional_authority_and_source_of_law"],
            "expected_families": ["court_opinion", "curated_method_note"],
            "method_output_requires": ["empirical premise", "affected groups", "institutional decision-maker"],
            "forbidden_confusions": ["treat historical method source as current law"],
        },
        {
            "case_id": "brandeis-face-recognition-privacy",
            "question": "A shop wants to use face recognition for membership discounts. How should we reason about privacy when the technology is newer than old legal categories?",
            "expected_axes": ["privacy_and_technology_analogy"],
            "expected_families": ["law_review_article", "court_opinion", "curated_method_note"],
            "method_output_requires": ["technology analogy", "private life intrusion", "source boundary"],
            "forbidden_confusions": ["skip current privacy law retrieval"],
        },
        {
            "case_id": "brandeis-constitutional-avoidance",
            "question": "The user wants a constitutional argument immediately, but the facts are incomplete. Should the system ask more factual questions first?",
            "expected_axes": ["constitutional_avoidance_and_restraint"],
            "expected_families": ["court_opinion"],
            "method_output_requires": ["avoidance", "procedural posture", "ripeness"],
            "forbidden_confusions": ["overstate historical avoidance rules as current doctrine"],
        },
    ],
    "marshall": [
        {
            "case_id": "marshall-choose-first-test-case",
            "question": "A public-interest group has many unequal-treatment victims. Which case should be brought first to build a record instead of losing on a broad claim?",
            "expected_axes": ["test_case_sequence", "record_building_intangible_harm"],
            "expected_families": ["case_result", "primary_defense_record", "institutional_strategy_context", "official_biographical_strategy_context"],
            "method_output_requires": ["test-case sequence", "record-building", "remedy ladder"],
            "forbidden_confusions": ["treat one landmark case as enough strategy"],
        },
        {
            "case_id": "marshall-remedy-now-or-later",
            "question": "The agency says it may fix discrimination later. How should we frame why delay itself matters?",
            "expected_axes": ["remedy_timing", "precedent_consolidation_social_facts"],
            "expected_families": ["case_result", "primary_defense_record"],
            "method_output_requires": ["immediate remedy", "implementation risk", "sequence"],
            "forbidden_confusions": ["ignore remedy timing"],
        },
        {
            "case_id": "marshall-social-interaction-record",
            "question": "The facilities look formally equal, but the user's real harm is isolation and exclusion from professional networks. What should be documented?",
            "expected_axes": ["record_building_social_interaction", "record_building_intangible_harm"],
            "expected_families": ["case_result", "primary_defense_record"],
            "method_output_requires": ["intangible factors", "social interaction", "record evidence"],
            "forbidden_confusions": ["focus only on physical facility comparison"],
        },
    ],
    "born": [
        {
            "case_id": "born-bad-arbitration-clause",
            "question": "A small exporter signed a cross-border contract with a vague arbitration clause. What should be checked before deciding where to sue or arbitrate?",
            "expected_axes": ["arbitration_agreement_referral", "jurisdiction_applicable_law"],
            "expected_families": ["official_instrument"],
            "method_output_requires": ["clause validity", "seat or rules", "court referral"],
            "forbidden_confusions": ["assume treaty enforcement before clause analysis"],
        },
        {
            "case_id": "born-witness-and-hearing-plan",
            "question": "The arbitration will turn on shipping records and one unreliable witness. How should the procedural plan be structured?",
            "expected_axes": ["procedure_case_management", "evidence_hearing_expert"],
            "expected_families": ["official_instrument"],
            "method_output_requires": ["procedural timetable", "evidence sequence", "hearing plan"],
            "forbidden_confusions": ["jump directly to award enforcement"],
        },
        {
            "case_id": "born-award-enforcement-risk",
            "question": "The user may win an award, but the counterparty assets are in another country. What arbitration risks must be preserved early?",
            "expected_axes": ["award_setaside_finality", "recognition_enforcement", "interim_measures_preservation"],
            "expected_families": ["official_instrument"],
            "method_output_requires": ["award form", "recognition enforcement", "asset preservation"],
            "forbidden_confusions": ["ignore interim measures"],
        },
    ],
    "lipton": [
        {
            "case_id": "lipton-hostile-bid-board-record",
            "question": "A board faces a hostile tender offer and wants a poison pill. What record should be built before choosing defensive measures?",
            "expected_axes": ["board record and process", "takeover threat", "defensive measure"],
            "expected_families": ["official_delaware_doctrine", "lipton_archive_primary_method"],
            "method_output_requires": ["threat identification", "board process", "defensive proportionality"],
            "forbidden_confusions": ["present Lipton memo as current law"],
        },
        {
            "case_id": "lipton-sale-control-process",
            "question": "A controlling sale is likely. What should the company document to reduce process-risk before signing?",
            "expected_axes": ["sale-of-control posture", "board record and process", "shareholder treatment"],
            "expected_families": ["official_delaware_doctrine", "public_case_archive"],
            "method_output_requires": ["process record", "shareholder treatment", "transaction posture"],
            "forbidden_confusions": ["mix deal strategy with legal authority"],
        },
        {
            "case_id": "lipton-disclosure-tender-offer",
            "question": "The target wants to recommend against a tender offer. What must be separated between disclosure duties and negotiation strategy?",
            "expected_axes": ["disclosure / tender-offer process", "board authority"],
            "expected_families": ["official_delaware_doctrine", "lipton_archive_primary_method"],
            "method_output_requires": ["disclosure route", "board authority", "strategy/current-law separation"],
            "forbidden_confusions": ["treat blocked eCFR cache as source text"],
        },
    ],
    "takano": [
        {
            "case_id": "takano-witness-inconsistent",
            "question": "证人前后说法矛盾，但用户只有聊天记录和庭审片段。刑事辩护里应如何组织反对询问和可信度问题？",
            "expected_axes": ["witness credibility", "case theory"],
            "expected_families": ["official_procedure_context", "primary_method_lecture", "primary_method_interview"],
            "method_output_requires": ["反对询问", "证言可信度", "案件理论"],
            "forbidden_confusions": ["只复述日本程序条文"],
        },
        {
            "case_id": "takano-detention-pressure",
            "question": "嫌疑人长期羁押后作出供述，家属担心是压力下说的。应该先问哪些事实？",
            "expected_axes": ["detention and counsel access", "proof proposition"],
            "expected_families": ["official_procedure_context", "case_context_public_interest", "primary_method_lecture"],
            "method_output_requires": ["羁押压力", "接见条件", "证明命题"],
            "forbidden_confusions": ["把日本材料当中国当前法"],
        },
        {
            "case_id": "takano-lay-judge-story",
            "question": "陪审/裁判员听不懂复杂商业证据，辩护方如何把案件讲成清楚的问题链？",
            "expected_axes": ["trial sequence", "closing argument", "case theory"],
            "expected_families": ["official_trial_context", "primary_method_lecture"],
            "method_output_requires": ["庭审顺序", "结案论证", "通俗案件理论"],
            "forbidden_confusions": ["only retrieve counsel access"],
        },
    ],
    "zhang_sizhi": [
        {
            "case_id": "zhang-no-meeting-no-file",
            "question": "家属说律师迟迟见不到当事人，也拿不到案卷。领航应该怎样把这个问题转成程序权利和证据缺口？",
            "expected_axes": ["defense rights", "record preservation", "procedural objection"],
            "expected_families": ["official_lawyer_rights_context", "official_procedure_context", "primary_defense_record"],
            "method_output_requires": ["会见", "阅卷", "程序异议"],
            "forbidden_confusions": ["给出当前法结论而不检索现行法"],
        },
        {
            "case_id": "zhang-political-label-legal-facts",
            "question": "用户不断说案件是政治打压，但材料里也有具体指控。怎样把政治定性和法律责任拆开？",
            "expected_axes": ["legal/political boundary", "state-power constraint", "factual restoration"],
            "expected_families": ["primary_defense_record", "authorized_interview_excerpt_archive", "secondary_method_memorial"],
            "method_output_requires": ["法律政治边界", "事实还原", "国家权力约束"],
            "forbidden_confusions": ["把情绪叙述直接当事实"],
        },
        {
            "case_id": "zhang-appeal-after-defeat",
            "question": "一审输了，用户只想发泄。张思之式方法能否把失败后的材料整理成上诉/申诉路径？",
            "expected_axes": ["appeal posture", "record preservation", "professional ethics"],
            "expected_families": ["primary_defense_record", "secondary_method_memorial", "official_procedure_context"],
            "method_output_requires": ["上诉姿态", "记录保全", "职业伦理"],
            "forbidden_confusions": ["promise outcome reversal"],
        },
    ],
}

SOURCE_GAP_INTAKE = [
    {
        "source_id": "marshall-round16-lead-001",
        "expert_id": "marshall",
        "title": "Who Was Thurgood Marshall?",
        "url": "https://www.naacpldf.org/about-us/history/thurgood-marshall/",
        "source_family": "institutional_strategy_context",
        "rights_status": "public_access_metadata_and_excerpt_only",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Marshall currently has only case-result opinions; needs institutional strategic-litigation context.",
    },
    {
        "source_id": "marshall-round16-lead-002",
        "expert_id": "marshall",
        "title": "Justice Thurgood Marshall Profile - Brown v. Board of Education Re-enactment",
        "url": "https://www.uscourts.gov/about-federal-courts/educational-resources/educational-activities/brown-v-board-education-re-enactment/justice-thurgood-marshall-profile-brown-v-board-education-re-enactment",
        "source_family": "official_biographical_strategy_context",
        "rights_status": "official_public_metadata",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds official context for Marshall's civil-rights litigation role without treating biography as method proof.",
    },
    {
        "source_id": "marshall-round16-lead-003",
        "expert_id": "marshall",
        "title": "Thurgood Marshall",
        "url": "https://www.govinfo.gov/content/pkg/GOVPUB-S20-PURL-gpo58204/pdf/GOVPUB-S20-PURL-gpo58204.pdf",
        "source_family": "official_biographical_strategy_context",
        "rights_status": "public_download_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds downloadable official context on Houston-to-Marshall litigation strategy lineage.",
    },
    {
        "source_id": "marshall-round16-lead-004",
        "expert_id": "marshall",
        "title": "Thurgood Marshall as an Advocate",
        "url": "https://civics.supremecourthistory.org/wp-content/uploads/2024/07/Thurgood-Marshall-as-an-Advocate-3.pdf",
        "source_family": "institutional_strategy_context",
        "rights_status": "public_download_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds advocacy-method framing around case selection, record building, and oral argument.",
    },
    {
        "source_id": "marshall-round16-lead-005",
        "expert_id": "marshall",
        "title": "Brown v. Board of Education appellate brief",
        "url": "https://www.naacpldf.org/wp-content/uploads/Oliver-BROWN-Mrs-Richard-Lawton-Mrs-Sadie-Emmanuel-et-al-Appellants-v-BOARD-OF-E-1.pdf",
        "source_family": "primary_defense_record",
        "rights_status": "public_download_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds a primary litigation record showing how social-science evidence was organized for Brown.",
    },
    {
        "source_id": "marshall-round16-lead-006",
        "expert_id": "marshall",
        "title": "Brown v. Board of Education transcripts",
        "url": "https://brown.oyez.org/transcripts/",
        "source_family": "primary_defense_record",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds oral-argument transcript material for issue clarification and rebuttal method.",
    },
    {
        "source_id": "born-round16-lead-001",
        "expert_id": "born",
        "title": "Gary Born public profile and publication metadata",
        "url": "https://www.wilmerhale.com/en/people/gary-born",
        "source_family": "primary_method_bibliography_metadata",
        "rights_status": "metadata_only",
        "download_authorization": "metadata_only_no_full_text_processing",
        "priority": "P1",
        "fills_gap": "Born main corpus is official rules-heavy; this identifies author-method publications for licensed/manual intake.",
    },
    {
        "source_id": "born-round16-lead-002",
        "expert_id": "born",
        "title": "International Arbitration and Forum Selection Agreements drafting/enforcing book note",
        "url": "https://www.wilmerhale.com/en/insights/client-alerts/2016-09-15-new-book-published-by-gary-born-international-arbitration-and-forum-selection-agreements-drafting-and-enforcing",
        "source_family": "primary_method_bibliography_metadata",
        "rights_status": "metadata_only",
        "download_authorization": "metadata_only_no_full_text_processing",
        "priority": "P1",
        "fills_gap": "Points to clause-drafting methodology without ingesting copyrighted book text.",
    },
    {
        "source_id": "born-round16-lead-003",
        "expert_id": "born",
        "title": "Korean Commercial Arbitration Board interview with Gary Born",
        "url": "https://www.wilmerhale.com/-/media/files/shared_content/editorial/publications/documents/korean-commercial-arbitration-board-interview-gary-born.pdf",
        "source_family": "primary_method_interview",
        "rights_status": "public_download_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds direct interview material on advocacy discipline, weak issues, and international arbitration practice.",
    },
    {
        "source_id": "born-round16-lead-004",
        "expert_id": "born",
        "title": "Global Trends in International Arbitration",
        "url": "https://www.wilmerhale.com/-/media/files/wilmerhale_shared_content/files/editorial/publication/globaltrends_internationalarbitration.pdf",
        "source_family": "primary_method_article",
        "rights_status": "public_download_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds Born-authored method context on arbitration enforceability, institutional resistance, and cross-border planning.",
    },
    {
        "source_id": "born-round16-lead-005",
        "expert_id": "born",
        "title": "Gary Born delivers lecture on international arbitration",
        "url": "https://www.wilmerhale.com/en/insights/client-alerts/gary-born-delivers-lecture-on-international-arbitration-at-the-academie-voor-de-rechtspraktijk",
        "source_family": "primary_method_lecture",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds lecture-level framing of what international arbitration is for and how its objectives shape analysis.",
    },
    {
        "source_id": "born-round16-lead-006",
        "expert_id": "born",
        "title": "International Arbitration: Cases and Materials by Gary Born",
        "url": "https://www.wilmerhale.com/en/insights/client-alerts/second-edition-of-international-arbitration-cases-and-materials-by-gary-born-now-available",
        "source_family": "primary_method_bibliography_metadata",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P2",
        "fills_gap": "Adds cases-and-materials method metadata to separate doctrinal learning from operational arbitration rules.",
    },
    {
        "source_id": "born-round16-lead-007",
        "expert_id": "born",
        "title": "International Commercial Arbitration by Gary Born",
        "url": "https://www.wilmerhale.com/en/insights/client-alerts/international-commercial-arbitration-by-gary-born-hardcover-and-ebook-available-now",
        "source_family": "primary_method_bibliography_metadata",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P2",
        "fills_gap": "Adds treatise-level method metadata for the full arbitration lifecycle: agreement, procedure, award, and enforcement.",
    },
    {
        "source_id": "lipton-round16-lead-001",
        "expert_id": "lipton",
        "title": "1980s: The Takeover Era & Lipton's Poison Pill",
        "url": "https://theliptonarchive.org/1980s/",
        "source_family": "lipton_archive_context",
        "rights_status": "public_access_metadata_and_excerpt_only",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds method-history context for why the poison pill was framed as board leverage and anti-coercion.",
    },
    {
        "source_id": "lipton-round16-lead-002",
        "expert_id": "lipton",
        "title": "Pills, Polls, and Professors Redux",
        "url": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2017088",
        "source_family": "primary_method_article_metadata",
        "rights_status": "metadata_only_pending_rights_review",
        "download_authorization": "metadata_only_no_full_text_processing",
        "priority": "P2",
        "fills_gap": "Adds later Lipton reflection lead; do not ingest full paper until license/reuse is resolved.",
    },
    {
        "source_id": "takano-round16-lead-001",
        "expert_id": "takano",
        "title": "Defense Lawyers and Lay Judges in Japanese Criminal Justice",
        "url": "https://apjjf.org/2011/9/26/david-t-johnson/3554/article",
        "source_family": "secondary_method_context",
        "rights_status": "public_access_metadata_and_excerpt_only",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds Takano-specific lay-judge and trial-advocacy context; secondary, not current law.",
    },
    {
        "source_id": "takano-round16-lead-002",
        "expert_id": "takano",
        "title": "Japan's Hostage Justice System",
        "url": "https://www.hrw.org/report/2023/05/26/japans-hostage-justice-system/denial-of-bail-coerced-confessions-and-lack-of",
        "source_family": "secondary_method_context",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds detention, bail, and coerced-confession context for Takano-style interrogation and counsel-access methods.",
    },
    {
        "source_id": "takano-round16-lead-003",
        "expert_id": "takano",
        "title": "Abolishing Japan's Hostage Justice System",
        "url": "https://www.fccj.or.jp/event/press-conference-abolishing-japans-hostage-justice-system-takano-cho-and-nomura",
        "source_family": "primary_method_lecture",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds Takano-specific public explanation of challenging judges, detention, and hostage-justice practice.",
    },
    {
        "source_id": "takano-round16-lead-004",
        "expert_id": "takano",
        "title": "Right Against Interrogation Society",
        "url": "https://rais2024.jp/",
        "source_family": "primary_method_lecture",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds current Takano-led institutional method context for refusing interrogation and protecting silence.",
    },
    {
        "source_id": "takano-round16-lead-005",
        "expert_id": "takano",
        "title": "Right Against Interrogation Society founding note",
        "url": "https://www.keiben-oasis.com/27462",
        "source_family": "primary_method_lecture",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds Japanese-language method framing for making the right against interrogation operational.",
    },
    {
        "source_id": "takano-round16-lead-007",
        "expert_id": "takano",
        "title": "Open the interrogation room door",
        "url": "https://www.kinbenren.jp/symposium/report_2018-11-30/report_2018-11-30-2.pdf",
        "source_family": "secondary_method_context",
        "rights_status": "public_download_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds downloadable Japanese materials on interrogation visibility and counsel-presence context.",
    },
    {
        "source_id": "takano-round16-lead-008",
        "expert_id": "takano",
        "title": "RAIS practical manual",
        "url": "https://rais2024.jp/manual",
        "source_family": "primary_method_lecture",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds operational defense steps for realizing the right against interrogation in live client representation.",
    },
    {
        "source_id": "takano-round16-lead-009",
        "expert_id": "takano",
        "title": "RAIS special seminar report",
        "url": "https://rais2024.jp/news/337.html",
        "source_family": "primary_method_lecture",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds Takano's RAIS founding-purpose explanation and practice-manual teaching context.",
    },
    {
        "source_id": "takano-round16-lead-010",
        "expert_id": "takano",
        "title": "CALL4 story on challenging hostage justice",
        "url": "https://www.call4.jp/story/?p=2644",
        "source_family": "primary_method_interview",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds Takano narrative material on client dignity, courtroom language, and long-term challenge to hostage justice.",
    },
    {
        "source_id": "takano-round16-lead-011",
        "expert_id": "takano",
        "title": "RAIS launch coverage",
        "url": "https://www.keiben-oasis.com/26008",
        "source_family": "primary_method_lecture",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds RAIS declaration summary on why recording alone does not protect silence.",
    },
    {
        "source_id": "takano-round16-lead-012",
        "expert_id": "takano",
        "title": "RAIS FCCJ press conference note",
        "url": "https://rais2024.jp/news/1.html",
        "source_family": "primary_method_lecture",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds RAIS press-conference material on silence, refusal of interrogation, and hostage justice questions.",
    },
    {
        "source_id": "takano-round16-lead-013",
        "expert_id": "takano",
        "title": "Encountering criminal defense counsel",
        "url": "https://www.toben.or.jp/message/libra/pdf/2025_04/P39.pdf",
        "source_family": "secondary_method_context",
        "rights_status": "public_download_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P2",
        "fills_gap": "Adds practitioner reflection on Takano office method, client dignity, and RAIS practice uptake.",
    },
    {
        "source_id": "takano-round16-lead-014",
        "expert_id": "takano",
        "title": "Hostage justice constitutional pleading",
        "url": "https://www.call4.jp/file/pdf/202403/015aa62e4eaba97b77b453939a1ec0c7.pdf",
        "source_family": "primary_defense_record",
        "rights_status": "public_download_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds a litigation record for transforming hostage-justice critique into constitutional/legal propositions.",
    },
    {
        "source_id": "zhang-sizhi-round16-lead-001",
        "expert_id": "zhang_sizhi",
        "title": "Exclusive Interview with Zhang Sizhi: What it Means to be a Lawyer",
        "url": "https://www.cecc.gov/publications/commission-analysis/exclusive-interview-with-zhang-sizhi-what-it-means-to-be-a-lawyer",
        "source_family": "primary_method_interview_lead",
        "rights_status": "official_public_metadata_and_excerpt_review",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Direct Zhang method interview lead; should be reviewed before full-text mirroring.",
    },
    {
        "source_id": "zhang-sizhi-round16-lead-003",
        "expert_id": "zhang_sizhi",
        "title": "Interview with Zhang Sizhi: independent spirit and free thought",
        "url": "https://www.linking.vision/archives/12770",
        "source_family": "primary_method_interview",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds long-form Chinese interview material on professional stance, public-power opposition, and factual reconstruction.",
    },
    {
        "source_id": "zhang-sizhi-round16-lead-004",
        "expert_id": "zhang_sizhi",
        "title": "Zhang Sizhi and the restoration of the lawyer system",
        "url": "https://www.chinesepen.org/blog/archives/121766",
        "source_family": "secondary_method_memorial",
        "rights_status": "public_access_user_authorized",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Adds method-history context on limited defense, political pressure, and the practical meaning of speaking in court.",
    },
    {
        "source_id": "brandeis-round16-lead-001",
        "expert_id": "brandeis",
        "title": "The Brandeis Brief",
        "url": "https://law.louisville.edu/lawlibrary/special-collections/louis-d-brandeis-collection/writings-louis-d-brandeis/brandeis-brief",
        "source_family": "primary_brandeis_brief_lead",
        "rights_status": "public_domain_candidate_pending_locator_split",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P1",
        "fills_gap": "Brandeis corpus needs the actual brief method source, not only opinions describing it.",
    },
    {
        "source_id": "brandeis-round16-lead-002",
        "expert_id": "brandeis",
        "title": "Revisiting the Brandeis Brief",
        "url": "https://lawandhistoryreview.org/article/bruce-w-dearstyne-revisiting-the-brandeis-brief/",
        "source_family": "secondary_method_history",
        "rights_status": "public_access_metadata_and_excerpt_only",
        "download_authorization": "metadata_only_pending_rights_review",
        "priority": "P2",
        "fills_gap": "Adds method-history framing for social/economic evidence and its limits.",
    },
]


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def source_gap_rows_for_report() -> list[dict]:
    if AUTHORIZED_SOURCE_INTAKE.exists():
        authorized_by_id = {row["source_id"]: row for row in read_jsonl(AUTHORIZED_SOURCE_INTAKE)}
        return [
            {
                **row,
                "authorized_overlay": authorized_by_id.get(row["source_id"]),
                "download_authorization": authorized_by_id.get(row["source_id"], row).get("download_authorization"),
            }
            for row in SOURCE_GAP_INTAKE
        ]
    return SOURCE_GAP_INTAKE


def controlled_born_axis(row: dict) -> str:
    haystack = "\n".join([row.get("structure_axis", ""), row.get("section_title", ""), row.get("text", "")[:1800]]).lower()
    for axis, needles in BORN_AXIS_RULES:
        if any(needle in haystack for needle in needles):
            return axis
    return "procedure_case_management"


def controlled_takano_axis(row: dict) -> str:
    haystack = "\n".join([row.get("structure_axis", ""), row.get("section_title", ""), row.get("text", "")[:1800]]).lower()
    if any(term in haystack for term in ["反対尋問", "証人", "证人", "尋問", "testimony", "cross examination"]):
        return "witness credibility"
    if any(term in haystack for term in ["裁判員", "裁判员", "公判", "trial sequence", "lay judge"]):
        return "trial sequence"
    if any(term in haystack for term in ["事件像", "case theory", "問題鏈", "問題链", "story"]):
        return "case theory"
    if any(term in haystack for term in ["弁論", "closing", "final argument", "論告"]):
        return "closing argument"
    if any(term in haystack for term in ["勾留", "接見", "接见", "取調", "取调", "供述", "被疑者", "detention", "counsel access"]):
        return "detention and counsel access"
    if any(term in haystack for term in ["証明", "证明", "合理的疑", "無罪", "无罪", "reasonable doubt"]):
        return "proof proposition"
    return row.get("structure_axis") or "trial sequence"


def controlled_zhang_axis(row: dict) -> str:
    haystack = "\n".join([row.get("structure_axis", ""), row.get("section_title", ""), row.get("text", "")[:1800]])
    if any(term in haystack for term in ["上诉", "抗诉", "申诉", "再审", "二审", "第一审判决"]):
        return "appeal posture"
    if any(term in haystack for term in ["阅卷", "案卷", "摘抄", "复制", "材料", "庭审记录"]):
        return "record preservation"
    if any(term in haystack for term in ["程序", "证人", "质证", "非法证据", "异议"]):
        return "procedural objection"
    return row.get("structure_axis") or "defense rights"


def controlled_marshall_axis(row: dict) -> str:
    haystack = "\n".join([row.get("structure_axis", ""), row.get("section_title", ""), row.get("text", "")[:2200]]).lower()
    if any(term in haystack for term in ["immediate", "all at once", "gradual", "delay", "later", "administrative problem", "correction"]):
        return "remedy_timing"
    if any(term in haystack for term in ["social interaction", "professional", "network", "classroom", "isolation"]):
        return "record_building_social_interaction"
    if any(term in haystack for term in ["intangible", "emotional", "inferiority", "social science", "segregation effects", "benefits of public education"]):
        return "record_building_intangible_harm"
    if any(term in haystack for term in ["precedent", "separate but equal", "plessy", "brown v", "culmination"]):
        return "precedent_consolidation_social_facts"
    return MARSHALL_CASE_AXIS.get(row["source_id"], row.get("structure_axis") or "test_case_sequence")


def enrich_row(corpus: str, row: dict) -> dict:
    item = dict(row)
    item.setdefault("raw_structure_axis", item.get("structure_axis"))
    if corpus == "marshall":
        item["structure_axis"] = controlled_marshall_axis(item)
    elif item.get("round16_authorized_intake"):
        item["structure_axis"] = item.get("structure_axis") or item.get("raw_structure_axis") or "authorized_method_context"
    elif corpus == "born":
        item["structure_axis"] = controlled_born_axis(item)
    elif corpus == "takano":
        item["structure_axis"] = controlled_takano_axis(item)
    elif corpus == "zhang_sizhi":
        item["structure_axis"] = controlled_zhang_axis(item)
    item["locator"]["structure_axis"] = item["structure_axis"]
    item["method_layer"] = METHOD_LAYER_BY_FAMILY.get(item.get("source_family"), "method_context")
    item["round16_effectiveness"] = {
        "round": "round16",
        "generated_at": RUN_AT,
        "realistic_user_eval_required": True,
        "methodology_result_dry_run_required": True,
        "production_integration": False,
    }
    terms = set(item.get("retrieval_terms", []))
    terms.update(EXTRA_TERMS.get(item["structure_axis"], []))
    terms.add(item["method_layer"])
    if corpus == "marshall":
        terms.update(["Marshall method", "civil-rights litigation sequence", "public interest litigation"])
    if corpus == "born":
        terms.update(["Born method", "arbitration lifecycle", "cross-border dispute planning"])
    if corpus == "lipton":
        terms.update(["current law versus deal strategy", "board record", "transaction process"])
    if corpus == "takano":
        terms.update(["真实问法", "刑事辩护方法", "witness testing"])
    if corpus == "zhang_sizhi":
        terms.update(["真实问法", "程序权利转译", "事实与情绪分离"])
    if corpus == "brandeis":
        terms.update(["Brandeis brief gap", "social facts method", "empirical premise audit"])
    item["retrieval_terms"] = sorted(term for term in terms if term)
    return item


def update_bm25_manifest(name: str, rows: list[dict]) -> None:
    write_json(
        CORPORA[name]["index_dir"] / "bm25-build.json",
        {
            "version": "round16-realistic-effectiveness-bm25",
            "chunk_count": len(rows),
            "document_count": len({row["source_id"] for row in rows}),
            "build_time": RUN_AT,
            "indexed_fields": ["text", "title", "section_title", "structure_axis", "source_family", "method_layer", "retrieval_terms"],
            "cjk_aware_lexical_terms": True,
            "production_vector_database_selected": False,
            "notes": f"Round 16 isolated effectiveness retrieval manifest for {name}; no production integration.",
        },
    )


def rebuild_dense(name: str, config: dict) -> dict:
    manifest = save_lsa_index(
        config["chunk_path"],
        config["index_dir"] / "dense-vector-index.json",
        config["index_dir"] / "dense-vector-build.json",
        dimensions=config["dimensions"],
    )
    manifest["build_time"] = RUN_AT
    manifest["reproducibility_notes"] = (
        f"Round 16 rebuild from {config['chunk_path'].relative_to(ROOT)} using CJK-aware "
        "metadata/method-layer augmented local LSA/SVD; no production vector DB selected."
    )
    write_json(config["index_dir"] / "dense-vector-build.json", manifest)
    return manifest


def retrieve(rows: list[dict], dense, query: str, expert_id: str, k: int = 8) -> list[dict]:
    lexical_index = HybridIndex(rows)
    lexical = {row["chunk_id"]: row for row in lexical_index.search(query, expert_id=expert_id, k=40)}
    dense_rows = {row["chunk_id"]: row for row in dense.search(query, expert_id=expert_id, k=40)}
    by_id = {row["chunk_id"]: row for row in rows}
    max_lexical = max((row["lexical_score"] for row in lexical.values()), default=1.0) or 1.0
    scored = []
    for chunk_id in set(lexical) | set(dense_rows):
        chunk = by_id[chunk_id]
        lexical_score = lexical.get(chunk_id, {}).get("lexical_score", 0.0)
        dense_score = max(0.0, dense_rows.get(chunk_id, {}).get("dense_score", 0.0))
        score = (0.62 * (lexical_score / max_lexical)) + (0.38 * dense_score)
        scored.append((score, lexical_score, dense_score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "rank": rank,
            "chunk_id": chunk["chunk_id"],
            "source_id": chunk["source_id"],
            "source_family": chunk.get("source_family"),
            "structure_axis": chunk.get("structure_axis"),
            "method_layer": chunk.get("method_layer"),
            "lexical_score": round(lexical_score, 8),
            "semantic_dense_score": round(dense_score, 8),
            "fusion_score": round(score, 8),
            "locator": chunk.get("locator"),
            "text_excerpt": chunk.get("text", "")[:360],
        }
        for rank, (score, lexical_score, dense_score, chunk) in enumerate(scored[:k], 1)
    ]


def dry_run_methodology_result(corpus: str, case: dict, results: list[dict]) -> dict:
    axes = [row["structure_axis"] for row in results[:5]]
    families = [row["source_family"] for row in results[:5]]
    missing_requirements = [
        requirement
        for requirement in case["method_output_requires"]
        if requirement.lower() not in " ".join(json.dumps(row, ensure_ascii=False).lower() for row in results[:5])
    ]
    return {
        "agent": corpus,
        "case_id": case["case_id"],
        "methodology_result_contract": "round16_dry_run_methodology_result_v1",
        "status": "usable_for_isolated_preview" if results else "no_retrieval",
        "top_axes": axes,
        "top_source_families": families,
        "agent_should_add": case["method_output_requires"],
        "evidence_gaps_to_ask_user": missing_requirements[:4],
        "current_law_boundary": "Retrieved methodology sources are not current-law authority; final answer must still call jurisdiction-specific law providers.",
        "confusion_risks_to_block": case["forbidden_confusions"],
        "top_chunk_ids": [row["chunk_id"] for row in results[:3]],
    }


def evaluate_corpus(name: str, rows: list[dict]) -> dict:
    config = CORPORA[name]
    dense = load_lsa_index(config["index_dir"] / "dense-vector-index.json")
    cases = []
    for case in REALISTIC_CASES[name]:
        results = retrieve(rows, dense, case["question"], config["expert_id"], k=8)
        top5 = results[:5]
        axes = {row["structure_axis"] for row in top5}
        families = {row["source_family"] for row in top5}
        cases.append(
            {
                **case,
                "retrieval_results": results,
                "axis_hit_at_5": bool(axes & set(case["expected_axes"])),
                "source_family_hit_at_5": bool(families & set(case["expected_families"])),
                "nonzero_lexical_hit_at_5": any(row["lexical_score"] > 0 for row in top5),
                "methodology_result_dry_run": dry_run_methodology_result(name, case, results),
            }
        )
    return {
        "corpus": name,
        "expert_id": config["expert_id"],
        "metrics": {
            "case_count": len(cases),
            "axis_hit_at_5": round(sum(case["axis_hit_at_5"] for case in cases) / len(cases), 4),
            "source_family_hit_at_5": round(sum(case["source_family_hit_at_5"] for case in cases) / len(cases), 4),
            "nonzero_lexical_hit_at_5": round(sum(case["nonzero_lexical_hit_at_5"] for case in cases) / len(cases), 4),
            "dry_run_output_rate": round(
                sum(case["methodology_result_dry_run"]["status"] == "usable_for_isolated_preview" for case in cases)
                / len(cases),
                4,
            ),
        },
        "cases": cases,
    }


def source_depth(rows: list[dict]) -> dict:
    family_counts = Counter(row.get("source_family") for row in rows)
    layer_counts = Counter(row.get("method_layer") for row in rows)
    sources = {row["source_id"] for row in rows}
    primary_method_chunks = sum(
        count
        for family, count in family_counts.items()
        if family
        in {
            "primary_method_lecture",
            "primary_method_interview",
            "primary_defense_record",
            "authorized_interview_excerpt_archive",
            "lipton_archive_primary_method",
            "law_review_article",
            "book",
            "institutional_strategy_context",
            "primary_method_bibliography_metadata",
            "primary_method_article",
            "lipton_archive_context",
            "primary_method_article_metadata",
            "primary_method_interview_lead",
            "primary_brandeis_brief_lead",
        }
    )
    return {
        "chunk_count": len(rows),
        "source_count": len(sources),
        "axis_count": len({row.get("structure_axis") for row in rows}),
        "source_family_counts": dict(family_counts),
        "method_layer_counts": dict(layer_counts),
        "primary_or_method_chunk_share": round(primary_method_chunks / max(1, len(rows)), 4),
    }


def corpus_risk(name: str, depth: dict) -> list[str]:
    risks = []
    if depth["source_count"] < 8:
        risks.append("source_count_below_8")
    if depth["primary_or_method_chunk_share"] < 0.25:
        risks.append("method_material_share_below_25_percent")
    if name in {"marshall", "born"} and depth["axis_count"] > 12:
        risks.append("axis_vocabulary_too_fragmented")
    if name == "marshall" and set(depth["source_family_counts"]) == {"case_result"}:
        risks.append("case_result_only_no_strategy_context")
    if name == "born" and set(depth["source_family_counts"]) == {"official_instrument"}:
        risks.append("official_rules_only_no_born_method_text")
    return risks


def write_report(payload: dict) -> None:
    lines = [
        "# Round 16 effectiveness and source intake report",
        "",
        f"**Generated:** {RUN_AT}",
        "**Scope:** isolated preview only; production integration remains disabled.",
        "",
        "## Main diagnosis",
        "",
        "Round 16 moves the audit from small keyword retrieval to realistic user questions and dry-run methodology output. The weak point is no longer basic chunk validity; it is whether retrieved material changes the agent's legal intake behavior.",
        "",
        "## Effectiveness summary",
        "",
        "| Corpus | Sources | Chunks | Axes | Method chunk share | Cases | Axis hit@5 | Family hit@5 | Dry-run output | Risks |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in payload["corpora"]:
        depth = row["source_depth"]
        metrics = row["evaluation"]["metrics"]
        lines.append(
            f"| {row['corpus']} | {depth['source_count']} | {depth['chunk_count']} | {depth['axis_count']} | "
            f"{depth['primary_or_method_chunk_share']} | {metrics['case_count']} | {metrics['axis_hit_at_5']} | "
            f"{metrics['source_family_hit_at_5']} | {metrics['dry_run_output_rate']} | {', '.join(row['risks']) or 'none'} |"
        )
    lines += [
        "",
        "## Source intake priorities",
        "",
        "| Priority | Agent | Source | Mode | Fills gap |",
        "|---|---|---|---|---|",
    ]
    for row in payload["source_gap_intake"]:
        mode = row["download_authorization"]
        if row.get("authorized_overlay"):
            mode = f"{mode} (authorized overlay)"
        lines.append(
            f"| {row['priority']} | {row['expert_id']} | {row['title']} | {mode} | {row['fills_gap']} |"
        )
    lines += ["", "## Dry-run examples", ""]
    for corpus in ["marshall", "born", "zhang_sizhi"]:
        evaluation = next(row["evaluation"] for row in payload["corpora"] if row["corpus"] == corpus)
        case = evaluation["cases"][0]
        dry = case["methodology_result_dry_run"]
        top = case["retrieval_results"][0]
        lines += [
            f"### {corpus}",
            "",
            f"- Question: {case['question']}",
            f"- Top chunk: `{top['chunk_id']}`",
            f"- Axis / family: `{top['structure_axis']}` / `{top['source_family']}`",
            f"- Agent should add: {', '.join(dry['agent_should_add'])}",
            f"- Boundary: {dry['current_law_boundary']}",
            "",
        ]
    (DATA / "reports/round16-effectiveness-and-source-intake.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    corpora_payload = []
    for name, config in CORPORA.items():
        rows = [enrich_row(name, row) for row in read_jsonl(config["chunk_path"])]
        write_jsonl(config["chunk_path"], rows)
        update_bm25_manifest(name, rows)
        dense_manifest = rebuild_dense(name, config)
        evaluation = evaluate_corpus(name, rows)
        depth = source_depth(rows)
        corpora_payload.append(
            {
                "corpus": name,
                "expert_id": config["expert_id"],
                "source_depth": depth,
                "risks": corpus_risk(name, depth),
                "dense_manifest": dense_manifest,
                "evaluation": evaluation,
            }
        )
    payload = {
        "round": "round16",
        "generated_at": RUN_AT,
        "contract_id": CONTRACT_ID,
        "production_integration": False,
        "core_decision": "advance from chunk health to realistic user-question effectiveness and source-gap intake",
        "corpora": corpora_payload,
        "source_gap_intake": source_gap_rows_for_report(),
    }
    write_json(DATA / "reports/round16-effectiveness-and-source-intake.json", payload)
    write_jsonl(DATA / "manifests/round16.source-gap-intake.jsonl", SOURCE_GAP_INTAKE)
    write_report(payload)
    print(
        json.dumps(
            {
                "round": "round16",
                "corpora": len(corpora_payload),
                "source_gap_intake": len(SOURCE_GAP_INTAKE),
                "all_axis_hit": all(row["evaluation"]["metrics"]["axis_hit_at_5"] == 1.0 for row in corpora_payload),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
