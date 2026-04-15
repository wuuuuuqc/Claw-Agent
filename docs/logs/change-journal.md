# Change Journal

本文件记录仓库级结构调整、流程约束变更、技能新增与其他需要可回滚线索的重要修改。

记录要求：

- 每次重要改动至少记录一次
- 记录目标、涉及文件、当前 Git 状态与回滚方式
- 已有 Git 提交后，优先使用 `git revert` 或回到检查点分支进行回滚
- 未形成 Git 提交前，必须写清楚手动回滚方式

## 2026-04-14

### Entry 001

- 目标：初始化仓库级 Harness Engineering skills、使用约束、变更日志与 Git 基线
- 涉及文件：
  - `AGENTS.md`
  - `docs/logs/change-journal.md`
  - `skills/harness-gap-analysis/SKILL.md`
  - `skills/agent-legibility-first/SKILL.md`
  - `skills/doc-sync-and-source-of-truth/SKILL.md`
  - `skills/mechanize-the-rule/SKILL.md`
  - `skills/agent-observable-validation/SKILL.md`
  - `skills/git-version-control/SKILL.md`
- Git 状态：
  - 仓库已于本次工作中初始化为 Git 仓库
  - 当前分支：`main`
  - 本机尚未配置 `git config user.name` / `git config user.email`，因此尚未自动创建提交检查点
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `skills/` 目录、删除 `docs/logs/change-journal.md` 中本条记录，并将 `AGENTS.md` 恢复到不含项目级 skills 约束的版本
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 当前产品事实源仍为 `docs/specs/claw-agent-v1-spec.md`
  - 当前新增 skills 为项目级 repo-local skills，不替代已有 `superpowers`，而是补充 Harness Engineering 所需的仓库判断与约束

### Entry 002

- 目标：为本地仓库配置 Git 远程仓库 `origin`
- 涉及文件：
  - `docs/logs/change-journal.md`
- Git 状态：
  - 本地仓库已初始化，当前分支：`main`
  - 远程仓库目标：`https://github.com/wuuuuuqc/Claw-Agent.git`
  - 远端当前未发现现有分支头，按空仓库处理
  - 本机仍未配置 `git config user.name` / `git config user.email`
- 回滚方式：
  - 如需撤销远程绑定，执行 `git remote remove origin`
  - 若仅需修改远程地址，执行 `git remote set-url origin <new-url>`
- 说明：
  - 本次只配置远程，不创建提交、不推送
  - 后续若要创建初始提交，需要先配置 Git 身份信息

### Entry 003

- 目标：为当前仓库补充本地 Git 身份配置
- 涉及文件：
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 配置范围：仅当前仓库（`--local`）
  - 目标身份：
    - `user.name = nomyA`
    - `user.email = 1097338256@qq.com`
- 回滚方式：
  - 如需移除本地身份，执行：
    - `git config --local --unset user.name`
    - `git config --local --unset user.email`
  - 如需替换身份，执行新的 `git config --local user.name ...` 与 `git config --local user.email ...`
- 说明：
  - 本次仅补本仓库身份配置，不修改全局 Git 设置
  - 身份配置完成后，本仓库即可创建本地提交检查点

### Entry 004

- 目标：新增“设计阶段子 agent 审查”项目级 skill，并将其纳入仓库约束
- 涉及文件：
  - `skills/subagent-design-review/SKILL.md`
  - `AGENTS.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 本地 Git 身份已配置
  - 当前仍未创建提交检查点
- 回滚方式：
  - 删除 `skills/subagent-design-review/`
  - 从 `AGENTS.md` 中移除该 skill 的列表项与使用约束
  - 删除本条 journal 记录
  - 若后续已形成提交，优先使用 `git revert <commit>`
- 说明：
  - 本 skill 用于在规格、设计、架构说明与实施计划定稿前，调用独立子 agent 做设计审查
  - 它不替代 `superpowers:brainstorming` 或 `superpowers:writing-plans`，而是在设计与计划草稿已经存在时提供独立审查回路

### Entry 005

- 目标：将 V1 事实源从“代码仓分析中心”重构为“工作空间中心、任务类型可扩展、以 Repo Insight 为主场景的学习型 Agent”
- 涉及文件：
  - `docs/specs/claw-agent-v1-spec.md`
  - `AGENTS.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 本次修改前后均存在未跟踪文件，仓库整体仍处于初始化后的早期文档阶段
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，手动将 `docs/specs/claw-agent-v1-spec.md` 恢复到上一版内容，将 `AGENTS.md` 中关于工作空间中心、任务类型扩展、Repo Insight / RAG QA 的描述恢复为旧版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 当前事实源仍为 `docs/specs/claw-agent-v1-spec.md`，但其内容已按新的产品方向整体重写
  - 新的 V1 默认方向强调：工作空间工作台、显式计划、半自动执行、风险审批、wiki 沉淀、`repo_insight` 主任务类型、通过 MCP 接入的 `rag_qa`

### Entry 006

