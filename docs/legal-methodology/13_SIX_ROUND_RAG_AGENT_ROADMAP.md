# Six-Round RAG And Agent Design Roadmap

Status: active planning note after Round 8

This roadmap converts the legal-methodology agents from source skeletons and
isolated previews into a consistent, rights-gated, structure-aware RAG system.
It does not authorize production use. Every runnable agent remains explicit
selection only, returns only `MethodologyResult`, and cannot provide current-law
conclusions by itself.

## Non-Negotiable Corpus Rule

Academic research use may justify metadata collection, citation maps, source
summaries, and short quotation review, but it does not automatically authorize
full-text mirroring. Full-text mirroring is allowed only when one of the
following is true:

1. the source is public domain;
2. the source is official-public and suitable for local corpus processing;
3. the source is clearly reusable under an explicit license;
4. the user supplies the text and records permission for local processing.

Commercial books, paywalled articles, law-firm memoranda, modern interviews,
modern media pages, and copied web essays remain citation-only until a rights
review upgrades them.

## Round 9 - Born Method Bridge

Goal: strengthen Born from an official arbitration-source preview into a better
methodology agent without ingesting copyrighted Born texts.

Required work:

- Add at least three more exact Born support leads with verified locators.
- Add official or public-domain arbitration case/source leads for enforcement,
  separability, competence-competence, interim measures, and tribunal procedure.
- Keep Born-authored treatises, firm pages, lectures, and interviews
  citation-only unless reuse rights are explicit.
- Add a Born method-bridge report that distinguishes:
  - official arbitration rules text;
  - current-law provider candidates;
  - Born-method metadata leads;
  - not-ingestable copyrighted source leads.
- Add evaluation cases for non-signatory, seat, enforcement forum, emergency or
  interim measures, and tribunal procedural discretion.

Acceptance gates:

- No copyrighted Born-authored full text in normalized corpus.
- Every Born chunk traces to official-public/public-domain source text.
- Evaluation still has full citation traceability.
- Router keeps Born `isolated_preview_only`.

## Round 10 - Lipton Official Corporate Governance Corpus

Goal: build Lipton's official-source foundation without mirroring Wachtell or
commercial materials.

Required work:

- Resolve exact official locators for Moran, Unocal, Revlon, and at least one
  later Delaware doctrine source.
- Download only official court PDFs or public-domain/government sources if
  rights allow.
- Normalize into structure-aware sections:
  - board authority;
  - takeover threat;
  - defensive measure;
  - proportionality / enhanced scrutiny;
  - sale-of-control posture;
  - disclosure / tender-offer process;
  - shareholder treatment;
  - board record and process.
- Build semantic chunks and BM25 + local LSA/SVD index.
- Generate `lipton-isolated-skill-run.json` and verifier.

Acceptance gates:

- At least six source leads remain in the manifest.
- At least four official/public-domain full-text sources are normalized before
  Lipton can become `isolated_preview_only`.
- Wachtell memos stay citation-only unless rights are explicit.

## Round 11 - Takano Criminal Procedure Corpus

Goal: build a Japanese criminal procedure and trial-technique source foundation
without mirroring modern interviews or copyrighted lecture text.

Required work:

- Verify exact Japanese Law Translation locators for criminal procedure,
  evidence, detention/interrogation, and lay judge trial materials.
- Normalize only official-public legal texts first.
- Keep Takano interviews, books, lectures, and news/media pages citation-only
  unless rights allow.
- Structure chunks by:
  - defense theory;
  - burden and standard of proof;
  - witness credibility;
  - interrogation and confession risk;
  - detention and bail posture;
  - cross-examination planning;
  - courtroom sequencing;
  - reasonable doubt.

Acceptance gates:

- Takano cannot be promoted until at least three official/public full-text
  sources are normalized and evaluation cases pass traceability checks.

## Round 12 - Zhang Sizhi Rights And Procedure Corpus

Goal: create a cautious rights-and-procedure agent where most materials may
remain citation-only.

Required work:

- Replace broad source leads with exact locators for interviews, case materials,
  memorial archives, and bibliographic entries.
- Identify public-domain or official case/background materials that can be
  mirrored.
- If full text is not reusable, build a citation-only source graph and do not
  generate RAG chunks from it.
- Structure any authorized source text by:
  - defense rights;
  - procedural objections;
  - factual restoration;
  - state-power constraints;
  - record preservation;
  - appeal posture;
  - professional ethics;
  - legal/political boundary.

Acceptance gates:

- No modern Chinese media/interview/book full text is mirrored without rights.
- If insufficient full text exists, Zhang remains blocked with a strong
  metadata/citation graph rather than a weak RAG agent.

## Round 13 - Brandeis Source-Density Repair

Goal: reduce reliance on curated method notes and improve primary-source
traceability.

Required work:

- Split Brandeis sources into:
  - direct primary/public-domain text;
  - official/public legal text;
  - secondary or curated method notes;
  - quarantined legacy claims.
- Add source-density metrics per MethodologyResult finding.
- Add retrieval penalties for curated notes when primary text is available.
- Rebuild chunks so headings reflect source family and method axis.

Acceptance gates:

- Brandeis remains useful for empirical-premise review but cannot quote curated
  notes as primary text.
- Evaluation reports primary-source density and note-dependence rate.

## Round 14 - Unified Agent Contract V2

Goal: unify all runnable methodology agents under a stronger semantic-RAG and
agent-design contract.

Required work:

- Define `isolated_preview_agent_contract_v2`.
- Define a shared chunk schema:
  - source_id;
  - chunk_id;
  - expert_id;
  - source_family;
  - rights_status;
  - structure_axis;
  - section_title;
  - locator;
  - normalized_sha256;
  - raw_sha256 where available;
  - current_law_authority=false for methodology corpora.
- Define a shared evaluation suite:
  - recall@5;
  - MRR@10;
  - citation traceability;
  - source-family correctness;
  - rights-status correctness;
  - forbidden-field absence;
  - current-law separation.
- Add router tests that distinguish:
  - runnable isolated preview agents;
  - blocked metadata-only agents;
  - production current-law providers.

Acceptance gates:

- No methodology agent is automatically invoked.
- No methodology agent writes `final_answer`, `legal_conclusion`, or
  `binding_law`.
- Every runnable agent has normalized text before chunks, chunks before index,
  and source-map before isolated run.
- Production legal answer path remains unchanged.
