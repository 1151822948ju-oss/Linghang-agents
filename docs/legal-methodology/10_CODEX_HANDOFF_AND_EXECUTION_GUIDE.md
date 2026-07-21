# Codex Handoff and Execution Guide

版本：v1.0  
文档性质：Codex任务交接和执行边界

---

## 1. 推荐执行环境

当前推荐新建完全独立的本地目录：

```text
F:\LinghangMethodologyLab
```

建议执行：

```powershell
mkdir F:\LinghangMethodologyLab
cd F:\LinghangMethodologyLab
git init
```

`git init`只建立本地Git仓库，不会创建GitHub仓库，也不会上传任何文件。

把本套文档放到：

```text
F:\LinghangMethodologyLab\docs\legal-methodology\
```

---

## 2. 为什么建议本地Git

本地Git提供变更记录、Diff、撤销、分支和Worktree。Git不等于GitHub，可以始终不添加remote。

---

## 3. 与现有领航仓库隔离

独立实验目录不得：

- 直接写入正在开发的领航目录；
- 共享 `node_modules`；
- 共享 `.env`；
- 使用相同数据库；
- 使用相同端口；
- 修改现有Git分支；
- 写入现有Provider Registry。

需要了解领航接口时，优先复制接口类型、架构文档、脱敏示例和必要只读快照。

---

## 4. Codex第一条任务

```text
请先只读审阅 docs/legal-methodology 下的全部Markdown文档。

目标：
1. 总结该项目的目标、非目标、核心边界和验收标准；
2. 检查文档之间是否存在冲突、字段不一致或缺失；
3. 提出适合独立本地实验仓库的最小工程结构；
4. 创建实施计划，但本轮不得联网、不得下载任何资料、不得安装大型依赖、不得接入领航主仓库；
5. 将审阅结果写入 docs/legal-methodology/reviews/INITIAL_ARCHITECTURE_REVIEW.md；
6. 更新 11_TASK_PROGRESS_TRACKER.md，但不得把未完成任务标记为完成。
```

---

## 5. 任务拆分

### Task 0：文档审查和骨架

交付架构审查、目录、TypeScript类型、空接口、测试骨架；不联网。

### Task 1：Manifest和来源治理

交付JSON Schema、验证脚本、状态机和示例；不下载全文。

### Task 2：Brandeis来源发现

交付候选来源、官方优先、URL、元数据和权利待审状态；不自动批准。

### Task 3：人工权利审核

由用户或审核者完成。Codex只整理，不作最终批准。

### Task 4：受控下载和解析

只处理已批准来源。

### Task 5：切片、索引和检索测试

建立本地混合检索。

### Task 6：方法候选抽取

AI生成候选，但必须为 `human_review_pending`。

### Task 7：人工方法审核

确定哪些方法进入正式Skill。

### Task 8：推理模板和离线评估

不接入生产。

### Task 9：主仓库集成设计

只生成接口、差异分析和合并计划。

### Task 10：经批准后合并

需要单独明确授权。

---

## 6. 网络访问策略

首轮默认不联网。需要来源发现时：

- 只开放必要域名；
- 优先官方和档案机构；
- 限制为 GET/HEAD；
- 设置下载数量上限；
- 不允许自动扩域；
- 保存工作日志；
- 防止网页提示注入改变任务。

---

## 7. Codex完成报告格式

```markdown
# 本轮完成

# 未完成

# 新建或修改文件

# 测试结果

# 发现的风险

# 与原规范的差异

# 需要人工决定

# 下一轮建议任务
```

不得只说“已完成”。

---

## 8. Codex不得自行决定

- 资料版权是否最终允许商业使用；
- 是否允许使用姓名作为产品名称；
- 是否接入生产；
- 是否更换现有领航架构；
- 是否把候选方法升级为正式方法；
- 是否开启联网；
- 是否写入现有主仓库。

---

## 9. 从实验仓库回到主仓库

实验结束后生成：

```text
integration/
├── INTEGRATION_PROPOSAL.md
├── API_CONTRACTS.md
├── FILE_CHANGE_PLAN.md
├── MIGRATION_PLAN.md
├── ROLLBACK_PLAN.md
└── OFFLINE_EVALUATION_REPORT.md
```

审查后才在领航主仓库建立专门分支实施。

---

## 10. 环境选择建议

### 最稳妥

Codex App／Codex CLI + 独立本地目录 + 本地Git。

### 可以但需注意

Codex App在同一项目中使用Worktree可以隔离文件改动，但共享同一Git历史。当前主仓库任务复杂时，方法论实验仍建议采用独立本地仓库。

### 当前不推荐

Codex Cloud/Web直接执行，因为云任务通常要求连接GitHub仓库，联网下载还需配置环境和互联网访问策略。

---

## 11. 本轮给Codex的最小指令

```text
这是一个独立的法律方法论RAG实验仓库，不是领航生产仓库。

请严格遵守：
- 先读全部docs；
- 不修改docs中的核心边界；
- 不联网；
- 不下载资料；
- 不接入生产；
- 不修改任何外部目录；
- 只完成Task 0；
- 完成后更新任务进程文档并停止。
```
