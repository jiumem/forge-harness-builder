# 更新日志

## Unreleased

- 初始化 `harness-builder` 与 `learning-harness` 插件骨架。
- 建立 Harness 设计、评估与教学工作区的初始提案结构。
- 从 `mattpocock/skills@391a2701dd948f94f56a39f7533f8eea9a859c87` 引入 `writing-great-skills` 与 `teach`，保存完整原样快照，并仅对插件副本执行 Codex User-invoked 元数据适配。
- 增加上游引用、致谢和 MIT 第三方许可记录。
- 新增 `develop-skill`，将真实工作方法开发为自包含、可移动的 Skill Package，并提供原子化脚手架和确定性结构验证脚本。
- 新增 `review-skill`，按 Package、Invocation、信息层级、执行契约、完成条件和精简度评审已有 Skill，默认只读并支持显式最小修订。
- 增加 Skill Package 工具的成功、失败、拒绝覆盖、元数据边界、断链、符号链接、空资源、严格 YAML 类型与层级和脚本语法测试。
- 吸收 Perplexity Agent Skills 生产方法，裁决首期聚焦 `develop-skill` 与 `review-skill`，将通用 Agent Eval Harness 延期至 GitHub Issue #1。
