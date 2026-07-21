/**
 * Offline contracts for the isolated legal-methodology research lab.
 * This module intentionally has no runtime dependencies and performs no I/O.
 */

export const RIGHTS_STATUSES = Object.freeze([
  'public_domain', 'licensed_fulltext', 'open_license',
  'public_access_citation_only', 'metadata_only', 'permission_required',
  'prohibited', 'unknown', 'research_internal_fulltext',
]);
export const REVIEW_STATUSES = Object.freeze([
  'candidate', 'rights_review_pending', 'approved_for_research_processing',
  'approved', 'rejected', 'needs_manual_review',
]);
export const COLLECTION_STATUSES = Object.freeze([
  'not_requested', 'metadata_saved', 'download_queued', 'downloaded',
  'failed', 'blocked', 'removed',
]);
export const CONTENT_ORIGINS = Object.freeze(['ai_derived', 'human_authored', 'human_reviewed']);
export const CANDIDATE_REVIEW_STATUSES = Object.freeze(['human_review_pending', 'approved', 'rejected', 'superseded']);
export const RULE_STATUSES = Object.freeze(['approved', 'superseded', 'retired']);

const SOURCE_TYPES = new Set(['court_opinion', 'brief', 'pleading', 'defense_statement', 'oral_argument', 'arbitration_rule', 'statute', 'book', 'book_chapter', 'article', 'speech', 'lecture', 'course', 'interview', 'letter', 'memo', 'archive_record', 'biography', 'scholarly_analysis', 'critique', 'news']);
const CHUNK_TYPES = new Set(['argument', 'fact', 'rule', 'evidence', 'strategy', 'counterargument', 'outcome', 'reflection', 'teaching_instruction', 'biographical_context']);
const SUPPORT_TYPES = new Set(['explicit_statement', 'repeated_case_behavior', 'teaching_instruction', 'authoritative_secondary_analysis']);

/** @typedef {{path: string, message: string}} ValidationError */
/** @typedef {{valid: boolean, errors: ValidationError[]}} ValidationResult */

function validate(value, spec) {
  const errors = [];
  const add = (path, message) => errors.push({ path, message });
  if (!value || typeof value !== 'object' || Array.isArray(value)) return { valid: false, errors: [{ path: '$', message: 'must be an object' }] };
  for (const key of spec.required) if (value[key] === undefined || value[key] === null || value[key] === '') add(`$.${key}`, 'is required');
  for (const [key, type] of Object.entries(spec.types)) {
    if (value[key] !== undefined && (type === 'array' ? !Array.isArray(value[key]) : typeof value[key] !== type)) add(`$.${key}`, `must be a ${type}`);
  }
  for (const [key, values] of Object.entries(spec.enums)) if (value[key] !== undefined && !values.includes(value[key])) add(`$.${key}`, `must be one of: ${values.join(', ')}`);
  for (const key of spec.nonEmptyArrays ?? []) if (Array.isArray(value[key]) && value[key].length === 0) add(`$.${key}`, 'must not be empty');
  for (const key of spec.isoDates ?? []) if (value[key] !== undefined && (typeof value[key] !== 'string' || Number.isNaN(Date.parse(value[key])))) add(`$.${key}`, 'must be an ISO-8601 date-time');
  spec.extra?.(value, add);
  return { valid: errors.length === 0, errors };
}

const provenanceTypes = { source_id: 'string', chunk_ids: 'array', support_type: 'string', confidence: 'number' };
function validateSupport(items, add, path) {
  if (!Array.isArray(items)) return;
  items.forEach((item, index) => {
    if (!item || typeof item !== 'object') return add(`${path}[${index}]`, 'must be an object');
    for (const key of ['source_id', 'chunk_ids', 'support_type', 'confidence']) if (item[key] === undefined || item[key] === null || item[key] === '') add(`${path}[${index}].${key}`, 'is required');
    for (const [key, type] of Object.entries(provenanceTypes)) if (item[key] !== undefined && (type === 'array' ? !Array.isArray(item[key]) : typeof item[key] !== type)) add(`${path}[${index}].${key}`, `must be a ${type}`);
    if (Array.isArray(item.chunk_ids) && item.chunk_ids.length === 0) add(`${path}[${index}].chunk_ids`, 'must not be empty');
    if (item.support_type !== undefined && !SUPPORT_TYPES.has(item.support_type)) add(`${path}[${index}].support_type`, 'is not an allowed support type');
    if (typeof item.confidence === 'number' && (item.confidence < 0 || item.confidence > 1)) add(`${path}[${index}].confidence`, 'must be between 0 and 1');
  });
}

