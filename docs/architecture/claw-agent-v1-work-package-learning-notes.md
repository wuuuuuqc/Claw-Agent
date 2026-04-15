# Claw Agent V1 工作包学习记录
版本：v0.1
状态：持续更新
最近更新：2026-04-15
读者：边学边做的实现者 / 复盘已完成工作包的读者 / 新加入的协作者

## 1. 文档目的

本文档用于按“已完成并已验证通过的工作包”沉淀更细粒度的学习记录。

它重点回答：

- 这个工作包到底解决了什么问题
- 它对应哪些关键文件和职责边界
- 运行时链路是怎样串起来的
- 为什么当前实现要这样做，而不是换一种更“理想化”的写法
- 你如果要跟着当前仓库学习，应该按什么顺序读代码、看测试、做验证

本文档不是新的事实源。
产品边界仍以 `docs/specs/claw-agent-v1-spec.md` 为准，系统设计仍以 `docs/architecture/claw-agent-v1-system-architecture.md` 与 `docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 为准，实施顺序仍以 `docs/plans/claw-agent-v1-implementation-plan.md` 为准。

## 2. 与其他文档的关系

- `docs/specs/claw-agent-v1-spec.md`
  - 回答产品是什么、做什么、不做什么
- `docs/architecture/claw-agent-v1-system-architecture.md`
  - 回答模块边界、状态机和主链路如何拆分
- `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - 回答 API、审批、事件与运行时合同
- `docs/plans/claw-agent-v1-implementation-plan.md`
  - 回答工作包顺序、验收标准和验证方式
- `docs/architecture/claw-agent-v1-technical-study-guide.md`
  - 回答整体学习路径与阶段性理解重点
- 本文档
  - 回答“已经完成的某个工作包，具体应该怎样学、怎样读、怎样验证”

## 3. 使用方式

建议按下面的顺序使用本文件：

1. 先在实施计划里找到一个已完成的 `P*.x` 工作包。
2. 再到本文档中阅读对应工作包的学习记录。
3. 按“推荐阅读顺序”打开代码和测试，而不是一次把整个目录全看完。
4. 按“自测动作”亲自跑一遍接口或命令，把理解变成可验证经验。
5. 如果你准备改这个工作包，先看对应的 commit checkpoint，再看 `docs/logs/change-journal.md`。

## 4. 维护规则

为了让本文档持续可用，默认遵守以下规则：

- 只记录“已验证通过并已形成独立 Git checkpoint”的 `P*.x` 工作包
- 每次新增记录时，至少写清：目标、关键文件、运行时流转、验证方式、推荐阅读顺序
- 如果某个已完成工作包后续被回退或语义发生明显变化，应同步修正对应记录
- 本文档负责学习桥接，不单独发明新的产品边界、状态或接口合同

## 5. 当前记录范围

当前详细记录从 `Phase 2` 主链路开始。

原因是：

- `P2.3` 开始，系统首次形成任务类型专属 Planner
- `P2.4` 开始，系统首次形成真正可执行的 Executor 与 worker 处理闭环
- `P2.5` 开始，系统首次形成结果沉淀到 wiki proposal 的完整知识流

`Phase 1` 的基础骨架仍可优先结合 `docs/architecture/claw-agent-v1-technical-study-guide.md` 学习。

## 6. P2.3 `repo_insight` Planner

### 6.1 工作包目标

这个工作包的核心目标，是把 `repo_insight` 从“通用默认规划草案”提升为“任务类型专属 Planner”。

它真正教你的，不只是“如何多写一个 planner 文件”，而是：

- 如何让任务类型拥有自己的输入校验和上下文加载逻辑
- 如何让 LangGraph 只负责编排，而不是把所有领域逻辑都塞进 graph 节点
- 如何在确认前提供可展示、可重生成、可版本化的 `TaskPlan`

### 6.2 这个工作包解决了什么问题

在 `P2.3` 之前，规划层只有一个通用最小草案。
这能证明系统有 Planner，但还学不到“任务类型扩展”真正难的部分。

`P2.3` 把这件事往前推进了一步：

- `repo_insight` 现在有自己的 Planner
- Planner 会读取仓库 snapshot 和根目录条目，而不是只靠 goal 猜
- 计划草案支持确认前重生成
- 已确认计划不会被静默覆盖

这意味着系统第一次真正开始体现“任务类型扩展优先”的产品骨架。

### 6.3 关键文件与职责

- `services/backend/app/task_types/repo_insight/planner.py`
  - `repo_insight` 专属 Planner、本任务类型的输入校验和计划构造逻辑
- `services/backend/app/runtime/planning_graph.py`
  - 规划运行时编排层，负责把 `repo_insight` 委派给专属 Planner