- 目标：将 skill / prompt 设计明确为“渐进披露、按需加载”，避免默认全量注入上下文窗口
- 涉及文件：
  - `docs/specs/claw-agent-v1-spec.md`
  - `AGENTS.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 仓库整体仍处于初始化后的文档阶段，存在未跟踪文件
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，手动删除 `docs/specs/claw-agent-v1-spec.md` 中关于 `Skill / Instruction Layer` 和“渐进披露”默认决策的描述，将 `AGENTS.md` 中对应入口约束恢复为前一版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动属于默认策略变化，不新增独立事实源
  - 当前锁定方向为：skill / prompt 资产只按任务类型、当前阶段和最小必要上下文进行加载，不采用默认全量加载策略

### Entry 007

- 目标：为 repo-local skills 建立“默认最小装配 + 阶段 / 信号按需加载”的仓库级路由规则
- 涉及文件：
  - `AGENTS.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 仓库整体仍处于初始化后的文档阶段，存在未跟踪文件
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，手动删除 `AGENTS.md` 中的 `Repo-Local Skill 装配` 章节，将 `Skills 使用约束`、`推荐顺序` 与 `当前建议` 恢复为前一版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动只影响仓库级 skill 导航与装配规则，不改变产品事实源
  - 当前默认最小装配集合为：`AGENTS.md`、`docs/specs/claw-agent-v1-spec.md`、`skills/git-version-control/SKILL.md`
  - 其余 repo-local skills 改为通过 `AGENTS.md` 中的阶段路由与问题信号按需加载，不再默认全量预读

### Entry 008

- 目标：为当前仓库补齐 Harness 设计基线、改进计划与最小机械校验回路，并把 `harness-engineering-zh` 纳入正式路由
- 涉及文件：
  - `AGENTS.md`
  - `docs/architecture/repo-harness-architecture.md`
  - `docs/plans/repo-harness-improvement-plan.md`
  - `scripts/validate_harness.py`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 仓库整体仍处于规格/设计主导阶段，存在未跟踪文件
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，手动删除 `docs/architecture/repo-harness-architecture.md`、`docs/plans/repo-harness-improvement-plan.md` 与 `scripts/validate_harness.py`
  - 将 `AGENTS.md` 中关于 Harness 设计基线、`harness-engineering-zh` 路由、目录启用状态与校验命令的内容恢复到前一版本
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动不改变产品 SPEC 与 V1 边界，只补强仓库级 Harness 的可读性与可验证性
  - 当前新增的校验脚本只负责仓库级结构与文档约束，不替代未来的实现测试、运行验证或 CI
  - `skills/harness-engineering-zh/SKILL.md` 现在被正式纳入仓库路由，用于直接处理 Harness Engineering 任务

### Entry 009

- 目标：补充人类读者入口 `README.md`，并将更多稳定的 Harness 规则机械化到 `scripts/validate_harness.py`
- 涉及文件：
  - `README.md`
  - `AGENTS.md`
  - `docs/architecture/repo-harness-architecture.md`
  - `docs/plans/repo-harness-improvement-plan.md`
  - `scripts/validate_harness.py`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 仓库整体仍处于规格/设计主导阶段，存在未跟踪文件
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `README.md`
  - 将 `AGENTS.md`、`docs/architecture/repo-harness-architecture.md`、`docs/plans/repo-harness-improvement-plan.md` 中关于 `README.md` 的导航说明恢复到前一版本
  - 将 `scripts/validate_harness.py` 恢复为不校验 `README.md`、文档元数据、AGENTS 行数与 journal 编号的前一版本
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - `README.md` 只作为人类读者与仓库首页访客的轻量入口，不替代 `AGENTS.md` 或产品规格
  - 当前新增的机械校验属于稳定仓库规则：入口路径、文档元数据、AGENTS 体量和 journal 编号
  - 本次改动仍不改变产品 SPEC 与 V1 默认边界

### Entry 010

