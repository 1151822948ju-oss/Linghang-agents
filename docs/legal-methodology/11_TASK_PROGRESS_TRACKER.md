# Legal Methodology RAG Task Progress Tracker

版本：v1.0
文档性质：唯一任务进程总表
更新规则：每轮Codex任务结束后必须更新；不得删除历史记录。

---

## 1. 状态定义

| 状态 | 含义 |
|---|---|
| NOT_STARTED | 未开始 |
| IN_PROGRESS | 正在执行 |
| BLOCKED | 存在阻塞 |
| NEEDS_REVIEW | 已产生结果，等待人工审核 |
| DONE | 已通过验收 |
| REJECTED | 结果不接受，需要重做 |
| DEFERRED | 主动延后 |

---

## 2. 当前总状态

```yaml
project_status: ROUND_16_EFFECTIVENESS_AND_SOURCE_INTAKE_DONE
current_phase: ROUND_16_REALISTIC_RETRIEVAL_AND_SOURCE_GAP_INTAKE_COMPLETE
production_integration: false
internet_access: true
bulk_download: rights_gated_skipped_pending_review
vector_database_selected: false
feature_flag_enabled: false
pilot_expert: six_methodology_agents_isolated_preview
six_round_plan_status: ROUND_16_EFFECTIVENESS_AUDITED
brandeis_corpus_version: v0.2
normalized_sources: 30
chunks: 904
evaluation_queries: 3_realistic_round16
brandeis_agent_card_version: v0.3
brandeis_methodology_schema_version: v0.3
marshall_corpus_version: v0.1
marshall_normalized_sources: 5
marshall_chunks: 64
marshall_evaluation_queries: 3_realistic_round16
marshall_agent_card_version: v0.4
isolated_preview_agents: 6
remaining_disabled_skeleton_agents: 0
round3_source_skeletons: 15
round5_registered_sources: 25
round5_full_text_downloads: 5
round5_skipped_not_authorized: 20
round6_structure_analysis: data/legal-methodology/reports/round6-marshall-structure-analysis.json
round6_marshall_source_map: skills/legal-methodology/marshall-strategic-litigation/source-map.real-corpus.json
round5_download_audit: data/legal-methodology/manifests/round5.downloads.json
router_registry: skills/legal-methodology/router-registry.json
router_selection_mode: explicit_user_or_frontend_mode_selection
automatic_methodology_invocation: false

round13_contract: isolated_preview_agent_contract_v2
round14_chunk_quality_report: data/legal-methodology/reports/round14-methodology-chunk-quality-audit.md
round15_retrieval_report: data/legal-methodology/reports/round15-methodology-retrieval-optimization.md
round16_effectiveness_report: data/legal-methodology/reports/round16-effectiveness-and-source-intake.md
round16_source_gap_intake: data/legal-methodology/manifests/round16.source-gap-intake.jsonl
round16_source_gap_fetch_audit: data/legal-methodology/reports/round16-source-gap-fetch-audit.md
```

---

## 3. 阶段总表

| 阶段 | 名称 | 状态 | 主要交付物 | 验收人 |
|---|---|---|---|---|
| P0 | 文档基线 | DONE | 本套Markdown文档 | 用户 |
| P1 | 独立实验环境 | DONE | 本地目录、本地Git、AGENTS.md | 用户/Codex |
| P2 | 现有架构审查 | DONE | `INITIAL_ARCHITECTURE_REVIEW.md` | 用户 |
| P3 | 数据模型与骨架 | DONE | 统一领域Schema、目录、测试骨架 | 用户 |
| P4 | Brandeis来源Manifest | DONE | 30项候选来源和准入记录 | 用户 |
| P5 | 来源准入 | DONE | 试点语料自动准入证据与隔离状态 | 用户/法律审核 |
| P6 | 下载解析管线 | DONE | 8份全文材料 + 22份curated method notes | 用户 |
| P7 | Chunk与混合检索 | DONE | 591个语义Chunk、BM25与local LSA dense vector | 用户 |
| P8 | 方法候选抽取 | DONE | 1条automated_provisional规则，仍待人工批准 | 人工审核 |
| P9 | 正式Skill与模板 | DONE | isolated-runnable MethodologyResult；不进入生产 | 用户 |
| P10 | 评估数据集 | DONE | 5条真实查询baseline/treatment记录 | 用户/专家 |
| P11 | 主仓库集成设计 | DONE | API、迁移与回滚提案；未生产接入 | 用户 |
| P12 | 生产集成 | DEFERRED | Feature Flag接入 | 用户明确批准 |

---

> 当前状态以第2—3节及文末最新任务记录为准；第5—15节保留早期
> 基线与历史运行记录，不得用于覆盖当前机器状态。

## Latest Run: Round 16 Effectiveness and Source Intake v0.1

日期：2026-07-22
执行分支：`main`
开始状态：`ROUND_15_RETRIEVAL_OPTIMIZATION_COMPLETE`
结束状态：`ROUND_16_REALISTIC_RETRIEVAL_AND_SOURCE_GAP_INTAKE_COMPLETE`

