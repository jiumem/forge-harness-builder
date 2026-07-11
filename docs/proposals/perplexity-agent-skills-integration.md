# Perplexity Agent Skills 方法融合提案

状态：已接受并进入实现  
日期：2026-07-11

## 1. 目标

本提案讨论如何将 Perplexity 技术文章 [《Designing, Refining, and Maintaining Agent Skills at Perplexity》](https://research.perplexity.ai/articles/designing-refining-and-maintaining-agent-skills-at-perplexity) 中面向生产实践的经验，融合进 Forge Harness Builder。

融合目标不是复制文章，也不是把 Perplexity Computer 的运行机制声明为 Codex 标准，而是在已有社区设计基础上增加可复用的生产判断，并形成两个清晰入口：

- `develop-skill`：从真实工作方法开发自包含 Skill Package。
- `review-skill`：评审已有 Skill，并在明确授权时实施最小修订。

通用 Agent Eval Harness 延期至 [GitHub Issue #1](https://github.com/jiumem/forge-harness-builder/issues/1)。首期不创建 `evaluate-skill`。

## 2. 两类方法的关系

`writing-great-skills` 更接近底层设计语言，解释 Predictability、Invocation、信息层级、Leading Words、精简纪律和常见失败模式。

Perplexity 的文章更接近生产经验，强调：

- Skill 是目录、格式、可调用单元和渐进上下文系统。
- 是否需要 Skill 应从默认 Agent 的真实表现判断。
- Description 是路由触发器，而不是功能介绍。
- 正例、相邻负例和已知失败有助于校准 Invocation。
- 正文应省略模型已经知道的命令和常识。
- Gotchas 应从真实失败中生长。
- `scripts/`、`references/` 和 `assets/` 应承担不同的按需角色。
- Skill 会对整个路由生态产生间接影响，需要基于真实使用持续迭代。

两者不是替代关系。Forge 采用以下分层：

```text
社区设计基础
  writing-great-skills 原样正文与 Glossary

生产实践 Reference
  面向 Forge/Codex 归纳的 Perplexity Skill 标准

Forge Workflow
  简洁说明制作位置、基本过程和交付格式
```

## 3. 内容归属

### 3.1 社区基础

`develop-skill/SKILL.md` 通过明确 Vendored 边界原样内嵌 `writing-great-skills` 正文，`GLOSSARY.md` 保持字节一致。固定上游快照作为差异核对基准；修改内嵌社区基础时，应同步核对快照并记录差异。社区基础被完整吸收后，不再保留独立 `writing-great-skills` 运行 Skill。

### 3.2 Perplexity 生产经验

Perplexity 经验进入：

```text
develop-skill/references/skill-production-practices.md
```

Reference 使用英文归纳质量标准，不复制文章正文。它提供判断工具，不建立必须逐项执行的固定状态机，并建议生成 Skill 默认使用英文、用户明确指定时采用其他语言。

### 3.3 Forge 主流程

Vendored 社区基础之后只保留精简 Forge 工作流。Agent 已经具备资料调查、文件操作、一般错误处理和方案组织能力，Skill 不重复教授这些通用能力。

## 4. `develop-skill` 最终结构

```text
develop-skill/
├── SKILL.md
├── GLOSSARY.md
├── agents/
│   └── openai.yaml
└── references/
    └── skill-production-practices.md
```

不保留自研 `init_skill.py` 和 `validate_skill.py`：

- 初始化目录和写入少量文件属于 Agent 的基础能力。
- 系统临时目录已经提供中间开发隔离。
- 通用 Validator 会复制并冻结平台 Schema，形成第二真理源。
- 静态结构通过不能证明 Skill 行为有效。
- 如果真实使用反复出现某个确定性失败，再为该失败增加针对性工具。

## 5. 基本开发流程

`develop-skill` 只规定以下必要过程：

1. 理解用户要沉淀的真实方法和现有 Workspace 证据。
2. 使用社区基础与 Perplexity Reference 设计 Invocation、正文和必要资源。
3. 默认使用英文编写生成 Skill，用户明确指定时采用其他语言。
4. 在系统临时目录完成 Package；目标 Package 自带脚本时实际运行它们。
5. 使用当前环境提供的权威 Skill Validator；没有 Validator 时执行必要结构自检。
6. 将最终目录交付到 `<current-workspace>/<skill-name>/`，成功后清理临时目录。

目标目录已存在时不得覆盖，除非用户明确授权。

最终 Package 格式为：

```text
<skill-name>/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── scripts/       # 按需
├── references/    # 按需
└── assets/        # 按需
```

Package 必须能够整体移动，不得运行时依赖 `develop-skill`、兄弟 Skill 或开发仓库中的私有路径。

`develop-skill` 在交付目录后停止，不负责安装、发布、提交或推送。

## 6. `review-skill`

`review-skill` 保持独立入口，面向已经存在的 Skill：

- 默认只读，输出可定位、可验证的 Findings。
- 通过独立 `skill-review-practices.md` 将完整质量模型转换为评审 Lens，覆盖 Skill 必要性、Predictability、Invocation、生态边界、信息层级、资源角色、领域信号、Completion、Leading Words、Pruning、Gotchas、语言、运行时和证据等级。
- 只有用户明确要求直接修改或应用修复时才写入文件。
- 不承担从零开发，也不自动发布或操作 GitHub。

最终结构为：

```text
review-skill/
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    └── skill-review-practices.md
```

主流程与运行 Package 使用英文。Review Reference 自包含评审所需标准，不运行时读取 `develop-skill`，也不复制其开发流程。评审输出只包含有证据、行为影响和最小修复方向的 Findings，不向用户返回形式化检查表。

## 7. 验证边界

首期区分三类证据：

- 平台 Validator：证明平台能够接受基本格式。
- Agent 自检和目标脚本运行：证明 Package 内部结构与确定性资源可用。
- 真实前向执行：观察 Skill 在代表性任务中的实际表现。

这些证据都不自动等于跨模型 Eval。Invocation Precision、Recall、Progressive Loading 和多模型稳定性继续由 Issue #1 研究。

## 8. 验收标准

- `develop-skill` 原样保留社区正文和 Glossary。
- `develop-skill` 运行 Package 全部使用英文，并默认生成英文 Skill。
- 独立 `writing-great-skills` 运行 Skill 已删除，固定上游快照继续作为完整性基准。
- Perplexity 实践具有明确来源，并与 Perplexity Computer 专属机制划清边界。
- Forge 主流程简洁，不重复 Agent 已掌握的通用步骤。
- 中间工作区固定为系统临时目录，最终目录固定为当前 Workspace。
- `develop-skill` 不包含自研脚手架或平台 Schema Validator。
- 目标 Skill Package 自包含，且不会被自动安装、发布、提交或推送。
- `review-skill` 使用英文运行 Package，保持默认只读和显式修订边界，并完整覆盖开发质量模型。
- 通用 Agent Eval Harness 继续延期，不被包装成静态验证结果。

## 9. 来源与说明

- Perplexity Research：[《Designing, Refining, and Maintaining Agent Skills at Perplexity》](https://research.perplexity.ai/articles/designing-refining-and-maintaining-agent-skills-at-perplexity)，发布于 2026-05-01。
- Matt Pocock：[`writing-great-skills`](https://github.com/mattpocock/skills/tree/391a2701dd948f94f56a39f7533f8eea9a859c87/skills/productivity/writing-great-skills)。

本文对相关方法进行了面向 Forge 和 Codex 的归纳与裁决。外部文章没有作为源码复制进入项目，其实现细节不代表本项目已经验证的 Codex 运行时契约。