- 目标：补充 V1 系统架构说明与实施计划，解决“从 SPEC 到实现落点”之间的桥接缺口，并同步仓库导航
- 涉及文件：
  - `AGENTS.md`
  - `README.md`
  - `docs/architecture/repo-harness-architecture.md`
  - `docs/architecture/claw-agent-v1-system-architecture.md`
  - `docs/plans/repo-harness-improvement-plan.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `scripts/validate_harness.py`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 当前仍处于文档先行阶段，尚未开始正式实现代码落地
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `docs/architecture/claw-agent-v1-system-architecture.md` 与 `docs/plans/claw-agent-v1-implementation-plan.md`
  - 将 `AGENTS.md`、`README.md`、`docs/architecture/repo-harness-architecture.md`、`docs/plans/repo-harness-improvement-plan.md`、`scripts/validate_harness.py` 恢复到不引用上述新文档的前一版本
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动不改变 V1 产品边界，而是把现有 SPEC 进一步桥接成可实现的系统设计与实施顺序
  - 新增文档主要收敛了模块边界、任务类型合同、状态机、审批模型、事件协议与阶段性交付路径
  - 当前改动完成后，准备实现的 agent 应同时阅读 SPEC、系统架构文档与实施计划

### Entry 011

- 目标：将 V1 实施计划从“工作包级阶段拆分”进一步细化为“工作包 + 包内拆单顺序”，使其更接近 DEV_SPEC 风格的执行蓝图
- 涉及文件：
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 当前仍处于文档先行阶段，尚未开始正式代码实现
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，将 `docs/plans/claw-agent-v1-implementation-plan.md` 恢复到仅包含阶段与工作包、尚未加入“拆单顺序”与执行粒度说明的上一版本
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动不改变 `docs/specs/claw-agent-v1-spec.md` 中的 V1 产品边界，也不新增事实源
  - 本次细化主要新增了三层执行粒度说明、各工作包内部的推荐拆分顺序、进入 Phase 1 前的阻塞项检查，以及各阶段的最小验证样例
  - 重点加强了 Phase 1 与 Phase 2 的实现可分配性，同时把只读仓库约束、secret 不暴露等高风险边界更早前置到阶段样例验证中

### Entry 012

- 目标：参考 `DEV_SPEC.md` 为 V1 实施计划补充可持续维护的“任务完成情况”与总体进度跟踪
- 涉及文件：
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 当前仍处于文档先行阶段，尚未开始正式代码实现
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，从 `docs/plans/claw-agent-v1-implementation-plan.md` 中移除“任务完成情况维护”章节、总体进度表与各 Phase 的状态表
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动不改变产品边界，不新增事实源，只增强实施计划的进度治理能力
  - 当前状态表采用 `DEV_SPEC.md` 风格的 `[ ] / [~] / [x]` 标记，并额外补充“证据 / 备注”列，以适配本仓库对最小可证明验证的要求

### Entry 013

- 目标：为当前仓库补充面向学习者的技术学习手册，并将其纳入仓库导航入口
- 涉及文件：
  - `docs/architecture/claw-agent-v1-technical-study-guide.md`
  - `AGENTS.md`
  - `README.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 当前仍处于文档先行阶段，尚未开始正式代码实现
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `docs/architecture/claw-agent-v1-technical-study-guide.md`
  - 将 `AGENTS.md` 与 `README.md` 中对该学习手册的导航入口移除
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动不改变 `docs/specs/claw-agent-v1-spec.md` 的事实源地位
  - 新增文档仅用于学习导读、技术理解和阅读路径桥接，不引入新的产品边界、对象合同或默认策略

### Entry 014

- 目标：继续增强技术学习手册，补充术语表、对象关系速览、分阶段学习检查清单与练习题
- 涉及文件：
  - `docs/architecture/claw-agent-v1-technical-study-guide.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 当前仍处于文档先行阶段，尚未开始正式代码实现
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，将 `docs/architecture/claw-agent-v1-technical-study-guide.md` 恢复到不含术语表、对象关系图和学习检查清单的上一版本
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动只增强学习体验，不改变产品事实、系统边界或实施顺序
  - 新增内容的目的，是让学习者能把规格、架构和实施计划转成可自测、可复述、可练习的知识结构

### Entry 015

- 目标：补充实现级的运行时与 API 合同文档，并将其纳入系统设计基线与仓库级校验范围
- 涉及文件：
  - `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - `docs/architecture/claw-agent-v1-system-architecture.md`
  - `docs/architecture/claw-agent-v1-technical-study-guide.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `AGENTS.md`
  - `README.md`
  - `scripts/validate_harness.py`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 当前仍处于文档先行阶段，尚未开始正式代码实现
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - 将 `docs/architecture/claw-agent-v1-system-architecture.md`、`docs/architecture/claw-agent-v1-technical-study-guide.md`、`docs/plans/claw-agent-v1-implementation-plan.md`、`AGENTS.md`、`README.md` 恢复到不引用该文档的上一版本
  - 将 `scripts/validate_harness.py` 恢复到不校验该文档与学习手册路径/引用的上一版本
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动不改变 `docs/specs/claw-agent-v1-spec.md` 的事实源地位
  - 新增文档用于把创建任务、审批解析、事件读写和错误合同细化到更接近实现的粒度，服务于 Phase 1 与 Phase 2 的实际落地

## 2026-04-15

### Entry 016

- 目标：启动 Phase 1 / P1.1，创建 `services/backend` 最小工程骨架、FastAPI API 入口、worker 入口与本地启动说明
- 涉及文件：
  - `.gitignore`
  - `README.md`
  - `AGENTS.md`
  - `services/backend/pyproject.toml`
  - `services/backend/README.md`
  - `services/backend/app/__init__.py`
  - `services/backend/app/config.py`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/api/__init__.py`
  - `services/backend/app/api/main.py`
  - `services/backend/app/api/routes/__init__.py`
  - `services/backend/app/api/routes/health.py`
  - `services/backend/app/runtime/__init__.py`
  - `services/backend/app/storage/__init__.py`
  - `services/backend/app/events/__init__.py`
  - `services/backend/app/worker.py`
  - `services/backend/tests/test_health.py`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - 当前改动将首次引入 `services/backend/` 作为真实代码根目录
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/` 目录，将 `README.md` 与 `AGENTS.md` 中关于后端骨架和 `services/backend/` 的导航说明恢复到前一版本，删除 `.gitignore` 中针对 Python / venv 的新增条目，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动属于 Phase 1 / P1.1 的最小实现落地，不改变产品事实源与系统边界
  - 当前目标是先建立可启动、可验证、可继续扩展的后端骨架，不提前实现 Task Router、Planner、Executor、Tool Registry 等业务模块

### Entry 017

- 目标：完成 P1.1 的最小可观察验证，并把验证证据回写到实施计划
- 涉及文件：
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库仍未形成首个提交检查点
  - `services/backend/` 骨架已通过本地校验、测试与启动验证
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，将 `docs/plans/claw-agent-v1-implementation-plan.md` 中 `P1.1` 的完成状态、日期与证据恢复到更新前状态
  - 删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动不新增产品能力边界，只把 `P1.1` 的完成证据同步到计划文档
  - 已验证项包括：`python scripts/validate_harness.py`、`services/backend/.venv/Scripts/python -m pytest services/backend/tests`、真实 `uvicorn` 启动后的 `GET /healthz` 成功返回，以及 `services/backend/.venv/Scripts/python -m app.worker --once` 的 worker boot 日志

### Entry 018

- 目标：把“已验证的 `P*.x` 工作包必须立即提交独立 Git checkpoint，中间态不得冒充完成态”的规则固化到仓库治理文档
- 涉及文件：
  - `AGENTS.md`
  - `skills/git-version-control/SKILL.md`
  - `docs/architecture/repo-harness-architecture.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库已形成首个提交检查点：`94a31b1`
  - 本次改动属于仓库治理规则收紧，不改变产品范围、系统边界与任务类型
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，将上述文档恢复到不包含“`P*.x` 工作包验证通过后立即提交独立 commit checkpoint”规则的上一版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动用于把用户新确认的协作规则写入仓库默认流程、Git skill 与实施计划维护规则
  - 该规则强调三件事必须同时成立：工作包完成、验证证据存在、独立 Git commit 已创建；journal 继续作为可读回滚索引保留

