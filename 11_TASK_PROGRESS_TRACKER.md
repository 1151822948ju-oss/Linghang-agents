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
project_status: OFFLINE_ARTIFACTS_AWAITING_HUMAN_REVIEW
current_phase: P8_P11_OFFLINE_BRANDEIS_DELIVERABLES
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
| P1 | 独立实验环境 | NOT_STARTED | 本地目录、本地Git、AGENTS.md | 用户/Codex |
| P2 | 现有架构审查 | NOT_STARTED | `INITIAL_ARCHITECTURE_REVIEW.md` | 用户 |
| P3 | 数据模型与骨架 | NOT_STARTED | Schema、目录、类型、测试骨架 | 用户 |
| P4 | Brandeis来源Manifest | NOT_STARTED | 候选来源和权利待审清单 | 用户 |
| P5 | 来源人工审核 | NOT_STARTED | approved/rejected状态 | 用户/法律审核 |
| P6 | 下载解析管线 | NOT_STARTED | Fetch、Parse、Normalize、日志 | 用户 |
| P7 | Chunk与混合检索 | NOT_STARTED | 索引、检索测试 | 用户 |
| P8 | 方法候选抽取 | NEEDS_REVIEW | Case Cards、候选规则、支持矩阵、反例 | 人工审核 |
| P9 | 正式Skill与模板 | NEEDS_REVIEW | 受审核约束的Skill、模板、来源映射 | 用户 |
| P10 | 评估数据集 | NEEDS_REVIEW | 离线评估集、Baseline/Treatment记录、结构验证 | 用户/专家 |
| P11 | 主仓库集成设计 | NEEDS_REVIEW | 仅提案、API、迁移和回滚方案 | 用户 |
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

---

## Run 1

日期：2026-07-21
执行环境：本地文档仓库
任务范围：记录P0五项人工决定、核对文档一致性并完成P0验收
开始状态：P0 `NEEDS_REVIEW`

### 完成
- 已记录五项人工决定的决定内容、日期、决策人和理由。
- 已交叉核对总规范、来源治理、收集计划、Manifest、运行时接入和交接指南；未发现重大文档冲突。
- 已将P0标记为 `DONE`，并将当前阶段更新为P1。

### 未完成
- P1独立实验环境尚未开始。

### 文件变更
- `11_TASK_PROGRESS_TRACKER.md`

### 测试
- 使用关键词交叉核对确认五项决定在相关文档中的约束一致。

### 风险
- 生产向量数据库仍未选定；该决定已明确延后，不阻塞P1。

### 人工决定
- 五项P0待确认事项均由用户于2026-07-21确认，详见关键决策日志。

### 结束状态
- P0 `DONE`；P1 `NOT_STARTED`。

### 下一轮建议
- 建立独立本地实验环境，然后执行P2只读文档审查。
