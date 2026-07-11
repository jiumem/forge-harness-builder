# Perplexity Skill 生产实践

本文归纳 Perplexity 在生产环境中设计、改进和维护 Agent Skills 的经验，用于补充 `writing-great-skills` 的底层设计语言。它是判断标准，不是要求逐项执行的固定流程。

## 先判断是否值得成为 Skill

Skill 用于注入默认 Agent 缺少、但任务需要稳定复用的上下文，例如：

- 训练数据中缺失的持久领域知识或企业流程。
- 无额外上下文时容易做错、表现波动或必须保持一致的判断。
- 来自专家的品味、取舍标准和组织约束。
- 值得复用的日常、周期性或业务流程。

不要把模型已经掌握的命令、系统提示的复述、适用于多数请求的全局规则，或快于维护速度变化的接口说明包装成 Skill。每句话都会占用上下文；如果删除后 Agent 仍会做对，就不值得保留。

## 把 Skill 当作目录和上下文系统

`SKILL.md` 是入口，不必承载全部内容：

- `scripts/`：Agent 否则会反复重写、且适合确定性执行的代码。
- `references/`：只在特定条件下需要的重型文档或领域资料。
- `assets/`：Agent 复制、填充或转换的模板、Schema 和静态材料。

复杂领域可以采用多层主题层级，先缩小到小范围，再选择具体资料。层级越深，越需要清晰导航、快速参考或搜索支持；未经策展的深层目录会把上下文成本转换成查找成本。

## Description 是路由触发器

Description 的核心问题是“用户在什么情况下需要加载它”，不是“这个 Skill 有什么功能”。优先使用真实请求中的意图表达，并检查：

- 目标请求是否容易触发。
- 相邻但不同的请求是否保持在边界外。
- 新 Skill 是否与现有 Skills 竞争或产生误加载。
- 每个词是否值得长期进入 Skill 索引上下文。

Perplexity 建议从少量真实正例、相邻负例和已知失败开始，并将约 50 个英文词视为 Description 的压缩提醒。它不是 Codex 的硬格式限制。

Description 的小改动也可能改变整个 Skill 生态的路由行为。修改它时，应重新检查目标请求和相邻请求，而不能把它当作普通文案调整。

## 正文只写模型缺少的部分

面向 Agent 写意图、判断和结果，不必像人类操作手册一样展开每条常识命令。相比固定命令序列，更有价值的内容通常是：

- 领域专家会选择、拒绝、保留或升级什么。
- 哪些边界、例外和失败模式会改变决策。
- 成功结果、权限和副作用应满足什么约束。
- 在多个合理方案之间应依据什么取舍。

Gotchas 应从真实失败中生长。Agent 失败、误加载、漏加载或系统上下文变化时，先记录最小、具体的经验；不要预先编造大量特殊情况。

条件性或体量很大的内容应移到按需加载的 Reference。只有所有执行路径都需要的规则才留在 `SKILL.md`。

## 用真实使用改进，而不是靠作者信心

在条件允许时，先观察没有 Skill 的 Agent，再用真实目标请求、相邻负例和已知失败检查新 Skill。需要区分不同证据：

- 静态验证只能证明格式和结构。
- 路由案例用于检查加载与相邻误触发。
- 真实 Agent 执行用于观察端到端行为。
- 跨模型稳定性需要独立、重复的 Eval，不能从单次成功推断。

首期 Forge 工作流不把通用 Agent Eval 当作交付前置条件，但必须诚实报告实际运行过什么以及哪些行为仍未验证。

维护时优先依据新失败追加或修订 Gotcha。涉及 Description 的变化需要重新检查路由边界；系统提示或平台契约变化时，还要检查重复和竞争。

## Codex 适配边界

Perplexity Computer 使用的 `depends:`、Frontmatter stripping、自动复制沙箱和 `config.json` 属于其运行时设计，不自动构成 Codex 契约。

Forge 生成 Codex Skill 时遵循当前 Codex 环境提供的元数据和验证能力：

- `SKILL.md` 使用 `name` 与 `description` 作为核心 Frontmatter。
- 产品界面和调用策略放在 `agents/openai.yaml`。
- 使用当前环境的权威 Validator，不在 Skill 内维护另一套平台 Schema。
- Package 自带的脚本必须实际运行，不能用语法检查代替行为验证。

## 来源

- Perplexity Research：[《Designing, Refining, and Maintaining Agent Skills at Perplexity》](https://research.perplexity.ai/articles/designing-refining-and-maintaining-agent-skills-at-perplexity)，发布于 2026-05-01。

本文为面向 Forge 与 Codex 的中文归纳，不复制文章正文，也不把 Perplexity Computer 的实现细节声明为 Codex 标准。