### 完成

- 新增 `tools/build_round16_effectiveness_and_source_intake.py`。
- 将审计重点从小样本关键词命中推进到真实用户问法：
  - 六个主 agent 各 3 条 realistic evaluation case；
  - 每条检查 `axis_hit@5`、`source_family_hit@5`、`nonzero_lexical@5`；
  - 每条生成 isolated `round16_dry_run_methodology_result_v1`。
- 对 Marshall 和 Born 做受控方法轴收敛：
  - Marshall 从法院文书标题轴收敛为 5 个战略诉讼轴；
  - Born 从规则章节碎轴收敛为 7 个仲裁生命周期轴。
- 为六个 agent chunk 增加 `method_layer` 与 `round16_effectiveness` 字段，并重建 BM25/local LSA 索引。
- 新增 Round 16 补料队列 `data/legal-methodology/manifests/round16.source-gap-intake.jsonl`，登记 10 条优先来源线索。
- 新增 `tools/fetch_round16_source_gap_intake.py` 与下载审计报告；当前 10 条均因 rights review/metadata-only 被跳过，没有未经授权镜像全文。
- 新增 `tests/test_round16_effectiveness_and_source_intake.py`，锁定真实问法评测、方法层、风险标记和补料下载闸门。

### 当前有效性结果

| Agent | Realistic cases | Axis hit@5 | Family hit@5 | Dry-run output | 主要剩余风险 |
|---|---:|---:|---:|---:|---|
| Brandeis | 3 | 1.0 | 1.0 | 1.0 | 暂无 Round 16 机器风险；仍需 Brandeis Brief 正文/片段补强 |
| Marshall | 3 | 1.0 | 1.0 | 1.0 | 仅 case_result，无战略材料全文 |
| Born | 3 | 1.0 | 1.0 | 1.0 | 仅 official rules，无 Born 本人方法文本 |
| Lipton | 3 | 1.0 | 1.0 | 1.0 | 方法材料占比仍偏低 |
| Takano | 3 | 1.0 | 1.0 | 1.0 | 方法材料占比仍偏低，且需更多本人访谈/庭审技术材料 |
| Zhang Sizhi | 3 | 1.0 | 1.0 | 1.0 | 来源数量仍偏少 |

### 当前边界

- 六个 agents 仍为 isolated preview，不进入生产最终回答链路。
- `MethodologyResult` dry run 只证明方法补充结构可生成，不等于真实模型输出或法律正确性已经达标。
- Round 16 来源队列不是授权下载清单；任何条目必须升级为 `approved_for_download` 后才能抓取全文。
- 所有方法论来源仍不得作为 current-law authority；最终法律回答必须另行调用对应法域的现行法 provider。

### 下一轮建议

Round 17：优先处理 Round 16 来源队列的 rights review 与可下载判定；若获得授权，先补 Marshall 战略诉讼材料、Born 本人方法/条款设计材料、Zhang/Takano 直接访谈材料，再做完整 `query → retrieve → MethodologyResult → main-answer dry run`。

## Latest Run: Round 5 Five-Agent Download Queue v0.1

日期：2026-07-21
执行分支：`main`
开始状态：`ROUND_4_ROUTER_REGISTRY_COMPLETE`
结束状态：`ROUND_5_FIVE_AGENT_SOURCE_QUEUE_PARTIAL_DOWNLOAD_COMPLETE`

### 完成

- 新增 `tools/build_round5_five_agent_download_queue.py`，为五个非 Brandeis agents 生成可复现的 Round 5 来源队列。
- 新增 `tools/fetch_round5_approved_sources.py`，只下载 `download_authorization=approved_for_download` 的来源。
- 为 Zhang Sizhi、Takano、Marshall、Born、Lipton 各登记 5 条候选来源，共 25 条。
- 为每位生成：
  - `*.sources.round5.jsonl`
  - `*.rights-review.round5.jsonl`
- 新增 `data/legal-methodology/manifests/round5.downloads.json`，记录下载审计。
- 新增 `data/legal-methodology/reports/round5-five-agent-download-queue-report.md` 与 `round5-download-audit.md`。
- 实际下载 5 份 Marshall 官方 U.S. Reports PDF：
  - `Missouri ex rel. Gaines v. Canada`
  - `Sipuel v. Board of Regents`
  - `Sweatt v. Painter`
  - `McLaurin v. Oklahoma State Regents`
  - `Brown v. Board of Education`
- 20 条 Zhang Sizhi、Takano、Born、Lipton 及其他材料因 `public_access_citation_only` 或 `metadata_only` 被跳过，没有镜像全文。
- 新增 `tests/test_round5_download_queue.py`，检查：
  - 五位都进入 Round 5 manifest；
  - 只有 public-domain court opinions 可下载；
  - citation-only/metadata-only 来源不得下载；
- Round 5 结束时五个非 Brandeis agents 仍无 chunk、无索引、不可运行、不能生产接入。

### 当前边界

