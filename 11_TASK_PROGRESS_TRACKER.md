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
current_phase: P4_BRANDEIS_CANDIDATE_MANIFEST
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
| P0 | 文档基线 | NEEDS_REVIEW | 本套Markdown文档 | 用户 |
| P1 | 独立实验环境 | NOT_STARTED | 本地目录、本地Git、AGENTS.md | 用户/Codex |
| P2 | 现有架构审查 | NOT_STARTED | `INITIAL_ARCHITECTURE_REVIEW.md` | 用户 |
| P3 | 数据模型与骨架 | NEEDS_REVIEW | Schema、目录、类型、测试骨架 | 用户 |
| P4 | Brandeis来源Manifest | NEEDS_REVIEW | 候选来源和权利待审清单 | 用户 |
| P5 | 来源人工审核 | NOT_STARTED | approved/rejected状态 | 用户/法律审核 |
| P6 | 下载解析管线 | NEEDS_REVIEW | Fetch、Parse、Normalize、日志 | 用户 |
| P7 | Chunk与混合检索 | NEEDS_REVIEW | 索引、检索测试 | 用户 |
| P8 | 方法候选抽取 | NOT_STARTED | Case Cards、候选规则 | 人工审核 |
| P9 | 正式Skill与模板 | NOT_STARTED | Skill、模板、来源映射 | 用户 |
| P10 | 评估数据集 | NOT_STARTED | 测试案例、评分和报告 | 用户/专家 |
| P11 | 主仓库集成设计 | NOT_STARTED | API和迁移方案 | 用户 |
| P12 | 生产集成 | DEFERRED | Feature Flag接入 | 用户明确批准 |

---

## 4. 当前禁止执行

- 不得修改领航主仓库
- 不得修改UI
- 不得修改Legacy Prompt
- 不得批量下载六位资料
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

状态：`NOT_STARTED`

- [ ] 创建独立目录
- [ ] 执行 `git init`
- [ ] 复制文档
- [ ] 创建根目录 `AGENTS.md`
- [ ] 创建 `.gitignore`
- [ ] 创建首个commit
- [ ] 确认没有remote
- [ ] 确认不在领航主仓库内

验收：独立路径、`git status`正常、无线上GitHub依赖、不共享`.env`、不修改原仓库。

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

状态：`NOT_STARTED`

- [x] 建立候选来源（24项，仅URL和元数据）
- [x] 标记原始/二手
- [x] 标记权利待审（未自动决定权利）
- [x] 标记方法价值（来源等级/优先级/目标Skill）
- [x] 建立缺口报告
- [ ] 不下载正文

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
