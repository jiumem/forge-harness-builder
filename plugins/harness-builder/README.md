# Harness Builder Plugin

`harness-builder` 用于开发和评审可预测的 Codex Skills。

当前正式能力：

- `develop-skill`：完整继承 `writing-great-skills` 的社区设计基础，按需读取 Perplexity 生产实践 Reference，并以精简流程从真实工作方法交付自包含、可移动的 Skill Package。
- `review-skill`：评审已有 Skill，默认只读；用户明确授权时实施最小修订。
- `writing-great-skills`：提供 Predictability、Invocation、信息层级和精简纪律等底层设计语言。

`develop-skill` 在系统临时目录中开发，并将最终 Package 交付到当前 Workspace；它不创建插件 Manifest、Marketplace，不安装或发布。通用 Agent Skill Eval Harness 已延期，不属于当前插件运行能力。

第一版直接采用 Matt Pocock 开源的 [`writing-great-skills`](https://github.com/mattpocock/skills/tree/391a2701dd948f94f56a39f7533f8eea9a859c87/skills/productivity/writing-great-skills) 作为基线，固定上游 Commit 为 `391a2701dd948f94f56a39f7533f8eea9a859c87`。独立插件副本只将 User-invoked 元数据适配为 Codex `agents/openai.yaml`；`develop-skill` 另行原样内嵌其正文与 `GLOSSARY.md`，并用自动测试防止漂移。

感谢 [Matt Pocock](https://github.com/mattpocock) 以 MIT License 公开这套 Skill 设计语言。完整归属与许可说明见项目根目录 `THIRD_PARTY_NOTICES.md`，插件包内许可文本见 `third-party-licenses/mattpocock-skills-MIT.txt`。
