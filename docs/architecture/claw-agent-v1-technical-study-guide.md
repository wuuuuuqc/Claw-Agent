# Claw Agent V1 技术学习手册
版本：v0.2
状态：学习参考文档
最近更新：2026-04-15
读者：学习者 / 新加入的实现者 / 设计评审

## 1. 文档目的

本文档用于把 Claw Agent V1 当前已经形成的规格、架构和实施计划，整理成一份更适合连续学习与回看的技术导读。

它重点回答：

- 这个项目在技术上到底想学什么
- 当前 V1 的关键系统结构是什么
- 各个模块为什么这样拆
- `repo_insight` 和 `rag_qa` 两条链路分别在学什么
- 如果要按当前仓库继续推进，应该先理解哪些合同、状态和事件

本文档不是新的事实源。
产品范围和默认边界仍以 `docs/specs/claw-agent-v1-spec.md` 为准，系统设计基线仍以 `docs/architecture/claw-agent-v1-system-architecture.md` 为准，实施顺序仍以 `docs/plans/claw-agent-v1-implementation-plan.md` 为准。

## 2. 与其他文档的关系

当前建议按下面的分工理解相关文档：

- `docs/specs/claw-agent-v1-spec.md`
  - 回答“产品是什么、做什么、不做什么”
- `docs/architecture/claw-agent-v1-system-architecture.md`
  - 回答“系统怎么拆、对象怎么落、链路怎么连”
- `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - 回答“接口怎么设计、审批怎么统一、事件怎么读写”
- `docs/plans/claw-agent-v1-implementation-plan.md`
  - 回答“先做什么、后做什么、每个工作包怎么验收”
- `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
  - 回答“某个已完成工作包应该怎样读代码、理解设计和自己验证”
- 本文档
  - 回答“应该怎样理解这些文档，并把它们串成一个学习路径”

如果本文档与上面三份文档冲突，应以上面三份文档为准，并同步修正本文档。

## 3. 建议阅读顺序

如果你是为了学习当前项目，而不是立刻开始编码，建议按下面顺序阅读：

1. `docs/specs/claw-agent-v1-spec.md`
   - 重点看第 2、4、7、10、13、17、18、20 章
2. 本文档
   - 用来把产品目标和系统结构串起来
3. `docs/architecture/claw-agent-v1-system-architecture.md`
   - 重点看第 3、4、5、6、7、8、9 章
