# AGENTS.md

## 仓库目的

本仓库用于构建 **Claw Agent**，一个以学习 Agent 框架为主要目标、同时保持真实可用性的自托管 Web Agent 产品。

当前 V1 的产品重心不是“大而全的万能助手”，而是：

- 以工作空间为中心的 Agent 工作台
- 以任务类型扩展为骨架的产品结构
- 以公开 Git 项目解读与 wiki 沉淀为主场景
- 以外部 MCP 接入的 RAG 问答为第二任务类型

当前项目已进入按工作包推进的实现阶段。仓库中的首要事实源仍然不是“代码即事实”，而是产品与系统规格文档。

在开始任何实现、重构、脚手架搭建或目录扩展之前，先阅读并遵循当前 SPEC。

## 当前事实源

当前产品范围、默认决策和 V1 边界，以以下文档为准：

- `docs/specs/claw-agent-v1-spec.md`

如果后续实现与 SPEC 冲突，优先处理冲突本身，不要悄悄偏离规格。
如果需要改变产品方向或系统边界，应先更新相关规格文档，再继续实现。

当前仓库的项目级 Harness skills 位于：

- `skills/`

## 当前 Harness 设计基线

当任务目标直接涉及 harness、repo-local skills、agent 工作方式或仓库治理时，以以下文档为准：

- `docs/architecture/repo-harness-architecture.md`
- `docs/plans/repo-harness-improvement-plan.md`

最小仓库级自检入口：

- `python scripts/validate_harness.py`

对人类读者与仓库首页访客的简要入口：

- `README.md`

上述文档只负责仓库级 harness 设计与演进，不替代 `docs/specs/claw-agent-v1-spec.md` 的产品事实源地位，也不自动进入默认必读集合。

## 当前系统设计与实施基线

当任务开始进入系统设计定稿、模块边界划分或实现准备时，以以下文档为准：

- `docs/architecture/claw-agent-v1-system-architecture.md`
- `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
- `docs/architecture/claw-agent-v1-technical-study-guide.md`
- `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
- `docs/plans/claw-agent-v1-implementation-plan.md`

其中：

- `docs/architecture/claw-agent-v1-system-architecture.md` 负责实现前系统设计基线
- `docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 负责运行时与 API 合同细化
- `docs/architecture/claw-agent-v1-technical-study-guide.md` 负责学习导读与技术理解，不是新的事实源
- `docs/architecture/claw-agent-v1-work-package-learning-notes.md` 负责按已完成工作包沉淀细粒度学习记录，不是新的事实源
- `docs/plans/claw-agent-v1-implementation-plan.md` 负责实施顺序、任务完成情况与验收路径

上述文档负责把 SPEC 桥接到模块边界、接口合同、状态机、事件协议与实施顺序，不替代产品规格事实源。

## 当前阶段

当前仓库处于 **Phase 2：`repo_insight` 主链路纵向切片阶段**。

这意味着：

- 可以继续按 `docs/plans/claw-agent-v1-implementation-plan.md` 推进 `P2.x` 工作包
- 当前重心是把已形成的后端主链路继续接到前端最小可用路径
- 仍应保持规格、架构、实现、验证和 journal 同步
- 不应在没有明确计划或规格支撑的情况下跨阶段铺开大量业务模块或重型基础设施
- 如果实现中暴露合同缺口，应先回到文档收敛，再继续编码

如果任务目标不明确，先收敛问题，再开始编码。

## 对 Agent 的工作方式要求

在本仓库中工作时，默认遵循以下流程：

1. 先读 `docs/specs/claw-agent-v1-spec.md`
2. 先确认任务是否属于当前 V1 范围
3. 先计划，再实现
4. 改动涉及产品行为、接口、边界或默认策略时，同步更新相关文档
5. 完成后做最小可证明的验证，不要在没有验证证据的情况下声称“已完成”
6. 结构性改动完成前，运行 `python scripts/validate_harness.py` 或同等级别的最小仓库级校验
7. 每完成一个 `P*.x` 工作包并验证通过后，立即创建一次独立 Git commit 检查点
8. 每完成一个 `P*.x` 工作包并验证通过后，同步更新 `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
9. 没有验证证据的中间态，不要宣称对应工作包“已完成”，也不要随意以“工作包完成”名义提交

如果任务只是文档整理，也应保证文档之间口径一致，不要制造新的事实源冲突。

## 项目级 Harness Skills

以下 skills 是当前仓库的项目级约束补充，不替代通用 `superpowers`，而是用于仓库级判断与治理：

- `skills/harness-engineering-zh/SKILL.md`
- `skills/harness-gap-analysis/SKILL.md`
- `skills/agent-legibility-first/SKILL.md`
- `skills/doc-sync-and-source-of-truth/SKILL.md`
- `skills/mechanize-the-rule/SKILL.md`
- `skills/agent-observable-validation/SKILL.md`
- `skills/git-version-control/SKILL.md`
- `skills/subagent-design-review/SKILL.md`

当项目级 skill 与通用流程 skill 同时适用时：

- 项目级 skill 负责仓库上下文、事实源和治理判断
- `superpowers` 负责通用开发流程、实现纪律和验证纪律

