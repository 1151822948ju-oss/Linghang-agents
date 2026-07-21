# Proposed Migration Plan (Not Approved)

1. Create a versioned, isolated methodology registry with no production writes from candidates.
2. Import only human-approved rules with source chunk IDs, reviewer identity, date, and rollback version.
3. Deploy the router and contract with both `LEGAL_METHODOLOGY_ENABLED=false` and `LEGAL_METHODOLOGY_BRANDEIS_ENABLED=false`.
4. Run shadow-mode observability only after separate approval; do not expose outputs to end users.
5. Enable a limited cohort only after a signed offline gate and release review.

No database migration, service deployment, or feature-flag mutation is included in this repository.
