import { readFileSync } from 'node:fs';

const required = ['source_id','expert_id','title','source_type','language','original_url','canonical_url','official_source','primary_or_secondary','rights_status','download_allowed','processing_allowed','commercial_use_allowed','display_allowed','methodology_relevance','priority','target_skills','target_questions','known_limitations','review_status','collection_status','parse_status','normalization_status','index_status','methodology_status','created_by','created_at','updated_by','updated_at','change_reason','access_review'];
const statuses = new Set(['public_domain','licensed_fulltext','open_license','public_access_citation_only','metadata_only','permission_required','prohibited','unknown','research_internal_fulltext']);
const reviews = new Set(['candidate','rights_review_pending','approved','rejected','needs_manual_review']);
const accessFields = ['reviewer','reviewed_at','access_terms','processing_basis','access_scope','retention_period','robots_review','decision_note'];
export function validateRecord(record, line) {
  const errors=[]; for (const field of required) if (!(field in record)) errors.push(`missing ${field}`);
  if (record.expert_id !== 'brandeis') errors.push('expert_id must be brandeis');
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(record.source_id ?? '')) errors.push('invalid source_id');
  for (const field of ['original_url','canonical_url']) { try { const u=new URL(record[field]); if (!['https:','http:'].includes(u.protocol)) errors.push(`${field} must use http(s)`); } catch { errors.push(`invalid ${field}`); } }
  if (!statuses.has(record.rights_status)) errors.push('invalid rights_status');
  if (!reviews.has(record.review_status)) errors.push('invalid review_status');
  for (const field of ['download_allowed','processing_allowed','commercial_use_allowed','display_allowed','official_source']) if (typeof record[field] !== 'boolean') errors.push(`${field} must be boolean`);
  for (const field of ['target_skills','target_questions','known_limitations']) if (!Array.isArray(record[field])) errors.push(`${field} must be array`);
  if (!record.access_review || typeof record.access_review !== 'object') errors.push('missing access_review');
  else for (const field of accessFields) if (!(field in record.access_review)) errors.push(`access_review missing ${field}`);
  if (record.review_status !== 'approved' && (record.download_allowed || record.processing_allowed)) errors.push('unapproved record cannot allow download or processing');
  return errors.map(error => `line ${line}: ${error}`);
}
export function validateJsonl(text) { const ids=new Set(), errors=[]; text.split(/\r?\n/).filter(Boolean).forEach((line, index)=>{ try { const r=JSON.parse(line); errors.push(...validateRecord(r,index+1)); if(ids.has(r.source_id)) errors.push(`line ${index+1}: duplicate source_id`); ids.add(r.source_id); } catch { errors.push(`line ${index+1}: invalid JSON`); } }); return errors; }
if (process.argv[1].endsWith('validate-manifest.mjs')) { const file=process.argv[2]; if(!file) throw new Error('Usage: validate-manifest.mjs <manifest.jsonl>'); const errors=validateJsonl(readFileSync(file,'utf8')); if(errors.length){ console.error(errors.join('\n')); process.exitCode=1; } else console.log(`Manifest valid: ${file}`); }
