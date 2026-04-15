# 仓库级 Harness 架构说明
版本：v0.2
状态：生效中
最近更新：2026-04-15
读者：在本仓库中工作的 agent / 维护者

## 1. 文档目的

本文档定义 Claw Agent 仓库级 Harness 的当前设计基线。

它回答的不是产品做什么，而是：

- agent 应该先看哪些文件
- repo-local skills 如何被路由和使用
- 哪些仓库级约束已经被锁定
- 当前最小可执行的校验入口是什么
- 哪些 Harness 组件已经存在，哪些暂时有意不做

本文档不替代产品规格。
产品范围、V1 边界与默认产品决策，仍以 `docs/specs/claw-agent-v1-spec.md` 为准。

## 2. 与其他事实源的关系

当前仓库的相关文档分工如下：

- 人类读者与仓库首页入口：`README.md`
- 产品事实源：`docs/specs/claw-agent-v1-spec.md`
- 仓库入口与路由地图：`AGENTS.md`
- 仓库级 Harness 设计基线：`docs/architecture/repo-harness-architecture.md`
- 仓库级 Harness 演进计划：`docs/plans/repo-harness-improvement-plan.md`
- 系统设计桥接：`docs/architecture/claw-agent-v1-system-architecture.md`
- 实施排序与阶段目标：`docs/plans/claw-agent-v1-implementation-plan.md`
- 重要结构改动与回滚线索：`docs/logs/change-journal.md`
- 最小仓库级机械校验：`python scripts/validate_harness.py`

如果上述文档发生冲突：

1. 先确认是否是产品事实冲突
2. 产品事实仍优先回到 `docs/specs/claw-agent-v1-spec.md`
3. 仓库导航、skill 路由与校验规则再回到 `AGENTS.md` 和本文档同步修正

## 3. 当前 Harness 目标

当前仓库已进入 `Phase 1` 的早期实现阶段，因此 Harness 的目标不是覆盖所有未来情况，而是先保证以下几点：

- 新进入的 agent 能在两跳内找到当前事实源、工作阶段和关键技能入口
- repo-local skills 采用渐进披露和信号触发，而不是默认全量预读
- 重要结构改动具备 change journal 和可说明的回滚方式
- 已验证完成的 `P*.x` 工作包会立即固化为独立 Git commit 检查点
- 已存在的 `services/backend/` 与 `apps/web/` 不会脱离文档、计划与导航入口单独漂移
- 最稳定、最不依赖主观判断的仓库约束，已经有最小机械校验入口
- Harness 本身保持轻量，不提前为尚未发生的实现阶段铺满基础设施

## 4. 当前 Harness 分层

### 4.1 入口与路由层

`AGENTS.md` 是仓库级入口地图，只负责：

- 说明当前产品方向和工作阶段
- 指出产品事实源与 repo-local skills 的入口
- 定义按阶段和问题信号加载 skill 的规则
- 告诉后续 agent 结束结构性改动前需要做哪些最小检查

`AGENTS.md` 不是百科全书，不承担大段细节设计说明。

`README.md` 面向人类读者和仓库首页访客，负责做轻量导航，不替代 `AGENTS.md` 或产品规格。

### 4.2 产品事实层

`docs/specs/claw-agent-v1-spec.md` 负责锁定：

- V1 的产品定位
- 任务类型边界
- 非目标范围
- 系统层级和验收标准

任何影响产品行为、接口、边界或默认策略的变更，都应先回到 SPEC，再同步仓库导航文档。

### 4.3 仓库治理技能层

`skills/` 目录承载 repo-local skills。
当前已被仓库正式路由和使用的 skill 分为三类：

- Harness 总入口：`skills/harness-engineering-zh/SKILL.md`
- 仓库治理与诊断：`skills/harness-gap-analysis/SKILL.md`、`skills/agent-legibility-first/SKILL.md`、`skills/doc-sync-and-source-of-truth/SKILL.md`、`skills/mechanize-the-rule/SKILL.md`
- 变更安全与验证：`skills/git-version-control/SKILL.md`、`skills/agent-observable-validation/SKILL.md`、`skills/subagent-design-review/SKILL.md`

这些 skill 负责按需提供仓库级判断方法，而不是替代产品规格或实现文档。

### 4.4 变更证据层

`docs/logs/change-journal.md` 是重要仓库级改动的证据和回滚索引。

当前 journal 记录至少要包含：

- 目标
- 涉及文件
- Git 状态
- 回滚方式

对于实施计划中的 `P*.x` 工作包，journal 不替代 Git 检查点；它与已验证后的独立 commit 一起构成“可回滚 + 可读”的双重证据。

### 4.5 最小机械校验层

`python scripts/validate_harness.py` 负责校验当前最稳定的 Harness 约束，包括：

- 关键文档与脚本是否存在
- 已路由的 repo-local skill 文件是否存在
- `skills/*/SKILL.md` 是否具备最小 frontmatter
- `AGENTS.md` 是否仍然引用关键 Harness 路径
- `docs/logs/change-journal.md` 的每条 entry 是否具备核心字段

它不是完整 CI，也不负责验证产品功能。
它只是仓库级 Harness 的最小反馈回路。

## 5. 默认工作流

当 agent 在本仓库工作时，默认采用以下顺序：

1. 阅读 `AGENTS.md`
2. 阅读 `docs/specs/claw-agent-v1-spec.md`
3. 如果任务直接涉及 harness、repo-local skill 或仓库治理，再读取本文档与 `docs/plans/repo-harness-improvement-plan.md`
4. 开始重要改动前，先走 `skills/git-version-control/SKILL.md` 的检查点与 journal 规则
5. 根据当前阶段与问题信号，按需加载其他 repo-local skill
6. 如果改动影响事实源、导航、长期目录或默认策略，先做文档同步判断
7. 完成结构性改动后，运行 `python scripts/validate_harness.py`
8. 如果本次任务完成了某个 `P*.x` 工作包，验证通过后立即创建独立 Git commit 检查点
9. 在最终汇报中明确写出：改了什么、为什么改、验证证据是什么、还有什么未覆盖

## 6. 当前有意暂缓的 Harness 组件

为避免过度工程化，以下 Harness 组件当前有意不做或延后引入：

- 不默认创建 `.harness/` 工作状态目录，也不预先放入 `progress.md` / `handoff.md`
- 不预先建设 CI、GC Agent 或完整 Eval 套件
- 不在没有稳定代码模块前引入 lint、类型边界或测试脚手架约束
- 不默认引入多 agent 编排结构，只有在单 agent 明确成为瓶颈时才升级

这些能力在真正进入实现阶段、并且出现真实摩擦后，再按需落地。

## 7. 下一阶段的进入条件

当仓库进入以下情形时，应继续补强 Harness：

- 开始出现稳定的代码模块和目录边界
  - 在 `docs/architecture/claw-agent-v1-system-architecture.md` 基础上继续细化 API、数据流与模块边界说明
  - 再考虑 lint、测试和模块边界约束
- 出现跨会话、跨数日的实现任务
  - 再引入工作状态文件、handoff artifact 或更明确的进度跟踪
- 出现真实 UI / API / worker 链路
  - 再补 `agent-observable-validation` 所需的可观察证据与执行验证
- 出现重复的 review 问题或文档漂移
  - 再把规则升格为脚本、测试或更强的 skill 约束

当前阶段的判断原则仍然是：先做最小但持久的补强，不做“看起来完整”的过度搭建。
