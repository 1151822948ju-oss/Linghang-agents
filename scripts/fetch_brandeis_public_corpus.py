#!/usr/bin/env python3
"""Fetch only records explicitly marked full_text_usable by a source-policy decision.
No source is eligible in the current network-denied environment."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for line in (ROOT/'data/legal-methodology/manifests/brandeis.sources.jsonl').read_text().splitlines():
 row=json.loads(line)
 if row.get('source_policy_status')=='full_text_usable':
  print(row['source_id'], row.get('canonical_url',row['url']))
