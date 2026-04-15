# Claw Agent V1 实施计划
版本：v0.6
状态：工作包级细化版
最近更新：2026-04-15
读者：产品 / 架构 / 实现评审

## 目录

- 1. 文档目的
- 2. 计划前提
- 3. 计划使用方式
- 4. 阶段总览
- 5. Phase 0：文档定稿与合同收敛
- 6. Phase 1：平台基础骨架
- 7. Phase 2：`repo_insight` 纵向切片
- 8. Phase 3：工作台、任务回放与 wiki 体验
- 9. Phase 4：`rag_qa` 纵向切片
- 10. Phase 5：边界校验与验收收口
- 11. 任务完成情况维护
- 12. 交付里程碑
- 13. 实施护栏

## 1. 文档目的

本文档把 `docs/architecture/claw-agent-v1-system-architecture.md` 转换成真正可执行的工作包级实施计划。

它重点回答：

- 每个阶段先做什么、后做什么
- 每个工作包的前置依赖是什么
- 预计代码落点在哪些目录与模块
- 每个工作包内部应先拆成哪些小步
- 每个工作包的验收标准是什么
- 需要通过什么验证方式证明阶段完成

本文档不替代 SPEC，也不替代系统架构文档。
产品边界以 `docs/specs/claw-agent-v1-spec.md` 为准，架构边界与核心合同以 `docs/architecture/claw-agent-v1-system-architecture.md` 和 `docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 为准。

## 2. 计划前提

默认前提如下：

- 当前仓库仍处于实现前阶段，允许先补文档，再开始代码
- V1 先做 `repo_insight`，后做 `rag_qa`
- 不先创建大量空目录或抽象层
- 先落一个共享后端代码库，再按入口拆 API 与 worker
- 前后端都必须围绕任务状态、审批与事件协议开发，不允许先各写一半再硬接
- 后端运行时编排优先使用 LangGraph，模型、工具、Prompt 与结构化输出抽象优先使用 LangChain
- 即使采用 LangGraph / LangChain，API、事件、审批与存储合同仍保持仓库自有边界，不把框架内部对象当成系统事实源
- 任何涉及接口、状态机、事件协议、审批模型的改动，都要先回文档同步
- 每个工作包都必须具备最小可观察验证证据，不能只靠 diff 断言“应该可以”

## 3. 计划使用方式

本计划默认按以下方式使用：

1. 先判断当前处于哪个阶段
2. 一个阶段内优先按照工作包顺序推进
3. 同一时间只推进一个主工作包，避免同时打开多个未闭环切片
4. 每完成一个工作包，就补对应验证证据
5. 如果工作包执行中发现合同缺口，先回到架构文档修正，再继续实现

工作包编号说明如下：

- `P0.x`：文档与合同收敛
- `P1.x`：平台基础骨架
- `P2.x`：`repo_insight` 主链路
- `P3.x`：工作台、任务详情与 wiki 体验
- `P4.x`：`rag_qa`
- `P5.x`：边界与验收收口

本计划的执行粒度分为三层：

- `Phase`：里程碑级目标，用于判断当前实现是否跨入下一阶段
- `Pn.x`：主工作包，用于形成一次可管理的实现闭环
- `拆单顺序`：工作包内部推荐的落地顺序，用于把一次大包拆成 2 到 4 个更小的实现动作

默认执行约束如下：

- 一个 `Pn.x` 最好对应一次明确的检查点或至少一轮可说明回滚方式的连续改动
- 一个 `Pn.x` 只有在验收标准满足且验证证据齐备后，才能标记完成并立即固化为一次独立 Git commit 检查点
- `拆单顺序` 不是新的事实源，而是实现时的推荐下钻顺序；如果实际落地中需要改写顺序，必须不破坏前置依赖
- 任何 `拆单顺序` 如果暴露出规格或合同冲突，应停止继续实现，先回写架构或计划文档
- 每个 Phase 额外给出的“最小验证样例”用于把抽象验证方式落成可执行的证明入口

## 4. 阶段总览

### Phase 0：文档定稿与合同收敛

目标：把实现必需的设计桥接文档补齐并完成复审。

### Phase 1：平台基础骨架

目标：建立最小可运行的前后端骨架、数据模型、事件协议与审批流。

### Phase 2：`repo_insight` 纵向切片

目标：打通公开 Git 仓库导入、计划确认、只读分析、结果沉淀与 wiki 建议。

### Phase 3：工作台、任务回放与 wiki 体验

目标：把工作台、任务详情页、wiki 页面和工具配置页补到可真实使用。

### Phase 4：`rag_qa` 纵向切片

目标：在已有工作空间、工具配置与 wiki 基础上接入外部 RAG MCP。

### Phase 5：边界校验与验收收口

目标：补齐失败路径、权限边界和验收证据。

## 5. Phase 0：文档定稿与合同收敛

### 阶段目标

把实现前会直接阻塞代码落地的合同全部收住，避免 Phase 1 开始后继续边写代码边猜规则。

### P0.1 系统架构桥接文档定稿

- 目标：
  - 收敛模块边界、运行时职责与任务类型扩展合同
- 前置依赖：
  - `docs/specs/claw-agent-v1-spec.md`
- 预计落点：
  - `docs/architecture/claw-agent-v1-system-architecture.md`
- 交付物：
  - 顶层目录落点
  - `services/backend` 内部模块划分
  - `repo_insight` / `rag_qa` 任务类型合同
  - 任务创建与路由合同
  - 运行时与 API 合同 companion doc
- 拆单顺序：
  - 收敛顶层代码落点与模块边界，明确 `apps/web` 与 `services/backend` 的默认职责
  - 收敛 Router、Planner、Executor 与 Knowledge Sink 的职责边界
  - 收敛任务创建、显式 task type、RepoSource 规范化三者的配合方式
- 验收标准：
  - 不再存在“是否需要先建 `packages/`”“Router 是否能静默改写 task_type”“URL 与 RepoSource 如何配合”等高优先级歧义
- 验证方式：
  - 独立子 agent 设计审查
  - 人工对照 SPEC 第 10、15、16、17、20、22 章

### P0.2 核心对象合同定稿

- 目标：
  - 把实现第一阶段必需的数据与审批合同补齐
- 前置依赖：
  - P0.1
- 预计落点：
  - `docs/architecture/claw-agent-v1-system-architecture.md`
- 交付物：
  - `Task`
  - `TaskPlan`
  - `RepoSource`
  - `TaskResult`
  - `ApprovalRequest`
  - `WikiProposal`
  - `WikiRevision`
- 拆单顺序：
  - 明确任务主对象与输入对象的最小字段与生命周期
  - 明确审批对象如何统一承接计划确认、工具审批与 wiki 应用
  - 明确 wiki proposal / revision 的主记录对象与历史模型
- 验收标准：
  - 不再需要在代码中临时发明 `TaskPlan` / `RepoSource` / wiki proposal 的字段与生命周期
- 验证方式：
  - 子 agent 复审
  - 后续工作包引用这些对象时不再出现“合同缺失”问题

### P0.3 事件协议与终态语义定稿

- 目标：
  - 把 SSE、回放和任务详情页依赖的事件协议定死
- 前置依赖：
  - P0.2
- 预计落点：
  - `docs/architecture/claw-agent-v1-system-architecture.md`
- 交付物：
  - `TaskEvent` 包络
  - 第一批事件矩阵
  - `task_cancelled` 终态事件
  - 回放与 SSE 续接语义
- 拆单顺序：
  - 定义事件包络字段与 `sequence_no` / `correlation_id` 语义
  - 定义第一批关键事件及最小 payload
  - 定义 replay 与 SSE 共用同一包络的续接约束
- 验收标准：
  - `completed` / `failed` / `cancelled` 三种终态都可被事件协议完整表达
  - 前端不需要自行猜测终态映射
- 验证方式：
  - 子 agent 复审
  - 事件矩阵检查

### P0.4 实施计划与验收路径定稿

- 目标：
  - 把阶段拆成可执行工作包，并明确每包的验证方式
- 前置依赖：
  - P0.1
  - P0.2
  - P0.3
- 预计落点：
  - `docs/plans/claw-agent-v1-implementation-plan.md`
- 交付物：
  - 当前文档
  - 阶段总览
  - 工作包顺序
  - 工作包内拆单顺序
  - 里程碑定义
- 验收标准：
  - 每个阶段至少有可执行工作包、验收标准与验证方式
  - 不再只停留在“先做 Phase 1，再做 Phase 2”的粗粒度说明
- 验证方式：
  - 子 agent 复审
  - 人工检查是否具备实施顺序、依赖与验证信息

### 阶段退出标准

- P0.1 至 P0.4 全部完成
- 不存在高优先级合同缺口
- 后续实现 agent 可以只阅读 SPEC、系统架构文档与本计划就进入 Phase 1

### 当前状态

- P0 已完成当前已识别范围内的文档桥接与多轮独立复审
- 运行时与 API companion contract 已作为实现前文档继续下钻
- 当前可进入 Phase 1，但实现中若出现新的高优先级合同缺口，应立即回到 P0 修正

### 进入 Phase 1 前阻塞项检查

以下阻塞项必须保持已收敛状态，否则不应直接进入代码实现：

- 任务创建请求是否允许显式 `task_type`、缺省 `task_type` 与输入不匹配拒绝
- `RepoSource` 是否在 `repo_insight` Planner 之前完成规范化与持久化
- `TaskPlan` 是否具备确认前可替换、确认后冻结的语义
- `ApprovalRequest` 是否统一承接 `plan_confirmation`、`tool_action`、`wiki_apply`
- `task_cancelled` 是否已成为显式终态事件，而不是前端自行推断
- 回放接口与 SSE 是否共享同一 `TaskEvent` 包络与续接语义

## 6. Phase 1：平台基础骨架

### 阶段目标

创建不会偏离架构基线的最小工程骨架，并把状态机、事件、审批和工具定义先跑通为平台能力。

### P1.1 后端工程骨架

- 目标：
  - 建立 `services/backend` 的基础工程与运行入口
- 前置依赖：
  - Phase 0
- 预计落点：
  - `services/backend/pyproject.toml`
  - `services/backend/app/api/`
  - `services/backend/app/runtime/`
  - `services/backend/app/storage/`
  - `services/backend/app/events/`
- 交付物：
  - FastAPI API 入口
  - worker 入口
  - 基础配置与启动方式
- 拆单顺序：
  - 初始化 Python 工程、依赖清单和基础配置对象
  - 建立 FastAPI 应用入口与最小健康检查
  - 建立 worker 运行入口与共享应用装配
  - 补启动命令和本地运行说明
- 验收标准：
  - 后端工程可启动
  - API 入口与 worker 入口可分别运行
- 验证方式：
  - 本地启动命令
  - 最小健康检查接口或日志输出

### P1.2 前端工程骨架

- 目标：
  - 建立 `apps/web` 的基础工程与页面路由骨架
- 前置依赖：
  - Phase 0
- 预计落点：
  - `apps/web/package.json`
  - `apps/web/src/`
  - `apps/web/src/routes/`
  - `apps/web/src/features/`
- 交付物：
  - 前端工程初始化
  - Workspace / Task / Wiki / Tool 的基础路由占位
  - SSE 消费与 API 客户端骨架
- 拆单顺序：
  - 初始化 Web 工程与开发命令
  - 建立基础路由与页面壳层
  - 建立 API 客户端与错误处理骨架
  - 建立 SSE 订阅工具与前端状态同步入口
- 验收标准：
  - 前端可启动
  - 基础页面路由可访问
- 验证方式：
  - 本地启动
  - 页面冒烟检查

### P1.3 数据模型骨架

- 目标：
  - 按架构文档建立第一批持久化模型
- 前置依赖：
  - P1.1
- 预计落点：
  - `services/backend/app/storage/models/`
  - `services/backend/app/storage/repos/`
- 交付物：
  - Workspace
  - RepoSource
  - Task
  - TaskPlan
  - TaskEvent
  - TaskResult
  - ToolDefinition
  - ApprovalRequest
  - WikiPage
  - WikiRevision
  - WikiProposal
- 拆单顺序：
  - 按架构合同定义 ORM / schema 模型
  - 按聚合边界拆出 repository 层
  - 补最小创建、读取、更新能力
  - 为关键对象补基本约束测试
- 验收标准：
  - 模型字段与架构文档合同一致
  - 关键对象具备最小 CRUD 能力
- 验证方式：
  - 模型单元测试
  - 最小持久化集成测试

### P1.4 任务创建、路由与状态机骨架

- 目标：
  - 跑通任务创建、Router 判定、计划确认、审批与终态推进
- 前置依赖：
  - P1.3
- 预计落点：
  - `services/backend/app/runtime/router.py`
  - `services/backend/app/runtime/state_machine.py`
  - `services/backend/app/application/tasks.py`
  - `services/backend/app/api/routes/tasks.py`
  - `services/backend/app/api/routes/approvals.py`
- 交付物：
  - 创建任务接口
  - 显式 / 推断任务类型逻辑
  - `plan_confirmation` 统一落为 `ApprovalRequest`
  - `cancelled` 终态推进
- 拆单顺序：
  - 定义创建任务 DTO、任务输入校验与持久化流程
  - 实现 Router 的显式选择 / 推断 / 拒绝逻辑
  - 以 LangGraph 建立最小运行时图骨架，并实现状态机与 `awaiting_plan_confirmation`、`cancelled` 等转换规则
  - 实现计划确认与拒绝后的审批落库与状态推进
- 验收标准：
  - 可以创建一个 `repo_insight` 任务并完成最小规划后进入 `awaiting_plan_confirmation`
  - 显式传入不匹配的 `task_type` 会被拒绝
  - 拒绝计划确认会进入 `cancelled`
- 验证方式：
  - API 集成测试
  - 状态机单元测试

### P1.5 事件包络、回放与 SSE 骨架

- 目标：
  - 把事件存储、回放与实时分发变成平台能力
- 前置依赖：
  - P1.4
- 预计落点：
  - `services/backend/app/events/`
  - `services/backend/app/api/task_events.py`
- 交付物：
  - 事件包络落库
  - 回放接口
  - SSE 流接口
  - `plan_created` / `task_cancelled` / `task_failed` 等基础事件
- 拆单顺序：
  - 实现统一事件包络、排序与落库
  - 实现按序回放接口
  - 实现 SSE 流与断线续接参数
  - 为基础终态和审批事件补回放 / 流式测试
- 验收标准：
  - 回放接口可以按序返回事件
  - SSE 可以从最近已知 `sequence_no` 续接
- 验证方式：
  - SSE 集成测试
  - 事件回放测试

### P1.6 工具定义与连通性测试骨架

- 目标：
  - 先把工具作为“可配置、可启停、可测试”的平台资源建立起来
- 前置依赖：
  - P1.3
- 预计落点：
  - `services/backend/app/tools/`
  - `services/backend/app/api/tools.py`
- 交付物：
  - ToolDefinition CRUD
  - 启用 / 禁用
  - 非敏感配置读写
  - 连通性测试入口
- 拆单顺序：
  - 定义工具主对象、风险标签与前后端可见字段边界
  - 实现 ToolDefinition 管理接口
  - 实现启用 / 禁用与健康检查入口
  - 为 secret 屏蔽和连通性测试补接口验证
- 验收标准：
  - 至少可以创建一个工具定义并执行连通性测试
  - secret 不出现在前端可读字段中
- 验证方式：
  - API 集成测试
  - 连通性测试模拟

### 阶段退出标准

- P1.1 至 P1.6 全部完成
- 可以创建工作空间、RepoSource、Task、ApprovalRequest
- 可以通过 API + SSE 观察到任务创建与计划生成链路

### 本阶段工作包的最小验证样例

- `P1.1`：本地执行 API 启动命令后，`GET /healthz` 返回成功；worker 启动后出现明确 boot 日志
- `P1.2`：启动前端后可访问 `/workspaces`、`/tasks/:id`、`/wiki`、`/tools` 等基础路由壳层
- `P1.3`：创建一个 workspace 与一个 task 后，数据库中可看到对应行且外键关系成立
- `P1.4`：向创建任务接口提交公开 Git URL，任务完成最小规划并进入 `awaiting_plan_confirmation`；提交不匹配的显式 `task_type` 被拒绝；拒绝计划确认后任务进入 `cancelled`
- `P1.5`：回放接口能按序返回 `task_started -> task_type_selected -> plan_created`；SSE 从已知 `sequence_no` 续接后不会重复旧事件
- `P1.6`：创建工具定义并执行健康检查时，响应中不暴露 `secret_ref`，同时返回可见的健康检查结果

### 本阶段明确不做

- 不接私有仓库
- 不做仓库写回
- 不做 `rag_qa`
- 不做复杂权限系统
- 不做复杂多进程拆分

## 7. Phase 2：`repo_insight` 纵向切片

### 阶段目标

让主任务类型形成从 Git URL 到分析结果、wiki 建议与确认处理的完整闭环。

### P2.1 RepoSource 规范化与公开仓库校验

- 目标：
  - 把用户输入的 Git URL 规范化成持久化 `RepoSource`
- 前置依赖：
  - P1.3
  - P1.4
- 预计落点：
  - `services/backend/app/application/repo_sources.py`
  - `services/backend/app/api/repo_sources.py`
- 交付物：
  - 公开 URL 校验
  - `canonical_git_url` 去重
  - workspace 级 RepoSource 持久化
- 拆单顺序：
  - 定义 Git URL 的输入格式与规范化规则
  - 实现公开仓库识别与私有 URL 拒绝
  - 实现 workspace 级去重与持久化
  - 为 URL 粘贴创建任务场景补接口测试
- 验收标准：
  - 粘贴公开 Git URL 时，系统会先规范化并持久化 `RepoSource`
  - 私有仓库 URL 会被拒绝
- 验证方式：
  - API 集成测试
  - 规范化用例测试

### P2.2 Repo Read Layer 与只读快照

- 目标：
  - 建立只读仓库快照与目录 / 文件读取能力
- 前置依赖：
  - P2.1
- 预计落点：
  - `services/backend/app/repo_read/`
- 交付物：
  - 公开仓库快照
  - 目录读取
  - 文件内容读取
  - 只读约束
- 拆单顺序：
  - 定义快照获取与缓存边界
  - 实现目录与文件读取接口
  - 实现不执行脚本、不安装依赖、不写回仓库的只读守卫
  - 为读取路径与边界拒绝补集成测试
- 验收标准：
  - 可以读取公开仓库的目录与文件
  - 不允许执行仓库脚本、安装依赖或写回仓库
- 验证方式：
  - Repo read 集成测试
  - 边界拒绝测试

### P2.3 `repo_insight` Planner

- 目标：
  - 为主任务类型生成显式计划
- 前置依赖：
  - P2.2
- 预计落点：
  - `services/backend/app/task_types/repo_insight/planner.py`
  - `services/backend/app/instructions/repo_insight/`
- 交付物：
  - `repo_insight` 输入校验
  - Planner 计划生成
  - `TaskPlan` 持久化与版本控制
- 拆单顺序：
  - 定义 `repo_insight` 的输入 schema 与上下文加载方式
  - 优先用 LangChain 的结构化输出能力实现 Planner 输出的 `TaskPlan`
  - 实现计划重生成、确认前覆盖与确认后不可变语义
  - 为 plan 生成、展示与确认前状态补测试
- 验收标准：
  - 可以生成可展示、可确认的计划
  - 计划确认后 `TaskPlan` 进入不可变快照语义
- 验证方式：
  - Planner 单元测试
  - 任务创建到计划生成的集成测试

### P2.4 `repo_insight` Executor 与结果产出

- 目标：
  - 把只读仓库分析链路执行出来
- 前置依赖：
  - P2.3
- 预计落点：
  - `services/backend/app/task_types/repo_insight/executor.py`
  - `services/backend/app/application/task_results.py`
- 交付物：
  - 目录 / 文件分析调用链
  - 结构化 `TaskResult`
  - 结果摘要与来源说明
- 拆单顺序：
  - 以 LangGraph 节点和边实现按计划推进的分析执行器骨架
  - 实现目录 / 文件读取与分析调用链编排
  - 实现结果汇总、来源摘要与任务完成落库
  - 为执行期事件流和结果结构补端到端测试
- 验收标准：
  - 用户可以提交一个公开 Git URL 并完成一次分析任务
  - 任务执行期间会产生完整事件流
- 验证方式：
  - 端到端集成测试
  - 结果结构检查

### P2.5 WikiProposal 与 wiki 确认流

- 目标：
  - 让主链路在结果产出后进入 wiki 建议与确认处理
- 前置依赖：
  - P2.4
- 预计落点：
  - `services/backend/app/knowledge/`
  - `services/backend/app/api/wiki_proposals.py`
- 交付物：
  - `WikiProposal` 生成
  - `awaiting_wiki_confirmation`
  - 应用 / 拒绝 / 跳过 wiki 建议
  - `WikiRevision` 写入
- 拆单顺序：
  - 定义结果到 wiki proposal 的生成规则
  - 实现 proposal 持久化与审批快照
  - 实现批准、拒绝、跳过三种处理路径
  - 为 revision 写入与任务终态推进补测试
- 验收标准：
  - wiki 建议可以被批准或拒绝
  - 拒绝 wiki 建议不会导致任务失败
- 验证方式：
  - WikiProposal 集成测试
  - 状态机测试

### P2.6 主链路最小前端接入

- 目标：
  - 为 `repo_insight` 提供最小可用的工作台操作路径
- 前置依赖：
  - P1.2
  - P2.5
- 预计落点：
  - `apps/web/src/features/tasks/`
  - `apps/web/src/features/workbench/`
- 交付物：
  - 任务创建入口
  - 计划确认 UI
  - 基础事件流显示
  - wiki 建议处理入口
- 拆单顺序：
  - 建立工作台任务创建与 URL 输入入口
  - 建立计划展示与确认交互
  - 建立任务事件流显示与终态反馈
  - 建立 wiki 建议处理入口与结果回显
- 验收标准：
  - 用户可以从工作台发起一次 `repo_insight`
  - 计划、事件、审批和 wiki 建议都能被看到并处理
- 验证方式：
  - 前后端联调
  - UI 冒烟验证

### 阶段退出标准

- P2.1 至 P2.6 全部完成
- `repo_insight` 主链路可用
- 系统能够证明仅接受公开仓库，并始终通过只读快照执行分析

### 本阶段工作包的最小验证样例

- `P2.1`：向系统粘贴公开 Git URL 会生成规范化 `RepoSource`；粘贴私有仓库 URL 时直接拒绝，不进入 Planner
- `P2.2`：对公开仓库能读取目录树与文件内容；尝试触发仓库脚本执行、依赖安装或写回路径时得到明确拒绝
- `P2.3`：创建 `repo_insight` 任务后能生成可展示 `TaskPlan`；确认前可重生成，确认后不能被静默覆盖
- `P2.4`：提交一个真实公开仓库后，任务产生完整事件流并写出结构化 `TaskResult`
- `P2.5`：生成 wiki proposal 后，批准、拒绝、跳过三种处理路径都可落库；拒绝 proposal 不导致任务失败
- `P2.6`：用户能在工作台输入 Git URL、确认计划、看到事件、处理 wiki 建议并获得最终结果回显

### 本阶段明确不做

- 不执行仓库脚本
- 不安装依赖
- 不写回仓库
- 不为任意新任务类型预建通用复杂框架

## 8. Phase 3：工作台、任务回放与 wiki 体验

### 阶段目标

把工作台、任务详情页、wiki 页面和工具配置页补到可真实使用，而不是只保留最小调试入口。

本阶段建议按三条用户路径收口：

- 任务读写路径：工作台发起任务、任务详情回放、结果查看
- wiki 资产路径：proposal 处理、页面浏览、页面编辑、历史查看
- 工具管理路径：工具配置、启停、健康检查与风险信息展示

### P3.1 Workspace 列表页与导航

- 目标：
  - 建立工作空间主导航与最近活动概览
- 前置依赖：
  - P1.2
  - P1.3
- 预计落点：
  - `apps/web/src/features/workspaces/`
- 交付物：
  - Workspace 列表页
  - 创建工作空间
  - 最近任务与最近更新 wiki 摘要
- 拆单顺序：
  - 建立 workspace 列表与创建入口
  - 建立工作空间跳转与主导航结构
  - 接入最近任务与 wiki 摘要视图
- 验收标准：
  - 用户可以创建并进入工作空间
- 验证方式：
  - UI 冒烟验证
  - API 联调

### P3.2 Workspace 工作台强化

- 目标：
  - 把工作台从最小操作入口补成主使用面
- 前置依赖：
  - P2.6
- 预计落点：
  - `apps/web/src/features/workbench/`
- 交付物：
  - 对话输入
  - 任务类型展示 / 提示
  - 计划展示与确认
  - 当前结果展示
  - 审批处理
- 拆单顺序：
  - 强化工作台布局与输入区
  - 强化当前任务状态、计划与审批展示
  - 强化执行中结果区与终态反馈区
- 验收标准：
  - 工作台可以完整承接 `repo_insight` 的主流程
- 验证方式：
  - UI 手动验收
  - SSE 联调验证

### P3.3 任务详情页与生命周期回放

- 目标：
  - 把事件、工具调用、审批和最终结果变成可回看的任务详情页
- 前置依赖：
  - P1.5
  - P2.4
  - P2.5
- 预计落点：
  - `apps/web/src/features/task-detail/`
- 交付物：
  - 时间线视图
  - 工具调用区块
  - 审批节点区块
  - 最终结果区块
- 拆单顺序：
  - 建立详情页基本路由与数据加载
  - 建立时间线和事件回放 UI
  - 建立工具调用、审批与结果区块
- 验收标准：
  - 用户可以在任务详情页看到完整生命周期
- 验证方式：
  - UI 冒烟验证
  - 事件回放联调

### P3.4 Wiki 页面与历史浏览

- 目标：
  - 把 wiki 资产补成可阅读、可编辑、可查看来源与历史的页面
- 前置依赖：
  - P2.5
- 预计落点：
  - `apps/web/src/features/wiki/`
  - `services/backend/app/api/wiki_pages.py`
- 交付物：
  - wiki 页面浏览
  - 最近更新记录
  - 页面来源
  - 手动编辑
- 拆单顺序：
  - 建立 wiki 页面浏览与列表入口
  - 建立页面来源、最近更新与 revision 读取
  - 建立手动编辑与保存接口
- 验收标准：
  - 用户可以浏览 wiki 页面并看到最近更新记录
- 验证方式：
  - UI 冒烟验证
  - wiki revision 集成测试

### P3.5 工具配置页与健康检查展示

- 目标：
  - 把工具定义和连通性测试能力补成可操作的管理页
- 前置依赖：
  - P1.6
- 预计落点：
  - `apps/web/src/features/tools/`
- 交付物：
  - 查看已配置工具
  - 新增 / 编辑 / 启用 / 禁用工具
  - 健康检查结果展示
- 拆单顺序：
  - 建立工具列表与详情面板
  - 建立新增 / 编辑 / 启停交互
  - 建立健康检查结果展示与错误反馈
- 验收标准：
  - 工具配置页可以展示健康检查结果
  - 用户可以启用 / 禁用工具
- 验证方式：
  - UI 冒烟验证
  - API 联调

### 阶段退出标准

- P3.1 至 P3.5 全部完成
- 工作台、任务详情页、wiki 页面和工具配置页都达到“可真实使用”的最低水平

### 本阶段工作包的最小验证样例

- `P3.1`：用户可以创建 workspace，并在列表页看到最近任务和最近更新 wiki 摘要
- `P3.2`：工作台能完整承接一次 `repo_insight` 的创建、计划确认、执行观察和结果查看
- `P3.3`：任务详情页能展示时间线、工具调用、审批记录和最终结果，不依赖手工刷新拼接
- `P3.4`：用户能浏览 wiki 页面、查看来源与最近 revision，并手动编辑保存
- `P3.5`：工具页能新增或编辑工具、执行健康检查，并显示启用状态与检查结果

## 9. Phase 4：`rag_qa` 纵向切片

### 阶段目标

在已有工具体系、工作空间上下文和 wiki 资产基础上接入第二任务类型。

### P4.1 外部 RAG MCP 工具接入

- 目标：
  - 把外部 RAG MCP 工具接成可配置、可测试、可调用的工具能力
- 前置依赖：
  - P1.6
- 预计落点：
  - `services/backend/app/tools/mcp/`
- 交付物：
  - MCP 工具适配
  - 连通性测试
  - 风险标签接入
- 拆单顺序：
  - 实现 MCP 工具适配层与基础配置
  - 接入健康检查与连接诊断
  - 接入风险标签与审批策略映射
- 验收标准：
  - 用户可以配置并连接一个外部 RAG MCP 工具
- 验证方式：
  - MCP 连接集成测试
  - 工具健康检查测试

### P4.2 `rag_qa` Planner / Executor

- 目标：
  - 为第二任务类型建立规划与执行链路
- 前置依赖：
  - P4.1
  - P1.4
  - P1.5
- 预计落点：
  - `services/backend/app/task_types/rag_qa/`
  - `services/backend/app/instructions/rag_qa/`
- 交付物：
  - `rag_qa` 的 `TaskTypeDefinition`
  - Planner
  - Executor
  - 结构化问答结果
- 拆单顺序：
  - 定义 `rag_qa` 的输入 / 结果合同与上下文加载规则
  - 优先用 LangChain 的结构化输出能力实现 Planner 计划生成
  - 以 LangGraph 承载 Executor 调 MCP 工具并产出结构化结果的执行编排
  - 为问答结果与失败路径补端到端测试
- 验收标准：
  - 用户可以创建 `rag_qa` 任务并获得结构化结果
- 验证方式：
  - 端到端集成测试
  - 结果结构检查

### P4.3 `rag_qa` 工作台接入与 wiki 价值判断

- 目标：
  - 把 `rag_qa` 接入工作台，并在有长期价值时生成 wiki 建议
- 前置依赖：
  - P4.2
  - P3.2
- 预计落点：
  - `apps/web/src/features/workbench/`
  - `apps/web/src/features/tasks/`
- 交付物：
  - `rag_qa` 创建入口
  - 结果展示
  - 可选 wiki 建议流
- 拆单顺序：
  - 在工作台接入 `rag_qa` 的创建和提示
  - 接入结果展示与引用说明
  - 接入“有长期价值时才生成 wiki proposal”的判定结果展示
- 验收标准：
  - 当结果具有长期价值时，可以生成 wiki 建议
- 验证方式：
  - 前后端联调
  - UI 冒烟验证

### 阶段退出标准

- P4.1 至 P4.3 全部完成
- `rag_qa` 任务类型达到 V1 的第二主能力标准

### 本阶段工作包的最小验证样例

- `P4.1`：用户可以配置一个外部 RAG MCP 工具，并得到成功或失败的连通性反馈
- `P4.2`：创建 `rag_qa` 任务后可生成计划、执行问答并产出结构化结果与引用摘要
- `P4.3`：用户可以在工作台发起 `rag_qa`；当结果被判定有长期价值时，系统生成可处理的 wiki proposal

### 本阶段明确不做

- 不内建 RAG 系统
- 不建设复杂检索索引或长期记忆

## 10. Phase 5：边界校验与验收收口

### 阶段目标

把成功路径、失败路径和非目标边界都变成可证明的验收结果。

### P5.1 仓库与工具边界验证

- 目标：
  - 把仓库和工具边界从文档要求变成可验证行为
- 前置依赖：
  - P2.2
  - P4.1
- 预计落点：
  - 测试目录
  - 验收脚本
- 交付物：
  - 公开仓库验证
  - 私有仓库拒绝
  - 不执行脚本
  - 不安装依赖
  - 工具风险边界验证
- 拆单顺序：
  - 为公开仓库与私有仓库 URL 分别补边界测试
  - 为脚本执行、依赖安装、仓库写回补拒绝测试
  - 为工具风险标签与审批边界补验收脚本
- 验收标准：
  - 私有仓库被拒绝
  - 仓库脚本执行与依赖安装路径被禁止
- 验证方式：
  - 边界测试
  - 验收脚本

### P5.2 失败、超时、拒绝与取消路径验证

- 目标：
  - 把主流程之外的失败路径收口
- 前置依赖：
  - P1.5
  - P2.5
  - P4.2
- 预计落点：
  - 测试目录
  - 可观察性日志与事件验证
- 交付物：
  - 工具超时 / 失败可见性验证
  - 拒绝计划审批验证
  - 拒绝阻塞式工具审批验证
  - `task_cancelled` 终态验证
- 拆单顺序：
  - 为工具失败与超时补事件与详情页验证
  - 为计划确认拒绝与运行时审批拒绝补状态测试
  - 为 `cancelled` 终态事件与 UI 呈现补联调检查
- 验收标准：
  - 工具超时和失败会进入任务事件流与任务详情页
  - 拒绝计划审批或阻塞式工具审批会使任务安全结束
- 验证方式：
  - 失败路径集成测试
  - UI 联调验证

### P5.3 前端敏感信息边界与验收清单对照

- 目标：
  - 完成 V1 收口前的安全与验收核对
- 前置依赖：
  - P5.1
  - P5.2
- 预计落点：
  - 测试目录
  - 文档与验收清单
- 交付物：
  - secret 不暴露前端的检查
  - 对照 SPEC 第 20 章的验收清单
  - 最终验收记录
- 拆单顺序：
  - 检查前端 API 响应与 UI 中的敏感字段暴露
  - 对照 SPEC 第 20 章逐项建立验收证据
  - 产出最终验收记录与剩余风险说明
- 验收标准：
  - 前端不可见任何 secret 引用或敏感值
  - SPEC 第 20 章的验收项全部可给出证据
- 验证方式：
  - API 响应检查
  - UI 检查
  - 最终验收清单

### 阶段退出标准

- P5.1 至 P5.3 全部完成
- V1 的成功路径、失败路径和边界约束均具备证据

### 本阶段工作包的最小验证样例

- `P5.1`：私有仓库 URL 被拒绝；仓库脚本执行、依赖安装与仓库写回均被阻断并留下可观察证据
- `P5.2`：工具超时、计划拒绝、运行时审批拒绝都能在事件流与任务详情页中看到明确终态
- `P5.3`：前端接口响应与 UI 中无 secret 暴露；SPEC 第 20 章的验收项逐条附有测试、截图或日志证据

## 11. 任务完成情况维护

### 维护规则

参考 `DEV_SPEC.md` 的进度跟踪方式，本计划维护统一的任务完成情况。

状态说明如下：

- `[ ]`：未开始
- `[~]`：进行中
- `[x]`：已完成

维护要求如下：

- 每完成一个工作包后，立即更新对应状态、完成日期与证据 / 备注
- 每完成一个已验证通过的 `P*.x` 工作包后，同步更新 `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
- 如果一个工作包处于进行中但存在阻塞，在“证据 / 备注”中明确写出阻塞点
- 一个工作包只有在“验收标准已满足”且“最小验证样例已有证据”后，才能从 `[~]` 更新为 `[x]`
- 当某个 `P*.x` 工作包从 `[~]` 更新为 `[x]` 时，应同步形成一次已验证通过的独立 Git commit 检查点
- 没有验证证据的中间态，不应标记为 `[x]`，也不应以“工作包完成”名义提交
- 如果后续实现回退导致原有验证失效，应把对应工作包状态退回 `[~]` 或 `[ ]`

