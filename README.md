# Forge Harness Builder

Forge Harness Builder 是一个面向 Codex Harness 设计、验证与长期演进的独立项目。

项目首期包含两个彼此独立发布的插件：

- `harness-builder`：设计、搭建、评审和评估 Codex Skills 与 Harnesses。
- `learning-harness`：围绕真实学习目标运行跨会话、可持续的教学闭环。

本仓库不承担软件工程专项交付。编码需求的澄清、Spec、Ticket、Coder、Reviewer 和修复循环仍属于独立的 Forgeloop 项目。

第一版从 Matt Pocock 的公开 Skills 仓库引入 `writing-great-skills` 与 `teach`。完整原样快照保存在 `third_party/mattpocock-skills/`；`writing-great-skills` 的正文与 Glossary 现已完整吸收到 `develop-skill`，不再作为独立运行 Skill，`teach` 的插件副本继续只适配 User-invoked 元数据。

在该基线之上，`harness-builder` 已开始提供 Forge 自有能力：`develop-skill` 完整内嵌 `writing-great-skills` 的社区设计基础，通过独立 Reference 提供 Perplexity 生产经验，并以精简工作流从真实工作方法交付自包含 Skill Package；`review-skill` 以完整 Skill 质量模型评审已有 Package，默认只读并按明确授权实施最小修订。

## 当前状态

当前已完成插件骨架、两项上游 Skill 的第一版导入，以及 `develop-skill`、`review-skill` 的首期实现。通用 Agent Skill Eval Harness 已延期并记录在 [GitHub Issue #1](https://github.com/jiumem/forge-harness-builder/issues/1)；当前不创建 `evaluate-skill`。

初始讨论稿见 [`docs/proposals/initial-architecture.md`](docs/proposals/initial-architecture.md)。
生产方法融合与首期能力裁决见 [`docs/proposals/perplexity-agent-skills-integration.md`](docs/proposals/perplexity-agent-skills-integration.md)。

## 安装

两个插件可以独立安装。首个仓库版本发布后，先将固定版本的 Marketplace 加入 Codex：

```bash
codex plugin marketplace add jiumem/forge-harness-builder --ref v0.2.0
```

再安装需要的插件：

```bash
codex plugin add harness-builder@forge-harness-builder
codex plugin add learning-harness@forge-harness-builder
```

安装后请新建 Codex 任务，使新 Skills 在干净上下文中加载。可以使用 `$develop-skill`、`$review-skill` 或 `$teach` 显式进入对应能力。

## 目录

```text
plugins/
  harness-builder/
    skills/
      develop-skill/
      review-skill/
  learning-harness/
tooling/
  evals/
  fixtures/
labs/
```

所有长期术语应进入 `CONTEXT.md`；难以撤销且具有真实权衡的项目决策应按“一项决策一个文件”写入 `docs/adr/`。

## 上游引用与致谢

本项目第一版直接引用并复制了 [Matt Pocock 的 `mattpocock/skills`](https://github.com/mattpocock/skills) 中以下源码：

- [`writing-great-skills`](https://github.com/mattpocock/skills/tree/391a2701dd948f94f56a39f7533f8eea9a859c87/skills/productivity/writing-great-skills)
- [`teach`](https://github.com/mattpocock/skills/tree/391a2701dd948f94f56a39f7533f8eea9a859c87/skills/productivity/teach)

固定上游 Commit：[`391a2701dd948f94f56a39f7533f8eea9a859c87`](https://github.com/mattpocock/skills/commit/391a2701dd948f94f56a39f7533f8eea9a859c87)。

衷心感谢 [Matt Pocock](https://github.com/mattpocock) 将这些经过真实工程实践打磨的 Skills 以 MIT License 开源。第一版的完整原样快照与该 Commit 对应源码一致；运行内容只包含明确记录的元数据适配或受控内嵌。完整来源和许可说明见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) 与 [`third_party/mattpocock-skills/LICENSE`](third_party/mattpocock-skills/LICENSE)。
