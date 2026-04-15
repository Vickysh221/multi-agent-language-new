# Codex 迁移与协作工作流原则总结

## 文档目的

这份文档用于把此前围绕 `language app multiagent -> CrewAI` 迁移、执行—review—修改循环、以及协作记录原则的讨论收敛成一套稳定的执行原则。

它不是产品 PRD，也不是未来架构蓝图。
它的作用是：

- 约束当前迁移方式
- 明确 source of truth
- 明确自治边界
- 固化 batch-based review loop
- 防止研究文档、未来设想、临时抽象名词带偏当前实现

---

## 1. 当前任务的根本定位

### 1.1 当前任务是什么

当前任务是：

**把原项目的现有代码架构，以 code-to-code 的方式迁移到 CrewAI 运行框架下。**

重点是：

- 保留原项目命名
- 保留原项目职责边界
- 保留原项目调用关系
- 保留原项目写入顺序与路由顺序
- 用 CrewAI 替换承载方式，而不是先做产品层重命名或理想化重构

### 1.2 当前任务不是什么

当前任务不是：

- 先按后来的概念文档重构系统对象
- 先发明一套新的 memory 架构
- 先把旧项目解释成一个更整洁的 ontology-first 系统
- 先引入 LangChain / LangGraph / Mem0 / Zep / DSPy 风格对象体系
- 先全量展开 Grammar / Knowledge / Morning / Night

---

## 2. Source of truth 层级

### 2.1 主资料源

当前迁移的 primary source of truth 是：

1. 原项目代码
2. 原项目已有 orchestrator / agent / service / repo / prompt / tests
3. 原项目真实调用链与写回链

### 2.2 次级资料源

下列文档属于补充解释、未来方向或校验材料，不是当前迁移的一阶 source of truth：

- event frontier / grammar / memory / UX 相关 PRD
- 研究型技术路线文档
- 外部框架建议文档
- 未来 schema 草图

### 2.3 冲突处理原则

当以下内容冲突时：

- 旧代码行为
- 原项目已有文档
- 后来补写的研究/设计文档

遵循顺序：

**代码已证实行为 > 原项目已有文档 > 补充设计/研究文档**

如果文档中的对象、能力或框架在旧代码中不存在，应明确标记为：

- `not implemented in legacy code`
- 或 `future design only`

---

## 3. 命名与架构抽象原则

### 3.1 当前迁移优先保留 legacy naming

类似下列词汇：

- Life memory
- Learning memory
- Grammar
- Night diary
- Morning recall
- Knowledge

在当前阶段可以作为**解释性标签**，但不应直接成为当前迁移中的新模块命名标准。

### 3.2 先迁移旧职责，再决定是否抽象

当前优先做：

- 学习原项目中真实存在的 agent / service / repo / orchestrator
- 迁移这些已存在的职责
- 保留其原命名和分散实现事实

不是：

- 先把职责清洗成更漂亮的概念对象
- 再反向套回旧系统

### 3.3 分散实现事实要被尊重

以下职责可能是分散实现，而不是单一类或单一 manager：

- DayCapture core
- continuity
- life memory
- grammar scene binding
- day-to-night continuity

迁移时不能为了整洁，提前强行集中成新对象。

---

## 4. 迁移策略：code-to-code migration into CrewAI

### 4.1 总原则

迁移时优先：

- 行为 parity
- 调用顺序 parity
- 写回顺序 parity
- 入口职责 parity

而不是：

- 代码外形 parity
- 文件组织形式 parity
- 理论上的最佳架构整洁性

### 4.2 第一阶段聚焦 DayCapture 主链

当前迁移的第一阶段只聚焦：

- Orchestrator 的 daytime 分支
- DaytimeCaptureAgent 主链
- EventFrontierManager 与相关状态对象
- parseEventFrame
- AnchorRouter
- RetrievalPlanner
- buildDayCapturePromptState
- SessionStore
- eventAnchorRepo / eventAnchorService
- messageRoutes 的最小 DayCapture 路径

以下内容在第一阶段只允许作为壳或占位：

- GrammarTeachingOrchestrator
- KnowledgeAgent
- MorningWakeAgent
- MorningToDayCaptureBridgeService
- EveningReviewAgent / DiaryAgent / NightWrapupAgent
- AutoMemoryCaptureService / MemoryFactRepo

---

## 5. 自治边界原则

### 5.1 大目标可以大，执行单元必须小

可以有大的北极星目标，例如：

- 用 CrewAI 1:1 迁移原系统的核心行为与机制

但真正执行时，不能把整个大目标直接当成单轮 task。