### Entry 019

- 目标：把 LangGraph / LangChain 收敛为当前默认技术方向，服务于后续 Runtime、Planner 与 Executor 的学习与实现
- 涉及文件：
  - `README.md`
  - `AGENTS.md`
  - `docs/specs/claw-agent-v1-spec.md`
  - `docs/architecture/claw-agent-v1-system-architecture.md`
  - `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - `docs/architecture/claw-agent-v1-technical-study-guide.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`696b168`
  - 本次改动只收敛默认技术方向，不改变 V1 产品边界、任务类型和非目标范围
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，将上述文档恢复到不包含“LangGraph-first + LangChain-first”默认技术方向的上一版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动将 LangGraph 设为运行时编排优先方向，将 LangChain 设为模型、工具、Prompt 与结构化输出抽象的优先方向
  - 同时明确 API、事件、审批与存储合同仍应保持仓库自有边界，不被具体框架内部类型污染

### Entry 020

- 目标：完成 Phase 1 / P1.2，创建 `apps/web` 前端最小工程骨架、基础路由壳、API 客户端与 SSE 订阅入口，并同步仓库入口文档到早期实现阶段
- 涉及文件：
  - `.gitignore`
  - `README.md`
  - `AGENTS.md`
  - `docs/architecture/repo-harness-architecture.md`
  - `docs/plans/repo-harness-improvement-plan.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
  - `scripts/validate_harness.py`
  - `apps/web/.env.example`
  - `apps/web/README.md`
  - `apps/web/index.html`
  - `apps/web/package.json`
  - `apps/web/package-lock.json`
  - `apps/web/tsconfig.json`
  - `apps/web/vite.config.ts`
  - `apps/web/src/`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`71c4475`
  - 本次改动将首次引入 `apps/web/` 作为真实前端代码根目录，并把仓库入口从“实现前”更新为 “Phase 1 早期实现”
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `apps/web/` 目录，将 `README.md`、`AGENTS.md`、`docs/architecture/repo-harness-architecture.md`、`docs/plans/repo-harness-improvement-plan.md`、`docs/plans/claw-agent-v1-implementation-plan.md`、`scripts/validate_harness.py` 恢复到不引用前端骨架和早期实现阶段的上一版本，移除 `.gitignore` 中针对 Node / dist 的新增条目，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动属于 Phase 1 / P1.2 的最小实现落地，不改变产品事实源、任务类型或非目标范围
  - 已验证项包括：`npm.cmd install`、`npm.cmd run build`、`python scripts/validate_harness.py`，以及 `vite preview` 下 `/`、`/workspaces`、`/tasks/demo-task`、`/wiki`、`/tools` 的 HTTP 200 路由冒烟验证

### Entry 021

- 目标：完成 Phase 1 / P1.3，建立后端数据模型骨架、数据库装配与 repository 层
- 涉及文件：
  - `.gitignore`
  - `README.md`
  - `services/backend/pyproject.toml`
  - `services/backend/README.md`
  - `services/backend/app/config.py`
  - `services/backend/app/storage/__init__.py`
  - `services/backend/app/storage/database.py`
  - `services/backend/app/storage/ids.py`
  - `services/backend/app/storage/models/`
  - `services/backend/app/storage/repos/`
  - `services/backend/tests/test_storage.py`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`a66daa4`
  - 本次改动属于 Phase 1 / P1.3 的后端持久化骨架落地，不改变产品边界、任务类型或默认非目标范围
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/storage/models/`、`services/backend/app/storage/repos/`、`services/backend/app/storage/database.py`、`services/backend/app/storage/ids.py` 与 `services/backend/tests/test_storage.py`，并将 `README.md`、`services/backend/pyproject.toml`、`services/backend/README.md`、`services/backend/app/config.py`、`services/backend/app/storage/__init__.py`、`docs/plans/claw-agent-v1-implementation-plan.md` 恢复到不包含 P1.3 的上一版本，同时删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动选择以 SQLAlchemy 2.0 + SQLite 跑通最小持久化骨架，后续仍可在不改变对象合同的前提下扩展到更完整的 PostgreSQL 配置
  - 已验证项包括：`services/backend/.venv/Scripts/python -m pip install -e \"services/backend[dev]\"`、`services/backend/.venv/Scripts/python -m pytest services/backend/tests`，其中 `test_storage.py` 验证了模型字段、最小 CRUD 和 `RepoSource(workspace_id + canonical_git_url)` 唯一约束

