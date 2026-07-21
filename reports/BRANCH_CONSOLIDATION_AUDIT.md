# Branch consolidation audit

Date: 2026-07-21
Canonical branch: `main`
Published base inspected: `origin/main@8e46ec7`
Consolidation merge head before tree cleanup: `0fb859a313afe1c825552a8b09edc5f790550873`
Safety pointer: `backup/pre-consolidation-8e46ec7`

## Result

Every fetched remote branch is now an ancestor of local `main`. The three branches
that were not already represented in `origin/main` were merged with explicit merge
commits:

| Branch | Tip | Decision |
|---|---:|---|
| `origin/codex/-initial_architecture_review-unz8ww` | `15eb1c8` | Merge ancestry; retire its older CommonJS validator and duplicate per-file schemas. |
| `origin/codex/-json-schema` | `2037029` | Merge ancestry; retire its incompatible ESM validator/schema variant. |
| `origin/codex/-p1-p4` | `289a5d9` | Merge ancestry; retain history, but do not restore its superseded queue/fetch runtime or overwrite the current manifest. |

The Task 2 branches were already merged upstream before this consolidation:

| Capability | Source commit | Upstream merge |
|---|---:|---:|
| Shared offline RAG | `acc4c39` | PR #10 / `5441c94` |
| Network evidence and automated admission | `d04b16f` | PR #11 / `68c569e` |
| Real Brandeis corpus artifacts | `d5c0d5e` | PR #12 / `8e46ec7` |

## Tree-resolution rules

1. Current `AGENTS.md`, the canonical tracker, the current 24-source manifest, and
   the Python shared-RAG implementation win every content conflict.
2. `src/legal-methodology/domain/legal_methodology.schema.json` remains the sole
   domain-contract location. The two older JavaScript validator stacks and three
   duplicate schema layouts were removed from the final tree; they remain recoverable
   from Git history.
3. The old download queue and `.mjs` controlled-fetch scripts were not retained
   because the current Python fetch/build path and machine-recorded download manifest
   supersede them.
4. The old branch's additional source candidates were not silently promoted into the
   current source registry. Their URLs and metadata still require current-policy
   verification and can be migrated in a separate source-admission change.
5. Empty runtime directories `raw`, `logs`, and `quarantine` keep placeholders;
   `.gitkeep` files were removed from populated directories and from
   `approved-methodologies` so governance checks cannot mistake a placeholder for an
   approved rule.

## Effective state after consolidation

- Real normalized documents: 8
- Real structural chunks: 373
- BM25 build: present and non-empty
- Automated provisional rules: 1
- Dense semantic vector index: absent
- Recorded baseline/treatment evaluation: absent
- Skill status: `non_runnable`
- Production feature flags: all `false`

This consolidation does not claim that Task 2 is complete and does not enable or
modify any production integration.