4. `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
   - 重点看第 4、7、8、9、12、13、14 章
5. `docs/plans/claw-agent-v1-implementation-plan.md`
   - 重点看 Phase 0、Phase 1、Phase 2 和任务完成情况维护

如果你已经准备进入实现，再补读：

- `AGENTS.md`
- `README.md`
- `docs/logs/change-journal.md`

## 4. 当前项目到底在学什么

Claw Agent V1 不是为了先做一个“功能最大化”的通用助手，而是为了学习一个真实可用的 Agent 产品在以下方面是怎样被系统化组织起来的：

- 如何让用户不是只和一个聊天框对话，而是进入一个可持续积累的工作空间
- 如何让任务不是“模型直接开干”，而是先被路由、规划、确认、执行、回放
- 如何把 Agent 的工具使用、风险判断和审批交互放进一个统一骨架里
- 如何用事件流让执行过程可观察，而不是只能看最终答案
- 如何把结果沉淀成 wiki 等长期资产，而不是停留在一次对话里

换句话说，这个项目主要不是在学“某个模型怎么调”，而是在学：

- Agent 产品骨架
- 任务类型扩展骨架
- 运行时职责边界
- 数据合同和状态机
- 审批与风险控制
- 可观察性和知识沉淀

同时，当前仓库已经把技术学习主线进一步收敛为：

- 用 LangGraph 学习如何把 Router、Planner、Executor、状态推进和审批节点组织成显式运行时图
- 用 LangChain 学习如何把模型调用、工具接入、Prompt 组织与结构化输出统一到主流抽象层中
- 学会在使用主流框架的同时，仍然把 API、事件、审批和数据合同保持为框架无关的仓库内部事实

## 5. 一张脑图式理解

你可以先把当前 V1 理解成下面这条主链路：

1. 用户进入某个 workspace
2. 用户在工作台发起任务
3. Router 判断任务类型
4. Planner 生成显式计划
5. 用户确认计划
6. Executor 按计划调工具执行
7. 运行时持续产出事件
8. 风险动作进入审批
9. 任务产出结构化结果
10. Knowledge Sink 决定是否生成 wiki 建议
11. 用户确认后，把结果写入 wiki

当前 V1 的两个任务类型是：

- `repo_insight`
  - 主任务类型
  - 学习重点是公开 Git 仓库的只读分析、结构理解、wiki 沉淀
- `rag_qa`
  - 第二任务类型
  - 学习重点是把外部 RAG MCP 作为普通工具纳入同一任务骨架

## 6. 核心概念导读

### 6.1 Workspace

Workspace 是产品主容器，不是附属概念。

它的意义是把以下资产放进一个长期上下文里：

- 多次任务
- 多个 wiki 页面
- 一个或多个公开 Git 仓库来源
- 工具配置
- 结果沉淀

学习重点：

- 为什么不是“只有聊天会话”
- 为什么知识资产要归属到 workspace，而不是散落在 task 里

### 6.2 TaskType

TaskType 是当前架构的第一层扩展骨架。

它决定：

- 输入长什么样
- 计划如何生成
- 允许哪些工具
- 结果怎么落
- 是否支持 wiki 建议

学习重点：

- 为什么先扩任务类型，而不是先扩工具市场
- 为什么 `repo_insight` 和 `rag_qa` 要共享运行时，而不是各自单独实现一套系统

### 6.3 Router

Router 负责把用户输入送到正确的任务类型链路。

当前设计不是“Router 全权替用户决定”，而是：

- 用户可以显式选择 `task_type`
- Router 负责校验与补全
- 当输入与任务类型明显不匹配时，要拒绝而不是偷偷改写

学习重点：

- 显式选择与自动推断的平衡
- 为什么 RepoSource 规范化必须发生在 `repo_insight` Planner 之前

### 6.4 Planner

Planner 负责把目标变成显式计划。

当前 V1 特别强调：

- 计划不是隐藏内部过程
- 用户在执行前能看到计划
- 用户要确认计划

学习重点：

- 为什么“先规划后执行”对于 Agent 产品很重要
- 为什么 TaskPlan 需要确认前可替换、确认后冻结

### 6.5 Executor

Executor 只在计划确认后工作。

它负责：

- 按计划推进
- 调用工具
- 产生事件
- 汇总结果
- 触发 wiki 建议

学习重点：

- 为什么 Executor 不能悄悄绕过计划
- 为什么执行链路必须产出可回放事件

### 6.6 Tool Registry

Tool Registry 统一抽象三类工具：

- 内建工具
- MCP 工具
- 本地注册工具

学习重点：

- 为什么要把工具统一抽象，而不是让任务类型直接依赖某个具体工具
- 为什么 secret 必须隔离在前端不可见字段之外

### 6.7 Risk Policy 与 ApprovalRequest

Risk Policy 负责判断动作是否：

- 自动执行
- 等待审批
- 直接拒绝

ApprovalRequest 统一承接：

- `plan_confirmation`
- `tool_action`
- `wiki_apply`

学习重点：

- 为什么用户确认不应该散落成多个临时逻辑
- 为什么“计划确认”“工具审批”“wiki 应用”要走同一套审批模型

### 6.8 Knowledge Sink

Knowledge Sink 负责把“任务结果”转成“可沉淀知识”。

它不负责执行任务，而负责：

- 判断是否值得沉淀
- 生成 wiki proposal
- 在用户确认后写入 wiki

学习重点：

- 为什么结果不直接写入 wiki
- 为什么 proposal 和 revision 是两个对象

### 6.9 Repo Read Layer

Repo Read Layer 只服务于公开 Git 仓库的只读分析。

它必须保证：

- 只接受公开仓库
- 只读快照
- 不执行仓库脚本
- 不安装依赖
- 不写回仓库

学习重点：

- 为什么 V1 要先把仓库能力收敛得这么紧
- 为什么这层是 `repo_insight` 的关键边界

### 6.10 Events、Replay 与 SSE

事件流是当前产品骨架的关键组成部分。

它至少服务三个目标：

- 让工作台看到实时执行过程
- 让任务详情页可以回放完整生命周期
- 让调试和验收有最小可证明证据

学习重点：

- 为什么系统不用“临时拼状态”而改用事件流
- 为什么 replay 和 SSE 要共享同一 TaskEvent 包络

## 7. 两条主链路怎么学

### 7.1 `repo_insight` 链路

这是当前 V1 的主学习场景，建议优先吃透。

主链路如下：

1. 用户在工作台描述想解读的公开 Git 仓库
2. 系统创建或复用 `RepoSource`
3. Router 选择 `repo_insight`
4. Planner 生成解读计划
5. 用户确认计划
6. Executor 通过 Repo Read Layer 做只读分析
7. 系统持续产出事件
8. 结果写入 `TaskResult`
9. 系统生成 `WikiProposal`
10. 用户决定是否写入 wiki

学习重点：

- 公开仓库 URL 如何变成 `RepoSource`
- TaskPlan 为什么是关键中间对象
- 只读仓库分析为什么需要单独的 Repo Read Layer
- WikiProposal 为什么是任务闭环的一部分

建议重点阅读：

- `docs/specs/claw-agent-v1-spec.md` 第 9、16、17、20 章
- `docs/architecture/claw-agent-v1-system-architecture.md` 第 6、7、8、9 章
- `docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 第 7、8、9、12、14 章
- `docs/plans/claw-agent-v1-implementation-plan.md` Phase 1、Phase 2