### Entry 022

- 目标：完成 Phase 1 / P1.4，建立任务创建、Router 判定、LangGraph 规划骨架、计划确认审批与 `cancelled` 终态推进
- 涉及文件：
  - `README.md`
  - `services/backend/pyproject.toml`
  - `services/backend/README.md`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/application/`
  - `services/backend/app/api/routes/approvals.py`
  - `services/backend/app/api/routes/tasks.py`
  - `services/backend/app/runtime/__init__.py`
  - `services/backend/app/runtime/planning_graph.py`
  - `services/backend/app/runtime/router.py`
  - `services/backend/app/runtime/state_machine.py`
  - `services/backend/tests/conftest.py`
  - `services/backend/tests/test_task_state_machine.py`
  - `services/backend/tests/test_tasks_api.py`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`6566da1`
  - 本次改动属于 Phase 1 / P1.4 的后端任务骨架落地，补齐了任务创建、读取、审批解析与状态推进的最小闭环，不改变产品边界、任务类型或默认非目标范围
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/application/`、`services/backend/app/api/routes/approvals.py`、`services/backend/app/api/routes/tasks.py`、`services/backend/app/runtime/planning_graph.py`、`services/backend/app/runtime/router.py`、`services/backend/app/runtime/state_machine.py`、`services/backend/tests/conftest.py`、`services/backend/tests/test_task_state_machine.py` 与 `services/backend/tests/test_tasks_api.py`，并将 `README.md`、`services/backend/pyproject.toml`、`services/backend/README.md`、`services/backend/app/bootstrap.py`、`services/backend/app/runtime/__init__.py` 与 `docs/plans/claw-agent-v1-implementation-plan.md` 恢复到不包含 P1.4 的上一版本，同时删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动按既有 LangGraph-first 方向，用最小规划图骨架承接“任务创建 -> 计划草案 -> 等待计划确认”，并通过应用层把状态机、RepoSource 规范化与审批落库组织起来
  - 已验证项包括：`services/backend/.venv/Scripts/python -m pip install -e \"services/backend[dev]\"`、`services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`；其中 `test_tasks_api.py` 覆盖创建任务、显式 `task_type` 不匹配拒绝与拒绝计划确认进入 `cancelled`，`test_task_state_machine.py` 覆盖状态机转换规则

### Entry 023

- 目标：完成 Phase 1 / P1.5，建立统一任务事件包络、按序回放接口与可续接的 SSE 骨架
- 涉及文件：
  - `README.md`
  - `services/backend/README.md`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/application/tasks.py`
  - `services/backend/app/api/routes/approvals.py`
  - `services/backend/app/api/routes/task_events.py`
  - `services/backend/app/api/routes/tasks.py`
  - `services/backend/app/events/`
  - `services/backend/app/storage/repos/tasks.py`
  - `services/backend/tests/test_task_events_api.py`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`953050a`
  - 本次改动属于 Phase 1 / P1.5 的事件平台骨架落地，不改变产品边界、任务类型或默认非目标范围
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/api/routes/task_events.py`、`services/backend/app/events/` 与 `services/backend/tests/test_task_events_api.py`，并将 `README.md`、`services/backend/README.md`、`services/backend/app/bootstrap.py`、`services/backend/app/application/tasks.py`、`services/backend/app/api/routes/approvals.py`、`services/backend/app/api/routes/tasks.py`、`services/backend/app/storage/repos/tasks.py` 与 `docs/plans/claw-agent-v1-implementation-plan.md` 恢复到不包含 P1.5 的上一版本，同时删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动把事件落库、回放与 SSE 放回统一 `TaskEvent` 包络下，保证 replay 与流式读取共享同一 `sequence_no` 续接语义
  - 当前骨架已把任务创建与计划审批链路接入事件流，能稳定观察 `task_started`、`task_type_selected`、`plan_created`、`approval_requested`、`approval_resolved`、`plan_confirmed` 与 `task_cancelled`
  - 已验证项包括：`services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`；其中 `test_task_events_api.py` 覆盖按序回放与 SSE 从 `after_sequence_no` 续接的行为

