# Deprecated Progress-Tracker Archive

> **Deprecated:** The sole authoritative human-readable tracker is [`docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md`](docs/legal-methodology/11_TASK_PROGRESS_TRACKER.md). This file preserves historical Run records only and must not be used for current status.

---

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
project_status: DESIGN_READY
current_phase: HUMAN_REVIEW_AND_OFFLINE_EVIDENCE_PENDING
production_integration: false
internet_access: false
bulk_download: false
vector_database_selected: false
feature_flag_enabled: false
pilot_expert: brandeis
```

---

## 3. 阶段总表

| 阶段 | 名称 | 状态 | 主要交付物 | 验收人 |
|---|---|---|---|---|
| P0 | 文档基线 | DONE | 本套Markdown文档 | 用户 |
| P1 | 独立实验环境 | DONE | 本地目录、本地Git、AGENTS.md | 用户/Codex |
| P2 | 现有架构审查 | DONE | `INITIAL_ARCHITECTURE_REVIEW.md` | 用户 |
| P3 | 数据模型与骨架 | NEEDS_REVIEW | Schema、目录、类型、测试骨架 | 用户 |
| P4 | Brandeis来源Manifest | NEEDS_REVIEW | 候选来源和权利待审清单 | 用户 |
| P5 | 来源人工审核 | NOT_STARTED | approved/rejected状态 | 用户/法律审核 |
| P6 | 下载解析管线 | NEEDS_REVIEW | Fetch、Parse、Normalize、日志 | 用户 |
| P7 | Chunk与混合检索 | NEEDS_REVIEW | 索引、检索测试 | 用户 |
| P8 | 方法候选抽取 | NEEDS_REVIEW | Case Cards、候选规则 | 人工审核 |
| P9 | 正式Skill与模板 | NEEDS_REVIEW | Skill、模板、来源映射 | 用户 |
| P10 | 评估数据集 | NEEDS_REVIEW | 测试案例、评分和报告 | 用户/专家 |
| P11 | 主仓库集成设计 | NEEDS_REVIEW | API和迁移方案 | 用户 |
| P12 | 生产集成 | DEFERRED | Feature Flag接入 | 用户明确批准 |

---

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

状态：`DONE`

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

### 人工确认（已完成）

- [x] 六位方法源保持不变
- [x] Brandeis作为首个试点
- [x] 采用独立本地仓库
- [x] 首轮仅建立Manifest，不下载正文
- [x] 未来生产数据库延后决定

### 文档冲突确认

- [x] 已完成P0范围内的交叉核对；未发现重大文档冲突。
- [x] 已确认上述五项人工决定与总规范、来源治理、收集计划、Manifest、运行时接入和交接指南一致。

### P0完成标准

用户确认核心边界，无重大文档冲突。

## Run 1

日期：2026-07-21

执行环境：隔离的 `Linghang-agents` 实验仓库；未联网、未下载、未修改外部目录。

任务范围：基于已批准 Brandeis 语料引用建立离线 P8—P11 工件；候选保持人工审核待定。
开始状态：`P0_DOCUMENT_BASELINE`。

### 完成
- 建立三个 Case Cards、三个方法候选、来源支持矩阵和五项反例约束记录。
- 建立 `brandeis-empirical-analysis` Skill、可审计模板和来源映射；`methodology_rules` 明确为空，所有候选均为 `human_review_pending`。
- 建立覆盖正常、边界、不适用、证据不足、反方强、跨法域和引用诱骗的离线评估集。
- 记录 Baseline/Treatment 对比合同；由于没有模型输出和双层人工签署，所有指标为 `null`，发布门槛为 `not_evaluated`。
- 仅创建主仓库集成提案、API 合同、迁移与回滚方案；没有生产集成，两个 Feature Flag 均保持 `false`。

### 未完成
- 审核人尚未对任何来源片段、案例卡、候选支持关系或反例作出确认。
- 尚无真实 Baseline/Treatment 输出，无法验证触发准确率、争点覆盖率、引用准确率、零编造来源和零一票否决错误。
- 尚未达到发布门槛，严禁将候选写入 `Approved Methodology Rules` 或实施集成提案。

### 文件变更
- 根目录执行约束、离线来源/派生工件、Skill、评估与集成提案（详见 Git diff）。

### 测试
- `python3 tools/verify_brandeis_offline_artifacts.py`：通过结构性约束检查；该检查不替代人工评估。

### 风险
- 该仓库没有保留可定位的语料 chunk；任何候选的三来源支持都只是待人工核验的映射，不能视为已证实。
- 评估夹具不是模型表现证据，且不得被解释为门槛通过。

### 人工决定
- 审核源文本和 chunk 定位，决定是否批准任一候选规则。
- 运行并双层审阅真实离线 Baseline/Treatment 结果。
- 如且仅如全部门槛达标，单独书面授权后续生产工作。

### 结束状态
- `P8—P11: NEEDS_REVIEW`；`P12: DEFERRED`；生产 Feature Flag 保持关闭。

### 下一轮建议
- 先进行来源片段和候选规则人工审核；不要执行生产集成。

## Run 002

日期：2026-07-21

执行环境：隔离的 `Linghang-agents` 本地 Git 实验仓库；仅读取仓库内文件，未联网、未下载任何来源正文、未读取 `.env`、未修改仓库外路径。

任务范围：完整阅读和交叉核对设计基线、架构审查、Brandeis 离线工件、受控处理脚本、评估夹具和集成提案，以形成当前进度认知；不改变方法论、来源或集成状态。

开始状态：`P1: DONE`；`P2: NOT_STARTED`（表内状态与已存在审查交付物不一致）；`P3—P11: NEEDS_REVIEW/NOT_STARTED`。

### 完成
- 已阅读根目录 13 份设计基线文档，并确认其中 12 份与 `docs/legal-methodology/` 副本字节一致；两处任务进度表存在历史状态差异，根目录表继续作为唯一总表。
- 已阅读 `reviews/INITIAL_ARCHITECTURE_REVIEW.md`，确认其已经完成 P2 所要求的只读架构审查，故将 P2 更正为 `DONE`。
- 已核对 Brandeis 候选 Manifest、权利审核模板、派生 Case Cards/候选、Skill/模板、离线评估合同、对比运行记录和 P11 集成提案；没有把任何候选或夹具解释为人工批准的正式规则或发布证据。
- 已确认工作树干净且 Git 没有 remote；P1 的隔离环境条件已具备。

### 未完成
- P3 数据模型仍未形成完整、统一且经过人工验收的 Schema/状态机/CitationLocator；架构审查列出的术语与状态冲突仍须处理。
- P5 尚无对可下载正文的逐项人工权利审批；因此不得执行受控抓取或将全文写入索引。
- P8 的 Case Cards 和三个候选仍为 `human_review_pending`；其来源支持与反例记录仍需授权人工核验，不能进入 `derived/approved-methodologies/`。
- P10 没有真实、双层人工签署的 Baseline/Treatment 输出；所有门槛指标仍为 `null`，发布门槛未评估。
- P11 仅有未批准的 API、迁移和回滚提案；P12 继续 `DEFERRED`，Feature Flag 保持关闭。

### 文件变更
- 仅更新本任务进程总表，校正 P1/P2 与已存在交付物的状态并记录本轮文档审查结果。

### 测试
- `python3 tests/test_brandeis_manifest.py`：通过。
- `python3 tools/verify_brandeis_offline_artifacts.py`：通过；结构性通过不替代人工审核或发布评估。
- `python3 -m py_compile scripts/brandeis_controlled_pipeline.py tools/verify_brandeis_offline_artifacts.py`：通过。

### 风险
- `brandeis.approved.sources.jsonl` 与结构检查中的 `approved` 标记是离线夹具/候选支持映射，不构成对下载、解析或正式方法规则的授权；不得以此绕过 P5。
- 文档存在根目录与 `docs/legal-methodology/` 双副本；除任务进度表外当前内容一致。后续需由人工指定唯一权威路径或维护同步规则，避免状态漂移。

### 人工决定
- 指定可作权利、来源片段、方法候选和离线评估签署的授权审核人，并完成相应记录。
- 决定任务进度表是否应迁移至 `docs/legal-methodology/` 或建立明确的双副本同步/弃用规则。
- 在所有离线门槛通过且书面授权前，继续禁止任何生产集成。

### 结束状态
- `P1: DONE`；`P2: DONE`；`P3、P4、P6、P7、P8、P9、P10、P11: NEEDS_REVIEW`；`P5: NOT_STARTED`；`P12: DEFERRED`。

### 下一轮建议
- 优先完成经授权的 P5 来源/权利审核，再处理 P3 架构审查列出的统一状态机与溯源模型；不得下载正文或推进生产集成。

---

## 6. P1：独立实验环境

状态：`DONE`

- [x] 创建独立目录
- [x] 执行 `git init`
- [x] 复制文档
- [x] 创建根目录 `AGENTS.md`
- [x] 创建 `.gitignore`
- [x] 创建首个commit
- [x] 确认没有remote
- [x] 确认不在领航主仓库内

验收：独立路径、`git status`正常、无线上GitHub依赖、不共享`.env`、不修改原仓库。

---

## 7. P2：Codex只读审查

状态：`DONE`

- [x] 阅读全部文档
- [x] 检查字段冲突
- [x] 检查与现有领航概念潜在冲突
- [x] 提出最小工程骨架
- [x] 不联网
- [x] 不安装大型依赖
- [x] 输出审查文档

验收：明确列出发现，不静默修改规范，所有建议有理由，并更新本进程文件。

---

## 8. P3：数据模型与骨架

状态：`NEEDS_REVIEW`

- [x] Source Manifest Schema（候选Manifest最小字段和验证测试）
- [ ] Chunk Schema
- [ ] Case Card Schema
- [ ] Methodology Candidate Schema
- [ ] Approved Rule Schema
- [x] 验证脚本（候选Manifest结构检查）
- [x] 单元测试（候选数量、待审核状态和来源覆盖）
- [ ] 空接口

验收：示例可通过、错误数据失败、无生产依赖、无联网。

---

## 9. P4：Brandeis来源Manifest

状态：`NEEDS_REVIEW`

- [x] 建立候选来源（24项，仅URL和元数据）
- [x] 标记原始/二手
- [x] 标记权利待审（未自动决定权利）
- [x] 标记方法价值（来源等级/优先级/目标Skill）
- [x] 建立缺口报告
- [x] 不下载正文

验收：至少20项候选，超过一半为高可信来源，包含反方资料，没有自动批准 `unknown`。

---

## 10. P5：人工来源审核

状态：`NOT_STARTED`

人工决定：public_domain、citation_only、metadata_only、approved_for_download或rejected。每个批准来源都要有理由和审核记录。

---

## 11. P6—P10简要门槛

- P6：只处理已批准来源，有哈希、日志、失败和隔离。（已提供受控本地骨架；未执行下载。）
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
| 2026-07-21 | 确认首批六位方法源保持不变 | 六位来源覆盖不同法域与方法，当前无需调整范围 | 用户 |
| 2026-07-21 | 确认Brandeis作为首个试点 | 其资料与方法边界清晰，适合先验证端到端闭环 | 用户 |
| 2026-07-21 | 确认采用独立本地仓库 | 与领航主仓库隔离，避免干扰现有任务并保留本地审计能力 | 用户 |
| 2026-07-21 | 确认首轮仅建立Manifest，不下载正文 | 先完成来源登记与权利审核，避免在批准前下载资料 | 用户 |
| 2026-07-21 | 确认未来生产数据库延后决定 | 首轮先以可替换的轻量本地方案验证闭环，生产选型留待后续决定 | 用户 |
| 2026-07-21 | 确认P0无重大文档冲突并完成验收 | 五项人工决定与相关规范一致，满足P0完成标准 | 用户 |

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

> P1建立独立本地实验环境，然后执行P2只读文档审查。

在P2验收前，不开始来源联网检索和下载。


## Run 001

日期：2026-07-21
执行环境：独立本地实验仓库；未下载任何正文。
任务范围：P3/P4候选Manifest、人工权利审核模板，以及只对人工批准条目开放的本地受控处理骨架。
开始状态：P0_DOCUMENT_BASELINE / P3、P4、P6、P7 NOT_STARTED。

### 完成

- 新建24项Brandeis候选来源；全部为`rights_review_pending`，不含自动权利结论。
- 建立来源覆盖、人工权利审核和缺口报告。
- 提供审核门控的Fetch、SHA-256完整性、解析/标准化、切片、本地混合索引与JSONL审计日志实现；当前没有任何可抓取条目。
- 运行Manifest测试、Python编译检查和资格检查。

### 未完成 / 人工决定

- P5逐项权利审核：必须填写权利状态、允许依据、访问范围、保留期限和审核人。
- 原始Brandeis Brief的馆藏级来源与元数据核验。
- 对任何获批条目实际执行受控Fetch及后续处理；不得在审核前运行。
