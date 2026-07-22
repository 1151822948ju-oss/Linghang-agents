# Round 16 effectiveness and source intake report

**Generated:** 2026-07-23T03:40:00+00:00
**Scope:** isolated preview only; production integration remains disabled.

## Main diagnosis

Round 16 moves the audit from small keyword retrieval to realistic user questions and dry-run methodology output. The weak point is no longer basic chunk validity; it is whether retrieved material changes the agent's legal intake behavior.

## Effectiveness summary

| Corpus | Sources | Chunks | Axes | Method chunk share | Cases | Axis hit@5 | Family hit@5 | Dry-run output | Risks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| brandeis | 32 | 918 | 10 | 0.3834 | 3 | 1.0 | 1.0 | 1.0 | none |
| marshall | 11 | 808 | 6 | 0.8676 | 3 | 1.0 | 1.0 | 1.0 | none |
| born | 10 | 419 | 9 | 0.0907 | 3 | 1.0 | 1.0 | 1.0 | method_material_share_below_25_percent |
| lipton | 14 | 778 | 9 | 0.2571 | 3 | 1.0 | 1.0 | 1.0 | none |
| takano | 19 | 2307 | 6 | 0.1131 | 3 | 1.0 | 1.0 | 1.0 | method_material_share_below_25_percent |
| zhang_sizhi | 9 | 434 | 8 | 0.4677 | 3 | 1.0 | 1.0 | 1.0 | none |

## Source intake priorities

