# ADR-0001：首期聚焦 Skill Package 开发与已有 Skill 评审

状态：已接受  
日期：2026-07-11

## 背景

初始架构提出 `scaffold-harness`、`review-skill`、`evaluate-skill` 和候选 `evolve-skill`。Perplexity 的生产经验进一步强调 Skill 必要性、Description 路由、目录层级、真实失败和持续迭代。

通用 Skill Eval 的真实执行对象不是函数，而是 `Agent + Skill + Prompt + Fixture`。可靠实现需要独立 Agent 会话、Skill 加载隔离、轨迹观测、重复运行和非确定性判定。首期同时建设这些基础设施会扩大范围，并推迟最核心用户价值的验证。

## 决策

`harness-builder` 首期提供两个 Forge 自有 Workflow Skills：

1. `develop-skill`：从真实工作方法开发一个自包含、可移动的 Skill Package。
2. `review-skill`：以完整 Skill 质量模型评审已有 Package，默认只读；用户明确授权时实施最小修订。

`develop-skill` 原样内嵌 `writing-great-skills` 的社区正文与 Glossary，保持其经过实践检验的设计语言；独立 `writing-great-skills` 运行 Skill 在完整吸收后删除。Perplexity 的生产经验归纳到独立 Reference，并明确区分来源系统实现细节与当前平台契约。

Forge 主流程只说明必要的产品约定：理解真实方法、设计必要内容、默认使用英文、在系统临时目录完成 Package、使用当前环境权威验证能力、将最终目录交付到当前 Workspace。用户明确指定时可以使用其他语言；中间流程由 Agent 自主组织，不建立额外状态机。

`review-skill` 同样保持简洁英文主流程，并通过自包含 Reference 将社区设计基础与生产经验转换为评审 Lens。它不输出形式化检查表，只报告有精确证据和行为影响的 Findings；探索性优化请求保持只读，只有明确写入授权才修改目标。

目标 Skill Package 至少包含 `SKILL.md` 和 `agents/openai.yaml`，只在实际需要时包含 `scripts/`、`references/` 或 `assets/`。Package 被整体移动后仍应独立工作。

`develop-skill` 不自带脚手架或平台 Schema Validator。创建文件是 Agent 的基础能力；自研 Validator 容易与 Codex 平台契约形成第二真理源。目标 Package 包含脚本时，应实际运行脚本；平台提供 Validator 时使用平台能力。

`develop-skill` 不创建插件 Manifest、Marketplace，不安装、发布、提交或推送。已有 Skill 的持续优化由 `review-skill` 承担，首期不创建 `evolve-skill`。

通用 Agent Skill Eval Harness 和 `evaluate-skill` 延期至 [GitHub Issue #1](https://github.com/jiumem/forge-harness-builder/issues/1)。首期不声称已经证明 Invocation Precision、Recall 或跨模型行为稳定性。

## 结果

正面结果：

- 用户只需理解“从零开发”和“评审已有 Skill”两个产品入口。
- 社区设计基础、Perplexity 生产经验和 Forge 交付约定各有唯一权威位置。
- 运行 Skill 默认使用英文，减少多语言维护分叉并提高跨环境复用性。
- `develop-skill` 交付完整文件目录，而不是提案或空骨架。
- `review-skill` 对同一质量模型提供独立、证据驱动的评审投影，不运行时依赖 `develop-skill`。
- 删除重复 Agent 能力和自维护平台 Schema，缩小运行与维护范围。

代价与限制：

- 首期无法自动计算 Invocation Precision、Recall 或跨模型稳定性。
- 没有平台 Validator 的环境只能执行 Agent 自检和目标脚本验证。
- 真实使用失败仍需要人工收集，直到 Issue #1 的启动条件满足。

## 被否决的方案

### 同时实现四个并列 Skills

用户需要自行拼装脚手架、评审、评估和演进，增加 Cognitive Load，且每个入口容易只交付中间状态。

### 首期实现通用 Agent Eval Harness

基础设施复杂度和未知运行时契约超过首期核心价值验证所需范围。

### 在 `develop-skill` 中维护脚手架和通用 Validator

脚手架重复 Agent 已有文件操作能力；通用 Validator 必须持续追踪 Codex Schema，容易误拒绝合法 Skill，并以静态通过制造行为可靠性的错觉。

### 让新 Skills 通过兄弟路径读取 `writing-great-skills`

这会使运行结果依赖兄弟 Skill 的可见性和安装布局。`develop-skill` 改为受控内嵌完整社区基础；目标 Package 仍保持自包含。
