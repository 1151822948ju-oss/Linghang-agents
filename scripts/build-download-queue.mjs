import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
const manifest='data/legal-methodology/manifests/brandeis.sources.jsonl'; const queue='data/legal-methodology/manifests/brandeis.download-queue.jsonl';
const records=readFileSync(manifest,'utf8').split(/\r?\n/).filter(Boolean).map(JSON.parse);
const eligible=records.filter(r => (r.review_status==='approved' && r.download_allowed===true) || (r.rights_status==='research_internal_fulltext' && r.rights_reviewed_by && r.rights_reviewed_at));
for(const r of eligible) { if(r.processing_allowed !== true) throw new Error(`${r.source_id}: download queue requires processing_allowed`); if(r.access_review.robots_review !== 'allowed') throw new Error(`${r.source_id}: robots review is not allowed`); }
mkdirSync('data/legal-methodology/logs',{recursive:true}); writeFileSync(queue, eligible.map(r=>JSON.stringify({source_id:r.source_id,url:r.canonical_url,approved_host:new URL(r.canonical_url).host,rights_status:r.rights_status,processing_basis:r.access_review.processing_basis,retention_period:r.access_review.retention_period})).join('\n')+(eligible.length?'\n':''));
console.log(`Queue built: ${eligible.length} approved source(s); allowlist derives only from queued canonical URLs.`);
