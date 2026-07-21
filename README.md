# Linghang Legal Methodology Lab

This repository is the isolated research and engineering workspace for the
Linghang legal-methodology agents. It is not the Linghang production system.

## Current pilot state

The Brandeis pilot currently contains eight normalized public documents, 373
traceable chunks, a non-empty BM25 build, and one low-confidence
`automated_provisional` methodology rule. Semantic embeddings, a dense vector
index, recorded baseline/treatment evaluation, and `isolated_runnable` status
remain incomplete. All production feature flags remain disabled.

## Canonical project files

- Human-readable progress: `docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md`
- Machine-readable state: `project-state/legal-methodology-state.json`
- Domain contracts: `src/legal-methodology/domain/legal_methodology.schema.json`
- Shared RAG primitives: `src/legal_methodology/rag_engine.py`
- Branch consolidation record: `reports/BRANCH_CONSOLIDATION_AUDIT.md`

## Verification

```bash
python3 tests/test_brandeis_manifest.py
python3 tests/test_automated_governance.py
python3 tests/test_shared_rag.py
python3 tests/test_project_state_consistency.py
python3 tools/verify_brandeis_offline_artifacts.py
python3 tools/verify_automated_governance.py
```
