---
name: harness-gap-analysis
description: Use when implementation keeps stalling, requirements keep drifting, or repeated retries suggest the repository lacks the right harness, documentation, tooling, observability, or enforcement layer.
---

# Harness Gap Analysis

## Overview

当 agent 反复卡住、反复猜测或反复返工时，先不要继续硬写代码。把问题当成“仓库缺少正确的 harness”来诊断。

核心原则：**重复摩擦通常不是执行力问题，而是仓库缺了可复用的支撑层。**

## Quick Reference

| 信号 | 典型缺口 | 优先补在哪里 |
| --- | --- | --- |
| 需求总在漂移 | 事实源不清楚 | `docs/specs/` 或设计文档 |
| 新 agent 进入后总迷路 | 仓库可读性差 | `AGENTS.md` 或 `agent-legibility-first` |
| 同一个规则反复被 review 提醒 | 缺少机械约束 | `mechanize-the-rule` |
| 运行结果只能靠猜 | 缺少可观测性 | `agent-observable-validation` |
| 改一次文档，别处马上冲突 | 文档漂移 | `doc-sync-and-source-of-truth` |

## Workflow

1. 用一句话写清当前卡点，不要抽象成“有点乱”
2. 明确反复失败的模式：
   - 事实不明
   - 结构不清
   - 工具缺失
   - 规则未被机械化
   - 结果不可观察
3. 只选一个最小但持久的补强点，不要同时修五件事
4. 按缺口类型选择落点：
   - 产品事实：更新 `docs/`
   - 仓库导航：更新 `AGENTS.md`
   - 复用判断：新增或更新 `skills/`
   - 可检查规则：升格为测试、脚本或 lint
5. 如果补强点会改变行为、边界或默认策略，立刻转到 `doc-sync-and-source-of-truth`

## Required Output

在继续实现前，至少产出以下三项：

- 当前阻塞点
- 缺失的 harness 是什么
- 为什么“再试一次”不是正确解法

## Common Mistakes

- 一遇到阻塞就继续加 prompt，而不是补事实源
- 明明是仓库结构问题，却试图靠更长的 `AGENTS.md` 解决
- 同一个问题重复三次后还不升格为 skill、脚本或测试
- 一次补太多基础设施，导致范围膨胀