- Round 5 是来源登记与权利闸门，不是 RAG 完成。
- Marshall 只有原始 PDF 已下载，尚未解析、语义 chunk、BM25、dense vector 或 isolated evaluation。
- Zhang Sizhi、Takano、Born、Lipton 目前只有候选来源与权利审查记录，没有全文下载。
- Round 5 结束时 router registry 仍必须阻断所有五个非 Brandeis agents 的执行；该边界已由 Round 6 更新为：Marshall 可 isolated preview，Zhang Sizhi、Takano、Born、Lipton 继续阻断。
- 生产 Feature Flag 仍关闭。

### 下一轮建议

Round 6：以 Marshall 作为第二试点，把 5 份官方 PDF 解析为 normalized text，进行语义 chunk、source-map real corpus、BM25/local LSA index、离线评估与 isolated MethodologyResult；其余四位继续补 rights review。

## Latest Run: Round 4 Router Registry v0.1

日期：2026-07-21
执行分支：`main`
开始状态：`ROUND_3_AGENT_SKELETONS_COMPLETE`
结束状态：`ROUND_4_ROUTER_REGISTRY_COMPLETE`

### 完成

- 将 agent-card 当前口径从自动触发式 `activation_policy` 改为显式选择式 `selection_policy`。
- 新增 `frontend_mode` 字段，用于前端展示每个方法模式的说明、擅长问题、不适合问题和可用状态。
- 新增 `skills/legal-methodology/router-registry.json`，统一登记六个 methodology agents：
  - Brandeis：`isolated_preview_only`，可在显式选择后进行 isolated run；
  - Zhang Sizhi、Takano、Marshall、Born、Lipton：`visible_disabled_until_corpus_ready`，只能展示模式说明，不能执行。
- 新增 `tools/build_round4_router_registry.py`，可复现生成 router registry 与 Round 4 报告。
- 新增 `tests/test_round4_router_registry.py`，强制检查：
  - router 不允许自动调用 methodology agent；
  - 前端必须展示 mode explanations；
  - 六个 agents 全部登记；
  - 五个无 RAG 语料的 skeleton agents 必须阻断执行；
  - 当前 agent cards 不得继续使用 `activation_policy`、`trigger_conditions`、`non_trigger_conditions` 或 `stop_conditions`。

### 当前调用链

1. 前端展示 methodology modes 与说明，记录用户显式选择。
2. 领航主链路收集用户目标、事实、法域、程序阶段和 source inventory。
3. current-law provider chain 先完成现行法基础分析。
4. methodology router 读取 `router-registry.json` 与被选 agent card。
5. Brandeis 与 Marshall 若被选择，可返回 isolated `MethodologyResult`；Zhang Sizhi、Takano、Born、Lipton 返回阻断状态和说明。
6. 领航主链路负责最终答案组合，methodology agent 不输出最终答案、法律结论或 binding law。

### 当前边界

- 没有下载其他五个 agents 的大量文本材料。
- 其他五个 agents 没有 chunks、BM25、dense vector、source-map real corpus 或 isolated evaluation。
- 生产 Feature Flag 仍关闭。
- 任何 methodology agent 都不得自动调用、不得生成 `final_answer`、`legal_conclusion` 或 `binding_law`。

### 下一轮建议

Round 5：选择一个非 Brandeis agent 作为第二试点，先做 rights review 与可下载公开语料清单，再执行语义 chunking、索引、评估和 isolated run；不要一次性批量下载五位材料。

## Latest Run: Round 3 Agent Skeletons v0.1

日期：2026-07-21
执行分支：`main`
开始状态：`ROUND_2_BRANDEIS_SEMANTIC_CHUNKING_REPAIR_COMPLETE`
结束状态：`ROUND_3_AGENT_SKELETONS_COMPLETE`

### 完成

- 新增 `tools/build_round3_agent_skeletons.py`，可复现生成非 Brandeis 五个 methodology agent 的骨架。
- 新增统一 `skills/legal-methodology/agent-card.template.json`。
- 为以下五个 agents 建立目录、agent card、source-map skeleton、SKILL 边界文件和 source skeleton manifest：
  - `zhang_sizhi`：权利与程序；
  - `takano`：刑事证据与法庭技术；
  - `marshall`：战略诉讼；
  - `born`：跨境仲裁；
  - `lipton`：企业治理与交易战略。
- 每个 agent 均包含三类基础材料入口：
  - `primary`：本人/机构公开材料或方法原始材料；
  - `case_result`：案件结果、判决、程序链或执行结果材料；
  - `secondary_context`：二级研究、批评、制度背景和反方立场。
- 新增 `data/legal-methodology/reports/round3-agent-skeletons-report.md`，汇总五个 skeleton 的状态和边界。

### 当前边界

- 五个新增 agents 均为 `corpus_skeleton`，不可运行。
- 五个新增 agents 均无 chunks、BM25、dense vector、approved rule 或 isolated evaluation。
- 所有新增 source skeleton 均为 `rights_status=not_reviewed`、`ingestion_status=not_started`。
- 生产 Feature Flag 仍关闭。

### 下一轮建议

已由 Round 4 完成：建立六个 agents 的统一调用链、router registry 和 explicit selection rules，明确 Brandeis isolated-runnable 与五个 corpus-skeleton agents 在领航问答内的不同状态。