| Priority | Agent | Source | Mode | Fills gap |
|---|---|---|---|---|
| P1 | marshall | Who Was Thurgood Marshall? | approved_for_download (authorized overlay) | Marshall currently has only case-result opinions; needs institutional strategic-litigation context. |
| P1 | marshall | Justice Thurgood Marshall Profile - Brown v. Board of Education Re-enactment | approved_for_download (authorized overlay) | Adds official context for Marshall's civil-rights litigation role without treating biography as method proof. |
| P1 | marshall | Thurgood Marshall | approved_for_download (authorized overlay) | Adds downloadable official context on Houston-to-Marshall litigation strategy lineage. |
| P1 | marshall | Thurgood Marshall as an Advocate | approved_for_download (authorized overlay) | Adds advocacy-method framing around case selection, record building, and oral argument. |
| P1 | marshall | Brown v. Board of Education appellate brief | approved_for_download (authorized overlay) | Adds a primary litigation record showing how social-science evidence was organized for Brown. |
| P1 | marshall | Brown v. Board of Education transcripts | approved_for_download (authorized overlay) | Adds oral-argument transcript material for issue clarification and rebuttal method. |
| P1 | born | Gary Born public profile and publication metadata | approved_for_download (authorized overlay) | Born main corpus is official rules-heavy; this identifies author-method publications for licensed/manual intake. |
| P1 | born | International Arbitration and Forum Selection Agreements drafting/enforcing book note | approved_for_download (authorized overlay) | Points to clause-drafting methodology without ingesting copyrighted book text. |
| P1 | born | Korean Commercial Arbitration Board interview with Gary Born | approved_for_download (authorized overlay) | Adds direct interview material on advocacy discipline, weak issues, and international arbitration practice. |
| P1 | born | Global Trends in International Arbitration | approved_for_download (authorized overlay) | Adds Born-authored method context on arbitration enforceability, institutional resistance, and cross-border planning. |
| P1 | born | Gary Born delivers lecture on international arbitration | approved_for_download (authorized overlay) | Adds lecture-level framing of what international arbitration is for and how its objectives shape analysis. |
| P2 | born | International Arbitration: Cases and Materials by Gary Born | approved_for_download (authorized overlay) | Adds cases-and-materials method metadata to separate doctrinal learning from operational arbitration rules. |
| P2 | born | International Commercial Arbitration by Gary Born | approved_for_download (authorized overlay) | Adds treatise-level method metadata for the full arbitration lifecycle: agreement, procedure, award, and enforcement. |
| P1 | lipton | 1980s: The Takeover Era & Lipton's Poison Pill | approved_for_download (authorized overlay) | Adds method-history context for why the poison pill was framed as board leverage and anti-coercion. |
| P2 | lipton | Pills, Polls, and Professors Redux | approved_for_download (authorized overlay) | Adds later Lipton reflection lead; do not ingest full paper until license/reuse is resolved. |
| P1 | takano | Defense Lawyers and Lay Judges in Japanese Criminal Justice | approved_for_download (authorized overlay) | Adds Takano-specific lay-judge and trial-advocacy context; secondary, not current law. |
| P1 | takano | Japan's Hostage Justice System | approved_for_download (authorized overlay) | Adds detention, bail, and coerced-confession context for Takano-style interrogation and counsel-access methods. |
| P1 | takano | Abolishing Japan's Hostage Justice System | approved_for_download (authorized overlay) | Adds Takano-specific public explanation of challenging judges, detention, and hostage-justice practice. |
| P1 | takano | Right Against Interrogation Society | approved_for_download (authorized overlay) | Adds current Takano-led institutional method context for refusing interrogation and protecting silence. |
| P1 | takano | Right Against Interrogation Society founding note | approved_for_download (authorized overlay) | Adds Japanese-language method framing for making the right against interrogation operational. |
| P1 | takano | Open the interrogation room door | approved_for_download (authorized overlay) | Adds downloadable Japanese materials on interrogation visibility and counsel-presence context. |
| P1 | takano | RAIS practical manual | approved_for_download (authorized overlay) | Adds operational defense steps for realizing the right against interrogation in live client representation. |
| P1 | takano | RAIS special seminar report | approved_for_download (authorized overlay) | Adds Takano's RAIS founding-purpose explanation and practice-manual teaching context. |
| P1 | takano | CALL4 story on challenging hostage justice | approved_for_download (authorized overlay) | Adds Takano narrative material on client dignity, courtroom language, and long-term challenge to hostage justice. |
| P1 | takano | RAIS launch coverage | approved_for_download (authorized overlay) | Adds RAIS declaration summary on why recording alone does not protect silence. |
| P1 | takano | RAIS FCCJ press conference note | approved_for_download (authorized overlay) | Adds RAIS press-conference material on silence, refusal of interrogation, and hostage justice questions. |
| P2 | takano | Encountering criminal defense counsel | approved_for_download (authorized overlay) | Adds practitioner reflection on Takano office method, client dignity, and RAIS practice uptake. |
| P1 | takano | Hostage justice constitutional pleading | approved_for_download (authorized overlay) | Adds a litigation record for transforming hostage-justice critique into constitutional/legal propositions. |
| P1 | zhang_sizhi | Exclusive Interview with Zhang Sizhi: What it Means to be a Lawyer | approved_for_download (authorized overlay) | Direct Zhang method interview lead; should be reviewed before full-text mirroring. |
| P1 | zhang_sizhi | Interview with Zhang Sizhi: independent spirit and free thought | approved_for_download (authorized overlay) | Adds long-form Chinese interview material on professional stance, public-power opposition, and factual reconstruction. |
| P1 | zhang_sizhi | Zhang Sizhi and the restoration of the lawyer system | approved_for_download (authorized overlay) | Adds method-history context on limited defense, political pressure, and the practical meaning of speaking in court. |
| P1 | brandeis | The Brandeis Brief | approved_for_download (authorized overlay) | Brandeis corpus needs the actual brief method source, not only opinions describing it. |
| P2 | brandeis | Revisiting the Brandeis Brief | approved_for_download (authorized overlay) | Adds method-history framing for social/economic evidence and its limits. |

## Dry-run examples

### marshall

- Question: A public-interest group has many unequal-treatment victims. Which case should be brought first to build a record instead of losing on a broad claim?
- Top chunk: `marshall-round16-lead-003-s4-c5`
- Axis / family: `record_building_intangible_harm` / `official_biographical_strategy_context`
- Agent should add: test-case sequence, record-building, remedy ladder
- Boundary: Retrieved methodology sources are not current-law authority; final answer must still call jurisdiction-specific law providers.

### born

- Question: A small exporter signed a cross-border contract with a vague arbitration clause. What should be checked before deciding where to sue or arbitrate?
- Top chunk: `born-round7-002-s21-c1`
- Axis / family: `arbitration_agreement_referral` / `official_instrument`
- Agent should add: clause validity, seat or rules, court referral
- Boundary: Retrieved methodology sources are not current-law authority; final answer must still call jurisdiction-specific law providers.

### zhang_sizhi

- Question: 家属说律师迟迟见不到当事人，也拿不到案卷。领航应该怎样把这个问题转成程序权利和证据缺口？
- Top chunk: `zhang-sizhi-round12-003-s1-c13`
- Axis / family: `record preservation` / `primary_defense_record`
- Agent should add: 会见, 阅卷, 程序异议
- Boundary: Retrieved methodology sources are not current-law authority; final answer must still call jurisdiction-specific law providers.

