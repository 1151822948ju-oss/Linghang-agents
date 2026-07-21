# Brandeis corpus v0.2 coverage report

**Generated:** 2026-07-21
**Scope:** isolated Brandeis methodology RAG expansion; production integration remains disabled.

## Inventory

| Measure | Count |
|---|---:|
| Registered candidates | 30 |
| Normalized sources in RAG | 30 |
| Full-text ingested sources retained from v0.1 | 8 |
| Curated method notes added for v0.2 | 22 |
| Chunks | 591 |
| S1 core primary/archive candidates | 12 |
| S2 case-result candidates | 10 |
| S4 secondary/context/critique candidates | 8 |

## Added Method Axes

v0.2 adds source-note coverage for privacy contextualism, constitutional avoidance,
institutional experimentation, institutional authority, professional responsibility,
archive navigation, and social-science caution. These notes are intentionally marked
as `curated_method_note_usable` rather than full-text ingestion.

## Boundary

The Brandeis agent remains an isolated methodology agent. It may identify social
fact premises, institutional competence questions, and evidence gaps. It may not
provide current law conclusions, final answers, or binding-law claims without a
separate current-law retrieval layer.