### Entry 024

- 目标：完成 Phase 1 / P1.6，建立 ToolDefinition 管理、启停与连通性测试骨架
- 涉及文件：
  - `README.md`
  - `services/backend/README.md`
  - `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/application/__init__.py`
  - `services/backend/app/application/errors.py`
  - `services/backend/app/application/tasks.py`
  - `services/backend/app/application/tools.py`
  - `services/backend/app/api/routes/tools.py`
  - `services/backend/app/tools/`
  - `services/backend/tests/test_tools_api.py`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`f7bbfe1`
  - 本次改动属于 Phase 1 / P1.6 的工具平台骨架落地，不改变产品边界、任务类型或默认非目标范围
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/api/routes/tools.py`、`services/backend/app/tools/`、`services/backend/app/application/errors.py`、`services/backend/app/application/tools.py` 与 `services/backend/tests/test_tools_api.py`，并将 `README.md`、`services/backend/README.md`、`docs/architecture/claw-agent-v1-runtime-and-api-contract.md`、`docs/plans/claw-agent-v1-implementation-plan.md`、`services/backend/app/bootstrap.py`、`services/backend/app/application/__init__.py`、`services/backend/app/application/tasks.py` 恢复到不包含 P1.6 的上一版本，同时删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动把工具定义落为显式平台资源，当前已支持最小 CRUD、启用 / 禁用与健康检查骨架，便于后续在不改 API 外形的前提下接入真实 MCP、本地注册工具或更复杂的风险策略
  - 当前健康检查只做配置级连通性模拟，优先验证 transport 与目标配置是否具备最小可用性，不提前引入真实远程调用
  - 已验证项包括：`services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`；其中 `test_tools_api.py` 覆盖工具创建、更新、启停、健康检查与 `secret_ref` 不出现在前端可读响应中的边界

### Entry 025

- 目标：完成 Phase 2 / P2.1，把公开 Git URL 规范化为持久化 RepoSource，并在进入 Planner 前完成公开仓库边界校验
- 涉及文件：
  - `README.md`
  - `services/backend/README.md`
  - `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/application/tasks.py`
  - `services/backend/app/application/repo_sources.py`
  - `services/backend/app/api/routes/repo_sources.py`
  - `services/backend/app/api/routes/tasks.py`
  - `services/backend/app/api/routes/approvals.py`
  - `services/backend/app/api/routes/task_events.py`
  - `services/backend/app/repo_sources/`
  - `services/backend/app/storage/repos/repo_sources.py`
  - `services/backend/tests/conftest.py`
  - `services/backend/tests/test_repo_sources_api.py`
  - `services/backend/tests/test_tasks_api.py`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`fde395c`
  - 本次改动属于 Phase 2 / P2.1 的 RepoSource 平台能力落地，不改变 V1 仅支持公开仓库、只读分析的既有产品边界
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/application/repo_sources.py`、`services/backend/app/api/routes/repo_sources.py`、`services/backend/app/repo_sources/` 与 `services/backend/tests/test_repo_sources_api.py`，并将 `README.md`、`services/backend/README.md`、`docs/architecture/claw-agent-v1-runtime-and-api-contract.md`、`docs/plans/claw-agent-v1-implementation-plan.md`、`services/backend/app/bootstrap.py`、`services/backend/app/application/tasks.py`、`services/backend/app/api/routes/tasks.py`、`services/backend/app/api/routes/approvals.py`、`services/backend/app/api/routes/task_events.py`、`services/backend/app/storage/repos/repo_sources.py`、`services/backend/tests/conftest.py` 与 `services/backend/tests/test_tasks_api.py` 恢复到不包含 P2.1 的上一版本，同时删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动把原先散落在任务创建链路中的 Git URL 规范化逻辑收拢为显式 `RepoSourceApplicationService`，并让显式 `POST /repo-sources` 与隐式 `POST /tasks` 共用同一套校验与去重规则
  - 当前公开仓库校验骨架只接受公开 HTTP(S) Git URL；SSH、带凭据 URL、本地地址与测试中标记为私有的仓库地址会在进入 Planner 前被拒绝
  - 已验证项包括：`services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`；其中 `test_repo_sources_api.py` 覆盖公开 URL 规范化去重与私有 URL 拒绝，`test_tasks_api.py` 额外覆盖私有仓库地址不会进入任务规划阶段

### Entry 026

