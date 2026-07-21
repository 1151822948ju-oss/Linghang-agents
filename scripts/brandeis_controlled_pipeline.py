#!/usr/bin/env python3
"""Local, approval-gated teaching/research processing for Brandeis sources.

This tool never discovers URLs, bypasses access controls, follows redirects, or exports
full text. It uses only the exact candidate URL after a human rights-review record passes
the gate. Run `eligibility` first; all operations create JSONL audit events.
"""
from __future__ import annotations
import argparse, hashlib, html.parser, json, math, re, sys, urllib.error, urllib.parse, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/legal-methodology"
MANIFEST = DATA / "manifests/brandeis.sources.jsonl"
REVIEWS = DATA / "manifests/brandeis.rights-review.jsonl"
RAW, NORMALIZED, CHUNKS, INDEXES, LOGS, QUARANTINE = [DATA / p for p in ("raw", "normalized", "chunks", "indexes", "logs", "quarantine")]
ALLOWED_RIGHTS = {"public_domain", "research_internal_fulltext"}
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")


def now(): return datetime.now(timezone.utc).isoformat()
def audit(event, **values):
    LOGS.mkdir(parents=True, exist_ok=True)
    with (LOGS / "brandeis-pipeline.audit.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "event": event, **values}, ensure_ascii=False) + "\n")
def records(path):
    if not path.exists(): return []
    result=[]
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() and not line.lstrip().startswith("#"):
            try: result.append(json.loads(line))
            except json.JSONDecodeError as exc: raise ValueError(f"{path}:{line_no}: invalid JSON") from exc
    return result

def eligible():
    sources={x["source_id"]: x for x in records(MANIFEST)}
    answer=[]
    for r in records(REVIEWS):
        s=sources.get(r.get("source_id"))
        missing=[k for k in ("reviewed_by","allowing_basis","access_scope","retention_period","review_evidence_url") if not r.get(k)]
        ok=(s is not None and r.get("review_status")=="approved" and r.get("rights_status") in ALLOWED_RIGHTS
            and r.get("access_scope")=="internal_teaching_research_fulltext" and r.get("teaching_research_processing_allowed") is True and not missing)
        if ok: answer.append((s,r))
        else: audit("eligibility_denied", source_id=r.get("source_id"), missing=missing, review_status=r.get("review_status"), rights_status=r.get("rights_status"))
    return answer

def safe_name(source_id, suffix): return re.sub(r"[^a-z0-9-]", "-", source_id.lower()) + suffix
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl): raise urllib.error.HTTPError(req.full_url, code, "redirect blocked", headers, fp)

def fetch(items):
    opener=urllib.request.build_opener(NoRedirect())
    for source, review in items:
        url=source["url"]; parsed=urllib.parse.urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            audit("fetch_denied", source_id=source["source_id"], reason="exact URL must be HTTPS") ; continue
        try:
            req=urllib.request.Request(url, headers={"User-Agent":"LinghangMethodologyResearch/0.1 (approved local processing)"})
            with opener.open(req, timeout=20) as response:
                content=response.read(25_000_000 + 1)
                if len(content)>25_000_000: raise ValueError("response exceeds 25 MB cap")
                content_type=response.headers.get_content_type()
                if content_type not in {"text/html", "text/plain", "application/pdf"}: raise ValueError(f"blocked content type {content_type}")
                suffix={"text/html":".html","text/plain":".txt","application/pdf":".pdf"}[content_type]
                target=RAW / safe_name(source["source_id"], suffix); RAW.mkdir(parents=True, exist_ok=True); target.write_bytes(content)
                digest=hashlib.sha256(content).hexdigest()
                audit("fetched", source_id=source["source_id"], url=url, content_type=content_type, bytes=len(content), sha256=digest, retention_period=review["retention_period"])
        except Exception as exc:
            audit("fetch_failed", source_id=source["source_id"], error=str(exc))

def verify(items):
    allowed={s["source_id"] for s,_ in items}
    for f in RAW.glob("brandeis-*.*"):
        source_id=f.stem
        if source_id not in allowed: audit("integrity_denied", source_id=source_id, reason="not currently approved"); continue
        data=f.read_bytes(); digest=hashlib.sha256(data).hexdigest()
        if len(data)==0: QUARANTINE.mkdir(parents=True, exist_ok=True); f.replace(QUARANTINE/f.name); audit("quarantined", source_id=source_id, reason="empty file"); continue
        audit("integrity_checked", source_id=source_id, bytes=len(data), sha256=digest)

