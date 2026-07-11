# 更新日志

## Unreleased

- 初始化 `harness-builder` 与 `learning-harness` 插件骨架。
- 建立 Harness 设计、评估与教学工作区的初始提案结构。
- 从 `mattpocock/skills@391a2701dd948f94f56a39f7533f8eea9a859c87` 引入 `writing-great-skills` 与 `teach`，保存完整原样快照，并仅对插件副本执行 Codex User-invoked 元数据适配。
- 增加上游引用、致谢和 MIT 第三方许可记录。
- 新增 `develop-skill`，原样内嵌 `writing-great-skills` 社区正文与 Glossary，以独立 Reference 承载 Perplexity 生产经验，并用精简工作流将真实方法交付为当前 Workspace 中的自包含 Skill Package。
- 新增 `review-skill`，按 Package、Invocation、信息层级、执行契约、完成条件和精简度评审已有 Skill，默认只读并支持显式最小修订。
- 删除重复 Agent 基础能力且容易形成第二规范来源的自研脚手架与 Validator，改用系统临时目录、当前环境权威验证能力和真实脚本执行。
- 增加社区基础与运行契约完整性测试，保证上游快照、独立 `writing-great-skills`、`develop-skill` 内嵌基础和 Perplexity Reference 不会静默漂移。
- 吸收 Perplexity Agent Skills 生产方法，裁决首期聚焦 `develop-skill` 与 `review-skill`，将通用 Agent Eval Harness 延期至 GitHub Issue #1。