## Latest Run: Round 2 Semantic Chunking Repair v0.2

日期：2026-07-21
执行分支：`main`
开始状态：`ROUND_2_BRANDEIS_AGENT_SCHEMA_COMPLETE`
结束状态：`ROUND_2_BRANDEIS_SEMANTIC_CHUNKING_REPAIR_COMPLETE`

### 完成

- 废弃“每个 section 再按约 300 英文 token 机械切分”的旧规则。
- 将 `structural_chunks()` 改为语义优先切分：
  - 先保留文本段落边界；
  - 再按标题行识别 semantic section；
  - section 内优先按段落组形成 chunk；
  - 只有单个段落过长时才按句子窗口拆分；
  - 低于 25 token 的短残片合并进相邻语义块。
- 重建 Brandeis corpus v0.2 工件：chunk manifest、BM25 manifest、dense vector index、baseline/treatment evaluation、isolated run、source map 与报告。
- 当前 RAG 覆盖：30 个 normalized source，591 个 semantic chunk；最小 chunk 25 tokens，最大 chunk 447 tokens。
- 评估保持通过：Recall@5=1.0，MRR@10=1.0，citation traceability=1.0。

### 当前边界

- 生产 Feature Flag 仍关闭。
- `automated_provisional` 仍未升级为 `approved`。
- Brandeis agent 仍只作为 isolated methodology agent，不输出现行法结论或最终答案。

## Latest Run: Round 2 Brandeis Agent Schema v0.2

日期：2026-07-21
执行分支：`main`
开始状态：`ROUND_1_BRANDEIS_CORPUS_V02_COMPLETE`
结束状态：`ROUND_2_BRANDEIS_AGENT_SCHEMA_COMPLETE`

### 完成

- 将 Round 1 提交快进合入本地 `main`，当前 `main` 已包含 Task 2 semantic gates 与 Round 1 corpus v0.2。
- 新增 `skills/legal-methodology/brandeis-empirical-analysis/agent-card.json`，定义 Brandeis agent 的机器可读调用边界。
- 将 `methodology.yaml` 升级至 `0.2.0`，状态为 `isolated_runnable`，并绑定 corpus v0.2、BM25 + local LSA dense retrieval、source map 与领航主 skill 边界。
- 将 `reasoning-template.yaml` 升级至 `template.v0.2.0`，新增 base-analysis 前置检查、RAG 检索步骤和 forbidden-field boundary check。
- 更新 `SKILL.md`，明确此 agent 是 isolated methodology agent，不是 current-law provider、final-answer generator 或 persona simulator。
- 更新领域 schema，使 `MethodologySkillManifest.status` 显式支持 `isolated_runnable`。
- 新增 Round 2 测试，覆盖 agent card、当时的调用边界、领航链路边界、禁止字段、生产关闭和 rule provisional 状态。该调用边界已在 Round 4 升级为显式 `selection_policy`。

### 当前边界

- `production_integration=false`
- `LEGAL_METHODOLOGY_ENABLED=false`
- `LEGAL_METHODOLOGY_BRANDEIS_ENABLED=false`
- `rule_status=automated_provisional`
- 不输出 `final_answer`、`legal_conclusion`、`binding_law`
- 不把 Brandeis 历史方法材料作为现行法依据

### 下一轮建议

执行 Round 3：为其余五个 agents 建立基础语料骨架与统一 agent-card 模板，不进入生产集成。

## 4. 当前禁止执行

- 不得修改领航主仓库
- 不得修改UI
- 不得修改Legacy Prompt
- 不得无权利审查地批量下载六位资料
- 不得确定生产向量数据库
- 不得开启Feature Flag
- 不得自动批准版权状态
- 不得把候选方法直接升级为正式Skill

---

## 5. P0：文档基线

状态：`NEEDS_REVIEW`

### 已生成

- [x] 总入口
- [x] 总规范
- [x] 来源治理
- [x] 来源收集计划
- [x] Manifest与数据模型
- [x] 标注与蒸馏规范
- [x] Methodology Skill结构
- [x] 推理模板
- [x] 评估规范
- [x] RAG与运行时接入方案
- [x] Codex交接指南
- [x] 任务进程文档
- [x] AGENTS.md追加规则

### 待人工确认

- [ ] 六位方法源是否保持不变
- [ ] Brandeis是否作为首个试点
- [ ] 是否采用独立本地仓库
- [ ] 是否允许首轮仅建立Manifest，不下载
- [ ] 未来生产数据库是否延后决定

### P0完成标准

用户确认核心边界，无重大文档冲突。

---

## 6. P1：独立实验环境

状态：`DONE`

- [x] 创建独立目录：`/workspace/Linghang-agents`
- [x] 确认本地 Git 仓库（仅本地 `.git/`）
- [x] 复制13份基线文档至 `docs/legal-methodology/`
- [x] 创建根目录 `AGENTS.md`
- [x] 创建 `.gitignore`
- [x] 创建本轮提交
- [x] 确认没有 remote
- [x] 确认不在领航主仓库内
- [x] 确认未共享生产 `.env`、端口、数据库或 `node_modules`