class TextOnly(html.parser.HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]
    def handle_data(self, data): self.parts.append(data)
def parse(items):
    approved={s["source_id"] for s,_ in items}; NORMALIZED.mkdir(parents=True, exist_ok=True)
    for f in RAW.glob("brandeis-*.*"):
        source_id=f.stem
        if source_id not in approved: continue
        if f.suffix==".pdf": audit("parse_blocked", source_id=source_id, reason="no approved PDF parser configured"); continue
        raw=f.read_text(encoding="utf-8", errors="replace")
        if f.suffix==".html": parser=TextOnly(); parser.feed(raw); raw="\n".join(parser.parts)
        text="\n".join(x.strip() for x in raw.splitlines() if x.strip())
        (NORMALIZED / safe_name(source_id, ".txt")).write_text(text, encoding="utf-8")
        audit("parsed_normalized", source_id=source_id, parser_version="stdlib-html-1", characters=len(text))
def chunk(items):
    approved={s["source_id"] for s,_ in items}; CHUNKS.mkdir(parents=True, exist_ok=True); output=[]
    for f in NORMALIZED.glob("brandeis-*.txt"):
        source_id=f.stem
        if source_id not in approved: continue
        words=TOKEN.findall(f.read_text(encoding="utf-8"))
        for i in range(0,len(words),220):
            part=" ".join(words[i:i+220]); output.append({"chunk_id":f"{source_id}-c{i//220+1:04d}","source_id":source_id,"text":part,"token_count":len(words[i:i+220]),"content_hash":hashlib.sha256(part.encode()).hexdigest()})
    with (CHUNKS/"brandeis.chunks.jsonl").open("w",encoding="utf-8") as out:
        for row in output: out.write(json.dumps(row,ensure_ascii=False)+"\n")
    audit("chunked", chunk_count=len(output), chunker_version="token-220-1")
def index(items):
    approved={s["source_id"] for s,_ in items}; rows=[x for x in records(CHUNKS/"brandeis.chunks.jsonl") if x["source_id"] in approved]
    df=Counter(); docs=[]
    for r in rows:
        terms=Counter(w.lower() for w in TOKEN.findall(r["text"])); docs.append({"chunk_id":r["chunk_id"],"source_id":r["source_id"],"terms":terms}); df.update(terms)
    INDEXES.mkdir(parents=True,exist_ok=True); (INDEXES/"brandeis.hybrid-index.json").write_text(json.dumps({"version":"local-hybrid-1","document_count":len(docs),"document_frequency":df,"documents":docs},default=dict),encoding="utf-8")
    audit("hybrid_indexed", document_count=len(docs), index_version="local-hybrid-1")
def search(query):
    p=INDEXES/"brandeis.hybrid-index.json"
    if not p.exists(): raise SystemExit("no local index; run index after approved processing")
    idx=json.loads(p.read_text()); q=Counter(w.lower() for w in TOKEN.findall(query)); n=idx["document_count"]
    ranked=[]
    for d in idx["documents"]:
        score=sum((1+math.log(d["terms"].get(t,0)))*math.log((n+1)/(idx["document_frequency"].get(t,0)+1))*v for t,v in q.items() if d["terms"].get(t,0))
        if score: ranked.append((score,d["chunk_id"],d["source_id"]))
    audit("search", query_hash=hashlib.sha256(query.encode()).hexdigest(), result_count=len(ranked)); print(json.dumps(sorted(ranked,reverse=True)[:10]))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("action",choices=["eligibility","fetch","verify","parse","chunk","index","run","search"]); ap.add_argument("query",nargs="?"); a=ap.parse_args(); items=eligible()
    if a.action=="eligibility": print(json.dumps({"eligible_source_ids":[s["source_id"] for s,_ in items],"count":len(items)})); return
    if a.action=="search": search(a.query or ""); return
    actions={"fetch":fetch,"verify":verify,"parse":parse,"chunk":chunk,"index":index}
    if a.action=="run":
        for fn in (fetch,verify,parse,chunk,index): fn(items)
    else: actions[a.action](items)
if __name__=="__main__": main()
