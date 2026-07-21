import importlib.util, json
from pathlib import Path
ROOT=Path(__file__).parents[1]
spec=importlib.util.spec_from_file_location('gate',ROOT/'tools/verify_automated_governance.py'); gate=importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)
def test_policy_downgrades_missing_evidence():
 assert gate.source_decision({'canonical_url':'https://x.test','source_type':'brief','publisher':'p','processing_scope':'full_text_eligible'})==('quarantined',False)
def test_policy_downgrades_bad_url():
 assert gate.source_decision({'canonical_url':'http://x.test','source_type':'brief','publisher':'p','access_basis':'public','processing_scope':'full_text_eligible'})==('quarantined',False)
def test_current_state_is_safe():
 s=json.loads((ROOT/'project-state/legal-methodology-state.json').read_text()); b=s['experts']['brandeis']; assert b['skill_status'] in {'non_runnable','isolated_runnable'} and b['rule_status']=='automated_provisional' and not b['production_enabled'] and not any(s['feature_flags'].values())
def test_result_contract_bans_final_answer():
 schema=json.loads((ROOT/'src/legal-methodology/domain/legal_methodology.schema.json').read_text()); assert 'final_answer' in str(schema['$defs']['MethodologyResult']['not'])
