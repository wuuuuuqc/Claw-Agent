---
name: mechanize-the-rule
description: Use when the same review comment, manual checklist item, or correction keeps recurring and may need to be turned into a stronger automated guardrail.
---

# Mechanize The Rule

## Overview

如果同一个问题反复出现，说明它不应该继续只靠人类记忆或 review 兜底。

核心原则：**可重复、可判定的规则，应该尽量机械化。**

## Decision Table

| 规则类型 | 最佳落点 |
| --- | --- |
| 强依赖上下文判断 | `skills/` 或 `AGENTS.md` |
| 稳定的文档口径 | 模板、事实源文档 |
| 可静态检查的格式或结构 | lint、脚本、CI 检查 |
| 可运行验证的行为 | 单元测试、集成测试、验收脚本 |

## Workflow

1. 记录重复出现的规则，不要只说“经常发生”
2. 判断它是否满足以下条件：
   - 重复出现
   - 可清晰表达
   - 违例代价真实存在
3. 如果满足，再判断最轻的机械化方式：
   - skill
   - 模板
   - 脚本
   - 测试
   - lint / CI
4. 只有在规则确实需要判断时，才写成 skill
5. 机械化后，更新 `docs/logs/change-journal.md` 说明原因

## Common Mistakes

- 明明可以写测试，却再加一层文字说明
- 为了“完整”提前机械化暂时还不稳定的规则
- 把一次性事故误判为长期规律
- 新增自动化后不更新相应文档，导致规则来源更混乱