- 目标：完成 Phase 2 / P2.2，建立 Repo Read Layer、只读快照与目录 / 文件读取能力，并把只读边界固化为可验证行为
- 涉及文件：
  - `README.md`
  - `services/backend/README.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/repo_read/`
  - `services/backend/tests/test_repo_read.py`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`5a7f92f`
  - 本次改动属于 Phase 2 / P2.2 的 repo-read 平台能力落地，不改变 V1 仅公开仓库、仅只读分析的既有产品边界
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/repo_read/` 与 `services/backend/tests/test_repo_read.py`，并将 `README.md`、`services/backend/README.md`、`docs/plans/claw-agent-v1-implementation-plan.md` 与 `services/backend/app/bootstrap.py` 恢复到不包含 P2.2 的上一版本，同时删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动把 repo-read 作为独立的只读层落地，当前提供只读快照、目录读取、文件内容读取和三类明确拒绝：脚本执行、依赖安装、仓库写回
  - 当前 provider 先以 GitHub 托管公开仓库为默认实现，服务层与 provider 抽象已预留后续扩展其他公开 Git host 的位置
  - 已验证项包括：`services/backend/.venv/Scripts/python -m pytest services/backend/tests` 与 `python scripts/validate_harness.py`；其中 `test_repo_read.py` 覆盖快照回写、目录读取、文件读取与三类拒绝路径
  - 额外尝试过对真实 GitHub 公开仓库做冒烟验证，但当前环境访问 GitHub API 超时，因此该冒烟结果未作为工作包完成证据

### Entry 027

- 目标：完成 Phase 2 / P2.3，为 `repo_insight` 建立任务类型专属 Planner、计划重生成语义与确认前版本控制
- 涉及文件：
  - `README.md`
  - `services/backend/README.md`
  - `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
  - `services/backend/pyproject.toml`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/api/routes/tasks.py`
  - `services/backend/app/application/tasks.py`
  - `services/backend/app/instructions/__init__.py`
  - `services/backend/app/instructions/repo_insight/__init__.py`
  - `services/backend/app/instructions/repo_insight/planner.md`
  - `services/backend/app/repo_read/service.py`
  - `services/backend/app/runtime/planning_graph.py`
  - `services/backend/app/task_types/__init__.py`
  - `services/backend/app/task_types/repo_insight/__init__.py`
  - `services/backend/app/task_types/repo_insight/planner.py`
  - `services/backend/tests/conftest.py`
  - `services/backend/tests/test_repo_insight_planner.py`
  - `services/backend/tests/test_tasks_api.py`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`db809dc`
  - 本次改动属于 Phase 2 / P2.3 的 Planner 落地，尚未创建新的提交检查点
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/task_types/` 与 `services/backend/app/instructions/` 下本次新增的 `repo_insight` Planner 资产
  - 将 `services/backend/app/application/tasks.py`、`services/backend/app/api/routes/tasks.py`、`services/backend/app/runtime/planning_graph.py`、`services/backend/app/repo_read/service.py`、`services/backend/tests/conftest.py`、`services/backend/tests/test_tasks_api.py` 恢复到不包含计划重生成与任务类型专属 Planner 的上一版本
  - 将 `README.md`、`services/backend/README.md`、`docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 与 `docs/plans/claw-agent-v1-implementation-plan.md` 恢复到不包含 P2.3 描述的上一版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动把 `repo_insight` 规划从通用默认草案提升为任务类型专属 Planner，并通过 LangChain 的结构化输出抽象生成 `TaskPlan`
  - 为避免新建 `RepoSource` 尚未提交时 planner 读不到上下文，本次补充了可直接消费当前 `repo_source` 记录的 repo-read 路径，保持单请求创建任务即可生成计划草案
  - 当前 `POST /tasks/{task_id}/plan/regenerate` 只允许在 `awaiting_plan_confirmation` 且审批仍为待处理时调用；成功后递增 `TaskPlan.version` 并同步刷新审批快照版本，已确认计划不会被静默覆盖

### Entry 028

- 目标：完成 Phase 2 / P2.4，为 `repo_insight` 建立最小 Executor、执行期结果落库与 worker 处理闭环
- 涉及文件：
  - `README.md`
  - `services/backend/README.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
  - `services/backend/app/application/__init__.py`
  - `services/backend/app/application/task_results.py`
  - `services/backend/app/application/tasks.py`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/runtime/__init__.py`
  - `services/backend/app/runtime/execution_graph.py`
  - `services/backend/app/runtime/state_machine.py`
  - `services/backend/app/storage/repos/tasks.py`
  - `services/backend/app/task_types/repo_insight/__init__.py`
  - `services/backend/app/task_types/repo_insight/executor.py`
  - `services/backend/app/worker.py`
  - `services/backend/tests/conftest.py`
  - `services/backend/tests/test_tasks_api.py`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`3a8e3e0`
  - 本次改动属于 Phase 2 / P2.4 的最小执行闭环落地，尚未创建新的提交检查点
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/application/task_results.py`、`services/backend/app/runtime/execution_graph.py` 与 `services/backend/app/task_types/repo_insight/executor.py`
  - 将 `services/backend/app/application/__init__.py`、`services/backend/app/application/tasks.py`、`services/backend/app/bootstrap.py`、`services/backend/app/runtime/__init__.py`、`services/backend/app/runtime/state_machine.py`、`services/backend/app/storage/repos/tasks.py`、`services/backend/app/task_types/repo_insight/__init__.py`、`services/backend/app/worker.py`、`services/backend/tests/conftest.py` 与 `services/backend/tests/test_tasks_api.py` 恢复到不包含执行期结果落库与 worker 处理逻辑的上一版本
  - 将 `README.md`、`services/backend/README.md` 与 `docs/plans/claw-agent-v1-implementation-plan.md` 恢复到不包含 P2.4 描述的上一版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动把 `repo_insight` 从“确认计划后进入执行态骨架”推进为“可由 worker 真正处理并产出结果”的最小闭环
  - 当前执行器只使用 `repo_read` 做只读分析，重点产出 snapshot 信息、根目录概览、代表性文件摘录与 wiki-ready findings，不引入仓库写回或脚本执行
  - `TaskResultApplicationService` 当前会为每个 tool trace 追加 `tool_call_requested / started / finished` 事件，并在成功后写入 `TaskResult`、追加 `task_completed`，失败时追加 `task_failed`

