# Document Authority and Automated State Policy

**Version:** 1.0.0 — Task 1 execution baseline.

1. This policy governs deterministic engineering and source-policy gates in this isolated lab. `AGENTS.md` remains the controlling safety instruction; no gate may fabricate rights, reviewer identity, approval, or current-law authority.
2. `docs/legal-methodology/00`–`10` remain design references. Historical phrases requiring human review are retained for provenance; automated gates may quarantine incomplete records but never convert AI-derived candidates into approved methodology rules.
3. `docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md` is the sole human-readable progress tracker. The root `11_TASK_PROGRESS_TRACKER.md` is a deprecated archive pointer.
4. `project-state/legal-methodology-state.json` is the sole machine-readable project state and is validated by its companion schema.
5. Repository presence, fixture success, and structural validation are distinct from source-policy eligibility, verified rules, runnable skills, and production enablement.
6. Every automated gate records a ruleset version, run identifier, outcome, reproducibility signal, and inputs. Missing evidence defaults to `quarantined`; quarantine is an engineering state, not an approval.
7. Source policy status and processing state are separate. `metadata_only`, `citation_only`, `restricted`, `unknown`, `quarantined`, and `revoked` never allow full-text chunking or indexing.
8. `production_enabled` is independent and false for every expert in this task.
