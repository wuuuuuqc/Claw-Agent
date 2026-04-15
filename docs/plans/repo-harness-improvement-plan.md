# 仓库级 Harness 改进计划
版本：v0.3
状态：进行中
最近更新：2026-04-15
读者：需要继续补强仓库级 Harness 的 agent / 维护者

## 1. 计划目标

本计划用于把当前仓库的 Harness 改进工作拆成可执行的阶段，而不是一次性堆砌文档、脚本和规则。

目标不是构建“大而全”的 Agent 基础设施，而是让仓库在当前阶段具备：

- 清晰的 Harness 路由
- 清晰的 Harness 设计基线
- 最小可执行的仓库级反馈回路
- 后续按阶段继续补强的路径

## 2. 当前 Gap Analysis

### 当前阻塞点

仓库级 Harness 的基础入口层已经建立：`AGENTS.md`、`README.md`、repo-local skills、change journal 与 `scripts/validate_harness.py` 已可共同工作。

系统架构桥接、运行时 / API 合同和实施计划也已经补齐，`services/backend/` 与 `apps/web/` 的最小工程骨架已经开始落地。

当前新的主要风险不再是“找不到文档”，而是：

- 真实实现目录可能脱离规格、架构和计划单独漂移
- UI、API、worker 与 SSE 链路可能只靠 diff 猜测，而没有足够的可观察证据

### 缺失的 Harness 是什么

当前最需要继续补的是两层：

- 进入实现阶段后的目录可读性、导航同步与回滚纪律
- UI / API / worker / SSE 链路的可观察验证与反馈回路

### 为什么“再试一次”不是正确解法

如果在进入实现阶段后不继续补 Harness：

- `apps/web/` 与 `services/backend/` 的演进会更容易脱离计划与事实源
- 同一个 `P*.x` 工作包的验证证据与 Git 检查点会再次断开
- 前端与后端链路容易退回“看起来像可以”的主观判断

因此，下一步必须在推进实现时同步补可观察验证、目录导航与回滚纪律，而不是只依赖对话记忆推进。

## 3. Phase 1：建立当前阶段可用的 Harness 基线

### 目标

把当前仓库已经存在的 Harness 组件正式接起来，并让它们具备最小可验证性。

### 交付物

- `README.md` 作为人类读者与仓库首页入口
- `AGENTS.md` 正式路由 `skills/harness-engineering-zh/SKILL.md`
- `docs/architecture/repo-harness-architecture.md`
- `docs/plans/repo-harness-improvement-plan.md`
- `scripts/validate_harness.py`
- `docs/logs/change-journal.md` 中对应的变更记录

### 验收标准

- 仓库首页读者能从 `README.md` 找到 `AGENTS.md`、SPEC 与 Harness 自检入口
- 新 agent 能从 `AGENTS.md` 找到 Harness 设计与改进计划
- 仓库内已经被正式引用的关键 Harness 路径可被脚本校验
- change journal 的核心 entry 结构可被脚本检查
- 上述改动本身不改变产品 SPEC 与 V1 边界

当前状态：

- 本阶段已完成

## 4. Phase 2：进入实现阶段前的约束补强

### 触发条件

- 开始创建 `apps/`、`services/`、`packages/` 等真实实现目录
- 出现稳定的模块边界和命名约定

### 计划内容

- 在 `docs/architecture/` 中补系统级架构说明，而不是把实现判断继续堆在 `AGENTS.md`
- 在 `docs/plans/` 中补与系统架构对应的 V1 实施计划
- 根据真实模块边界补最小目录与依赖方向约束
- 当跨会话任务开始成为常态时，再引入工作状态 artifact，例如进度文件或 handoff 模板

### 本阶段明确不做

- 不为了未来可能的模块而提前生成大批空目录
- 不在没有真实代码边界前发明 lint 规则

## 5. Phase 3：进入运行时与验证阶段后的反馈回路

### 触发条件

- 仓库开始出现 UI、API、worker、SSE、工具调用链路等真实运行时能力

### 计划内容

- 为关键链路定义可观察成功信号
- 为真实失败案例建立最小 eval backlog
- 在出现重复质量问题时，把规则升级为脚本、测试或更强的自动检查

### 本阶段明确不做

- 不在没有真实运行链路前伪造 Eval 体系
- 不把“应该以后会需要”的校验先全部铺上

## 6. 当前非目标

本计划当前明确不包括以下内容：

- 内建多 agent 编排框架
- 完整 CI 流水线
- 运行时功能测试体系
- 与产品功能实现无关的大规模脚手架
- 为尚未出现的问题预先建设复杂 Harness

## 7. 维护规则

后续如果继续补强仓库级 Harness，应遵循以下顺序：

1. 先判断属于哪个阶段
2. 只补当前最薄弱的一层
3. 如果新增长期结构或默认规则，同步更新 `AGENTS.md`
4. 如果新增了可机械化的稳定约束，优先扩展 `scripts/validate_harness.py`
5. 把改动写入 `docs/logs/change-journal.md`

本计划本身不是产品事实源，而是仓库级 Harness 的演进路径说明。