- `services/backend/app/application/tasks.py`
  - 负责创建任务、持久化 `TaskPlan`、处理计划重生成和审批快照同步
- `services/backend/app/repo_read/service.py`
  - 提供“可直接消费当前 `repo_source` 记录”的只读路径，解决未提交记录在新会话中不可见的问题
- `services/backend/app/instructions/repo_insight/planner.md`
  - `repo_insight` 规划阶段的最小指令资产
- `services/backend/tests/test_repo_insight_planner.py`
  - 验证 Planner 是否真正使用 repo snapshot、根目录条目和 `focus_scope`
- `services/backend/tests/test_tasks_api.py`
  - 验证计划确认前可重生成、确认后不可静默覆盖

### 6.4 运行时链路怎么走

当前 `repo_insight` 规划链路可以按下面顺序理解：

1. `POST /tasks` 进入 `TaskApplicationService.create_task`
2. 任务创建前先完成 `RepoSource` 解析与规范化
3. `TaskPlanningRuntime` 根据 `task_type` 把规划委派给 `RepoInsightPlanner`
4. `RepoInsightPlanner` 读取 repo snapshot 与根目录条目
5. Planner 生成结构化 `TaskPlan` 草案并持久化
6. 系统创建 `plan_confirmation` 审批并把任务推进到 `awaiting_plan_confirmation`
7. 若用户请求 `POST /tasks/{task_id}/plan/regenerate`，系统在同一 `TaskPlan.id` 上递增 `version`

### 6.5 当前实现里最值得学的设计点

- 设计点 1：LangGraph 负责编排，不负责吞掉所有领域逻辑
  - 这能帮你学到“graph 是 orchestration 层，不是业务黑洞”
- 设计点 2：Planner 输出用 LangChain 的结构化输出抽象承接
  - 重点不在模型多聪明，而在输出合同先被固定下来
- 设计点 3：计划重生成保留同一个 `TaskPlan.id`，只递增 `version`
  - 这样更符合“当前有效草案”的语义，也方便审批快照同步
- 设计点 4：已确认计划不可被静默覆盖
  - 这是典型的“半自动系统”边界：确认前可变，确认后冻结
- 设计点 5：repo-read 服务支持直接消费当前 `repo_source` 记录
  - 这是一次很典型的实现细节学习点：应用层单请求内尚未提交的数据，不一定能在新的数据库会话里被读到

### 6.6 推荐阅读顺序

建议按下面顺序读代码：

1. `services/backend/tests/test_tasks_api.py`
   - 先看用户视角下的接口语义
2. `services/backend/app/application/tasks.py`
   - 看任务创建和计划重生成如何落库
3. `services/backend/app/runtime/planning_graph.py`
   - 看通用规划运行时如何委派任务类型
4. `services/backend/app/task_types/repo_insight/planner.py`
   - 看专属 Planner 如何组织输入和输出
5. `services/backend/app/repo_read/service.py`
   - 看 Planner 为什么需要 repo-read 的直接记录路径

### 6.7 你应该亲自做的自测动作

- 创建一个 `repo_insight` 任务，确认它进入 `awaiting_plan_confirmation`
- 调用 `GET /tasks/{task_id}`，确认 `current_plan.status = pending_confirmation`
- 在确认前调用 `POST /tasks/{task_id}/plan/regenerate`
- 确认 `current_plan.version` 递增，审批快照里的 `plan_version` 也递增
- 批准计划后再次调用 regenerate，确认得到 `plan_regeneration_not_allowed`

### 6.8 常见误解

- 误解 1：Planner 就是“把 prompt 写长一点”
  - 更准确地说，Planner 是任务类型语义、上下文加载和结构化计划合同的结合点
- 误解 2：重生成计划最好直接新建一个 `TaskPlan`
  - 当前设计更强调“当前有效草案”的连续版本语义
- 误解 3：只要接口能返回计划就算完成
  - 真正重要的是确认前可变、确认后冻结，以及审批快照同步

### 6.9 当前 checkpoint

- Git commit：`3a8e3e0`

## 7. P2.4 `repo_insight` Executor 与结果产出

### 7.1 工作包目标

这个工作包的核心目标，是把“计划确认后进入 `executing`”从状态壳推进成真正可执行的最小闭环。

它重点教你：

- Executor 和 Planner 的职责边界到底怎么分
- worker 在这个项目里承担什么角色
- `TaskResult` 为什么既要有结构化 payload，也要有可读 Markdown
- 执行期事件怎样设计得既可观察，又不泄露不该暴露的内部细节

### 7.2 这个工作包解决了什么问题

在 `P2.4` 之前，任务批准计划后会进入 `executing`，但系统还没有真正去做分析和结果落库。

`P2.4` 解决了这条断点：

