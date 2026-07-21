"""Download only Round 5 sources explicitly approved for full-text storage."""
from __future__ import annotations

import hashlib
import json
import mimetypes
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = ROOT / "data/legal-methodology/manifests"
RAW = ROOT / "data/legal-methodology/raw"
REPORTS = ROOT / "data/legal-methodology/reports"
AGENTS = ["zhang_sizhi", "takano", "marshall", "born", "lipton"]
USER_AGENT = "LinghangLegalMethodologyRound5/0.1"


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path: Path, payload: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def extension_for(row: dict, content_type: str | None) -> str:
    if row["url"].lower().endswith(".pdf"):
        return ".pdf"
    if content_type:
        guessed = mimetypes.guess_extension(content_type.split(";")[0].strip())
        if guessed:
            return guessed
    return ".bin"


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def is_valid_payload(path: Path, payload: bytes, content_type: str | None) -> bool:
    if path.suffix == ".pdf":
        return payload.startswith(b"%PDF")
    if content_type and "html" in content_type.lower():
        return False
    return bool(payload)


def fetch(row: dict) -> dict:
    request = urllib.request.Request(row["url"], headers={"User-Agent": USER_AGENT})
    started = datetime.now(timezone.utc).isoformat()
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = response.read()
            content_type = response.headers.get("content-type")
            ext = extension_for(row, content_type)
            output = RAW / row["expert_id"] / f"{row['source_id']}{ext}"
            if not is_valid_payload(output, payload, content_type):
                return {
                    "source_id": row["source_id"],
                    "expert_id": row["expert_id"],
                    "download_status": "failed",
                    "error": "invalid_payload_or_html_error_page",
                    "retrieved_at": started,
                    "url": row["url"],
                }
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(payload)
            return {
                "source_id": row["source_id"],
                "expert_id": row["expert_id"],
                "byte_size": len(payload),
                "canonical_url": row["url"],
                "download_status": "downloaded",
                "local_path": str(output.relative_to(ROOT)),
                "mime_type": content_type or mimetypes.guess_type(str(output))[0] or "application/octet-stream",
                "retrieved_at": started,
                "sha256": sha256_bytes(payload),
            }
    except (TimeoutError, urllib.error.URLError, urllib.error.HTTPError) as exc:
        return {
            "source_id": row["source_id"],
            "expert_id": row["expert_id"],
            "download_status": "failed",
            "error": str(exc),
            "retrieved_at": started,
            "url": row["url"],
        }


def build_report(audit: list[dict]) -> None:
    downloaded = [row for row in audit if row["download_status"] == "downloaded"]
    failed = [row for row in audit if row["download_status"] == "failed"]
    skipped = [row for row in audit if row["download_status"] == "skipped_not_authorized"]
    lines = [
        "# Round 5 Download Audit",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        f"- Downloaded: {len(downloaded)}",
        f"- Failed: {len(failed)}",
        f"- Skipped because not authorized: {len(skipped)}",
        "",
        "## Downloaded Files",
        "",
        "| Expert | Source | Bytes | Local path |",
        "|---|---|---:|---|",
    ]
    for row in downloaded:
        lines.append(f"| {row['expert_id']} | {row['source_id']} | {row['byte_size']} | `{row['local_path']}` |")
    if failed:
        lines += ["", "## Failures", "", "| Expert | Source | Error |", "|---|---|---|"]
        for row in failed:
            lines.append(f"| {row['expert_id']} | {row['source_id']} | {row['error']} |")
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "round5-download-audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    audit: list[dict] = []
    for expert_id in AGENTS:
        for row in read_jsonl(MANIFESTS / f"{expert_id}.sources.round5.jsonl"):
            if row["download_authorization"] != "approved_for_download":
                audit.append(
                    {
                        "source_id": row["source_id"],
                        "expert_id": expert_id,
                        "download_status": "skipped_not_authorized",
                        "rights_status": row["rights_status"],
                    }
                )
                continue
            audit.append(fetch(row))
            time.sleep(0.25)

    write_json(MANIFESTS / "round5.downloads.json", audit)
    build_report(audit)
    print(json.dumps({"downloaded": sum(1 for row in audit if row["download_status"] == "downloaded"), "failed": sum(1 for row in audit if row["download_status"] == "failed"), "skipped": sum(1 for row in audit if row["download_status"] == "skipped_not_authorized")}))


if __name__ == "__main__":
    main()
