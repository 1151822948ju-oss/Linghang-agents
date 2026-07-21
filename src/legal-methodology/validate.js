'use strict';

const fs = require('node:fs');
const path = require('node:path');
const schemaDir = path.resolve(__dirname, '../../schemas/legal-methodology');
const schemas = Object.fromEntries(fs.readdirSync(schemaDir).filter((file) => file.endsWith('.json')).map((file) => {
  const schema = JSON.parse(fs.readFileSync(path.join(schemaDir, file), 'utf8'));
  return [schema.title, schema];
}));

const governanceTransitions = Object.freeze({
  discovered: ['registered'], registered: ['rights_review_pending'],
  rights_review_pending: ['rejected', 'metadata_only', 'citation_only', 'approved_for_research_processing'],
  approved_for_research_processing: ['research_internal_fulltext'],
  research_internal_fulltext: ['integrity_checked'], integrity_checked: ['parsed'],
  parsed: ['normalized'], normalized: ['indexed'], rejected: [], metadata_only: [], citation_only: [], indexed: []
});

function validateSchema(schema, value, location = '$') {
  const errors = [];
  if (schema.type === 'object') {
    if (!value || Array.isArray(value) || typeof value !== 'object') return [`${location} must be an object`];
    for (const key of schema.required || []) if (!(key in value)) errors.push(`${location}.${key} is required`);
    if (schema.additionalProperties === false) for (const key of Object.keys(value)) if (!schema.properties[key]) errors.push(`${location}.${key} is not allowed`);
    for (const [key, rule] of Object.entries(schema.properties || {})) if (key in value) errors.push(...validateSchema(rule, value[key], `${location}.${key}`));
    return errors;
  }
  if (schema.type === 'array') {
    if (!Array.isArray(value)) return [`${location} must be an array`];
    if (schema.minItems && value.length < schema.minItems) errors.push(`${location} must contain at least ${schema.minItems} item(s)`);
    return errors.concat(...value.map((item, index) => validateSchema(schema.items || {}, item, `${location}[${index}]`)));
  }
  if (schema.type === 'string' && typeof value !== 'string') errors.push(`${location} must be a string`);
  if (schema.type === 'integer' && (!Number.isInteger(value))) errors.push(`${location} must be an integer`);
  if (schema.type === 'boolean' && typeof value !== 'boolean') errors.push(`${location} must be a boolean`);
  if (schema.minLength && typeof value === 'string' && value.length < schema.minLength) errors.push(`${location} must not be empty`);
  if (schema.minimum !== undefined && typeof value === 'number' && value < schema.minimum) errors.push(`${location} must be >= ${schema.minimum}`);
  if (schema.pattern && typeof value === 'string' && !(new RegExp(schema.pattern).test(value))) errors.push(`${location} has an invalid format`);
  if (schema.enum && !schema.enum.includes(value)) errors.push(`${location} must be one of: ${schema.enum.join(', ')}`);
  if (schema.const !== undefined && value !== schema.const) errors.push(`${location} must equal ${schema.const}`);
  return errors;
}

function validate(kind, value) {
  const errors = validateSchema(schemas[kind], value);
  if (kind === 'Source Manifest' && value && typeof value === 'object') {
    if (['unknown', 'prohibited', 'metadata_only', 'public_access_citation_only', 'permission_required'].includes(value.rights_status) && value.download_allowed) errors.push('$.download_allowed must be false for this rights_status');
    if (value.governance_status === 'approved_for_research_processing' && (value.review_status !== 'approved' || !value.processing_allowed)) errors.push('$.governance_status requires approved review_status and processing_allowed=true');
    if (value.governance_status === 'research_internal_fulltext' && (!value.download_allowed || !value.processing_allowed || value.collection_status !== 'downloaded')) errors.push('$.governance_status requires downloaded internal full text and both permissions');
  }
  return { valid: errors.length === 0, errors };
}

function validateGovernanceTransition(from, to, manifest) {
  const errors = [];
  if (!Object.hasOwn(governanceTransitions, from) || !Object.hasOwn(governanceTransitions, to)) errors.push('Unknown governance status');
  else if (!governanceTransitions[from].includes(to)) errors.push(`Invalid governance transition: ${from} -> ${to}`);
  if (to === 'approved_for_research_processing' && (!manifest || manifest.review_status !== 'approved' || !manifest.processing_allowed)) errors.push('Approval requires review_status=approved and processing_allowed=true');
  if (to === 'research_internal_fulltext' && (!manifest || !manifest.download_allowed || !manifest.processing_allowed || manifest.collection_status !== 'downloaded')) errors.push('Internal full text requires a downloaded, approved processing record');
  return { valid: errors.length === 0, errors };
}

module.exports = { validate, validateGovernanceTransition, governanceTransitions };
