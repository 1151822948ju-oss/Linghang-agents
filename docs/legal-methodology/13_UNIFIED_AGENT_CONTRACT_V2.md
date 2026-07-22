# Unified Isolated Preview Agent Contract V2

Contract id: `isolated_preview_agent_contract_v2`

Round 13 strengthens the earlier isolated-preview contract without enabling production use.
Every methodology agent remains explicit-selection-only and may return only `MethodologyResult`.

## Required Chunk Fields

| Field | Requirement |
|---|---|
| `source_id` | Required on every retrievable methodology chunk. |
| `chunk_id` | Required on every retrievable methodology chunk. |
| `expert_id` | Required on every retrievable methodology chunk. |
| `source_family` | Required on every retrievable methodology chunk. |
| `rights_status` | Required on every retrievable methodology chunk. |
| `structure_axis` | Required on every retrievable methodology chunk. |
| `section_title` | Required on every retrievable methodology chunk. |
| `locator` | Required on every retrievable methodology chunk. |
| `normalized_sha256` | Required on every retrievable methodology chunk. |
| `raw_sha256` | Required on every retrievable methodology chunk. |
| `current_law_authority` | Required on every retrievable methodology chunk. |

## Required Evaluation Gates

- citation traceability must remain complete for recorded retrieval outputs.
- rights status must be present on each retrievable chunk.
- `current_law_authority` must be `false` for methodology chunks.
- no isolated result may contain `final_answer`, `legal_conclusion`, or `binding_law`.
- router entries must remain explicit-selection-only and production disabled.

## Chain Boundary

```text
current-law provider -> selected methodology agent -> MethodologyResult -> Linghang final composer
```

The methodology agent never replaces current-law retrieval and never writes the user-facing legal conclusion.