执行必须落到：

- 当前 stage
- 当前 batch
- 当前 parity checkpoints
- 当前 done-when

### 5.2 当前所需的自治类型

不是无限自治，而是：

**在当前 stage / batch contract 内持续推进的自治。**

也就是：

- 自己审计当前 batch 剩余 backlog
- 自己跑相关代码 / 测试 / trace
- 自己 debug 并 rerun
- 自己更新 review packet 和 issue ledger
- 只在真正 blocked 时停下

### 5.3 什么时候必须停下来

worker 只应在以下情况下停止并请求人类输入：

- 当前 batch contract 无法判定
- 旧系统行为互相冲突
- 缺少关键 legacy evidence
- deferred issue 变成了真实 blocker
- 需要跨 batch / 跨 stage 扩 scope 才能继续

---

## 6. Stage 与 Batch 原则

### 6.1 review 的单位是 batch，不是整个 stage

为了防止 scope 膨胀与 review 混乱：

- **执行单位 = batch**
- **review gate 单位 = batch**
- **done-when 单位 = stage**

### 6.2 当前推荐批次划分

#### Batch A
- Orchestrator shell
- eventFrontier.ts
- dateKey.ts
- SessionStore

#### Batch B
- parseEventFrame
- AnchorRouter
- EventFrontierManager

#### Batch C
- RetrievalPlanner
- buildDayCapturePromptState
- DaytimeCaptureAgent

#### Batch D
- eventAnchorRepo
- eventAnchorService
- messageRoutes minimal path
- minimal end-to-end trace

### 6.3 批次推进规则

- 不应同时展开多个 batch
- 当前 batch 未达到 `Ready for review` 或 `Blocked` 前，不进入下一 batch
- review 通过后，才允许进入下一 batch

---

## 7. Review 的核心原则

### 7.1 review 不是另一个 planner

reviewer 的职责不是重做架构，而是做 gatekeeping：

- 检查当前 diff / 当前 batch 是否满足进入下一步的条件
- 检查是否有 scope violation
- 检查是否有 invariant violation
- 检查是否缺乏 evidence
- 输出修正提示

### 7.2 review 先看尺子，再看答案

reviewer 应优先读取：

1. `AGENTS.md`
2. `docs/current_stage_plan.md`
3. `docs/review_packet.md`
4. 当前 diff / 当前 batch 相关文件

不要先被执行 agent 的叙述带走。

### 7.3 reviewer 的立场

reviewer 应偏保守：

- 不替执行 agent 补脑
- 不因为报告流畅就默认成立
- 不另起一套新架构
- 不把所有问题都当当前 blocker

---

## 8. Review 结果必须分流

review 的关键不是“再找更多问题”，而是把问题分流。

### 8.1 四类问题

#### A. Blocking now
当前不修，当前 batch 不能过。

#### B. Must-fix in current stage
当前 pass 可以先不修，但 stage 结束前必须解决。

#### C. Deferred
明确延期到后续 batch / stage，必须带延期理由和重开条件。

#### D. Accepted deviation
你已经接受这次迁移不追这条 parity，但必须记录原因和 revisit condition。

### 8.2 为什么这一步重要

如果不分流，review 一结束，所有问题会重新混成一团：

- worker 不知道哪些必须现在修
- reviewer 会反复报同一类问题
- 已经决定延期的内容会不断重新进入当前 revision scope

---

## 9. review_packet 与 issue_ledger 的分工

### 9.1 review_packet.md

只负责：

- 当前 pass 摘要
- 当前 batch 范围
- 当前 pass 的 review findings ledger
- 当前 pass 的 evidence / risks / open questions

### 9.2 issue_ledger.md

负责：

- 跨 pass 持续累积的 issue 台账
- 当前 stage 内必须修的问题
- 延期问题
- 已接受偏差
- 已解决问题

### 9.3 关键规则

每个问题都必须有稳定 ID，例如：

- `B-001` = Blocking now
- `S-003` = Must-fix in current stage
- `D-005` = Deferred
- `A-002` = Accepted deviation
- `Q-004` = Open question

Deferred 必须写清：

- deferral reason
- deferred to 哪个 batch / stage
- trigger to reopen

Accepted deviation 必须写清：

- why accepted
- revisit condition

Open questions 不应和 issues 混在一起。

---

## 10. Worker bookkeeping 规则

每轮执行前后，worker 需要承担文档更新责任。

### 10.1 worker 停止前必须更新

- `docs/review_packet.md`
- `docs/issue_ledger.md`

### 10.2 worker 必须带着 issue ID 继续工作

