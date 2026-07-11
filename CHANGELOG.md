# 更新日志

## Unreleased

- 初始化 `harness-builder` 与 `learning-harness` 插件骨架。
- 建立 Harness 设计、评估与教学工作区的初始提案结构。
- 从 `mattpocock/skills@391a2701dd948f94f56a39f7533f8eea9a859c87` 引入 `writing-great-skills` 与 `teach`，保存完整原样快照，并仅对插件副本执行 Codex User-invoked 元数据适配。
- 增加上游引用、致谢和 MIT 第三方许可记录。
- 新增 `develop-skill`，原样内嵌 `writing-great-skills` 社区正文与 Glossary，在其上叠加必要性证明、有来源的工作契约、Hero Queries、相邻负例、Description 路由、Gotchas、目录层级、红队精简和证据交付流程，并提供原子化脚手架与确定性结构验证脚本。
- 新增 `review-skill`，按 Package、Invocation、信息层级、执行契约、完成条件和精简度评审已有 Skill，默认只读并支持显式最小修订。
- 增加 Skill Package 工具的成功、失败、拒绝覆盖、元数据边界、断链、符号链接、空资源、严格 YAML 类型与层级和脚本语法测试。
- 增加社区基础完整性测试，保证上游快照、独立 `writing-great-skills` 和 `develop-skill` 内嵌基础不会静默漂移。
- 吸收 Perplexity Agent Skills 生产方法，裁决首期聚焦 `develop-skill` 与 `review-skill`，将通用 Agent Eval Harness 延期至 GitHub Issue #1。
