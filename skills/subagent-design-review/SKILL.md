---
name: subagent-design-review
description: Use when drafting or revising specs, designs, architecture notes, or implementation plans and an independent subagent should critique completeness, assumptions, interfaces, failure modes, and execution readiness before finalizing.
---

# Subagent Design Review

## Overview

当规格、设计或实施计划已经有了初稿，但还没有定稿时，调用一个独立子 agent 做审查。

核心原则：**让 reviewer 审查成型中的工件，而不是复读整段对话。**

## Use This Skill For

- 产品规格审查
- 架构说明审查
- 实施计划审查
- 重大范围调整后的再审查

不要在“还没有任何初稿”时使用本 skill。先形成可审查工件，再进入设计审查。

## Review Focus

reviewer 默认应检查以下维度：

- 事实源是否清晰
- 范围是否收敛
- 假设是否显式
- 接口、数据流、状态流是否缺口明显
- 失败模式、权限边界、可观察性是否缺失
- 测试与验收标准是否足够支撑实现
- 是否存在过度设计或无根据扩张
- 是否需要同步更新其他文档

## Workflow

1. 先确保存在明确工件：
   - SPEC
   - 设计文档
   - 架构文档
   - 实施计划
2. 给 reviewer 最小必要上下文：
   - 工件路径
   - 当前目标
   - 当前事实源
   - 需要重点关注的问题
3. 不要把整段会话历史直接喂给 reviewer，优先给工件本身
4. 要求 reviewer 输出：
   - actionable findings first
   - open questions second
   - 不要给泛泛而谈的夸奖
5. 人类或主 agent 对结果做三分法处理：
   - 接受并修改
   - 拒绝并写明原因
   - 延后处理并明确风险
6. 如果工件发生了实质性修改，再做一轮更聚焦的复审

## Prompt Template

给子 agent 的提示应尽量接近下面这种结构：

```text
Use the design review skill mindset on the artifact at <path>.

Goal:
<one-sentence goal>

Source of truth:
<path or paths>

Review this artifact for:
- missing assumptions
- scope drift
- interface or data-flow gaps
- state or failure-mode gaps
- missing validation or acceptance criteria
- over-engineering
- places that should trigger doc sync

Return:
1. Actionable findings
2. Open questions
```

## Integration

- 如果审查对象是规格或设计文档，同时结合 `doc-sync-and-source-of-truth`
- 如果审查对象是实施计划，同时结合 `superpowers:writing-plans`
- 如果审查发现反复出现的缺口模式，同时结合 `harness-gap-analysis`

## Common Mistakes

- 在没有初稿时就让 reviewer“帮我设计”
- 给 reviewer 太多聊天上下文，导致它受对话叙事污染
- 只问“有没有问题”，不指定审查维度
- reviewer 给出建议后，不记录接受 / 拒绝 / 延后原因
- 一次大改后不做复审，直接当作定稿