worker 需要：

- carry forward unresolved issues using their IDs and current status
- 不要静默重开 deferred issues
- 除非 deferred issue 直接阻塞当前 batch parity，否则不进入本轮范围

### 10.3 运行行为

对于当前 batch，worker 应：

- run relevant program/tests/traces
- inspect output/logs
- if failure occurs, debug and rerun
- do not stop after the first failed run
- continue until review-ready or truly blocked

---

## 11. reviewer 输出格式原则

reviewer 的输出不应再只是：

- Pass / Revise
- Blocking issues
- Required revision prompt

而应至少包含：

- Verdict: Pass / Revise / Blocked
- Blocking now
- Must-fix in current stage
- Deferred issue candidates
- Accepted deviation candidates
- Evidence gaps
- Invariant violations
- Scope violations
- Open questions
- Required revision prompt

其中：

- `Required revision prompt` 只针对 `Blocking now`
- `Deferred` 和 `Accepted deviation` 只是 reviewer 提议
- 最终确认由人类或 orchestration layer 决定

---

## 12. 长期治理规则应进入 AGENTS.md

适合写进 `AGENTS.md` 的不是本轮任务说明，而是长期有效的治理规则，例如：

- 不是所有 review finding 都是当前 blocker
- findings 必须分类
- deferred 必须有延期理由和重开条件
- accepted deviation 必须有显式接受理由和 revisit condition
- reviewer 只提议，最终 deferral / acceptance 由 human/orchestration 决定

也就是说：

`AGENTS.md` 应存放 repo 的长期协作宪法，而不是当前单轮执行细节。

---

## 13. 协作记录与 cognition ontology 原则

后续如果要把执行—review—修改循环进一步接到更高层的协作记录系统，应遵循以下原则：

### 13.1 不是单纯 task log

系统不应只记录“做了什么任务”，而应记录：

- 围绕什么 object
- 在什么 frame 下
- 发生了哪些 cognitive moves
- 理解如何从一个状态转到另一个状态

这与 cognition ontology 的核心一致：

- object-centered
- state continuity first
- intent continuity as guardrail fileciteturn4file0

### 13.2 collaboration trace 的目标

trace synthesizer 的目标不是压缩对话，而是保留：

- focus object
- intent frame
- ownership
- key cognitive moves
- state transitions
- confirmed vs unconfirmed conclusions
- next-entry point fileciteturn4file1

### 13.3 durable artifact 原则

如果后续真的把迁移过程纳入 collaboration trace 系统，则结构化输出应包括：

- session markdown record
- session JSON record
- writeback patch（当且仅当值得写回）
- 可选 handoff contract fileciteturn4file2

不过这属于更上层的协作记录系统，不应反向干扰当前 code-to-code migration 的实现边界。

---

## 14. 当前最实用的执行顺序

### Step 1
固化：

- `AGENTS.md`
- `docs/current_stage_plan.md`
- `docs/review_packet.md`
- `docs/issue_ledger.md`
- `docs/reviewer_instructions.md`
- `docs/revision_prompt.md`

### Step 2
执行 Batch A，直到：

- Ready for review
- 或 Blocked

### Step 3
review 当前 batch

### Step 4
把 findings 分流：

- Blocking now
- Must-fix in current stage
- Deferred
- Accepted deviation

### Step 5
仅对 Blocking now 生成下一轮 revision prompt

### Step 6
Pass 后进入下一 batch

---

## 15. 最终原则总结

### 15.1 关于迁移

- 当前任务是 code-to-code migration into CrewAI
- 旧代码是真相源
- 保留原命名、原职责、原调用顺序
- 不先理想化重构

### 15.2 关于自治

- 允许 batch 内自治推进
- 不允许脱离 stage/batch contract 的自由扩张
- worker 只在真正 blocked 时停下

### 15.3 关于 review

- review 是 gate，不是第二个 planner
- review 要分类问题，不是把所有问题都变成 blocker
- Required revision prompt 只服务于当前 blocker

### 15.4 关于治理

- review_packet 记录当前 pass
- issue_ledger 维护跨轮问题台账
- AGENTS.md 存 repo 级长期规则

### 15.5 关于未来文档

- 研究文档和未来设计只作补充和校验
- 它们不能覆盖当前 legacy behavior
- 未在旧代码落地的能力必须明确标记为 future design only

---

## 一句话版本

**先按旧代码真实结构，把 DayCapture 主链分 batch 迁到 CrewAI；用 review_packet + issue_ledger + AGENTS.md 把 execute → review → modify 变成文件化治理，而不是靠聊天记忆推进。**