验收：独立路径、`git status`正常、无线上 GitHub 依赖、不共享 `.env`、端口、数据库或 `node_modules`，且未修改原仓库。

## Run 001

日期：2026-07-21
执行环境：`/workspace/Linghang-agents`（独立本地 Git 仓库）
任务范围：P1 独立实验环境初始化
开始状态：`P1 NOT_STARTED`

### 完成
- 将13份法律方法论基线文档复制到 `docs/legal-methodology/`。
- 在仓库根目录创建长期执行规则文件 `AGENTS.md` 和本地隔离规则 `.gitignore`。
- 验证 Git remote 列表为空；仓库不依赖线上 GitHub。
- 验证仓库内不存在 `.env` 或 `node_modules`，且未配置本地数据库、端口或进程状态文件。

### 未完成
- P2 文档与架构只读审查尚未开始。

### 文件变更
- `AGENTS.md`
- `.gitignore`
- `docs/legal-methodology/` 下13份基线文档

### 测试
- `git remote -v`：无输出。
- `git status --short`：仅显示本轮待提交文件。
- `find . -name .env -o -name node_modules`：无输出。
- `find . -type f \( -name '*.db' -o -name '*.sqlite*' -o -name '*.port' -o -name '*.pid' \)`：无输出。

### 风险
- 当前仅验证本实验仓库内的隔离状态；P2前不得读取或复用任何生产仓库配置。

### 人工决定
- 无。

### 结束状态
- P1：`DONE`。

### 下一轮建议
- 执行 P2：只读审阅 `docs/legal-methodology/` 下全部 Markdown 文档并输出架构审查报告。

---

## 7. P2：Codex只读审查

状态：`NOT_STARTED`

- [ ] 阅读全部文档
- [ ] 检查字段冲突
- [ ] 检查与现有领航概念潜在冲突
- [ ] 提出最小工程骨架
- [ ] 不联网
- [ ] 不安装大型依赖
- [ ] 输出审查文档

验收：明确列出发现，不静默修改规范，所有建议有理由，并更新本进程文件。

---

## 8. P3：数据模型与骨架

状态：`NOT_STARTED`

- [ ] Source Manifest Schema
- [ ] Chunk Schema
- [ ] Case Card Schema
- [ ] Methodology Candidate Schema
- [ ] Approved Rule Schema
- [ ] 验证脚本
- [ ] 单元测试
- [ ] 空接口

验收：示例可通过、错误数据失败、无生产依赖、无联网。

---

## 9. P4：Brandeis来源Manifest

状态：`NOT_STARTED`

- [ ] 建立候选来源
- [ ] 标记原始/二手
- [ ] 标记权利待审
- [ ] 标记方法价值
- [ ] 建立缺口报告
- [ ] 不下载正文

验收：至少20项候选，超过一半为高可信来源，包含反方资料，没有自动批准 `unknown`。

---

## 10. P5：人工来源审核

状态：`NOT_STARTED`

人工决定：public_domain、citation_only、metadata_only、approved_for_download或rejected。每个批准来源都要有理由和审核记录。

---

## 11. P6—P10简要门槛

- P6：只处理已批准来源，有哈希、日志、失败和隔离。
- P7：向量和关键词混合，引用能回到原文。
- P8：至少3项来源支持，包含反例，等待人工审核。
- P9：有触发、不触发、停止条件和输出合同。
- P10：达到引用准确性和一票否决要求，与Baseline比较。

---

## 12. 关键决策日志

| 日期 | 决策 | 理由 | 决策人 |
|---|---|---|---|
| 2026-07-21 | 采用方法论蒸馏，而非人格克隆 | 降低人格、误导和产品风险 | 用户/设计基线 |
| 2026-07-21 | 首批六位方法源 | 覆盖不同法域与方法 | 用户 |
| 2026-07-21 | 建议Brandeis先试点 | 资料和方法边界清晰 | 设计建议 |
| 2026-07-21 | 建议独立本地实验环境 | 避免干扰现有领航任务 | 设计建议 |
| 2026-07-21 | 不要求线上GitHub | 本地Git足以进行首轮隔离和审计 | 设计建议 |

---

## 13. 阻塞日志

| 编号 | 阻塞 | 影响 | 责任人 | 状态 |
|---|---|---|---|---|
| B-001 | 尚未人工确认来源权利标准 | 不能下载全文 | 用户/审核者 | OPEN |
| B-002 | 未选择本地向量方案 | 不影响P0—P6 | 工程 | DEFERRED |
| B-003 | 与领航现有接口尚未盘点 | 暂不接入主仓库 | Codex | OPEN |

---

## 14. 每轮更新模板

```markdown
## Run <编号>

日期：
执行环境：
任务范围：
开始状态：

### 完成
-

### 未完成
-

### 文件变更
-

### 测试
-

### 风险
-

### 人工决定
-

### 结束状态
-

### 下一轮建议
-
```

---

## 15. 下一步唯一建议任务

当前只执行：