- worker 会主动处理 `executing` 任务
- `repo_insight` 有了只读执行器
- 执行结果会写成 `TaskResult`
- 执行过程会产出 `tool_call_requested / started / finished`
- 任务最终会进入 `completed` 或 `failed`

这让系统第一次形成了“Planner + Executor + worker”的完整技术学习闭环。

### 7.3 关键文件与职责

- `services/backend/app/task_types/repo_insight/executor.py`
  - `repo_insight` 专属 Executor，负责做最小只读仓库分析
- `services/backend/app/runtime/execution_graph.py`
  - 执行运行时编排层，负责把 `Task` 委派给专属 Executor
- `services/backend/app/application/task_results.py`
  - 执行结果落库、执行事件记录、任务终态推进
- `services/backend/app/runtime/state_machine.py`
  - 新增 `complete_task` / `fail_task` 等执行期状态推进规则
- `services/backend/app/storage/repos/tasks.py`
  - 支持按 `status` 查询 ready 任务
- `services/backend/app/worker.py`
  - worker 启动后会主动处理 `executing` 任务
- `services/backend/tests/test_tasks_api.py`
  - 验证计划批准后由 worker 执行、结果落库和执行期事件流

### 7.4 运行时链路怎么走

可以按下面顺序理解当前执行链路：

1. 用户批准 `plan_confirmation`
2. 任务进入 `executing`
3. worker 轮询 `executing` 任务
4. `TaskExecutionRuntime` 根据 `task_type` 委派给 `RepoInsightExecutor`
5. Executor 调用 `repo_read` 读取 snapshot、根目录和代表性文件
6. 应用层把结果写成 `TaskResult`
7. 系统追加执行期工具事件
8. 任务被推进到 `completed`

### 7.5 当前实现里最值得学的设计点

- 设计点 1：Executor 只消费已确认计划，不重新定义任务意图
  - 这体现了 Planner / Executor 的职责分离
- 设计点 2：worker 不直接执行业务细节
  - worker 负责捞 ready 任务，再调用应用层和运行时
- 设计点 3：结果同时提供 `result_payload` 和 `rendered_markdown`
  - 前者更适合系统读写，后者更适合人读和后续 wiki 沉淀
- 设计点 4：每个 tool trace 都会被映射成显式事件
  - 这样后续前端或调试工具可以观察“做了什么”，而不是只看到最终结果
- 设计点 5：当前执行器保持只读
  - 这是对 V1 边界的直接贯彻：不执行脚本、不装依赖、不写回仓库

### 7.6 推荐阅读顺序

1. `services/backend/tests/test_tasks_api.py`
   - 先从“批准计划后发生什么”开始看
2. `services/backend/app/worker.py`
   - 理解 worker 在闭环中的位置
3. `services/backend/app/application/task_results.py`
   - 看执行、结果落库和事件记录怎样组织
4. `services/backend/app/runtime/execution_graph.py`
   - 看运行时如何委派给任务类型执行器
5. `services/backend/app/task_types/repo_insight/executor.py`
   - 看最小 repo insight 分析到底读了什么

### 7.7 你应该亲自做的自测动作

- 创建 `repo_insight` 任务并批准计划
- 运行 `services/backend/.venv/Scripts/python -m app.worker --once`
- 调用 `GET /tasks/{task_id}`，确认 `latest_result` 已存在
- 检查 `result_payload.snapshot`、`root_entries`、`inspected_files`
- 调用 `GET /tasks/{task_id}/events`，确认出现执行期 `tool_call_*` 与 `task_completed`

### 7.8 常见误解

- 误解 1：worker 只是一个“以后再说”的壳
  - 从这个工作包开始，它已经进入真实任务处理路径
- 误解 2：执行结果只要有摘要就够了
  - 当前项目更强调“结构化结果 + 可读内容”双输出
- 误解 3：执行器应该尽量做更多自动分析
  - 当前目标不是把能力做满，而是先把闭环、可观察性和边界做稳

### 7.9 当前 checkpoint

- Git commit：`7a170b8`

## 8. P2.5 WikiProposal 与 wiki 确认流

### 8.1 工作包目标

这个工作包的核心目标，是把执行结果进一步接到知识沉淀链路上，让系统真正出现“结果完成”和“知识确认”这两个不同阶段。

它重点教你：

- `TaskResult` 和 `WikiProposal` 为什么不能混成一个对象
- 为什么系统需要 `awaiting_wiki_confirmation`
- 为什么 `wiki_apply` 可以复用统一 `ApprovalRequest`
- 为什么拒绝知识沉淀不应该等同于任务失败

### 8.2 这个工作包解决了什么问题

在 `P2.4` 之前，任务执行完就直接 `completed`。
这说明系统已经能产出结果，但还没体现“沉淀到长期知识资产”这一层产品价值。

`P2.5` 把这条后链路接上了：

