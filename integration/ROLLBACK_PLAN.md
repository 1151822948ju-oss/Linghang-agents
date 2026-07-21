# Proposed Rollback Plan (Not Approved)

1. Disable `LEGAL_METHODOLOGY_BRANDEIS_ENABLED`, then the global methodology flag, without changing base legal analysis.
2. Stop the methodology router from issuing retrieval requests and retain audit logs according to the approved retention policy.
3. Revert the registry to the last signed rule version; quarantine the triggering source, rule, or retrieval configuration.
4. Re-run the full offline suite, including citation-bait and cross-jurisdiction cases, before any re-enable decision.

The current state already satisfies step 1: both proposed production flags are `false`.