不要用更长的 prompt 替代本应使用的项目级 skill。

## Repo-Local Skill 装配

本仓库采用“轻路由 + 按需加载”的 repo-local skill 装配方式。

默认必读集合只有：

- `AGENTS.md`
- `docs/specs/claw-agent-v1-spec.md`
- `skills/git-version-control/SKILL.md`

强约束如下：

- 不要在开始任务时默认加载 `skills/` 下全部 repo-local skills
- `AGENTS.md` 负责路由，不负责展开每个 skill 的完整内容
- 其他 repo-local skills 只在命中当前阶段与问题信号时按需加载

阶段路由只用于缩小判断范围，不等于进入该阶段就默认加载一组 skills。
真正的加载触发以问题信号为准。

### 阶段路由

| 当前阶段 | 优先判断重点 | 常见按需 skill |
| --- | --- | --- |
| 规格 / 设计阶段 | 事实源、范围边界、设计定稿准备 | `doc-sync-and-source-of-truth`、`subagent-design-review`、`agent-legibility-first` |
| 计划阶段 | 计划是否与事实源一致、是否需要补结构说明 | `doc-sync-and-source-of-truth`、`agent-legibility-first`、`subagent-design-review` |
| 实现阶段 | 回滚能力、范围漂移、反复卡住 | `git-version-control`、`doc-sync-and-source-of-truth`、`harness-gap-analysis` |
| 验证阶段 | 是否存在可观察证据、是否只是凭 diff 猜测 | `agent-observable-validation` |
| 治理 / 复盘阶段 | 是否需要把重复问题固化成长期规则 | `mechanize-the-rule`、`harness-gap-analysis` |

### 信号触发

| 出现的信号 | 应加载的 skill |
| --- | --- |
| 开始重要改动、需要检查点或明确回滚方式 | `skills/git-version-control/SKILL.md` |
| 任务目标直接是完善 harness、改进 agent 工作方式或诊断 agent 质量 | `skills/harness-engineering-zh/SKILL.md` |
| 修改事实源、行为边界、默认策略、接口口径 | `skills/doc-sync-and-source-of-truth/SKILL.md` |
| 新增长期存在的目录、文档、共享结构或导航规则 | `skills/agent-legibility-first/SKILL.md` |
| 正在验证 UI、API、worker、任务流或工具链路，不能只靠 diff 判断 | `skills/agent-observable-validation/SKILL.md` |
| 同一个 review 问题、手工检查项或纠正动作反复出现 | `skills/mechanize-the-rule/SKILL.md` |
| 实现反复卡住、需求反复漂移、反复返工仍无进展 | `skills/harness-gap-analysis/SKILL.md` |
| 规格、设计、架构说明或实施计划已有初稿，准备定稿前需要独立审查 | `skills/subagent-design-review/SKILL.md` |

## Skills 使用约束

在本仓库中，以下触发条件视为强约束。
这些条件用于按需触发 skill，不表示进入仓库时应默认预读全部 repo-local skills：

- 开始任何重要仓库改动、需要检查点或需要考虑回滚时，先使用 `skills/git-version-control/SKILL.md`
- 任务目标直接是完善 harness、改进 agent 工作方式或诊断 agent 质量时，先使用 `skills/harness-engineering-zh/SKILL.md`
- 实现反复卡住、需求反复漂移、反复重试仍没有进展时，先使用 `skills/harness-gap-analysis/SKILL.md`
- 新增长期存在的目录、文档、共享模块、仓库说明或导航规则时，先使用 `skills/agent-legibility-first/SKILL.md`
- 修改行为、接口、默认策略、边界定义或事实源文档时，先使用 `skills/doc-sync-and-source-of-truth/SKILL.md`
- 同一条 review 意见、手工检查项或错误反复出现时，先使用 `skills/mechanize-the-rule/SKILL.md`
- 验证 UI、API、worker、任务流、工具调用链路等不可只靠 diff 判断的改动时，先使用 `skills/agent-observable-validation/SKILL.md`
- 规格、架构说明、设计文档或实施计划已有初稿，且准备定稿前需要独立审查时，先使用 `skills/subagent-design-review/SKILL.md`

推荐顺序：

1. `AGENTS.md`
2. `docs/specs/claw-agent-v1-spec.md`
3. `skills/git-version-control/SKILL.md`
4. 命中当前阶段与问题信号的项目级 skill
5. 再进入通用 `superpowers` 流程

## 目录约定

当前已存在并已启用的目录：

- `README.md`：面向人类读者的仓库首页入口与导航说明
- `docs/specs/`：产品规格与设计基线
- `docs/logs/`：重要结构改动与回滚线索日志
- `docs/architecture/`：仓库级 harness 设计基线与后续系统架构说明
- `docs/plans/`：仓库级 harness 演进计划与后续实施计划
- `apps/web/`：前端最小工程骨架、基础路由壳、API 客户端与 SSE 入口
- `services/backend/`：后端最小工程骨架、FastAPI API 入口与 worker 入口
- `skills/`：项目级 Harness Engineering skills
- `scripts/`：仓库级校验脚本与辅助工具

