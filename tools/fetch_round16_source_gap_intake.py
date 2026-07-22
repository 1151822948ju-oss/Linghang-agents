#!/usr/bin/env python3
"""Fetch Round 16 source-gap intake rows only when full-text download is authorized."""
from __future__ import annotations

import hashlib
import json
import mimetypes
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/legal-methodology"
MANIFEST = DATA / "manifests/round16.source-gap-intake.jsonl"
RAW = DATA / "raw"
REPORT_JSON = DATA / "reports/round16-source-gap-fetch-audit.json"
REPORT_MD = DATA / "reports/round16-source-gap-fetch-audit.md"
USER_AGENT = "LinghangLegalMethodologyRound16/0.1"


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def extension_for(url: str, content_type: str | None) -> str:
    lower = url.lower()
    if lower.endswith(".pdf"):
        return ".pdf"
    if lower.endswith(".html") or "text/html" in (content_type or "").lower():
        return ".html"
    if content_type:
        guessed = mimetypes.guess_extension(content_type.split(";")[0].strip())
        if guessed:
            return guessed
    return ".bin"


def valid_payload(ext: str, payload: bytes, content_type: str | None) -> bool:
    if ext == ".pdf":
        return payload.startswith(b"%PDF")
    if ext == ".html":
        return b"<html" in payload[:1000].lower() or b"<!doctype html" in payload[:1000].lower()
    return bool(payload and content_type)


def fetch(row: dict) -> dict:
    if row.get("download_authorization") != "approved_for_download":
        return {
            "source_id": row["source_id"],
            "expert_id": row["expert_id"],
            "download_status": "skipped_rights_review_required",
            "download_authorization": row.get("download_authorization"),
            "rights_status": row.get("rights_status"),
            "url": row["url"],
        }
    started = datetime.now(timezone.utc).isoformat()
    request = urllib.request.Request(row["url"], headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = response.read()
            content_type = response.headers.get("content-type")
            ext = extension_for(row["url"], content_type)
            if not valid_payload(ext, payload, content_type):
                return {
                    "source_id": row["source_id"],
                    "expert_id": row["expert_id"],
                    "download_status": "failed_invalid_payload",
                    "retrieved_at": started,
                    "content_type": content_type,
                    "url": row["url"],
                }
            output = RAW / row["expert_id"] / f"{row['source_id']}{ext}"
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(payload)
            return {
                "source_id": row["source_id"],
                "expert_id": row["expert_id"],
                "download_status": "downloaded",
                "retrieved_at": started,
                "byte_size": len(payload),
                "content_type": content_type,
                "local_path": str(output.relative_to(ROOT)),
                "sha256": sha256_bytes(payload),
                "url": row["url"],
            }
    except (TimeoutError, urllib.error.URLError, urllib.error.HTTPError) as exc:
        return {
            "source_id": row["source_id"],
            "expert_id": row["expert_id"],
            "download_status": "failed_network_or_http",
            "retrieved_at": started,
            "error": str(exc),
            "url": row["url"],
        }


def write_report(payload: dict) -> None:
    rows = payload["rows"]
    lines = [
        "# Round 16 source-gap fetch audit",
        "",
        f"**Generated:** {payload['generated_at']}",
        "",
        f"- Downloaded: {sum(row['download_status'] == 'downloaded' for row in rows)}",
        f"- Skipped for rights review: {sum(row['download_status'] == 'skipped_rights_review_required' for row in rows)}",
        f"- Failed: {sum(row['download_status'].startswith('failed') for row in rows)}",
        "",
        "| Agent | Source | Status | Reason / URL |",
        "|---|---|---|---|",
    ]
    for row in rows:
        reason = row.get("error") or row.get("download_authorization") or row["url"]
        lines.append(f"| {row['expert_id']} | {row['source_id']} | {row['download_status']} | {reason} |")
    REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    rows = [fetch(row) for row in read_jsonl(MANIFEST)]
    payload = {
        "round": "round16",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "production_integration": False,
        "policy": "Only approved_for_download rows are fetched. Metadata-only or rights-pending rows are skipped.",
        "rows": rows,
    }
    write_json(REPORT_JSON, payload)
    write_report(payload)
    print(
        json.dumps(
            {
                "downloaded": sum(row["download_status"] == "downloaded" for row in rows),
                "skipped": sum(row["download_status"] == "skipped_rights_review_required" for row in rows),
                "failed": sum(row["download_status"].startswith("failed") for row in rows),
            }
        )
    )


if __name__ == "__main__":
    main()
