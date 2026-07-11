# Forge Harness Builder 初始架构提案

状态：历史讨论稿；首期能力范围已由 [`perplexity-agent-skills-integration.md`](perplexity-agent-skills-integration.md) 和 ADR-0001 更新  
创建日期：2026-07-11  
适用项目：`/Users/nuc8/project/forge-harness-builder`

## 1. 提案目的

本提案定义 Forge Harness Builder 的初始项目边界。项目承载两个独立插件：

- `harness-builder`：用于设计、搭建、评审和评估 Codex Skills 与 Harnesses。
- `learning-harness`：用于运行跨会话、以真实目标和掌握证据为中心的长期教学闭环。

两者位于同一仓库，以便 Harness Builder 使用 Learning Harness 作为真实、复杂的非编码样板；但两个插件必须拥有独立 Manifest、Skill 清单、发布边界和触发语义。

本文不是实施计划，不承诺具体 Skill 数量、技术栈、Marketplace 或发布时间。

## 2. 项目边界

Forge Harness Builder 只解决两类问题：

1. 如何把一个工作方法编码成可预测、可评估、可演进的 Codex Harness。
2. 如何用这套方法构建一个有真实状态和反馈循环的长期教学 Harness。

项目不承担：

- 软件工程 Spec、Ticket、Coder、Reviewer 和交付工作流。
- GitHub Issue Graph 驱动的编码执行。
- Forgeloop 现有 Skills 的迁移。
- 通用 Agent Marketplace 或任意插件托管平台。

## 3. 当前骨架

```text
forge-harness-builder/
├── README.md
├── CONTEXT.md
├── CHANGELOG.md
├── docs/
│   └── proposals/
├── plugins/
│   ├── harness-builder/
│   │   ├── .codex-plugin/plugin.json
│   │   └── skills/
│   └── learning-harness/
│       ├── .codex-plugin/plugin.json
│       └── skills/
├── tooling/
│   ├── scripts/
│   ├── evals/
│   │   ├── invocation/
│   │   ├── behavior/
│   │   └── regression/
│   └── fixtures/
└── labs/
```

第一版曾原样导入两个上游 Skill：

- `plugins/harness-builder/skills/writing-great-skills/`
- `plugins/learning-harness/skills/teach/`

来源固定为 `mattpocock/skills@391a2701dd948f94f56a39f7533f8eea9a859c87`。完整原样快照保存在 `third_party/mattpocock-skills/`；插件副本只适配 Codex User-invoked 元数据。除这两个明确的上游基线外，不在提案未确认前生成其他占位 `SKILL.md`。

后续实现已将 `writing-great-skills` 正文与 Glossary 完整吸收到 `develop-skill`，并删除其独立运行目录；`teach` 仍保留独立运行副本。本节仅记录初始状态。

## 4. 共同设计原则

### 4.1 Predictability 是根目标

Harness 应让模型每次遵循相同过程，而不是要求每次生成相同文字。评估重点是触发、步骤、边界、状态和完成条件。

### 4.2 Invocation 是正式设计边界

Model-invoked Skill 以 Context Load 换取自动发现；User-invoked Skill 以用户 Cognitive Load 换取控制权。只有模型或其他 Skill 必须自动发现的能力才应成为 Model-invoked。

### 4.3 Steps 与 Reference 分层

所有路径都需要的步骤和完成条件留在 `SKILL.md`；只服务特定分支的规则、模板和示例通过明确 Context Pointer 外置。Progressive Disclosure 的目标是保护信息层级，不只是节省 Token。

### 4.4 一项含义一个真理源

同一规则不在多个 Skills 中复制。跨 Skill 共享的契约应有唯一参考文件；修改行为时只修改一个权威位置。

### 4.5 Skill 必须可评估

任何正式 Skill 至少需要能够回答：

- 哪些请求应该触发？
- 哪些相似请求不应该触发？
- 触发后必须遵循哪些过程？
- 完成条件是否可观察？
- 修改后如何证明没有回归？

## 5. Harness Builder 插件候选能力

### 5.1 `writing-great-skills`（第一版曾导入，现已吸收到 `develop-skill`）

提供 Predictability、Invocation、Information Hierarchy、Leading Word、Completion Criterion、Progressive Disclosure、Premature Completion、Single Source of Truth、No-op、Sediment 和 Sprawl 等共享领域语言。

它是参考能力，不直接创建或修改 Skill。

### 5.2 `scaffold-harness`

将已经确认的 Harness 边界转换成合法插件、Skill 目录、Manifest 和按需 Reference 骨架。它只搭结构，不替用户发明触发语义和完成条件。

### 5.3 `review-skill`

从 Invocation、信息层级、过程引导、完成条件和精简度五个维度评审一个现有 Skill，区分硬性契约问题、行为风险和可选优化。

### 5.4 `evaluate-skill`

围绕 Skill 建立 Invocation、Behavior 和 Regression Evals，运行样本并保存可重复结果。它判断过程可预测性，不使用自然语言输出逐字一致作为成功标准。

### 5.5 `evolve-skill`

根据真实失败样本修改 Skill，并要求每项修改对应至少一个回归案例。该能力是否首期加入仍待裁决；如果 `review-skill` 与 `evaluate-skill` 已足够支撑人工修订，可以延期。

## 6. Learning Harness 插件候选能力

