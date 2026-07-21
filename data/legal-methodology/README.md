# Brandeis Controlled Source Workspace

This workspace is a local, audit-oriented staging area for the Brandeis methodology pilot.

- `manifests/brandeis.sources.jsonl` contains 24 **candidate** records only: URL, metadata, source level/priority, target Skill, and `rights_review_pending` status.
- `manifests/brandeis.rights-review.jsonl` is a human-only review register. Do not infer rights from availability or age.
- `reports/` documents coverage, required individual rights-review fields, and known gaps.
- `scripts/brandeis_controlled_pipeline.py` is disabled by default because no source is approved. It will only process an exact registered HTTPS URL when a human records the required internal teaching/research full-text authorization.

The pipeline writes local raw, normalized, chunks, index, quarantine, and audit-log artifacts. It blocks redirects, credentials/access-control bypasses, non-approved rights states, and non-text/PDF content. It does not serve, publish, or export full text.

## Permitted workflow

1. A human reviews a candidate and creates an item-level review record with basis, access scope, retention period, reviewer, date, and evidence URL.
2. Run `python scripts/brandeis_controlled_pipeline.py eligibility` and confirm the expected source IDs.
3. For approved sources only, run sequentially: `fetch`, `verify`, `parse`, `chunk`, and `index` (or `run`).
4. Use `search "terms"` only against the local index; cite the returned chunk ID and source ID in downstream internal work.
5. On revocation or expiry, remove the source's local artifacts, record the removal in the audit log, and rebuild the index.

No automated action can change a human review determination.
