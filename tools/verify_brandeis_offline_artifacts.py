#!/usr/bin/env python3
"""Dependency-free safety gate for Brandeis offline artifacts; it grants no source approval."""
from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PENDING='automated_pending_evidence'
def load(relative):
 with (ROOT/relative).open(encoding='utf-8') as f:return json.load(f)
def main():
 failures=[]
 legacy=ROOT/'data/legal-methodology/manifests/legacy/brandeis.unverified-legacy-claims.jsonl'
 claims=[json.loads(x) for x in legacy.read_text(encoding='utf-8').splitlines() if x]
 if len(claims)!=3 or any(x.get('source_policy_status')!='quarantined' or x.get('processing_allowed') for x in claims): failures.append('legacy claims must be quarantined and processing-disabled')
 source_map=load('skills/legal-methodology/brandeis-empirical-analysis/source-map.json')
 if any(s['chunk_ids'] or s['current_law_authority'] for s in source_map['sources']):failures.append('unverified source map cannot expose chunks or current-law authority')
 suite=load('skills/legal-methodology/brandeis-empirical-analysis/evaluations/offline-evaluation-set.json')
 if {c['category'] for c in suite['cases']}!=set(suite['required_categories']):failures.append('evaluation categories incomplete')
 comparison=load('evaluations/runs/2026-07-21-brandeis-v0.1.0/baseline-treatment-comparison.json')
 if any(comparison['production_feature_flags'].values()) or comparison['gate_status']=='passed':failures.append('fixture run may not enable production or pass')
 if failures:raise SystemExit('Artifact verification failed:\n- '+'\n- '.join(failures))
 print('Artifact verification passed: legacy claims quarantined; release gate remains unevaluated.')
if __name__=='__main__':main()