首期只建议一个顶层 `teach` Skill，避免过早拆分大量用户必须记忆的入口。第一版已经原样导入该 Skill，后续修改必须保留上游归属和差异记录。

`teach` 将用户选择的目录视为一个长期教学工作区：

```text
MISSION.md
RESOURCES.md
GLOSSARY.md
NOTES.md
lessons/
reference/
learning-records/
assets/
```

### 6.1 Mission

一个工作区只服务一个现实学习目标。Mission 记录 Why、可观察成功表现、约束和 Out of Scope。Mission 变化必须由用户确认。

### 6.2 Trusted Resources

知识性结论优先来自一手资料、同行评议研究、认可专家或高质量社区。每个资源必须说明覆盖范围和适用时机；资源缺口显式记录，不用大量低质量链接掩盖。

### 6.3 Lessons

每节课只提供一个位于用户最近发展区内的具体小胜利。候选输出为短小、自包含、可打印的 HTML，并复用 `assets/` 中的样式、Quiz、模拟器和图表组件。

### 6.4 Durable Learning

教学区分当前流畅感与长期存储强度，通过主动回忆、间隔练习和技能交错提高长期保持。知识输入降低无关难度，技能练习增加适当难度并提供紧密反馈。

### 6.5 Learning Records

只有用户展示真实理解、披露有深度的既有知识、纠正重要误区或改变 Mission 时，才创建一条原子 Learning Record。Learning Record 不是课程日志；旧理解被新理解替代时保留 supersession 关系。

## 7. Eval 体系

### 7.1 Invocation Evals

验证 Skill 在应该触发的请求中触发，并在相似但不属于职责范围的请求中保持静默。每个触发 Branch 都需要正例和边界反例。

### 7.2 Behavior Evals

验证 Skill 被触发后是否遵守：

- 必要步骤顺序。
- 用户与 Agent 的决策权限边界。
- 必须读取的 Context Pointer。
- 可观察完成条件。
- 写入范围和安全边界。
- 失败或阻塞时的正式状态。

### 7.3 Regression Evals

每个真实失败样本在修复 Skill 时转化为回归案例。Skill 版本升级必须证明既有关键案例仍通过。

### 7.4 Fixtures

Fixtures 提供可重复的示例工作区、Skill、失败样本和目标状态。Fixture 必须说明它能够证明什么，以及它不能替代哪些真实验证。

## 8. 插件关系

`harness-builder` 可以读取 `learning-harness` 作为被评审和被评估对象，但不得在运行时成为 Learning Harness 的隐式依赖。Learning Harness 安装后应能独立工作。

```text
harness-builder
  -> 可搭建和评估 learning-harness

learning-harness
  -> 不依赖 harness-builder 才能教学
```

共享 Eval Tooling 属于仓库开发设施，不直接暴露为插件运行状态。

## 9. 信息生命周期

| 信息 | 建议位置 |
|---|---|
| 项目领域语言 | 根目录 `CONTEXT.md` |
| 难以撤销的项目决策 | `docs/adr/NNNN-*.md` |
| 插件 Manifest | `plugins/*/.codex-plugin/plugin.json` |
| Skill 主步骤与触发 | 各 Skill 的 `SKILL.md` |
| 条件性规则与模板 | Skill 内 `references/` |
| Eval 定义与结果契约 | `tooling/evals/` |
| 可重复输入工作区 | `tooling/fixtures/` |
| 未稳定实验 | `labs/`，不进入 Manifest |

## 10. 非目标

- 不在提案阶段创建两个上游基线之外的占位 Skills。
- 不把 Learning Harness 合并到 Harness Builder 的单一 Skill 清单。
- 不依赖聊天记忆保存长期学习状态。
- 不把“已经讲过”当成“用户已经掌握”。
- 不用输出文本完全一致衡量 Skill Predictability。
- 不为尚未出现的 Harness 类型预建通用框架层。
- 不在本阶段创建 Marketplace、安装记录或 GitHub 仓库。

## 11. 待讨论决策

1. `harness-builder` 首期是否包含 `evolve-skill`，还是只交付参考、脚手架、评审和评估四项能力？
2. Eval 定义使用 Markdown、YAML、JSON，还是组合格式？
3. Behavior Eval 是否需要真实模型矩阵，首期支持哪些模型与推理强度？
4. Eval 结果是否进入版本库，还是只保留定义与失败样本？
5. Learning Lesson 是否坚持 HTML 为主产物，还是允许 Markdown 分支？
6. Learning Harness 是否负责间隔复习调度，还是只记录下一次建议时间？
7. `primary-source-research` 在两个仓库中如何避免重复维护：独立依赖、复制并同步，还是各自实现不同边界？
8. 两个插件是否进入同一个 Marketplace，以及是否采用独立版本号？

## 12. 后续落地前的接受条件

进入实施规划前，应至少确认：

- 两个插件的正式 Skill 清单和 Invocation 类型。
- Harness、Skill、Eval、Learning Mission 和 Learning Record 的最终术语。
- 插件之间没有运行时循环依赖。
- `harness-builder` 能通过 Eval 发现 Invocation 与 Behavior 回归。
- `learning-harness` 能跨新会话读取 Mission、资源、学习记录和用户偏好后选择下一课。
- Lesson、Reference、Glossary 和 Learning Record 的生命周期边界明确。
- Marketplace、远程仓库和发布策略有单独决策。
