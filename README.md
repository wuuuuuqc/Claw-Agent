# Claw Agent

Claw Agent 是一个以学习 Agent 框架为主要目标、同时保持真实可用性的自托管 Web Agent 项目。

当前仓库已从规格收敛进入 `Phase 2` 的 `repo_insight` 主链路落地阶段。现阶段的重点是在不偏离规格的前提下，把公开仓库来源、只读分析链路、显式 Planner 与 wiki 沉淀主路径逐步跑通。

## 当前重点

- 以工作空间为中心的 Agent 工作台
- 以任务类型扩展为骨架的产品结构
- 以公开 Git 项目解读与 wiki 沉淀为主场景
- 以外部 MCP 接入的 RAG 问答为第二任务类型
- 技术学习主线优先围绕 LangGraph 与 LangChain 组织

## 先看哪里

如果你是第一次进入仓库，建议按这个顺序：

1. 阅读 `AGENTS.md`
2. 阅读 `docs/specs/claw-agent-v1-spec.md`
3. 如果任务与仓库治理或 agent 工作方式有关，再阅读：
   - `docs/architecture/repo-harness-architecture.md`
   - `docs/plans/repo-harness-improvement-plan.md`
4. 如果你的目标是学习当前 V1 的系统结构、关键对象和主链路，再阅读：
   - `docs/architecture/claw-agent-v1-technical-study-guide.md`
   - `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
5. 如果任务开始进入系统设计定稿、模块边界划分或实现准备，再阅读：
   - `docs/architecture/claw-agent-v1-system-architecture.md`
   - `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
   - `docs/plans/claw-agent-v1-implementation-plan.md`
6. 在结构性改动完成前，运行 `python scripts/validate_harness.py`

## 当前事实源

产品范围、默认决策和 V1 边界，以 `docs/specs/claw-agent-v1-spec.md` 为准。

`AGENTS.md` 是仓库入口地图，不是完整事实数据库。
仓库级 Harness 的设计与演进，分别下沉到：

- `docs/architecture/repo-harness-architecture.md`
- `docs/plans/repo-harness-improvement-plan.md`

系统设计与实现准备的基线文档为：

- `docs/architecture/claw-agent-v1-technical-study-guide.md`
- `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
- `docs/architecture/claw-agent-v1-system-architecture.md`
- `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
- `docs/plans/claw-agent-v1-implementation-plan.md`

## 当前目录

- `AGENTS.md`：agent 入口地图与仓库级强约束
- `docs/specs/`：产品规格与设计基线
- `docs/architecture/`：仓库级 harness 设计基线与后续系统架构文档
- `docs/plans/`：可执行计划与演进路线
- `docs/logs/`：重要改动与回滚线索日志
- `apps/web/`：前端最小工程骨架、基础路由壳、API 客户端与 SSE 入口
- `services/backend/`：后端最小工程骨架、FastAPI 入口与 worker 入口
- `skills/`：项目级 repo-local skills
- `scripts/`：仓库级校验脚本与辅助工具

## 当前实现起点

当前已完成 `Phase 1 / P1.1` 与 `Phase 1 / P1.2`：

- `services/backend/` 提供后端最小工程骨架、FastAPI API 入口与 worker 入口
- `apps/web/` 提供前端最小工程骨架、基础路由壳、API 客户端与 SSE 订阅入口

当前已继续完成 `Phase 1 / P1.3`：

- `services/backend/app/storage/` 提供 SQLAlchemy 数据模型骨架、数据库装配与 repository 层
- 后端已具备 Workspace、RepoSource、Task、TaskPlan、TaskEvent、TaskResult、ToolDefinition、ApprovalRequest、WikiPage、WikiRevision、WikiProposal 的最小持久化能力

当前已继续完成 `Phase 1 / P1.4`：

- `services/backend/app/application/` 已提供任务创建、任务读取与计划确认审批解析的最小应用层
- `services/backend/app/runtime/` 已提供 Task Router、LangGraph 规划图骨架与任务状态机骨架
- 后端已开放 `POST /tasks`、`GET /tasks/{task_id}`、`GET /workspaces/{workspace_id}/tasks`、`GET /approvals/{approval_id}` 与 `POST /approvals/{approval_id}/resolve`
- 当前 `POST /tasks` 会在进程内完成最小规划草案生成，并把任务推进到 `awaiting_plan_confirmation`，作为后续事件流、SSE 与执行链路继续扩展的运行时起点

当前已继续完成 `Phase 1 / P1.5`：

- `services/backend/app/events/` 已提供任务事件持久化、按任务序号排序的回放读取与进程内广播骨架
- 后端已开放 `GET /tasks/{task_id}/events` 与 `GET /tasks/{task_id}/events/stream`
- 现有任务创建与计划确认链路会产出统一 `TaskEvent` 包络，包括 `task_started`、`task_type_selected`、`plan_created`、`approval_requested`、`approval_resolved`、`plan_confirmed` 与 `task_cancelled`
- 当前 SSE 骨架与 replay 共享同一包络和 `after_sequence_no` 续接语义；流接口会在短暂空闲后结束，便于前端后续按最近序号重连

