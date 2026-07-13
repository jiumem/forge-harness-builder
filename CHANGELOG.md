# 更新日志

## Unreleased

## v0.2.0 - 2026-07-13

本次仓库版本包含 `harness-builder 0.2.0` 与 `learning-harness 0.1.0`。

### Harness Builder 0.2.0

- 新增 `develop-skill`，原样内嵌 `writing-great-skills` 社区正文与 Glossary，以独立 Reference 承载 Perplexity 生产经验，并用精简工作流将真实方法交付为当前 Workspace 中的自包含 Skill Package。
- 将 `develop-skill` 运行 Package 全部改为英文，并约定生成 Skill 默认使用英文、用户明确指定时采用其他语言。
- 删除已经完整吸收到 `develop-skill` 的独立 `writing-great-skills` 运行副本，继续保留固定上游快照和来源记录。
- 重构 `review-skill` 为英文、平台中性的简洁工作流，以独立 Reference 全面覆盖 Skill 必要性、Predictability、Invocation、层级、领域信号、Leading Words、Pruning、Gotchas、语言、运行时和证据等级；默认只读并支持显式最小修订。
- 删除重复 Agent 基础能力且容易形成第二规范来源的自研脚手架与 Validator，改用系统临时目录、当前环境权威验证能力和真实脚本执行。
- 删除仅用于固定文本断言的项目内测试脚本及其说明，保持纯文本插件工程。
- 吸收 Perplexity Agent Skills 生产方法，裁决首期聚焦 `develop-skill` 与 `review-skill`，将通用 Agent Eval Harness 延期至 GitHub Issue #1。

### Learning Harness 0.1.0

- 从 `mattpocock/skills@391a2701dd948f94f56a39f7533f8eea9a859c87` 引入 `teach`，保留原始正文和参考文件，仅适配 Codex User-invoked 元数据。
- 提供以 Mission、可信资源、Lessons、Learning Records 和教学偏好为状态的跨会话教学闭环。

### 仓库与发布

- 初始化两个可独立安装的插件骨架，并建立 Harness 设计、评估与教学工作区的提案结构。
- 增加上游引用、致谢和 MIT 第三方许可记录。
- 增加仓库级 Marketplace 清单与固定版本安装入口。