### 总体进度

| 阶段 | 工作包总数 | 已完成 | 进行中 | 进度 |
| --- | --- | --- | --- | --- |
| Phase 0 | 4 | 4 | 0 | 100% |
| Phase 1 | 6 | 4 | 0 | 67% |
| Phase 2 | 6 | 0 | 0 | 0% |
| Phase 3 | 5 | 0 | 0 | 0% |
| Phase 4 | 3 | 0 | 0 | 0% |
| Phase 5 | 3 | 0 | 0 | 0% |
| 总计 | 27 | 8 | 0 | 30% |

### Phase 0：任务完成情况

| 任务编号 | 任务名称 | 状态 | 完成日期 | 证据 / 备注 |
| --- | --- | --- | --- | --- |
| P0.1 | 系统架构桥接文档定稿 | [x] | 2026-04-14 | `docs/architecture/claw-agent-v1-system-architecture.md` 与 `docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 已形成实现前设计基线 |
| P0.2 | 核心对象合同定稿 | [x] | 2026-04-14 | `TaskPlan`、`RepoSource`、`ApprovalRequest`、`WikiProposal`、`WikiRevision` 合同已写入架构文档 |
| P0.3 | 事件协议与终态语义定稿 | [x] | 2026-04-14 | 事件矩阵、`task_cancelled`、SSE / replay 续接语义已收敛到架构文档 |
| P0.4 | 实施计划与验收路径定稿 | [x] | 2026-04-14 | 当前计划文档已细化到工作包与拆单顺序级别，并通过独立复审 |

### Phase 1：任务完成情况

| 任务编号 | 任务名称 | 状态 | 完成日期 | 证据 / 备注 |
| --- | --- | --- | --- | --- |
| P1.1 | 后端工程骨架 | [x] | 2026-04-15 | `services/backend/` 已提供 FastAPI API 入口、`GET /healthz`、worker 入口与本地启动说明；已通过 `python scripts/validate_harness.py`、`services/backend/.venv/Scripts/python -m pytest services/backend/tests`、真实 `uvicorn` 启动与 `services/backend/.venv/Scripts/python -m app.worker --once` 验证 |
| P1.2 | 前端工程骨架 | [x] | 2026-04-15 | `apps/web/` 已提供 React + TypeScript + Vite 工程入口、Workspace / Workbench / Task / Wiki / Tool 路由壳、API 客户端骨架与 SSE 订阅入口；已通过 `npm.cmd install`、`npm.cmd run build`，并通过 `vite preview` 对 `/`、`/workspaces`、`/tasks/demo-task`、`/wiki`、`/tools` 的 HTTP 200 冒烟验证 |
| P1.3 | 数据模型骨架 | [x] | 2026-04-15 | `services/backend/app/storage/` 已提供 SQLAlchemy 数据模型、数据库装配与 repository 层；已通过 `services/backend/.venv/Scripts/python -m pip install -e \"services/backend[dev]\"` 和 `services/backend/.venv/Scripts/python -m pytest services/backend/tests`，其中 `test_storage.py` 覆盖模型字段、最小 CRUD 与 RepoSource 去重约束 |
| P1.4 | 任务创建、路由与状态机骨架 | [x] | 2026-04-15 | `services/backend/app/application/`、`services/backend/app/runtime/` 与 `services/backend/app/api/routes/` 已提供任务创建、Router 判定、LangGraph 规划骨架、状态机推进与计划确认审批接口；已通过 `services/backend/.venv/Scripts/python -m pip install -e \"services/backend[dev]\"`、`services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`，其中 `test_tasks_api.py` 覆盖创建任务、显式 `task_type` 不匹配拒绝与拒绝计划确认进入 `cancelled`，`test_task_state_machine.py` 覆盖状态机转换规则 |
| P1.5 | 事件包络、回放与 SSE 骨架 | [x] | 2026-04-15 | `services/backend/app/events/` 已提供统一事件包络落库、按序回放与进程内广播骨架，`services/backend/app/api/routes/task_events.py` 已开放 replay / SSE 接口；已通过 `services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`，其中 `test_task_events_api.py` 覆盖 `task_started -> task_type_selected -> plan_created -> approval_requested` 的按序回放，以及从 `after_sequence_no=4` 续接得到 `approval_resolved -> task_cancelled` 的 SSE 响应 |
| P1.6 | 工具定义与连通性测试骨架 | [x] | 2026-04-15 | `services/backend/app/tools/` 已提供最小健康检查骨架，`services/backend/app/api/routes/tools.py` 已开放 ToolDefinition CRUD、启停与健康检查接口；已通过 `services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`，其中 `test_tools_api.py` 覆盖创建工具、更新工具、启停、健康检查与 `secret_ref` 不出现在前端可读响应中的边界 |