### 7.2 `rag_qa` 链路

这是第二任务类型，建议在读完 `repo_insight` 后再看。

主链路如下：

1. 用户在工作台提出问题
2. Router 选择 `rag_qa`
3. Planner 生成问答计划
4. 用户确认计划
5. Executor 调外部 RAG MCP 工具
6. 系统产出结构化回答
7. 如果结果有长期价值，生成 wiki 建议

学习重点：

- 为什么 RAG 在 V1 中只是外部工具能力，不是内建系统
- 为什么 `rag_qa` 也要复用同一套 Planner / Executor / Event / Approval 骨架

建议重点阅读：

- `docs/specs/claw-agent-v1-spec.md` 第 9、11、16、20 章
- `docs/architecture/claw-agent-v1-system-architecture.md` 第 6、7、8、9、10 章
- `docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 第 7、8、9、12、14 章
- `docs/plans/claw-agent-v1-implementation-plan.md` Phase 4

## 8. 任务状态机为什么重要

当前实现前基线里，任务状态被细化为：

- `pending`
- `planning`
- `awaiting_plan_confirmation`
- `awaiting_runtime_approval`
- `executing`
- `awaiting_wiki_confirmation`
- `completed`
- `failed`
- `cancelled`

你学习这套状态机时，重点不要只记名字，而要理解它解决的是什么问题：

- 计划生成和计划确认要分开，否则无法明确“尚未授权执行”
- 运行时审批要单独成态，否则工具阻塞点会模糊
- wiki 建议确认要单独成态，否则“任务完成”和“知识沉淀确认”会混成一坨
- `cancelled` 必须是显式终态，否则前端和日志都只能靠猜

这套状态机本质上是在训练你把 Agent 的内部过程变成产品可见流程。

## 9. 六个最关键的数据合同

如果你现在只想抓住最核心的对象，建议先盯住下面六个：

### 9.1 `Task`

它是整个运行时的主对象。

需要重点理解：

- 一个 Task 如何绑定 workspace
- 一个 Task 如何绑定 task type
- 一个 Task 如何指向 plan、result、repo source、blocking approval

### 9.2 `TaskPlan`

它是“计划显式化”的核心对象。

需要重点理解：

- 为什么确认前可以重生成
- 为什么确认后必须冻结
- 为什么 Executor 只能依赖确认后的 plan

### 9.3 `RepoSource`

它是把“用户贴上来的 Git URL”变成“可治理对象”的关键。

需要重点理解：

- `canonical_git_url` 去重的意义
- 为什么它以 workspace + canonical URL 组合去重
- 为什么 snapshot 信息要落在结果或事件中

### 9.4 `ApprovalRequest`

它是审批模型的统一落点。

需要重点理解：

- `approval_kind`
- `target_type`
- `target_id`
- `snapshot_payload`

### 9.5 `WikiProposal`

它是知识沉淀的中间对象。

需要重点理解：

- 为什么 proposal 不等于 revision
- 为什么拒绝 wiki proposal 不应直接导致任务失败

### 9.6 `TaskEvent`

它是整个产品可观察性的底层骨架。

需要重点理解：

- `sequence_no`
- `event_type`
- `payload`
- `correlation_id`

## 10. 当前模块图怎么对应到未来代码

当前系统设计已经给出了未来代码的推荐落点。

如果你后面开始实现，可以先记住下面这张简单映射：

- `apps/web/`
  - 工作空间
  - 工作台
  - 任务详情页
  - wiki 页面
  - 工具配置页
- `services/backend/app/api`
  - HTTP 与 SSE 接口
- `services/backend/app/application`
  - 资源级应用服务
- `services/backend/app/runtime`
  - Router / Planner / Executor / 状态推进
- `services/backend/app/task_types`
  - `repo_insight` 与 `rag_qa`
- `services/backend/app/tools`
  - 工具注册、接入与健康检查
- `services/backend/app/repo_read`
  - 公开仓库只读读取
- `services/backend/app/knowledge`
  - wiki proposal 与 revision
- `services/backend/app/events`
  - 事件落库、回放、SSE
- `services/backend/app/storage`
  - 数据模型与仓储

学习重点：

- 为什么模块是按职责拆，而不是按技术框架拆
- 为什么前端不拥有 Router / Planner / Executor
- 为什么后端内部还要再分 application / runtime / events / knowledge

## 11. 对应实施计划怎么学

如果你想把学习和实现准备结合起来，建议按实施阶段理解：

### 11.1 Phase 0

学习重点：

- 把规格、架构、计划三份文档的关系理清
- 搞清楚任务创建、对象合同、事件协议三个前置问题

### 11.2 Phase 1

学习重点：

- 骨架工程怎么搭
- 模型、状态机、事件、工具定义为什么必须先于具体任务类型落地
- LangGraph 运行时骨架应该落在哪一层，为什么不能直接泄露到 API 和存储合同

### 11.3 Phase 2

学习重点：

- 主链路为什么从 `RepoSource` 开始
- 为什么 `repo_insight` 是当前最值得先打通的纵向切片
- 如何用 LangChain / LangGraph 把 `repo_insight` 的计划生成与执行链路做成可观察、可约束的实现

### 11.4 Phase 3

学习重点：

- 为什么工作台、任务详情页、wiki、工具页要按用户路径补齐，而不是只做一个聊天框

### 11.5 Phase 4

学习重点：

- 如何把外部 MCP 工具接入统一运行时，而不是额外新建一个 RAG 子系统

### 11.6 Phase 5

学习重点：

- 为什么 Agent 产品最后一定要做边界验证、失败路径验证和验收收口

## 12. 建议的学习方式

如果你是以“边学边做”的方式推进，建议使用下面的方法：

1. 先读 SPEC，明确不做什么。
2. 再读系统架构，明确模块和对象怎么拆。
3. 再读实施计划，只看当前准备推进的一个工作包。
4. 每做完一个工作包，就把实施计划里的“任务完成情况”更新掉。
5. 每完成一个已验证通过的 `P*.x` 工作包，就同步更新 `docs/architecture/claw-agent-v1-work-package-learning-notes.md`。
6. 在 change journal 里留下回滚线索，不要只在脑中记住“我改过什么”。
7. 进入运行时实现时，主动区分“框架提供的编排能力”和“仓库自己要长期维护的对象合同”。

## 13. 常见误解

下面这些点很容易在学习时误解：

- 误解 1：Claw Agent 的核心是“做一个聊天界面”
  - 更准确地说，核心是“做一个工作空间中心的 Agent 工作台”
- 误解 2：`repo_insight` 只是一个 demo 任务
  - 更准确地说，它是当前 V1 的主任务类型和主验收场景
- 误解 3：RAG 是系统内建主能力
  - 更准确地说，V1 中 RAG 通过外部 MCP 工具接入
- 误解 4：Planner 和 Executor 只是 prompt 名称
  - 更准确地说，它们对应不同职责边界
- 误解 5：只要最后结果能出来，中间状态无所谓
  - 更准确地说，当前项目非常强调中间过程的可观察性和可回放性

## 14. 术语表

下面这份术语表优先覆盖当前 V1 最常见、最容易混淆的概念。

### 14.1 产品与运行时术语

- `Workspace`
  - 产品主容器，承载任务、wiki、RepoSource 与工具配置
- `Task`
  - 一次具体任务执行的主记录
- `TaskType`
  - 任务类型定义，决定输入、计划、结果和允许工具
- `Router`
  - 负责把任务请求路由到正确任务类型
- `Planner`
  - 负责把目标转成显式计划
- `Executor`
  - 负责在计划确认后真正推进执行
- `Knowledge Sink`
  - 负责把任务结果转成 wiki 沉淀建议
- `Risk Policy`
  - 负责判断动作是否自动执行、审批或拒绝
- `Instruction Asset`
  - 运行时按需加载的指导资产，避免与 repo-local skills 混名

### 14.2 数据与合同术语

- `TaskPlan`
  - 任务显式计划对象；确认前可替换，确认后冻结
- `TaskResult`
  - 任务执行完成后的结构化结果
- `TaskEvent`
  - 任务生命周期中的事件记录，用于实时展示与回放
- `RepoSource`
  - 公开 Git URL 的持久化、可治理表示
- `ToolDefinition`
  - 工具的统一定义对象，包括接入信息、风险标签和健康状态
- `ApprovalRequest`
  - 统一承接计划确认、工具审批和 wiki 应用确认
- `WikiPage`
  - 当前最新 wiki 页面内容
- `WikiRevision`
  - wiki 页面每次变更的历史快照
- `WikiProposal`
  - 任务结果生成的 wiki 更新建议对象

### 14.3 可观察性与交互术语

- `SSE`
  - 服务端事件流，用于前端实时接收任务事件
- `Replay`
  - 任务事件的按序回放读取
- `sequence_no`
  - 单个任务内事件严格递增的顺序号
- `correlation_id`
  - 用于把某次工具调用、审批或 wiki proposal 串到一起的关联标识
- `Terminal State`
  - 任务终态，当前包括 `completed`、`failed`、`cancelled`

## 15. 对象关系速览

如果把当前系统里的关键对象串起来，可以先记这张简化关系图：

```text
Workspace
  ├─ RepoSource
  ├─ ToolDefinition
  ├─ WikiPage
  │    └─ WikiRevision
  └─ Task
       ├─ TaskPlan
       ├─ TaskEvent
       ├─ TaskResult
       ├─ ApprovalRequest
       └─ WikiProposal
