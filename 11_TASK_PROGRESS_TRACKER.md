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
project_status: HUMAN_RIGHTS_REVIEW_PENDING
current_phase: P5_SOURCE_RIGHTS_REVIEW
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
| P1 | 独立实验环境 | DONE | 本地目录、本地Git、AGENTS.md | 用户/Codex |
| P2 | 现有架构审查 | DONE | `INITIAL_ARCHITECTURE_REVIEW.md` | 用户 |
| P3 | 数据模型与骨架 | DONE | Schema、目录、类型、测试骨架 | 用户 |
| P4 | Brandeis来源Manifest | DONE | 候选来源和权利待审清单 | 用户 |
| P5 | 来源人工审核 | IN_PROGRESS | approved/rejected状态 | 用户/法律审核 |
| P6 | 下载解析管线 | BLOCKED | Fetch、Parse、Normalize、日志 | 用户 |
| P7 | Chunk与混合检索 | NOT_STARTED | 索引、检索测试 | 用户 |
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

---

## 6. P1：独立实验环境

状态：`DONE`（本轮提交完成后形成首个实验环境提交）

- [x] 独立目录：`/workspace/Linghang-agents`
- [x] 本地 Git 仓库已存在并正常工作
- [x] 文档保留在独立实验仓库根目录
- [x] 创建根目录 `AGENTS.md`
- [x] 创建 `.gitignore`
- [x] 本轮创建首个实验环境提交
- [x] 已确认没有 remote
- [x] 已确认该路径是当前 Git 根目录，不共享生产目录

验收：独立路径、`git status`正常、无线上GitHub依赖、不共享`.env`、不修改原仓库。

---

## 7. P2：Codex只读审查

状态：`DONE`

- [x] 阅读全部基线文档
- [x] 检查字段冲突
- [x] 检查与现有领航概念潜在冲突
- [x] 提出最小工程骨架
- [x] 未安装依赖；没有资料下载
- [x] 输出 `reviews/INITIAL_ARCHITECTURE_REVIEW.md`

验收：明确列出发现，不静默修改规范，所有建议有理由，并更新本进程文件。

---

## 8. P3：数据模型与骨架

状态：`DONE`

- [x] Source Manifest Schema
- [x] Chunk、Case Card、Methodology Candidate 与 Approved Rule Schema 及 TypeScript 接口
- [x] 验证脚本
- [x] 单元测试
- [x] 受控下载队列与获取器接口（默认空队列）

验收：示例可通过、错误数据失败、无生产依赖、无联网。

---

## 9. P4：Brandeis来源Manifest

状态：`DONE`

- [x] 在 `data/legal-methodology/manifests/brandeis.sources.jsonl` 建立 22 项候选来源
- [x] 标记原始/二手
- [x] 全部标记为权利待审；仅保存元数据和 URL
- [x] 标记方法价值
- [x] 建立人工访问审核工作表 `data/legal-methodology/review/BRANDEIS_ACCESS_REVIEW.md`
- [x] 未下载正文

验收：至少20项候选，超过一半为高可信来源，包含反方资料，没有自动批准 `unknown`。

---

## 10. P5：人工来源审核

状态：`IN_PROGRESS`

人工决定：public_domain、citation_only、metadata_only、approved_for_download或rejected。每个批准来源都要有理由和审核记录。

本轮状态：22 项均为 `rights_review_pending`。人工必须逐项在 Manifest 的 `access_review` 中完成访问条款、教学/研究处理依据、访问范围、保留期限及 robots/限速结论；在此之前没有任何来源可进入下载队列。

---

## 11. P6—P10简要门槛

- P6：获取器与队列接口已实现但被 P5 人工审核阻塞；只处理合格已批准来源，记录哈希、日志、失败和隔离。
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

> P5：由人工逐项完成 Brandeis 候选来源的访问与权利审核；仅在审核产生合格批准记录后运行 P6 受控队列和下载器。

P6 下载器已经就绪但当前空队列运行；不得在 P5 完成前请求任何候选 URL。


## Run 001

日期：2026-07-21
执行环境：`/workspace/Linghang-agents`，独立本地 Git，未配置 remote
任务范围：P1—P4；随后建立受 P5 审核门槛限制的 P6 获取器。
开始状态：P0 文档基线，P1—P6 未开始。

### 完成
- 建立独立实验目录结构、根 `AGENTS.md`、`.gitignore` 和本地 Node.js 脚本入口。
- 完成只读架构审查并记录三个规范衔接事项；未静默改写基线。
- 实现 Source Manifest JSON Schema、JSONL 校验器、单元测试和空下载队列构建器。
- 登记 22 项 Brandeis 候选来源；每项仅有元数据和 URL，均为 `rights_review_pending`/`unknown`/禁止下载和处理。
- 为每项创建人工审核字段和工作指引，覆盖访问条款、教学/研究处理依据、范围、保留期限及 robots/限速。
- 在更新本追踪器后建立 P6 受控下载器：它只读取生成队列、拒绝重定向、仅允许队列登记 URL/主机、记录时间/类型/哈希/依据/失败，并在空队列时不发网络请求。

### 未完成
- P5 人工审核尚未由有权人员完成；没有 `approved` 或 `research_internal_fulltext` 记录。
- 因为空队列，P6 没有下载、解析或标准化任何正文。

### 文件变更
- `AGENTS.md`、`.gitignore`、`package.json`
- `schemas/source-manifest.schema.json`、`scripts/`、`test/`
- `data/legal-methodology/manifests/brandeis.sources.jsonl`、`data/legal-methodology/review/BRANDEIS_ACCESS_REVIEW.md`
- `reviews/INITIAL_ARCHITECTURE_REVIEW.md`、本文件

### 测试
- `npm test`
- `npm run validate:manifest`
- `npm run queue:downloads`
- `npm run fetch:approved`（验证空队列不访问网络）

### 风险
- URL 和出版元数据是 P4 发现记录，不构成链接可访问性、许可或权威性确认。
- `research_internal_fulltext` 是当前任务新增的显式内部授权状态；其授权证据仍必须人工填写。

### 人工决定
- 对 22 项逐项填入并确认 `access_review`，再决定拒绝、仅引注、仅元数据或批准下载。

### 结束状态
- P1—P4 完成；P5 进行中；P6 实现完成但下载/解析被人工审核门槛阻塞。

### 下一轮建议
- 先完成 P5 人工逐项审核；只有合格批准记录出现后，才运行 `npm run queue:downloads` 和 `npm run fetch:approved`。