### Phase 2：任务完成情况

| 任务编号 | 任务名称 | 状态 | 完成日期 | 证据 / 备注 |
| --- | --- | --- | --- | --- |
| P2.1 | RepoSource 规范化与公开仓库校验 | [x] | 2026-04-15 | `services/backend/app/application/repo_sources.py` 已提供公开 HTTP(S) Git URL 规范化、workspace 级 `canonical_git_url` 去重与显式 / 隐式 RepoSource 创建；`services/backend/app/api/routes/repo_sources.py` 已开放 RepoSource 管理接口，并且 `POST /tasks` 复用同一套校验逻辑；已通过 `services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`，其中 `test_repo_sources_api.py` 覆盖公开 URL 规范化去重与私有 URL 拒绝，`test_tasks_api.py` 覆盖私有 URL 在进入 Planner 前被拒绝 |
| P2.2 | Repo Read Layer 与只读快照 | [x] | 2026-04-15 | `services/backend/app/repo_read/` 已提供只读快照、目录读取、文件内容读取与变更型操作拒绝骨架，`RepoReadService` 会把快照元数据回写到 `RepoSource`；已通过 `services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`，其中 `test_repo_read.py` 覆盖快照回写、目录读取、文件读取与脚本执行 / 依赖安装 / 写回拒绝；另已尝试对真实 GitHub 公开仓库做冒烟验证，但当前环境访问 GitHub API 超时，因此未将该冒烟结果作为完成证据 |
| P2.3 | `repo_insight` Planner | [x] | 2026-04-15 | `services/backend/app/task_types/repo_insight/` 已提供 `RepoInsightPlanner` 与输入校验，`services/backend/app/runtime/planning_graph.py` 已把 `repo_insight` 规划委派给任务类型专属 Planner，`POST /tasks/{task_id}/plan/regenerate` 已支持确认前重生成与 `TaskPlan.version` 递增；已通过 `services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`，其中 `test_repo_insight_planner.py` 覆盖 repo snapshot / 根目录条目 / `focus_scope` 驱动的计划生成，`test_tasks_api.py` 覆盖计划确认前可重生成、确认后不可静默覆盖，`test_task_events_api.py` 验证该链路仍保持既有事件回放语义 |
| P2.4 | `repo_insight` Executor 与结果产出 | [x] | 2026-04-15 | `services/backend/app/task_types/repo_insight/executor.py` 已提供最小只读执行器，`services/backend/app/application/task_results.py` 已提供执行结果落库、执行期事件记录与任务终态推进，`services/backend/.venv/Scripts/python -m app.worker --once` 已能处理 `executing` 任务；已通过 `services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`，其中 `test_tasks_api.py` 覆盖计划确认后由 worker 执行、结果落库、结构化 `TaskResult` 与完整执行事件流 |
| P2.5 | WikiProposal 与 wiki 确认流 | [x] | 2026-04-15 | worker 执行完成后已能生成 `WikiProposal` 与 `wiki_apply` 审批，并把任务推进到 `awaiting_wiki_confirmation`；`POST /approvals/{approval_id}/resolve` 已支持批准、拒绝、跳过 proposal，批准时会写入 / 更新 `WikiPage` 并追加 `WikiRevision`，拒绝 proposal 不导致任务失败；已通过 `services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`，其中 `test_tasks_api.py` 覆盖生成 wiki proposal、批准后写页并完成任务、拒绝后无页面写入但任务仍完成 |
| P2.6 | 主链路最小前端接入 | [ ] |  |  |