- worker 执行后会生成 `WikiProposal`
- 任务会进入 `awaiting_wiki_confirmation`
- 用户可以批准、拒绝或跳过 proposal
- 批准时会写 `WikiPage` 和 `WikiRevision`
- 拒绝或跳过时任务仍然 `completed`

这让系统第一次把“知识沉淀”和“任务执行完成”明确拆开。

### 8.3 关键文件与职责

- `services/backend/app/knowledge/wiki.py`
  - wiki proposal 生成规则和 proposal 内容组织
- `services/backend/app/application/task_results.py`
  - 执行结果完成后决定是否生成 proposal，并创建 `wiki_apply` 审批
- `services/backend/app/application/tasks.py`
  - 处理 `wiki_apply` 审批的批准、拒绝和跳过逻辑
- `services/backend/app/application/wiki.py`
  - wiki 读取应用层
- `services/backend/app/api/routes/wiki.py`
  - 提供 `GET /wiki-proposals/{proposal_id}`、`GET /wiki-pages/{page_id}` 和 workspace 级 wiki 页读取
- `services/backend/app/runtime/state_machine.py`
  - 新增 `await_wiki_confirmation` 和 `complete_after_wiki`
- `services/backend/app/storage/repos/wiki.py`
  - 新增按 title 查找页面，支撑 create/update proposal 路径
- `services/backend/tests/test_tasks_api.py`
  - 验证生成 proposal、批准 proposal 写页、拒绝 proposal 但任务仍完成

### 8.4 运行时链路怎么走

当前 wiki proposal 链路可按下面顺序理解：

1. worker 执行 `repo_insight`
2. 生成 `TaskResult`
3. `WikiKnowledgeService` 判断是否值得沉淀
4. 系统创建 `WikiProposal`
5. 系统创建 `ApprovalRequest(wiki_apply)`
6. 任务进入 `awaiting_wiki_confirmation`
7. 若用户批准 proposal
   - 写入或更新 `WikiPage`
   - 追加 `WikiRevision`
   - proposal 标记为 `applied`
   - 任务进入 `completed`
8. 若用户拒绝或跳过 proposal
   - proposal 标记为 `rejected` 或 `skipped`
   - 任务仍进入 `completed`

### 8.5 当前实现里最值得学的设计点

- 设计点 1：`TaskResult` 与 `WikiProposal` 分离
  - 结果是执行产物，proposal 是知识沉淀建议，两者生命周期不同
- 设计点 2：统一审批模型继续复用 `ApprovalRequest`
  - 没有为 wiki 单独发明一套审批系统
- 设计点 3：批准 proposal 写 `WikiPage`，同时追加 `WikiRevision`
  - 这让页面当前内容和历史记录都保留了位置
- 设计点 4：拒绝 proposal 不等于任务失败
  - 这体现产品语义：任务可以成功，但知识沉淀建议不一定被接受
- 设计点 5：当前 proposal 默认直接承接执行期 Markdown 结果
  - 这是一种很实用的 V1 策略：先跑通沉淀路径，再逐步提升 proposal 的压缩和编辑质量

### 8.6 推荐阅读顺序

1. `services/backend/tests/test_tasks_api.py`
   - 先看用户如何经历 proposal 生成和处理
2. `services/backend/app/application/task_results.py`
   - 看执行完成后怎样决定进入 proposal 路径
3. `services/backend/app/knowledge/wiki.py`
   - 看 proposal 的标题、内容和 change kind 如何生成
4. `services/backend/app/application/tasks.py`
   - 看 `wiki_apply` 审批解析如何落到页面和 revision
5. `services/backend/app/api/routes/wiki.py`
   - 看 proposal 和 page 如何被读出来

### 8.7 你应该亲自做的自测动作

- 执行一个 `repo_insight` 任务直到进入 `awaiting_wiki_confirmation`
- 调用 `GET /wiki-proposals/{proposal_id}`，直接查看 proposal 内容
- 批准一次 proposal，确认 `GET /wiki-pages/{page_id}` 可读到页面内容
- 再走一次拒绝 proposal 的路径，确认任务仍进入 `completed`
- 对照 `GET /tasks/{task_id}/events`，确认出现 `wiki_update_suggested` 和 `wiki_update_applied`

### 8.8 常见误解

- 误解 1：有了 `TaskResult` 以后就不需要 `WikiProposal`
  - 结果和知识沉淀建议不是一回事
- 误解 2：拒绝 wiki proposal 说明任务失败
  - 当前产品语义恰好相反：任务可以成功，但 proposal 可以不采纳
- 误解 3：wiki proposal 一定要做得很“智能”才值得引入
  - V1 更强调先把对象、审批和状态流做清楚

### 8.9 当前 checkpoint

- Git commit：`ef39cb0`