export function validateSourceManifest(value) {
  return validate(value, {
    required: ['source_id', 'expert_id', 'title', 'source_type', 'language', 'original_url', 'primary_or_secondary', 'rights_status', 'download_allowed', 'processing_allowed', 'display_allowed', 'review_status', 'collection_status', 'created_at', 'updated_at'],
    types: { source_id: 'string', expert_id: 'string', title: 'string', source_type: 'string', language: 'string', original_url: 'string', primary_or_secondary: 'string', rights_status: 'string', download_allowed: 'boolean', processing_allowed: 'boolean', display_allowed: 'boolean', review_status: 'string', collection_status: 'string', created_at: 'string', updated_at: 'string' },
    enums: { rights_status: RIGHTS_STATUSES, review_status: REVIEW_STATUSES, collection_status: COLLECTION_STATUSES, primary_or_secondary: ['primary', 'secondary'] }, isoDates: ['created_at', 'updated_at'],
    extra: (v, add) => {
      if (v.source_type && !SOURCE_TYPES.has(v.source_type)) add('$.source_type', 'is not an allowed source type');
      if (typeof v.original_url === 'string' && !/^https?:\/\//.test(v.original_url)) add('$.original_url', 'must be an HTTP(S) URL');
      if (v.rights_status === 'research_internal_fulltext' && v.review_status !== 'approved_for_research_processing') add('$.review_status', 'must be approved_for_research_processing for research_internal_fulltext');
      if (v.review_status === 'approved_for_research_processing' && !v.processing_allowed) add('$.processing_allowed', 'must be true when research processing is approved');
      if (v.collection_status === 'downloaded' && (!v.download_allowed || !v.processing_allowed || !['approved', 'approved_for_research_processing'].includes(v.review_status))) add('$.collection_status', 'downloaded requires an approved, downloadable, processable source');
    },
  });
}

export function validateChunk(value) {
  return validate(value, { required: ['chunk_id', 'source_id', 'expert_id', 'text', 'language', 'chunk_type', 'token_count', 'content_hash'], types: { chunk_id: 'string', source_id: 'string', expert_id: 'string', text: 'string', language: 'string', chunk_type: 'string', token_count: 'number', content_hash: 'string' }, enums: {}, extra: (v, add) => { if (v.chunk_type && !CHUNK_TYPES.has(v.chunk_type)) add('$.chunk_type', 'is not an allowed chunk type'); if (typeof v.token_count === 'number' && (!Number.isInteger(v.token_count) || v.token_count < 0)) add('$.token_count', 'must be a non-negative integer'); } });
}

export function validateCaseCard(value) {
  return validate(value, { required: ['case_card_id', 'expert_id', 'source_ids', 'case_name', 'known_facts', 'legal_issues', 'expert_strategy', 'limitations', 'review_status', 'content_origin'], types: { case_card_id: 'string', expert_id: 'string', source_ids: 'array', case_name: 'string', known_facts: 'array', legal_issues: 'array', expert_strategy: 'array', limitations: 'array', review_status: 'string', content_origin: 'string' }, enums: { review_status: ['draft', 'human_review_pending', 'approved', 'rejected'], content_origin: CONTENT_ORIGINS }, nonEmptyArrays: ['source_ids'] });
}

export function validateMethodologyCandidate(value) {
  return validate(value, { required: ['candidate_id', 'expert_id', 'candidate_name', 'candidate_description', 'source_support', 'recurrence_count', 'supporting_cases', 'contradicting_cases', 'applicable_conditions', 'non_applicable_conditions', 'risk_of_overgeneralization', 'generated_by', 'generated_at', 'human_review_status', 'content_origin'], types: { candidate_id: 'string', expert_id: 'string', candidate_name: 'string', candidate_description: 'string', source_support: 'array', recurrence_count: 'number', supporting_cases: 'array', contradicting_cases: 'array', applicable_conditions: 'array', non_applicable_conditions: 'array', risk_of_overgeneralization: 'string', generated_by: 'string', generated_at: 'string', human_review_status: 'string', content_origin: 'string' }, enums: { human_review_status: CANDIDATE_REVIEW_STATUSES, content_origin: CONTENT_ORIGINS }, nonEmptyArrays: ['source_support'], isoDates: ['generated_at'], extra: (v, add) => { if (typeof v.recurrence_count === 'number' && (!Number.isInteger(v.recurrence_count) || v.recurrence_count < 0)) add('$.recurrence_count', 'must be a non-negative integer'); validateSupport(v.source_support, add, '$.source_support'); if (v.content_origin === 'ai_derived' && v.human_review_status !== 'human_review_pending') add('$.human_review_status', 'AI-derived candidates must remain human_review_pending'); } });
}

export function validateApprovedRule(value) {
  return validate(value, { required: ['methodology_rule_id', 'expert_id', 'version', 'name', 'purpose', 'trigger_conditions', 'required_inputs', 'analysis_steps', 'evidence_preferences', 'counter_checks', 'stop_conditions', 'output_contract', 'source_support', 'approved_by', 'approved_at', 'status', 'content_origin'], types: { methodology_rule_id: 'string', expert_id: 'string', version: 'string', name: 'string', purpose: 'string', trigger_conditions: 'array', required_inputs: 'array', analysis_steps: 'array', evidence_preferences: 'array', counter_checks: 'array', stop_conditions: 'array', output_contract: 'object', source_support: 'array', approved_by: 'string', approved_at: 'string', status: 'string', content_origin: 'string' }, enums: { status: RULE_STATUSES, content_origin: ['human_reviewed', 'human_authored'] }, nonEmptyArrays: ['source_support', 'analysis_steps'], isoDates: ['approved_at'], extra: (v, add) => validateSupport(v.source_support, add, '$.source_support') });
}
