# Matt Pocock Skills 来源记录

- Repository: `https://github.com/mattpocock/skills`
- Commit: `391a2701dd948f94f56a39f7533f8eea9a859c87`
- Imported: `2026-07-11`
- License: `MIT`

导入目录：

```text
skills/productivity/writing-great-skills
  -> plugins/harness-builder/skills/writing-great-skills

skills/productivity/teach
  -> plugins/learning-harness/skills/teach
```

`third_party/` 下的第一版快照使用递归 Diff 验证，与本地固定上游源码一致。

插件运行副本只进行 Codex 元数据适配：

- 从 `SKILL.md` 移除 Claude 专用 User-invoked Frontmatter。
- 新增 `agents/openai.yaml`。
- 使用 `policy.allow_implicit_invocation: false` 保持显式调用语义。

Skill 正文和上游参考文件不做内容改写。
