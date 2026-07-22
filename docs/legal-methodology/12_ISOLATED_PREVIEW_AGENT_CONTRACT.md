# Isolated Preview Agent Contract

Contract id: `isolated_preview_agent_contract_v1`

This contract defines the minimum engineering and governance boundary for a legal methodology agent to run as an isolated preview inside the legal-methodology experiment. It does not approve production use.

## Required Boundary

1. The agent may run only after explicit user or frontend selection.
2. The agent must never be automatically invoked from inferred intent.
3. A current-law provider remains primary for jurisdiction-specific law.
4. The methodology agent may return only `MethodologyResult`.
5. Every methodology observation must be traceable to `source_id`, `chunk_id`, and locator.
6. Every source used for retrieval must have a recorded source rights status.
7. Normalized source text must exist before any semantic chunk is generated.
8. Semantic chunking must follow structure understanding, not raw token splitting.
9. The router must block production use and block skeleton agents.
10. The agent cannot provide a current legal conclusion by itself.

## Required Artifacts

Each isolated preview agent must provide:

| Artifact | Requirement |
|---|---|
| `agent-card.json` | Records explicit selection, production disabled, output contract, retrieval stack, and this contract id. |
| `SKILL.md` | States isolated-only role, current-law boundary, prohibited outputs, and MethodologyResult-only output. |
| `source-map.real-corpus.json` | Maps source IDs to chunk IDs and marks `current_law_authority=false`. |
| Sources manifest | Lists source metadata, canonical URLs, and processing status. |
| Rights review manifest | Records rights status and download/full-text decision. |
| Normalized text | Exists before chunking and is reproducible from rights-reviewed sources. |
| Structure-analysis report | Records the structure-understanding pass used before chunking. |
| Semantic chunks | Carry source ID, chunk ID, locator, rights status, and chunking pipeline version. |
| Retrieval index | Includes BM25 and local LSA/SVD build manifests. |
| Evaluation result | Records baseline/treatment outputs, traceability, unsupported assertion count, and production flags. |
| Isolated MethodologyResult | Contains no `final_answer`, `legal_conclusion`, or `binding_law`. |
| Router registry | Marks the agent `isolated_preview_only` and production disabled. |
| Machine state and tracker | Record current phase, contract id, and remaining disabled agents. |
| Governance tests | Enforce this contract offline and deterministically. |

## Production Block

Passing this contract means only:

```text
explicit selection -> isolated retrieval -> MethodologyResult
```

It never means:

```text
automatic trigger -> current-law conclusion -> production answer
```

Current-law retrieval, final answer composition, and legal conclusion generation remain outside the methodology agent.
