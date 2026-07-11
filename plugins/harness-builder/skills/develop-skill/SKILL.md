---
name: develop-skill
description: 将已经明确的真实工作方法从零开发为自包含、可移动的 Codex Skill 文件 Package。仅在用户明确要求新建或开发一个不存在的 Skill，或把工作流沉淀为 Skill 目录时使用；已有 Skill 的评审、修订和优化不属于此 Skill。
---

# Develop Skill

交付一个完整、自包含、可移动的 Skill 文件 Package。成功产物是目录，不是插件、Marketplace、安装结果、发布结果或行为稳定性证明。

## 交付契约

成功 Package 至少包含：

```text
<skill-name>/
├── SKILL.md
└── agents/
    └── openai.yaml
```

仅在行为契约证明必要时增加 `scripts/`、`references/` 或 `assets/`。Package 内不得留下空目录、占位文件、开发日志或对本 Skill、兄弟 Skill 的运行时依赖。

正式终态只有四种：

- `not-needed`：默认 Agent 或一句局部提示已经能够稳定完成目标；不创建目录。
- `blocked`：缺少会实质改变行为契约的信息，或目标路径不允许安全写入；明确阻塞原因和解除方式。
- `draft`：已创建 Package，但内容或验证尚未达到交付标准；列出剩余差距。
- `skill-package-ready`：Package 自包含，静态验证和交付前自检通过，未自动验证的行为风险已经披露。

## 1. 限定入口

先读取用户提供的工作方法、示例和目标位置，尽量从现有上下文完成判断。只在缺失信息会改变 Skill 边界时提问。

在任何写入前记录目标目录是否已经存在：

- 调用前已经存在的完整 Skill 属于 `review-skill`，停止创建路径并告知用户。
- 用户明确要求恢复未完成草稿时，先检查现状，再从第一个未完成阶段继续。
- 本次运行创建的目录可以继续修改直到正式终态。
- 不静默覆盖、合并或删除调用前已存在的目录。

确认本次只交付 Skill Package。新建插件 Manifest、Marketplace、安装、发布、GitHub 操作和通用 Agent Eval Harness 均不在范围内。

完成条件：目标位置、既存状态、用户目标和本次交付边界均已明确。

## 2. 证明 Skill 必要

收集或从现有信息归纳：

- Skill 要改变的默认 Agent 行为。
- 至少两个真实或可信的目标请求。
- 至少一个相邻但不属于职责范围的请求。
- 用户期望看到的可观察结果。

先做无 Skill 判断：如果内容只是模型已知的命令序列、全局规则的重复、普通说明文档，或一句请求内提示已经足够，返回 `not-needed`。不要为了完成任务而强行创建 Skill。

完成条件：存在明确的默认行为差距，且 Skill 比局部提示、`AGENTS.md`、普通文档或确定性工具更适合作为承载面。

## 3. 冻结行为契约

在搭目录前明确：

- 名称：使用不超过 64 字符的 kebab-case 动词短语，目录名与 `name` 完全一致。
- Invocation：确定 Model-invoked 或 User-invoked，并写出应触发和不应触发的请求。
- Branches：只保留真正改变执行路径的分支，不堆叠同义表达。
- Steps：写出不可省略的状态变化和用户/Agent 决策权限。
- Completion Criteria：为每个主要阶段定义可检查的结束条件。
- Output：明确用户最终会获得的文件和状态。
- Failure：明确空输入、权限不足、冲突、取消和部分失败后的行为。

Model-invoked Skill 的 Description 表达何时加载，不总结整个流程；User-invoked Skill 的界面文案帮助用户准确选择入口，并在 `agents/openai.yaml` 中设置 `allow_implicit_invocation: false`。

完成条件：正例、相邻反例、主路径、关键失败路径和最终结果都能由契约解释。

## 4. 规划 Package

默认只创建 `SKILL.md` 和 `agents/openai.yaml`。按以下证据增加资源：

- `scripts/`：同一确定性逻辑会被反复重写，或错误代价要求程序化执行。
- `references/`：只有特定 Branch 需要的重型规则、知识或格式。
- `assets/`：最终产物需要复制、填充或组合的模板和静态材料。

把所有路径都会执行的步骤和完成条件留在 `SKILL.md`。不要创建空资源目录，也不要用 README、CHANGELOG 或示例占位文件解释 Skill。

完成条件：每个计划文件都有运行时用途和明确加载条件，没有为未来可能性预建结构。

## 5. 初始化并编写

以当前 `SKILL.md` 所在目录作为 `develop-skill` 根目录，解析其中 `scripts/init_skill.py` 的绝对路径并创建原子化骨架。先运行 `--help` 确认参数；至少提供名称、目标父目录、Description、界面文案、默认 Prompt 和 Invocation 类型。不要假定当前工作目录就是 `develop-skill`。

脚手架成功后：

1. 先实现已经证明必要的脚本、参考或资产。
2. 用祈使式编写 `SKILL.md`，只保留改变默认行为的规则。
3. 保持 Frontmatter 只有 `name` 和 `description`。
4. 让每个本地 Context Pointer 同时说明读取条件，并使用可验证的 Markdown 行内本地链接指向 Package 内目标文件；不使用引用式链接承载运行时 Pointer。
5. 让 `agents/openai.yaml` 与最终 Skill 语义一致；默认 Prompt 必须显式包含 `$skill-name`。

若中途停止，保留可诊断的 `draft`，说明哪些文件已完成、哪些契约尚未落实。不要把半成品报告为成功。

完成条件：行为契约中的每项必要规则都在唯一权威位置落实，Package 中没有无来源的额外能力。

## 6. 验证并交付

以 `develop-skill` 根目录解析 Validator 的绝对路径，然后运行：

```bash
python3 <develop-skill-dir>/scripts/validate_skill.py <skill-package>
```

修复全部静态错误后执行交付前自检：

- 目标请求是否能从入口走到可观察结果。
- 相邻请求是否被明确排除。
- 用户是否知道当前状态、成功标准和失败处理方式。
- 条件性 Reference 是否只在需要时加载。
- Package 被整体复制后是否仍能独立工作。
- 本次范围内的文件是否都已验证，且没有无关写入。

静态验证和 Agent 自检不等于自动行为 Eval。明确报告已验证内容、未验证风险和建议的真实使用样本。

仅当静态验证通过、自检没有未处理的阻塞问题、Package 自包含且交付摘要完整时，返回 `skill-package-ready`。
