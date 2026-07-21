"""Build Round 5 source queues for the five non-Brandeis methodology agents.

This round intentionally separates source discovery from full-text ingestion.
Rows marked citation-only or metadata-only may help a human reviewer choose
future sources, but they are not eligible for downloader execution.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = ROOT / "data/legal-methodology/manifests"
REPORTS = ROOT / "data/legal-methodology/reports"
RUN_AT = "2026-07-21T21:10:00+00:00"

AGENTS = {
    "zhang_sizhi": {
        "display": "Zhang Sizhi rights-and-procedure",
        "sources": [
            {
                "source_id": "zhang_sizhi-round5-001",
                "source_category": "primary",
                "title": "Interview: China needs someone to stand up and speak",
                "creator": "Zhang Sizhi interview record",
                "publisher": "Renmin University constitutional law/public law site",
                "source_type": "interview",
                "url": "https://calaw.ruc.edu.cn/fzpl/msft/5caec7d8272842e6999b98dac13083f8.htm",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "procedural rights, lawyer independence, state-power critique",
            },
            {
                "source_id": "zhang_sizhi-round5-002",
                "source_category": "primary",
                "title": "Fragments from the Wei Jingsheng defense record",
                "creator": "Zhang Sizhi",
                "publisher": "Wei Jingsheng Foundation site",
                "source_type": "defense_reflection",
                "url": "https://www.weijingsheng.org/doc/cn/attorney%20zhang%27s%20essay.html",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "defense framing, factual restoration, procedural record",
            },
            {
                "source_id": "zhang_sizhi-round5-003",
                "source_category": "primary",
                "title": "Interview: I am ashamed of China's lawyer system",
                "creator": "Zhang Sizhi interview record",
                "publisher": "Sina News republication",
                "source_type": "interview",
                "url": "https://news.sina.cn/sa/2006-11-22/detail-ikftpnny3773636.d.html?vt=4",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "lawyer-system critique and professional ethics",
            },
            {
                "source_id": "zhang_sizhi-round5-004",
                "source_category": "secondary_context",
                "title": "Book page: Xingzhe Sizhi",
                "creator": "Oxford University Press China",
                "publisher": "Oxford University Press China",
                "source_type": "book_metadata",
                "url": "https://www.oupchina.com.hk/en/general-interest/humanities/archives/2014/09_sizhi",
                "rights_status": "metadata_only",
                "download_authorization": "not_authorized",
                "method_relevance": "memoir metadata and rights lead",
            },
            {
                "source_id": "zhang_sizhi-round5-005",
                "source_category": "secondary_context",
                "title": "Biographical reference page",
                "creator": "Wikipedia contributors",
                "publisher": "Wikipedia",
                "source_type": "biography",
                "url": "https://zh.wikipedia.org/zh-hans/%E5%BC%A0%E6%80%9D%E4%B9%8B",
                "rights_status": "metadata_only",
                "download_authorization": "not_authorized",
                "method_relevance": "case list discovery lead only",
            },
        ],
    },
    "takano": {
        "display": "Takano criminal evidence and trial technique",
        "sources": [
            {
                "source_id": "takano-round5-001",
                "source_category": "primary",
                "title": "Lecture transcript: Why defend?",
                "creator": "Takano Takashi",
                "publisher": "Law & Practice No. 08",
                "source_type": "lecture_pdf",
                "url": "https://sd6ed8aaa66162521.jimcontent.com/download/version/1571382502/module/8909883976/name/8_10.pdf",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "criminal-defense ethics, courtroom posture, presumption of innocence",
            },
            {
                "source_id": "takano-round5-002",
                "source_category": "primary",
                "title": "Interview: Ten years of courtroom-technique training",
                "creator": "Takano Takashi interview record",
                "publisher": "Keiben Oasis",
                "source_type": "interview",
                "url": "https://www.keiben-oasis.com/25871/2",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "trial technique pedagogy and witness-testing practice",
            },
            {
                "source_id": "takano-round5-003",
                "source_category": "case_result",
                "title": "Hostage justice litigation public story",
                "creator": "CALL4 editorial/story page",
                "publisher": "CALL4",
                "source_type": "public_interest_litigation_story",
                "url": "https://www.call4.jp/story/?p=2644",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "criminal procedure, detention practice, collective litigation context",
            },
            {
                "source_id": "takano-round5-004",
                "source_category": "secondary_context",
                "title": "Book record: Constitutional criminal defense",
                "creator": "CiNii Research",
                "publisher": "CiNii Research",
                "source_type": "book_metadata",
                "url": "https://cir.nii.ac.jp/crid/1130000796968591360",
                "rights_status": "metadata_only",
                "download_authorization": "not_authorized",
                "method_relevance": "bibliographic lead for later licensed review",
            },
            {
                "source_id": "takano-round5-005",
                "source_category": "secondary_context",
                "title": "Book review: Constitutional criminal defense",
                "creator": "Fukuoka Bar Association book column",
                "publisher": "Fukuoka Bar Association",
                "source_type": "book_review",
                "url": "https://www.fben.jp/bookcolumn/2024/10/03/7817/",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "secondary description of narrative and courtroom technique",
            },
        ],
    },
    "marshall": {
        "display": "Thurgood Marshall strategic litigation",
        "sources": [
            {
                "source_id": "marshall-round5-001",
                "source_category": "case_result",
                "title": "Missouri ex rel. Gaines v. Canada, 305 U.S. 337",
                "creator": "Supreme Court of the United States",
                "publisher": "Library of Congress",
                "source_type": "court_opinion_pdf",
                "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep305/usrep305337/usrep305337.pdf",
                "rights_status": "public_domain",
                "download_authorization": "approved_for_download",
                "method_relevance": "early test-case sequencing against separate-but-equal graduate education",
            },
            {
                "source_id": "marshall-round5-002",
                "source_category": "case_result",
                "title": "Sipuel v. Board of Regents, 332 U.S. 631",
                "creator": "Supreme Court of the United States",
                "publisher": "Library of Congress",
                "source_type": "court_opinion_pdf",
                "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep332/usrep332631/usrep332631.pdf",
                "rights_status": "public_domain",
                "download_authorization": "approved_for_download",
                "method_relevance": "graduate-school equal-protection sequence and remedy timing",
            },
            {
                "source_id": "marshall-round5-003",
                "source_category": "case_result",
                "title": "Sweatt v. Painter, 339 U.S. 629",
                "creator": "Supreme Court of the United States",
                "publisher": "Library of Congress",
                "source_type": "court_opinion_pdf",
                "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep339/usrep339629/usrep339629.pdf",
                "rights_status": "public_domain",
                "download_authorization": "approved_for_download",
                "method_relevance": "record building on intangible inequality",
            },
            {
                "source_id": "marshall-round5-004",
                "source_category": "case_result",
                "title": "McLaurin v. Oklahoma State Regents, 339 U.S. 637",
                "creator": "Supreme Court of the United States",
                "publisher": "Library of Congress",
                "source_type": "court_opinion_pdf",
                "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep339/usrep339637/usrep339637.pdf",
                "rights_status": "public_domain",
                "download_authorization": "approved_for_download",
                "method_relevance": "factual record on internal segregation and educational interaction",
            },
            {
                "source_id": "marshall-round5-005",
                "source_category": "case_result",
                "title": "Brown v. Board of Education, 347 U.S. 483",
                "creator": "Supreme Court of the United States",
                "publisher": "Library of Congress",
                "source_type": "court_opinion_pdf",
                "url": "https://tile.loc.gov/storage-services/service/ll/usrep/usrep347/usrep347483/usrep347483.pdf",
                "rights_status": "public_domain",
                "download_authorization": "approved_for_download",
                "method_relevance": "culminating strategic-litigation decision and social-fact record",
            },
        ],
    },
    "born": {
        "display": "Gary Born cross-border arbitration",
        "sources": [
            {
                "source_id": "born-round5-001",
                "source_category": "secondary_context",
                "title": "UNCITRAL Arbitration Rules 2013",
                "creator": "UNCITRAL",
                "publisher": "United Nations",
                "source_type": "official_instrument_pdf",
                "url": "https://uncitral.un.org/sites/default/files/media-documents/uncitral/en/uncitral-arbitration-rules-2013-e.pdf",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "procedural source map for arbitration-rule analysis",
            },
            {
                "source_id": "born-round5-002",
                "source_category": "secondary_context",
                "title": "UNCITRAL Model Law on International Commercial Arbitration",
                "creator": "UNCITRAL",
                "publisher": "United Nations",
                "source_type": "official_instrument_pdf",
                "url": "https://uncitral.un.org/sites/default/files/media-documents/EN/Texts/UNCITRAL/Arbitration/06-54671_ebook.pdf",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "seat-law and court-intervention framework",
            },
            {
                "source_id": "born-round5-003",
                "source_category": "secondary_context",
                "title": "UNCITRAL Notes on Organizing Arbitral Proceedings",
                "creator": "UNCITRAL",
                "publisher": "United Nations",
                "source_type": "official_instrument_pdf",
                "url": "https://uncitral.un.org/sites/default/files/media-documents/uncitral/en/arb-notes-2016-e.pdf",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "procedure planning and tribunal-management checklist",
            },
            {
                "source_id": "born-round5-004",
                "source_category": "secondary_context",
                "title": "New York Convention text and guide",
                "creator": "New York Convention Guide",
                "publisher": "NYCG 1958",
                "source_type": "treaty_guide",
                "url": "https://newyorkconvention1958.org/index.php?lvl=cmspage&menu=866&opac_view=-1&pageid=10",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "recognition and enforcement framework",
            },
            {
                "source_id": "born-round5-005",
                "source_category": "primary",
                "title": "Gary Born lectures on international arbitration",
                "creator": "Gary Born",
                "publisher": "WilmerHale",
                "source_type": "lecture_catalog",
                "url": "https://www.wilmerhale.com/en/insights/client-alerts/20180917-gary-borns-lectures-on-international-arbitration",
                "rights_status": "metadata_only",
                "download_authorization": "not_authorized",
                "method_relevance": "primary-method lead; lecture content requires license review",
            },
        ],
    },
    "lipton": {
        "display": "Martin Lipton corporate governance",
        "sources": [
            {
                "source_id": "lipton-round5-001",
                "source_category": "primary",
                "title": "SEC comment letter on shareholder access",
                "creator": "Martin Lipton and William Savitt",
                "publisher": "U.S. Securities and Exchange Commission",
                "source_type": "public_comment_pdf",
                "url": "https://www.sec.gov/comments/s7-16-07/s71607-190.pdf",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "board election contest and governance disruption argument",
            },
            {
                "source_id": "lipton-round5-002",
                "source_category": "primary",
                "title": "Lipton archive of memos and scholarly articles",
                "creator": "Martin Lipton archive",
                "publisher": "The Lipton Archive",
                "source_type": "archive_catalog",
                "url": "https://theliptonarchive.org/archive/",
                "rights_status": "metadata_only",
                "download_authorization": "not_authorized",
                "method_relevance": "catalog lead for rights-reviewed memo selection",
            },
            {
                "source_id": "lipton-round5-003",
                "source_category": "primary",
                "title": "Wachtell corporate-governance update materials",
                "creator": "Wachtell Lipton",
                "publisher": "Wachtell Lipton",
                "source_type": "memo_catalog",
                "url": "https://www.wlrk.com/section-13-d/",
                "rights_status": "metadata_only",
                "download_authorization": "not_authorized",
                "method_relevance": "current governance memo discovery lead",
            },
            {
                "source_id": "lipton-round5-004",
                "source_category": "case_result",
                "title": "Unocal Corp. v. Mesa Petroleum Co.",
                "creator": "Supreme Court of Delaware",
                "publisher": "Justia republication",
                "source_type": "court_opinion_page",
                "url": "https://law.justia.com/cases/delaware/supreme-court/1985/493-a-2d-946-9.html",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "takeover-defense standard and board-threat analysis",
            },
            {
                "source_id": "lipton-round5-005",
                "source_category": "secondary_context",
                "title": "Harvard corporate-governance forum: Thoughts for Boards",
                "creator": "Martin Lipton et al.",
                "publisher": "Harvard Law School Forum on Corporate Governance",
                "source_type": "forum_post",
                "url": "https://corpgov.law.harvard.edu/2026/02/03/thoughts-for-boards-key-issues-for-2026/",
                "rights_status": "public_access_citation_only",
                "download_authorization": "not_authorized",
                "method_relevance": "current governance issue map and board-centered framing",
            },
        ],
    },
}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def build_rows(expert_id: str, config: dict) -> list[dict]:
    rows = []
    for index, source in enumerate(config["sources"], start=1):
        rows.append(
            {
                **source,
                "created_at": RUN_AT,
                "expert_id": expert_id,
                "ingestion_status": "download_queue"
                if source["download_authorization"] == "approved_for_download"
                else "registered_no_download",
                "locator_verified": True,
                "round": "round5",
                "source_priority": index,
                "source_status": "registered",
                "target_skill": f"methodology.{expert_id}",
            }
        )
    return rows


def rights_review_rows(rows: list[dict]) -> list[dict]:
    review = []
    for row in rows:
        review.append(
            {
                "source_id": row["source_id"],
                "expert_id": row["expert_id"],
                "rights_status": row["rights_status"],
                "download_authorization": row["download_authorization"],
                "decision": "download_allowed"
                if row["download_authorization"] == "approved_for_download"
                else "metadata_or_citation_only",
                "decision_basis": "Official U.S. Reports public-domain court opinion"
                if row["download_authorization"] == "approved_for_download"
                else "Public access does not establish full-text reuse rights; register URL only pending human review.",
                "reviewed_at": RUN_AT,
                "reviewer": "automated_round5_precheck",
                "production_approved": False,
            }
        )
    return review


def build_report(all_rows: dict[str, list[dict]]) -> None:
    approved = sum(1 for rows in all_rows.values() for row in rows if row["download_authorization"] == "approved_for_download")
    total = sum(len(rows) for rows in all_rows.values())
    lines = [
        "# Round 5 Five-Agent Download Queue Report",
        "",
        f"Generated: {RUN_AT}",
        "",
        "Round 5 advances all five non-Brandeis methodology agents from skeleton-only sources to registered source queues.",
        "It does not make any non-Brandeis agent runnable. Full-text download is allowed only for entries explicitly marked `approved_for_download`.",
        "",
        "## Summary",
        "",
        f"- Agents covered: {len(all_rows)}",
        f"- Registered source candidates: {total}",
        f"- Approved full-text downloads: {approved}",
        "- Production integration: false",
        "- Router status: still blocked until semantic chunking, indexing, and isolated evaluation pass",
        "",
        "## Agent Status",
        "",
        "| Expert | Registered | Approved downloads | Policy note |",
        "|---|---:|---:|---|",
    ]
    for expert_id, rows in all_rows.items():
        allowed = sum(1 for row in rows if row["download_authorization"] == "approved_for_download")
        note = "official public-domain court opinions" if allowed else "metadata/citation only pending rights review"
        lines.append(f"| {expert_id} | {len(rows)} | {allowed} | {note} |")
    lines += [
        "",
        "## Boundary",
        "",
        "Zhang Sizhi, Takano, Born, and Lipton include important public URLs, but their primary method materials are not treated as full-text reusable in this automated pass.",
        "Marshall has five official U.S. Reports PDFs approved for download because they are court opinions from the Library of Congress.",
    ]
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "round5-five-agent-download-queue-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    all_rows: dict[str, list[dict]] = {}
    all_reviews: list[dict] = []
    for expert_id, config in AGENTS.items():
        rows = build_rows(expert_id, config)
        all_rows[expert_id] = rows
        write_jsonl(MANIFESTS / f"{expert_id}.sources.round5.jsonl", rows)
        reviews = rights_review_rows(rows)
        all_reviews.extend(reviews)
        write_jsonl(MANIFESTS / f"{expert_id}.rights-review.round5.jsonl", reviews)

    build_report(all_rows)
    print(json.dumps({"agents": len(all_rows), "sources": sum(len(rows) for rows in all_rows.values()), "status": "round5_download_queue_built"}))


if __name__ == "__main__":
    main()
