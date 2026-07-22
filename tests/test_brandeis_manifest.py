import json
from pathlib import Path
p=Path('data/legal-methodology/manifests/brandeis.sources.jsonl')
rows=[json.loads(x) for x in p.read_text().splitlines() if x.strip()]
assert len(rows) >= 20
assert len({x['source_id'] for x in rows}) == len(rows)
assert all(x['review_status'] == 'rights_review_pending' for x in rows)
base_fields = {'source_id','url','metadata','source_level','source_priority','target_skills','review_status'}
assert all(set(x) <= base_fields | {'round9_locator_repaired'} for x in rows)
assert any(x.get('round9_locator_repaired') is True for x in rows)
assert all(x['url'].startswith('https://') for x in rows)
assert sum(x['source_priority'] <= 2 for x in rows) > len(rows) / 2
assert {'S1','S2','S4'} <= {x['source_level'] for x in rows}
legacy=Path('data/legal-methodology/manifests/legacy/brandeis.unverified-legacy-claims.jsonl')
claims=[json.loads(x) for x in legacy.read_text().splitlines() if x]
assert len(claims)==3
assert all(x['legacy_status']=='unverified_legacy_claim' and x['source_policy_status']=='quarantined' for x in claims)
assert all(not x['processing_allowed'] for x in claims)