后续建议按以下方式扩展：

- `docs/specs/`：产品规格、功能规格、设计说明
- `docs/architecture/`：系统架构、模块边界、关键数据流
- `docs/plans/`：可执行实施计划
- `apps/`：前端或 Web 应用
- `services/`：后端 API、runtime、worker 等服务
- `packages/`：共享类型、客户端、工具抽象等公共模块

在继续扩展实现前，不要为了“看起来完整”而一次性创建大量空目录。
优先创建那些被当前任务真实需要的结构。

## 代码与架构原则

在没有更新 SPEC 的前提下，默认遵守以下方向：

- 产品形态：工作空间中心的 Web Agent 工作台
- 部署方式：单用户 / 单主要操作者自托管
- Runtime 模型：Planner + Executor
- Agent runtime 技术方向：LangGraph 优先组织 Router / Planner / Executor / 状态推进，LangChain 优先承载模型、工具、Prompt 与结构化输出抽象
- 任务结构：任务类型扩展优先
- 主任务类型：公开 Git 项目解读与 wiki 生成 / 更新建议
- 第二任务类型：通过外部 RAG MCP 完成知识问答
- skill / prompt 策略：渐进披露，不默认全量加载，按任务类型与当前阶段最小必要注入上下文
- 工具策略：内建工具 + MCP 工具 + 本地注册工具
- 仓库分析：仅支持公开 Git 仓库的只读分析
- 知识沉淀：以 workspace wiki 与任务历史为主，不先做复杂长期记忆系统
- 前端 / 后端方向：TypeScript 前端 + Python 后端
- 基础设施方向：PostgreSQL + Redis

不要擅自把 V1 扩展为以下范围：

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

## 文档优先级

当多个文档同时存在时，默认按以下优先级理解：

1. 当前任务中用户明确提出的要求
2. 最新的规格或设计文档
3. `AGENTS.md`
4. 尚未更新的历史说明

`AGENTS.md` 是入口地图，不是完整事实数据库。
详细设计应下沉到 `docs/` 中，而不是不断把细节堆进这个文件。

## 修改文档时的要求

当你修改规格、设计或计划文档时：

- 保持术语一致
- 保持路径、模块命名和职责描述一致
- 不要留下 `TBD`、`TODO`、`以后再说` 之类的空洞占位
- 如果改变了默认方向，要明确指出改了什么，以及为什么改
- 如果新增文档，应让 `AGENTS.md` 继续能把后续 agent 导航到正确位置

## 修改代码时的要求

当仓库进入实现阶段后，默认要求如下：

- 优先做小而可验证的改动
- 不要一次引入与当前任务无关的大规模重构
- 不要发明未经规格支持的新能力边界
- 新增公共模块前，先确认它是否真的会被多个子系统共享
- 涉及接口、数据结构、事件流或任务状态机的变更时，先检查是否需要补文档

## 日志与回滚要求

当前仓库使用以下文件保留重要变更日志：

- `docs/logs/change-journal.md`

强约束如下：

- 重要结构改动、流程约束改动、skills 变更、事实源调整都必须记录 journal
- journal 记录必须包含：目标、涉及文件、Git 状态、回滚方式
- 优先使用 Git 检查点和 `git revert` 做回滚
- 每完成一个已验证通过的 `P*.x` 工作包，应立即形成一次独立 Git commit 检查点
- 不要依赖破坏性历史重写作为默认回滚方案
- 如果尚未形成提交，journal 必须提供手动回滚说明

## 提交结果时的要求

在汇报工作结果时，优先说明：

- 改了什么
- 为什么这样改
- 是否影响当前 SPEC 或默认边界
- 做了什么验证
- 还有哪些风险或未覆盖项

不要只说“完成了”，要让下一位人类或 agent 能快速接手。

## 当前建议

如果你是首次进入这个仓库的 agent，建议按这个顺序开始：

1. 阅读 `AGENTS.md`
2. 阅读 `docs/specs/claw-agent-v1-spec.md`
3. 阅读 `skills/git-version-control/SKILL.md`
4. 如果任务目标直接与 harness、repo-local skill 或 agent 工作方式相关，再阅读 `docs/architecture/repo-harness-architecture.md` 与 `docs/plans/repo-harness-improvement-plan.md`
5. 如果任务目标包含学习当前系统设计，再阅读 `docs/architecture/claw-agent-v1-technical-study-guide.md`
6. 如果任务目标是复盘已完成工作包或把实现结果转成学习材料，再阅读 `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
7. 如果任务开始进入系统设计定稿、模块边界划分或实现准备，再阅读 `docs/architecture/claw-agent-v1-system-architecture.md`、`docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 与 `docs/plans/claw-agent-v1-implementation-plan.md`
8. 用几句话总结当前产品目标与 V1 边界
9. 判断当前处于哪个工作阶段
10. 仅在命中问题信号时再加载对应 repo-local skill
11. 再决定是补文档、写计划，还是开始实现
12. 在结束结构性改动前，运行 `python scripts/validate_harness.py`

如果你无法从现有文档判断事实，请先暴露不确定点，不要自行脑补为既定事实。
