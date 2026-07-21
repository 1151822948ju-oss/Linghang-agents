#!/usr/bin/env python3
"""Offline deterministic gates for Task 1; never grants source rights or rule approval."""
import json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RULESET='source-policy-v1'
FORBIDDEN={'restricted','quarantined','revoked','unknown','metadata_only','citation_only'}
def rows(path):
 return [json.loads(x) for x in path.read_text().splitlines() if x.strip() and not x.startswith('#')]
def source_decision(s):
 required=('canonical_url','source_type','publisher','access_basis','processing_scope')
 if not all(s.get(k) for k in required): return 'quarantined',False
 if not re.match(r'^https://',s['canonical_url']): return 'quarantined',False
 scope=s['processing_scope']
 return scope, scope=='full_text_eligible'
def main():
 failures=[]
 state=json.loads((ROOT/'project-state/legal-methodology-state.json').read_text())
 if state['execution_mode']!='autonomous_fast_track' or any(state['feature_flags'].values()): failures+=['invalid machine state or feature flag']
 brandeis=state['experts']['brandeis']
 if brandeis['skill_status'] not in {'non_runnable','isolated_runnable'}: failures+=['invalid isolated skill status']
 if brandeis.get('production_enabled') or brandeis.get('rule_status')=='approved': failures+=['isolated skill may not enable production or approve rules']
 legacy=rows(ROOT/'data/legal-methodology/manifests/legacy/brandeis.unverified-legacy-claims.jsonl')
 if len(legacy)!=3: failures+=['expected three legacy claims']
 for source in legacy:
  if source.get('review_status')=='approved' or source.get('methodology_status')!='automated_pending_evidence': failures+=['legacy claims retain invalid approval or candidate boundary']
  if source_decision({'source_id':source['source_id']}) != ('quarantined',False): failures+=['legacy claim not quarantined']
 candidates=list((ROOT/'data/legal-methodology/derived/methodology-candidates/brandeis').glob('*.yaml'))
 if len(candidates)!=3 or any('automated_pending_evidence' not in p.read_text() for p in candidates): failures+=['candidate boundary broken']
 if (ROOT/'data/legal-methodology/derived/approved-methodologies').exists() and any((ROOT/'data/legal-methodology/derived/approved-methodologies').iterdir()): failures+=['approved rules must be zero']
 tracker=(ROOT/'docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md').read_text()
 root_tracker=(ROOT/'11_TASK_PROGRESS_TRACKER.md').read_text()
 policy=(ROOT/'docs/legal-methodology/DOCUMENT_AUTHORITY_AND_AUTOMATED_STATE_POLICY.md').read_text()
 if 'sole human-readable progress tracker' not in policy or 'deprecated' not in root_tracker.lower() or not tracker: failures+=['tracker authority unresolved']
 if failures: raise SystemExit('Governance gate failed: '+ '; '.join(failures))
 print('Governance gate passed: 3 legacy claims quarantined; 0 production-enabled skills or approved rules.')
if __name__=='__main__': main()
