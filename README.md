# Linghang Legal Methodology Lab

Offline data contracts for the isolated legal-methodology research lab. This repository contains no network client, production integration, or runtime dependency.

## Contracts

- JSON Schema documents are in `schemas/`.
- TypeScript declarations are in `src/contracts.d.ts`.
- Dependency-free offline validators are in `src/contracts.js`.
- Legal and illegal fixture tests are in `test/contracts.test.js`.

The source-manifest contract adds `research_internal_fulltext` as a rights status and `approved_for_research_processing` as a review status. Internal full text requires that review status and `processing_allowed: true`; downloaded material additionally requires explicit download permission.

## Test

```bash
npm test
```
