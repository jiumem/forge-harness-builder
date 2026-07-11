# ADR-0001：首期聚焦 Skill Package 开发与已有 Skill 评审

状态：已接受  
日期：2026-07-11

## 背景

初始架构提出 `scaffold-harness`、`review-skill`、`evaluate-skill` 和候选 `evolve-skill`。Perplexity 的生产方法进一步强调无 Skill 基线、Eval-first、Description 路由、目录层级和 Gotchas 维护。

通用 Skill Eval 的真实执行对象不是函数，而是 `Agent + Skill + Prompt + Fixture`。可靠实现需要独立 Agent 会话、Skill 加载隔离、轨迹观测、重复运行和非确定性判定。首期同时建设这些基础设施会扩大范围，并推迟最核心用户价值的验证。

## 决策

`harness-builder` 首期提供两个 Forge 自有 Workflow Skills：

1. `develop-skill`：从真实工作方法开发一个自包含、可移动的 Skill Package。
2. `review-skill`：评审已有 Skill，默认只读；用户明确授权时实施最小修订。

`writing-great-skills` 保持上游正文不变，作为用户主动调用的独立设计参考。`develop-skill` 同时原样内嵌其社区正文与 Glossary，再追加 Forge/Perplexity 生产流程；自动完整性测试防止内嵌基础与固定快照漂移。生成的目标 Skill Package 不依赖 `develop-skill`、`writing-great-skills` 或其他兄弟 Skill。

Skill Package 的成功交付状态为 `skill-package-ready`。它至少包含 `SKILL.md` 和 `agents/openai.yaml`，只在行为契约证明必要时包含 `scripts/`、`references/` 或 `assets/`。Package 被整体移动后仍应独立工作。

`develop-skill` 不创建插件 Manifest、Marketplace，不安装、发布或操作 GitHub。原 `scaffold-harness` 的确定性部分折叠为 `develop-skill` 内部脚手架。已有 Skill 的持续优化由 `review-skill` 承担，首期不创建 `evolve-skill`。

通用 Agent Skill Eval Harness 和 `evaluate-skill` 延期至 [GitHub Issue #1](https://github.com/jiumem/forge-harness-builder/issues/1)。首期只承诺确定性结构验证、Agent 交付前自检和风险披露，不声称已经证明跨模型行为稳定性。

## 结果

正面结果：

- 用户只需理解“从零开发”和“评审已有 Skill”两个产品入口。
- `develop-skill` 能从输入工作方法形成完整文件交付，而不是停在提案或目录骨架。
- 自动验证基础设施不会阻塞核心工作流落地。
- Skill Package 边界使产物能够独立复制、安装或进入插件。

代价与限制：

- 首期无法自动计算 Invocation Precision、Recall 或跨模型稳定性。
- `skill-package-ready` 不能解释为 Eval 通过或已经发布。
- 真实使用失败仍需要人工收集，直到 Issue #1 的启动条件满足。

## 被否决的方案

### 同时实现四个并列 Skills

用户需要自行拼装脚手架、评审、评估和演进，增加 Cognitive Load，且每个入口容易只交付中间状态。

### 首期实现通用 Agent Eval Harness

基础设施复杂度和未知运行时契约超过首期核心价值验证所需范围。

### 让新 Skills 通过兄弟路径运行时读取 `writing-great-skills`

这会使运行结果依赖兄弟 Skill 的可见性和安装布局。`develop-skill` 改为受控内嵌完整社区基础；目标 Package 仍保持自包含。
