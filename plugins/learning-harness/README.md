# Learning Harness Plugin

`learning-harness` 用于围绕真实学习目标运行跨会话、以掌握证据为中心的长期教学闭环。

第一版直接采用 Matt Pocock 开源的 [`teach`](https://github.com/mattpocock/skills/tree/391a2701dd948f94f56a39f7533f8eea9a859c87/skills/productivity/teach) 作为基线，固定上游 Commit 为 `391a2701dd948f94f56a39f7533f8eea9a859c87`。插件副本只将 User-invoked 元数据适配为 Codex `agents/openai.yaml`，Skill 正文与四个格式参考文件保持上游内容。

感谢 [Matt Pocock](https://github.com/mattpocock) 以 MIT License 公开这套长期教学工作区设计。完整归属与许可说明见项目根目录 `THIRD_PARTY_NOTICES.md`，插件包内许可文本见 `third-party-licenses/mattpocock-skills-MIT.txt`。