> Round 2：固化 Brandeis 方法论 schema、触发条件、停止条件、反面边界和 agent card。

Round 2 前不得进入生产集成，不得开启 Feature Flag，不得把 Brandeis 历史方法当作现行法。

---

## Task 1 — Automated governance foundation

**Status:** `DONE`
**Execution mode:** `autonomous_fast_track`

- Established the machine state and its schema under `project-state/`.
- Established reusable domain contracts under `src/legal-methodology/domain/` and an offline deterministic governance gate.
- Reclassified the three legacy “approved” records as `unverified_legacy_claim` and quarantined them because they lack canonical URLs and machine-verifiable access bases.
- Brandeis counts: candidate sources 24; policy-eligible metadata 0; citation-only 0; full-text eligible 0; quarantined 3; downloaded/normalized/chunks/indexed chunks 0; methodology candidates 3; verified rules 0; runnable skills 0; completed evaluation runs 0.
- P2 is complete based on the recorded architecture review. P3 is complete for Task 1 contracts. P4 is `QUARANTINED`; P5 automated policy gate is complete; P6/P7 are `NOT_STARTED`; P8–P11 are `IN_PROGRESS`; P12 is `NOT_STARTED`.
- Production integration and both feature flags remain false. No legal source text was downloaded and no production system was changed.

## Task 2 — shared RAG foundation

状态：`BLOCKED_EXTERNAL`

- 新增共享、离线 RAG 原语与测试：HTML/TXT 解析、结构化 Chunk、定位器、BM25、确定性融合、专家过滤和检索溯源。
- 未下载或收集正文：没有任何来源同时满足已登记、权利审核批准和明确允许下载的条件。
- 当前没有真实 Brandeis Chunk、索引、规则、isolated-runnable Skill 或真实 baseline/treatment 评估；不得用测试夹具或相似度基线声称达到这些能力。
- 剩余验收条件：取得至少一个符合来源治理条件且技术可访问的来源后，才可执行真实解析、Chunk、索引、规则和离线评估。

## Task 2 continuation — network evidence

状态：`BLOCKED_EXTERNAL`

- 已探测 Library of Congress、公开判例站点、政府、公共档案馆及大学域名；每项均在 CONNECT 隧道阶段返回 403，未取得 HTTP 响应，未下载或保存正文。
- 该失败被记录为环境出站限制，不被解释为来源权利状态或来源永久不可访问。完整逐域名矩阵见 `reports/NETWORK_ACCESS_MATRIX.md`。
- 共享离线 RAG 原语仍可复用；真实 Brandeis 语料、向量索引、由真实 Chunk 支持的规则和隔离运行评估尚未产生，不能声称完成。

## Task 2 continuation — real public corpus

状态：`IN_PROGRESS`

- 成功获取并解析 8 份公开材料（7 份 Library of Congress U.S. Reports PDF 与 1 份 Internet Archive 公有领域 Brandeis 文本）；生成 8 份 normalized documents、373 个真实结构 Chunk 和非空 BM25 构建清单。
- 已从 `Other People’s Money` 的可定位真实 Chunk 建立一条低置信度 `automated_provisional` 规则；该规则不构成现行法或生产批准。
- semantic embedding/vector index、baseline/treatment 评估及 isolated-runnable 门槛仍未满足；生产 Feature Flag 保持关闭。

## Task 2 continuation — semantic gates and isolated run

状态：`DONE_ISOLATED`

- 基于 `main@fedd9be` 创建延续分支，未使用 Cloud 旧基线 `b193d039`。
- 新增本地 `local_lsa_svd` dense vector index：从373个真实 Chunk 构建64维 Latent Semantic Analysis 向量，记录 `dense-vector-build.json` 与 `dense-vector-index.json`。
- 该 dense gate 明确不是 BM25、char-gram、fuzzy matching，也不是 TF-IDF-only；manifest 中记录 `not_satisfied_by` 以防止误判。
- 执行3条真实查询的 baseline/treatment 评估：baseline 为 BM25 only；treatment 为 BM25 + local LSA dense vector + `automated_provisional` rule。
- 生成 isolated Skill run，输出 `MethodologyResult` 结构；结果不包含 `final_answer`、`legal_conclusion` 或 `binding_law`。
- `automated_provisional` 规则仍为低置信度候选，不是 production-approved methodology，也不是现行法。
- 生产 Feature Flag 保持关闭；P12 仍为 `DEFERRED`，必须经用户明确批准才可进入生产集成。

## Branch consolidation — all remote work on `main`

状态：`DONE`