```

更具体一点，可以这样理解它们之间的依赖方向：

```text
用户输入
   ↓
Task ──→ Router ──→ TaskTypeDefinition
   ↓
TaskPlan ──(确认后冻结)──→ Executor
   ↓                          ↓
ApprovalRequest ←──── Risk Policy
   ↓                          ↓
TaskEvent  ←──────────────  工具调用 / 状态推进
   ↓
TaskResult
   ↓
WikiProposal ──(批准后)──→ WikiPage ──→ WikiRevision
```

### 15.1 关系理解重点

- `Workspace -> Task`
  - 一个 workspace 承载多次任务
- `Workspace -> RepoSource`
  - 同一个 workspace 可以维护多个公开仓库来源
- `Task -> TaskPlan`
  - 一个任务在 V1 中只保留一个当前有效计划
- `Task -> TaskEvent`
  - 一个任务会产生多条事件，构成完整时间线
- `Task -> TaskResult`
  - 一个任务最终产出一个主结果对象
- `Task -> ApprovalRequest`
  - 一个任务可能产生多个审批请求
- `Task -> WikiProposal`
  - 一个任务可能生成一个或多个 wiki 建议，但 V1 先按轻量主链路理解即可
- `WikiPage -> WikiRevision`
  - 页面保存最新内容，revision 负责留历史

## 16. 分阶段学习检查清单

下面这部分不是实现任务表，而是“学到这个阶段时，你应该能说清什么、能做什么”的学习检查清单。

### 16.1 Phase 0 学习检查

学完 Phase 0，建议你至少能回答：

- 为什么这个仓库当前的事实源不是代码，而是规格文档
- SPEC、系统架构文档、实施计划三者分别负责什么
- 为什么 `TaskPlan`、`RepoSource`、`ApprovalRequest`、`WikiProposal` 这些对象要在实现前先定合同
- 为什么 `task_cancelled` 必须是显式终态事件

建议练习题：

1. 用自己的话解释为什么 `RepoSource` 不能等到 Executor 里临时生成。
2. 画出 `Task -> TaskPlan -> Executor` 的依赖关系。
3. 解释为什么“拒绝计划确认”应进入 `cancelled` 而不是 `failed`。

### 16.2 Phase 1 学习检查

学完 Phase 1，建议你至少能回答：

- 为什么要先做共享后端代码库，再拆 API 和 worker 入口
- 为什么状态机、事件流、审批模型要先于具体任务类型落地
- 为什么前端骨架此时只需要路由壳层和 SSE / API 客户端骨架
- 为什么工具定义要先建立成平台资源，而不是在任务类型里硬编码

建议练习题：

1. 解释 `api`、`application`、`runtime`、`events`、`storage` 五层分别负责什么。
2. 写出创建一个 `repo_insight` 任务最少会经过哪些后端模块。
3. 解释为什么 `ToolDefinition` 不能把 secret 直接暴露给前端。

### 16.3 Phase 2 学习检查

学完 Phase 2，建议你至少能回答：

- 为什么 `repo_insight` 是当前 V1 的主链路
- 为什么公开 Git URL 必须先变成 `RepoSource`
- 为什么 Repo Read Layer 必须保持只读边界
- 为什么 `WikiProposal` 是主链路的一部分，而不是任务完成后的附加功能

建议练习题：

1. 从用户输入 Git URL 开始，写出 `repo_insight` 的 10 步主链路。
2. 说明 Planner 和 Executor 在 `repo_insight` 中各自产出的核心对象是什么。
3. 解释为什么拒绝 wiki proposal 不应导致任务失败。

### 16.4 Phase 3 学习检查

学完 Phase 3，建议你至少能回答：

- 为什么产品主入口是工作台，而不是任务详情页
- 为什么任务详情页需要回放完整生命周期
- 为什么 wiki 页面要支持来源与 revision
- 为什么工具配置页要把健康检查和风险信息一起展示

建议练习题：

1. 说明工作台、任务详情页、wiki 页面三者各自解决什么问题。
2. 解释为什么任务详情页不能只显示最终结果。
3. 说明 wiki 页面为什么要同时有“当前页”和“历史 revision”。

### 16.5 Phase 4 学习检查

学完 Phase 4，建议你至少能回答：

- 为什么 `rag_qa` 是任务类型，不是一个独立系统
- 为什么 V1 不内建 RAG，而是接外部 MCP 工具
- 为什么 `rag_qa` 也需要 Planner、Executor、Event、Approval 的统一骨架

建议练习题：

1. 比较 `repo_insight` 和 `rag_qa` 共用哪些骨架，差异主要落在哪些地方。
2. 解释为什么 MCP 工具要先走 Tool Registry，再进入任务链路。
3. 说明什么情况下 `rag_qa` 的结果值得生成 wiki proposal。

### 16.6 Phase 5 学习检查

学完 Phase 5，建议你至少能回答：

- 为什么边界验证不能只看代码 diff
- 为什么私有仓库拒绝、仓库只读约束、secret 不暴露要形成显式证据
- 为什么失败路径和取消路径也是产品能力的一部分

建议练习题：

1. 写出一个“计划确认被拒绝”的完整状态和事件变化过程。
2. 说明为什么 secret 不暴露需要同时检查 API 响应和 UI。
3. 解释为什么 Agent 产品的验收必须覆盖成功路径、失败路径和边界路径。

## 17. 建议的自测方式

如果你想把这份学习手册真正用起来，建议每读完一个阶段后做一次自测：

1. 不看文档，口头复述该阶段主目标。
2. 不看文档，写出该阶段最关键的 3 个对象或模块。
3. 选一个练习题，用自己的语言写 5 到 10 句解释。
4. 回到系统架构文档，对照自己是否漏掉关键约束。
5. 如果你已经开始实现，就把当前学习阶段和实施计划里的任务完成情况对应起来。

## 18. 维护要求

为了让本文档持续可用，后续维护时默认遵守以下规则：

- 如果 `docs/specs/claw-agent-v1-spec.md` 的产品边界改变，必须同步检查本文档
- 如果 `docs/architecture/claw-agent-v1-system-architecture.md` 的模块、状态、对象合同改变，必须同步检查本文档
- 如果 `docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 的接口、审批或事件合同改变，必须同步检查本文档
- 如果 `docs/plans/claw-agent-v1-implementation-plan.md` 的阶段、工作包或学习节奏发生明显变化，必须同步检查本文档
- 如果新增已验证通过的 `P*.x` 工作包，应同步更新 `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
- 本文档只做学习桥接，不主动发明新边界、新对象或新默认策略