当前已继续完成 `Phase 1 / P1.6`：

- `services/backend/app/tools/` 已提供最小工具健康检查骨架，当前可对 `in_process`、`stdio` 与 `http` 三类 transport 做配置级连通性判断
- 后端已开放 `GET /tools`、`POST /tools`、`GET /tools/{tool_id}`、`PATCH /tools/{tool_id}`、`DELETE /tools/{tool_id}`、`POST /tools/{tool_id}/enable`、`POST /tools/{tool_id}/disable` 与 `POST /tools/{tool_id}/health-check`
- 工具定义已支持最小 CRUD、显式启停与健康检查结果落库
- 当前工具响应只返回前端可见摘要字段，不回显 `secret_ref`

当前已继续完成 `Phase 2 / P2.1`：

- `services/backend/app/application/repo_sources.py` 已把公开仓库 URL 规范化、workspace 级去重与显式 / 隐式 `RepoSource` 创建收拢成统一应用层
- 后端已开放 `POST /repo-sources` 与 `GET /workspaces/{workspace_id}/repo-sources`
- `POST /tasks` 在处理 `repo_insight` 的 `git_url` 时，会先复用同一套 RepoSource 规范化规则，再进入 Planner
- 当前仅接受公开 HTTP(S) Git 仓库 URL；SSH、带凭据 URL、本地地址与测试中标记为私有的仓库地址会被拒绝

当前已继续完成 `Phase 2 / P2.2`：

- `services/backend/app/repo_read/` 已提供只读仓库快照、目录读取、文件内容读取与变更型操作拒绝骨架
- `RepoReadService` 会把快照信息回写到 `RepoSource.default_branch`、`last_snapshot_commit`、`last_snapshot_at` 与 `last_snapshot_status`
- 当前 repo-read provider 先以 GitHub 托管的公开仓库为默认实现落地，便于后续继续扩展其他公开 Git host
- 仓库脚本执行、依赖安装和写回路径在 repo-read 层会被显式拒绝

当前已继续完成 `Phase 2 / P2.3`：

- `services/backend/app/task_types/repo_insight/` 已提供面向主任务类型的 `RepoInsightPlanner`
- Planner 当前会读取 repo snapshot、顶层目录条目与 `focus_scope`，并用 LangChain 的结构化输出抽象生成可展示 `TaskPlan`
- 后端已开放 `POST /tasks/{task_id}/plan/regenerate`，允许在计划确认前重生成当前草案，并把 `TaskPlan.version` 与审批快照版本同步递增
- 已确认计划不会被该接口静默覆盖，只有 `awaiting_plan_confirmation` 且存在待处理计划确认审批时才允许重生成

当前已继续完成 `Phase 2 / P2.4`：

- `services/backend/app/task_types/repo_insight/executor.py` 已提供最小只读执行器，会读取 repo snapshot、根目录和代表性文件，生成结构化 `TaskResult`
- `services/backend/app/application/task_results.py` 已把执行期结果落库、执行事件记录和任务终态推进收拢为独立应用层
- `services/backend/.venv/Scripts/python -m app.worker --once` 现在不再只是启动检查，而是会处理处于 `executing` 的任务并写出分析结果
- 当前主链路已经可以跑通“创建任务 -> 计划确认 -> worker 执行 -> 任务完成 -> 结果可读”的最小闭环

当前已继续完成 `Phase 2 / P2.5`：

- worker 在执行完 `repo_insight` 后会生成 `WikiProposal` 和 `wiki_apply` 审批，把任务推进到 `awaiting_wiki_confirmation`
- 现有 `POST /approvals/{approval_id}/resolve` 已支持对 wiki proposal 做 `approved`、`rejected`、`skipped` 处理
- 批准 proposal 会写入或更新 `WikiPage` 并追加 `WikiRevision`；拒绝 proposal 不会导致任务失败
- 后端已开放 `GET /wiki-proposals/{proposal_id}`、`GET /wiki-pages/{page_id}` 与 `GET /workspaces/{workspace_id}/wiki-pages`

当前默认技术方向：

- 运行时编排优先使用 LangGraph
- 模型、工具、Prompt 与结构化输出抽象优先使用 LangChain

最小本地启动路径：

1. `py -3.11 -m venv services/backend/.venv`
2. `services/backend/.venv/Scripts/python -m pip install -e "services/backend[dev]"`
3. `npm.cmd --prefix apps/web install`
4. `services/backend/.venv/Scripts/python -m uvicorn app.api.main:app --app-dir services/backend`
5. `npm.cmd --prefix apps/web run dev -- --host 127.0.0.1 --port 5173`
6. `services/backend/.venv/Scripts/python -m app.worker --once`

## 当前非目标

当前仓库明确不把 V1 扩展为以下范围：

- 多租户 SaaS
- 私有仓库支持
- 可写仓库操作
- Shell 执行
- 桌面级电脑操作自动化
- 原生插件市场
- 远程执行节点
- 企业级 SSO
- 定时工作流系统
- 内建 RAG 系统实现

如果某项改动需要引入这些能力，应先回到规格层讨论。