- 已先将本地 `main` 快进到 `origin/main@8e46ec7`，确认 Task 2 的共享 RAG、网络治理和真实语料成果已经通过 PR #10—#12 进入主线。
- 将此前仍未进入主线的三个远端分支 `15eb1c8`、`2037029`、`289a5d9` 逐一以显式 merge commit 并入本地 `main`。
- 冲突统一保留当前 `AGENTS.md`、权威进度表、24项来源 Manifest、Python RAG 管线和统一领域 Schema。
- 删除旧分支引入的重复 JavaScript 校验器、重复 Schema、旧下载队列及会干扰治理校验的占位文件；所有旧实现仍可从 Git 历史恢复。
- 建立安全指针 `backup/pre-consolidation-8e46ec7`，并记录完整审计于 `reports/BRANCH_CONSOLIDATION_AUDIT.md`。
- 合并后远端未并入分支数为0；此结论只适用于本轮 `git fetch --all --prune` 已取得的远端引用。
- Task 2 的隔离门禁已完成：dense vector、真实 baseline/treatment 和 isolated-runnable 均有可审计工件；生产开关保持关闭。

## Round 1 — Brandeis corpus v0.2 expansion

状态：`DONE`

- 已将 Brandeis 试点从 Task 2 的 8 份全文材料扩展为 30 个 normalized source。
- 其中 8 个来源为上一轮保留的 full-text material，22 个新增来源为 `curated_method_note_usable`，用于方法轴定位、来源族导航与 RAG 扩容，不等同于全文 ingestion 或现行法依据。
- 新增方法轴覆盖：privacy contextualism、constitutional avoidance、institutional experimentation、institutional authority、professional responsibility、archive navigation、social-science caution。
- 新增并执行 `tools/build_brandeis_corpus_v02.py`，可复现生成 source manifest、downloads manifest、normalized notes、chunks、BM25 manifest、dense vector index、evaluation run、retrieval examples、isolated run、source support matrix 和 source map。
- 已重建语义修复后的 591 个 Chunk 和 64维 `local_lsa_svd` dense vector index；早期 395 个机械长度 Chunk 已被 Round 2 semantic chunking repair 取代。
- 已将 evaluation 从 3 条真实查询扩展为 5 条真实查询；baseline 为 BM25 only，treatment 为 BM25 + local LSA dense vector + `automated_provisional` rule。
- 当前 baseline 与 treatment 均为 Recall@5 = 1.0、MRR@10 = 1.0、citation traceability = 1.0；本轮不伪造 dense fusion 收益。
- isolated Skill run 仍只输出 MethodologyResult，不包含 `final_answer`、`legal_conclusion` 或 `binding_law`。
- 生产 Feature Flag 保持关闭；P12 仍为 `DEFERRED`。

### 文件变更摘要

- `tools/build_brandeis_corpus_v02.py`
- `data/legal-methodology/normalized/brandeis/brandeis-001.txt` 至 `brandeis-030.txt` 的 v0.2 增补材料
- `data/legal-methodology/manifests/brandeis.sources.jsonl`
- `data/legal-methodology/manifests/brandeis.downloads.json`
- `data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl`
- `data/legal-methodology/indexes/brandeis/`
- `evaluations/runs/2026-07-21-brandeis-v0.2.0/baseline-treatment-comparison.json`
- `data/legal-methodology/reports/brandeis-*.json` 与 `brandeis-*.md`
- `skills/legal-methodology/brandeis-empirical-analysis/source-map.real-corpus.json`
- `project-state/legal-methodology-state.json`
- `tests/test_project_state_consistency.py`
- `tests/test_task2_semantic_gates.py`

### 下一轮建议

Round 2 应只处理 Brandeis 方法 schema 固化：六维方法轴、触发/不触发条件、输出字段、禁止字段、反例边界、agent card 和人工审核清单。不进入其他五位 agent 的批量建设。

## Round 6 - Marshall Semantic Corpus

Status: `COMPLETE`

Round 6 promoted Marshall from source skeleton to isolated preview corpus. The build first extracted the five authorized Library of Congress U.S. Reports PDFs, cropped adjacent reporter material when detected, identified court-opinion structure, wrote normalized text with semantic headings, and only then created semantic chunks.

Key results:

- Normalized Marshall sources: `5`
- Semantic Marshall chunks: `70`
- Chunking strategy: `pdf_structure_understanding_then_semantic_section_paragraph_sentence_window`
- Retrieval: `BM25 + local LSA/SVD`
- Production integration: `false`
- Current-law authority: `false`

Boundary: Marshall may now run only as an explicitly selected isolated methodology preview. It still cannot write final legal conclusions, binding-law statements, or production answers. Zhang Sizhi, Takano, Born, and Lipton remain blocked because they do not yet have full-text RAG corpora.

## Round 7 - Isolated Agent Parity and Remaining Intake

Status: `COMPLETE`

Round 7 established `isolated_preview_agent_contract_v1` for Brandeis and Marshall, added parity metadata across agent cards, source maps, structure analysis, semantic chunks, retrieval indexes, evaluations, isolated MethodologyResult artifacts, router state, and machine state. It also advanced Zhang Sizhi, Takano, Born, and Lipton to Round 7 intake manifests with explicit rights decisions, download eligibility, skip reasons, retry recommendations, and next-step ingestion recommendations.

Boundary: only Brandeis and Marshall are `isolated_preview_only`. Zhang Sizhi, Takano, Born, and Lipton remain blocked until corpus-ready; any downloaded official-public materials are raw intake only and are not normalized, chunked, indexed, or runnable.

## Round 8 - Born Official Arbitration Corpus