### Phase 3：任务完成情况

| 任务编号 | 任务名称 | 状态 | 完成日期 | 证据 / 备注 |
| --- | --- | --- | --- | --- |
| P3.1 | Workspace 列表页与导航 | [ ] |  |  |
| P3.2 | Workspace 工作台强化 | [ ] |  |  |
| P3.3 | 任务详情页与生命周期回放 | [ ] |  |  |
| P3.4 | Wiki 页面与历史浏览 | [ ] |  |  |
| P3.5 | 工具配置页与健康检查展示 | [ ] |  |  |

### Phase 4：任务完成情况

| 任务编号 | 任务名称 | 状态 | 完成日期 | 证据 / 备注 |
| --- | --- | --- | --- | --- |
| P4.1 | 外部 RAG MCP 工具接入 | [ ] |  |  |
| P4.2 | `rag_qa` Planner / Executor | [ ] |  |  |
| P4.3 | `rag_qa` 工作台接入与 wiki 价值判断 | [ ] |  |  |

### Phase 5：任务完成情况

| 任务编号 | 任务名称 | 状态 | 完成日期 | 证据 / 备注 |
| --- | --- | --- | --- | --- |
| P5.1 | 仓库与工具边界验证 | [ ] |  |  |
| P5.2 | 失败、超时、拒绝与取消路径验证 | [ ] |  |  |
| P5.3 | 前端敏感信息边界与验收清单对照 | [ ] |  |  |

## 12. 交付里程碑

- `M0`：Phase 0 完成，系统架构与实施计划定稿，可开始代码实现
- `M1`：Phase 1 完成，平台基础骨架、状态机、事件流与审批模型可运行
- `M2`：Phase 2 完成，`repo_insight` 主链路跑通
- `M3`：Phase 3 完成，工作台、任务详情页、wiki 页面与工具页可真实使用
- `M4`：Phase 4 完成，`rag_qa` 主链路接入完成
- `M5`：Phase 5 完成，V1 边界与验收证据收口

## 13. 实施护栏

在进入代码实现时，默认遵守以下护栏：

- 一次只推进一个阶段中的一个主工作包
- 任何新增目录都必须能在 `AGENTS.md` 或相关设计文档中找到入口
- 任何涉及接口、状态机、事件协议、审批模型的改动，都先回文档同步
- 任何运行时链路改动完成后，都必须给出可观察验证证据
- 当同一类错误反复出现时，优先把规则升级到脚本、测试或 lint，而不是重复口头提醒
- 如果工作包在推进中暴露新的合同缺口，优先回到 Phase 0 收敛，而不是继续硬写代码
