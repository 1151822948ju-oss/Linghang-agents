'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { validate, validateGovernanceTransition } = require('../../src/legal-methodology/validate');

const manifest = { source_id:'brandeis-brief-001', expert_id:'brandeis', title:'Muller v. Oregon Brief', author:'Louis D. Brandeis et al.', source_type:'brief', language:'en', primary_or_secondary:'primary', rights_status:'public_domain', download_allowed:true, processing_allowed:true, display_allowed:true, review_status:'approved', collection_status:'downloaded', parse_status:'not_started', normalization_status:'not_started', index_status:'not_started', methodology_status:'not_analyzed', governance_status:'research_internal_fulltext', created_by:'offline-test', created_at:'2026-07-21T00:00:00Z', updated_by:'offline-test', updated_at:'2026-07-21T00:00:00Z', change_reason:'fixture' };
const chunk = { chunk_id:'chunk-1', source_id:manifest.source_id, expert_id:'brandeis', text:'Evidence supports the factual premise.', language:'en', chunk_type:'evidence', token_count:6, content_hash:'fixture-hash' };
const card = { case_card_id:'card-1', expert_id:'brandeis', source_ids:[manifest.source_id], case_name:'Muller v. Oregon', known_facts:['working-hour record'], unknown_facts:[], legal_issues:['hours regulation'], expert_strategy:['test factual premise'], evidence_used:['labor statistics'], argument_sequence:['state premise', 'supply evidence'], methodology_candidates:['candidate-1'], limitations:['offline fixture'], review_status:'human_review_pending' };
const candidate = { candidate_id:'candidate-1', expert_id:'brandeis', candidate_name:'empirical premise audit', candidate_description:'Test disputed factual assumptions with attributable evidence.', source_support:['chunk-1'], recurrence_count:3, supporting_cases:['card-1'], contradicting_cases:[], applicable_conditions:['factual premise disputed'], non_applicable_conditions:['no relevant factual premise'], risk_of_overgeneralization:'Evidence may not transfer across jurisdictions.', generated_by:'offline-test', generated_at:'2026-07-21T00:00:00Z', human_review_status:'human_review_pending' };
const rule = { methodology_rule_id:'rule-1', expert_id:'brandeis', version:'1.0.0', name:'Empirical premise audit', purpose:'Structure factual evidence review.', trigger_conditions:['factual premise disputed'], required_inputs:['case facts'], analysis_steps:['identify premise'], evidence_preferences:['primary data'], counter_checks:['test relevance'], stop_conditions:['evidence unavailable'], output_contract:'Return evidence gaps and qualified findings.', source_support:['chunk-1'], approved_by:'human-reviewer', approved_at:'2026-07-21T00:00:00Z', status:'approved' };

test('valid offline examples satisfy all five contracts', () => {
  for (const [kind, value] of Object.entries({'Source Manifest':manifest, Chunk:chunk, 'Case Card':card, 'Methodology Candidate':candidate, 'Approved Methodology Rule':rule})) assert.deepEqual(validate(kind, value), {valid:true, errors:[]});
});
test('unknown rights status cannot authorize download', () => assert.equal(validate('Source Manifest', {...manifest, rights_status:'unknown'}).valid, false));
test('approved research processing requires rights approval and processing permission', () => assert.equal(validateGovernanceTransition('rights_review_pending', 'approved_for_research_processing', {...manifest, review_status:'rights_review_pending'}).valid, false));
test('research internal full text requires download and allowed processing', () => assert.equal(validateGovernanceTransition('approved_for_research_processing', 'research_internal_fulltext', {...manifest, collection_status:'metadata_saved'}).valid, false));
test('governance state machine permits the explicit research path only in order', () => {
  assert.equal(validateGovernanceTransition('rights_review_pending', 'approved_for_research_processing', manifest).valid, true);
  assert.equal(validateGovernanceTransition('approved_for_research_processing', 'research_internal_fulltext', manifest).valid, true);
  assert.equal(validateGovernanceTransition('registered', 'research_internal_fulltext', manifest).valid, false);
});
test('approved rules cannot omit mandatory stop conditions', () => assert.equal(validate('Approved Methodology Rule', {...rule, stop_conditions:[]}).valid, false));