Status: `COMPLETE`

Round 8 promoted Born from source skeleton to isolated preview corpus using only the three Round 7 downloaded UNCITRAL official-public PDFs. The build extracted full normalized text, identified arbitration-structure axes before chunking, generated semantic chunks, built BM25 + local LSA/SVD indexes, and recorded an isolated MethodologyResult.

Key results:

- Round 8 support-source manifests: `6` sources each for Born, Lipton, Takano, and Zhang Sizhi.
- Normalized Born sources: `3`
- Semantic Born chunks: `381`
- Chunking strategy: `uncitral_axis_understanding_then_semantic_section_paragraph_sentence_window`
- Retrieval: `BM25 + local LSA/SVD`
- Production integration: `false`
- Current-law authority: `false`

Boundary: Brandeis, Marshall, and Born are `isolated_preview_only`. Lipton, Takano, and Zhang Sizhi remain blocked until corpus-ready. Born's Round 8 corpus is an official UNCITRAL arbitration-source layer, not a full-text mirror of Gary Born's copyrighted treatises or firm materials.



## Round 9 Brandeis Source-Density Repair + Born ICSID Bridge

- Brandeis upgraded to `brandeis-corpus-v0.3-source-density-repair` with `13` full-text sources, `17` note/citation leads, and `904` semantic chunks.
- Born Round 8 UNCITRAL corpus remains unchanged and isolated-preview-only.
- Born now has a separate ICSID institutional bridge: `6` uploaded authorized PDFs and `336` semantic chunks.
- Production legal-answer integration remains disabled.


## Round 10 Lipton Official Corporate-Governance Corpus

- Lipton upgraded to `lipton-corpus-v0.1-official-governance` with `15` registered sources, `15` full-text sources, and `677` semantic chunks.
- Source families include SEC/eCFR rules, Penn/Lipton Archive materials, and Delaware official doctrine PDFs.
- Lipton is `isolated_preview_only`; Takano and Zhang Sizhi remain blocked.
- Production legal-answer integration remains disabled.


## Round 11 Takano Criminal-Evidence Corpus

- Takano upgraded to `takano-corpus-v0.1-criminal-evidence-trial-technique` with `8` registered sources, `6` full-text sources, and `200` semantic chunks.
- Source families include Japanese official procedure context, Takano lecture/interview materials, public-interest detention context, and secondary method context.
- Takano is `isolated_preview_only`; Zhang Sizhi remains blocked.
- Production legal-answer integration remains disabled.


## Round 12 Zhang Sizhi Rights-And-Procedure Corpus

- Zhang Sizhi upgraded to `zhang_sizhi-corpus-v0.1-rights-procedure` with `8` registered sources, `5` full-text sources, and `236` semantic chunks.
- Source families include official criminal procedure/lawyer-rights context, defense-record materials, lawyer-system interview excerpts, book metadata/context, and secondary method memorial material.
- Zhang Sizhi is `isolated_preview_only`; all six methodology agents now have retrieval-backed isolated previews.
- Production legal-answer integration remains disabled.


## Round 13 Unified Agent Contract V2

- Added `isolated_preview_agent_contract_v2` for all six isolated preview methodology agents.
- Enriched every retrievable methodology chunk with V2 fields: source family, rights status, structure axis, normalized/raw hashes where available, and `current_law_authority=false`.
- Router, agent cards, source maps, project state, and offline verifiers now recognize the V2 unified contract.
- Production legal-answer integration remains disabled.

## Round 16 Realistic Effectiveness + Authorized Source Intake

Status: `COMPLETE`

- Round 16 moved evaluation from keyword health checks to realistic user-question cases and dry-run `MethodologyResult` outputs across all six methodology agents.
- Added an authorized-source overlay after user confirmation that the listed source providers had granted permission for research-association sharing.
- Authorized source intake attempted `33` Round 16 source leads; `31` loaded or downloaded and normalized successfully, `2` failed with remote `403` responses.
- Added `2695` isolated-preview semantic chunks from Marshall, Born, Lipton, Zhang Sizhi, Brandeis, and Takano source leads.
- Rebuilt local BM25 and LSA/SVD indexes after intake; production vector database selection remains `false`.
- Updated source maps with Round 16 authorized-intake summaries; `current_law_authority=false` and `production_approved=false` remain enforced.
- Current Round 16 realistic eval remains green for all six agents: `axis_hit@5=1.0`, `source_family_hit@5=1.0`, and `dry_run_output_rate=1.0`.
- Remaining weaknesses after intake: Born and Takano still have low chunk-weighted method-material shares because their official/secondary corpora are large. Marshall, Zhang Sizhi, Brandeis, and Lipton no longer carry Round 16 source-depth risks. The only failed remote fetches are Lipton SSRN and the original APJJF Takano HTML lead, both returning `403`; Takano has been supplemented with RAIS, FCCJ, CALL4, HRW, and Japanese PDF alternatives.

Boundary: Round 16 improves isolated methodology retrieval and source depth only. It does not enable automatic invocation, production legal conclusions, or current-law authority from methodology sources.