### Entry 029

- 目标：完成 Phase 2 / P2.5，把 `repo_insight` 结果接入 wiki proposal、审批与 wiki revision 写入流
- 涉及文件：
  - `README.md`
  - `services/backend/README.md`
  - `docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
  - `services/backend/app/api/routes/wiki.py`
  - `services/backend/app/application/tasks.py`
  - `services/backend/app/application/task_results.py`
  - `services/backend/app/application/wiki.py`
  - `services/backend/app/bootstrap.py`
  - `services/backend/app/knowledge/__init__.py`
  - `services/backend/app/knowledge/wiki.py`
  - `services/backend/app/runtime/state_machine.py`
  - `services/backend/app/storage/repos/wiki.py`
  - `services/backend/tests/conftest.py`
  - `services/backend/tests/test_tasks_api.py`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`7a170b8`
  - 本次改动属于 Phase 2 / P2.5 的 wiki proposal 流落地，尚未创建新的提交检查点
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `services/backend/app/api/routes/wiki.py`、`services/backend/app/application/wiki.py` 与 `services/backend/app/knowledge/`
  - 将 `services/backend/app/application/tasks.py`、`services/backend/app/application/task_results.py`、`services/backend/app/bootstrap.py`、`services/backend/app/runtime/state_machine.py`、`services/backend/app/storage/repos/wiki.py`、`services/backend/tests/conftest.py` 与 `services/backend/tests/test_tasks_api.py` 恢复到不包含 wiki proposal 确认流的上一版本
  - 将 `README.md`、`services/backend/README.md`、`docs/architecture/claw-agent-v1-runtime-and-api-contract.md` 与 `docs/plans/claw-agent-v1-implementation-plan.md` 恢复到不包含 P2.5 描述的上一版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动把 worker 执行后的主链路从“直接完成任务”细化为“先产出结果，再进入 wiki proposal 审批”，与系统架构中的 `awaiting_wiki_confirmation` 状态对齐
  - 当前 repo insight 结果默认会生成 wiki proposal，proposal 内容直接承接执行阶段生成的 Markdown 结果，并通过 `wiki_apply` 审批进入写页 / 拒绝 / 跳过三条路径
  - 批准 proposal 时会写入或更新 `WikiPage` 并追加 `WikiRevision`；拒绝或跳过 proposal 时任务仍进入 `completed`，不会被视为失败

### Entry 030

- 目标：把“每完成一个工作包同步更新详细学习文档”固化为仓库默认流程，并补建工作包学习记录文档
- 涉及文件：
  - `AGENTS.md`
  - `README.md`
  - `docs/architecture/claw-agent-v1-technical-study-guide.md`
  - `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
  - `docs/plans/claw-agent-v1-implementation-plan.md`
  - `docs/logs/change-journal.md`
- Git 状态：
  - 当前分支：`main`
  - 当前仓库最近检查点：`ef39cb0`
  - 本次改动属于仓库治理与学习文档增强，尚未创建新的提交检查点
- 回滚方式：
  - 在尚未创建提交前，如需回滚本次改动，删除 `docs/architecture/claw-agent-v1-work-package-learning-notes.md`
  - 将 `AGENTS.md`、`README.md`、`docs/architecture/claw-agent-v1-technical-study-guide.md` 与 `docs/plans/claw-agent-v1-implementation-plan.md` 恢复到不要求“工作包完成后同步更新学习文档”的上一版本，并删除本条 journal 记录
  - 在后续创建提交后，优先使用 `git revert <commit>` 回滚，不要使用 `git reset --hard`
- 说明：
  - 本次改动不改变产品范围、系统边界或运行时合同，只强化“学习型项目”的输出纪律
  - 新增的 `docs/architecture/claw-agent-v1-work-package-learning-notes.md` 不是新的事实源，而是对已完成工作包的细粒度学习桥接
  - 当前已先补入 `P2.3`、`P2.4` 与 `P2.5` 的详细学习记录，后续每完成一个已验证通过的 `P*.x` 工作包都应继续更新该文档
