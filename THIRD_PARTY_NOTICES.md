# 第三方来源与许可说明

## Matt Pocock Skills

本项目第一版包含从以下上游项目复制的源码：

- 项目：[mattpocock/skills](https://github.com/mattpocock/skills)
- 上游 Commit：[`391a2701dd948f94f56a39f7533f8eea9a859c87`](https://github.com/mattpocock/skills/commit/391a2701dd948f94f56a39f7533f8eea9a859c87)
- 许可证：MIT License
- 原作者：[Matt Pocock](https://github.com/mattpocock)

复制范围：

| 本项目路径 | 上游路径 |
|---|---|
| `plugins/harness-builder/skills/writing-great-skills/` | `skills/productivity/writing-great-skills/` |
| `plugins/harness-builder/skills/develop-skill/SKILL.md` 中标记的社区基础区块及 `GLOSSARY.md` | `skills/productivity/writing-great-skills/` |
| `plugins/learning-harness/skills/teach/` | `skills/productivity/teach/` |

完整原样快照保存在：

```text
third_party/mattpocock-skills/skills/productivity/writing-great-skills/
third_party/mattpocock-skills/skills/productivity/teach/
```

独立的插件运行副本基于该快照，仅进行 Codex 元数据适配：移除 Claude 专用 `disable-model-invocation` / `argument-hint` Frontmatter，并增加 `agents/openai.yaml`，通过 `policy.allow_implicit_invocation: false` 保持 User-invoked 语义。Skill 正文及上游 Reference 文件保持不变。

`develop-skill` 为了在一个 Workflow Skill 中同时获得社区设计判断与 Forge 生产流程，完整内嵌 `writing-great-skills` 的上游正文，并保存一份原样 `GLOSSARY.md`。内嵌正文位于明确的 Vendored 边界标记之间；其后的 Forge Skill Package Development 是本项目新增内容，不归属于上游。仓库测试会比较上游快照、独立运行副本和内嵌基础，防止原文静默漂移。

后续本项目可能独立修改这些文件；届时应通过 Git 历史和更新日志记录差异，不应删除本说明或淡化原始贡献归属。

上游完整 MIT License 文本保存在 [`third_party/mattpocock-skills/LICENSE`](third_party/mattpocock-skills/LICENSE)。

感谢 Matt Pocock 将这些 Skills 以开放许可证公开，使本项目能够在真实实践基础上继续实验和演进。
