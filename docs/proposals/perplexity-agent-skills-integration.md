# Perplexity Agent Skills 方法融合提案

状态：首期范围已接受；通用 Agent Eval 部分延期  
创建日期：2026-07-11  
适用项目：`/Users/nuc8/project/forge-harness-builder`

## 1. 提案目的

本提案讨论如何将 Perplexity 技术文章 [《Designing, Refining, and Maintaining Agent Skills at Perplexity》](https://research.perplexity.ai/articles/designing-refining-and-maintaining-agent-skills-at-perplexity) 中面向生产实践的 Agent Skill 方法，融合进 Forge Harness Builder。

本次融合不直接复制文章，不把外部实现约定原样视为 Codex 契约，也不修改已经导入的 `writing-great-skills` 上游基线。目标是吸收文章中已经过生产验证的工作方法，在 Forge 现有领域语言之上形成一套自有、可执行、可评估的 Harness 开发闭环。

本文记录方法论、首期能力边界与已经接受的产品裁决；具体文件实现和验证结果由插件源码、ADR 与更新日志承载。

首期裁决见 [`../adr/0001-first-release-skill-package-workflows.md`](../adr/0001-first-release-skill-package-workflows.md)：实现 `develop-skill` 与 `review-skill`；`develop-skill` 交付自包含 Skill Package；`evaluate-skill` 和通用 Agent Eval Harness 延期至 [GitHub Issue #1](https://github.com/jiumem/forge-harness-builder/issues/1)。

## 2. 背景判断

当前 `writing-great-skills` 更接近底层设计语言和判断框架，主要回答：

- 什么是 Skill 的 Predictability。
- Invocation 为什么是一项正式设计选择。
- 如何组织 Steps、Reference 和 Context Pointer。
- 如何通过 Completion Criterion、Leading Word 和 Legwork 引导行为。
- 如何识别 Premature Completion、Duplication、No-op、Sediment 和 Sprawl。

Perplexity 的文章更接近生产 Playbook，主要回答：

- 如何证明一个 Skill 确实有必要存在。
- 为什么应该先写 Evals，再写 Description 和正文。
- 如何把 Skill 组织成包含脚本、参考资料和资产的目录。
- 如何测试加载、条件性文件读取和端到端行为。
- 如何从线上失败中持续积累 Gotchas 和回归案例。
- 如何控制 Skill 对其他 Skills 产生的间接影响。

两者不是替代关系，而是上下层关系：

| 层级 | `writing-great-skills` | Perplexity 方法 |
|---|---|---|
| 主要角色 | 设计哲学与评审标尺 | 创建、验证和维护 Playbook |
| 核心问题 | 为什么这样设计 | 如何把它做成并长期维护 |
| 主要产物 | 领域语言、原则、失败模式 | 生命周期、目录纪律、Eval 纪律、维护反馈循环 |
| 对 Forge 的价值 | 稳定底层语义 | 补齐端到端落地方法 |

Forge 应保留这两个层次，而不是把它们合并成一个不断膨胀的 Reference Skill。

## 3. 融合原则

### 3.1 吸收方法，不复制文章

文章是重要输入，不是本项目的运行时规范。Forge 应用自己的领域语言重新表达所采纳的方法，并保留来源和贡献说明。

所有进入正式 Skill 的内容都必须经过以下判断：

1. 是否改变模型相对于默认行为的表现。
2. 是否适用于 Codex 的真实运行机制。
3. 是否有 Eval 可以证明其价值。
4. 是否已经存在于其他权威位置。

### 3.2 保持上游基线清晰

`plugins/harness-builder/skills/writing-great-skills/` 当前是带明确来源和最小 Codex 元数据适配的上游副本。第一阶段不把 Perplexity 内容直接写入该 Skill。

Forge 自有方法应进入新的项目文档、Eval 契约和 Workflow Skills。独立 `writing-great-skills` 保持不变；`develop-skill` 通过受控 Vendoring 完整内嵌其正文与 Glossary，再在明确边界之后追加 Forge/Perplexity 流程。完整性测试确保社区区块仍与固定上游快照一致。

### 3.3 验证案例先于正式行为

一个新的 Skill 或一次高风险 Skill 修改，在编写正文前，应先形成目标请求、相邻反例、可观察结果和失败样本。首期使用这些案例冻结行为契约，并执行确定性结构验证和交付前自检；自动 Agent Eval 在 Issue #1 启动前不作为 `skill-package-ready` 的前置条件。

### 3.4 以真实失败驱动细化

Skill 正文应从最小有效规则开始。新增 Gotcha、分支、脚本或 Reference 的主要依据，应是真实失败、稳定复现的风险或明确的条件性知识需求。

### 3.5 保护整个 Skill 生态

新 Skill 不只可能自身失败，也可能改变其他 Skill 的 Invocation。新增或修改 Description 时，必须检查相邻 Skill 的误触发、漏触发和竞争关系。

## 4. Forge Skill 开发生命周期

首期采用以下 Skill Package 开发闭环：

```text
观察真实需求或失败
  -> 建立无 Skill 基线
  -> 判断 Skill 是否必要
  -> 从资料、仓库和执行证据提取工作契约
  -> 建立 Hero Queries 与相邻负例
  -> 设计 Invocation 边界
  -> 编写最小有效正文
  -> 分配 scripts / references / assets
  -> 运行确定性结构验证
  -> 执行交付前自检并披露未验证风险
  -> 交付 skill-package-ready
```

### 4.1 观察问题

Skill 的起点应是可描述的问题，而不是一个听起来合理的能力名称。有效输入包括：

- 无额外上下文时模型稳定做错的任务。
- 多次运行中过程波动过大的任务。
- 企业内部、领域专有或训练数据缺失的知识。
- 需要明确品味、判断标准或组织约束的产物。
- 高频重复且值得编码为可复用流程的工作。

仅仅能够写成文档、模型本来就会执行、与全局请求普遍相关，或变化速度超过维护能力的内容，不应自动成为 Skill。

完成条件：存在至少一个可复现的基线失败或可验证的非确定性问题。

### 4.2 建立无 Skill 基线

在创建 Skill 前，使用若干代表性 Hero Queries 运行没有该 Skill 的 Agent。基线应回答：

- 模型已经能稳定完成什么。
- 具体在哪个判断、过程或边界上失败。
- 一句局部提示是否已经足以修复问题。
- 新 Skill 是否会比现有全局上下文或工具契约更合适。

如果默认 Agent 已经稳定完成任务，或一句请求内提示即可解决问题，应优先不创建 Skill。

完成条件：记录基线输入、观察结果和创建或拒绝 Skill 的理由。

### 4.3 提取有来源的工作契约并定义验证案例

在写 Skill 前，先从用户陈述、项目资料、仓库行为、历史失败和安全的只读执行中提取真实方法。契约至少覆盖入口、参与者、权限、状态转换、分支依据、输出、副作用、持久化、错误恢复和验收结果。高影响规则必须带来源；会改变权限、破坏性副作用、核心分支或验收结果的事实缺失时，应进入 `blocked`，不得由 Agent 补写猜测。

正式编写 Skill 前，至少定义：

- 应触发的真实用户意图。
- 与目标非常相似但不应触发的相邻意图。
- 已知失败样本。
- 触发后必须遵守的核心行为。
- 明确禁止发生的加载、读取或写入。

正例定义目标行为，负例定义 Invocation 边界，禁止行为定义安全和写入范围。相邻负例通常比宽泛正例更能暴露 Invocation 设计问题。

完成条件：案例能在无 Skill 基线上暴露目标问题，并能区分目标领域与相邻领域；尚未自动执行的案例被明确标记为契约证据而非 Eval 结果。

### 4.4 设计 Invocation

Invocation 设计先于正文，因为 Skill 内容再好，错误加载或未加载都会使其失去价值。

对于 Model-invoked Skill，Description 应：

- 表达何时加载，而不是总结 Skill 做什么。
- 使用真实用户意图和项目中的 Leading Words。
- 覆盖独立 Branch，而不是堆叠同义词。
- 保持足够短，降低长期 Context Load。
- 通过相邻正负样本证明边界。

对于 User-invoked Skill，重点转为：

- 名称和界面描述是否让用户能准确选择入口。
- 是否需要 Router Skill 降低 Cognitive Load。
- 显式调用后是否仍需判断分支或拒绝越界请求。

Perplexity 提出的固定字数预算可以作为压缩提醒，但不能在未验证 Codex 运行机制前成为硬性门槛。

完成条件：Description 能解释目标正例和相邻反例，Invocation 类型与 `agents/openai.yaml` 一致。

### 4.5 编写最小有效正文

Skill 正文只保留模型在没有额外上下文时容易做错、遗漏或不稳定执行的内容。正文应优先表达：

- 用户和 Agent 的决策权限。
- 不可省略的过程与状态转换。
- 清晰、可检查的 Completion Criteria。
- 领域判断、品味和关键 Gotchas。
- 条件性内容的 Context Pointers。
- 失败、阻塞和恢复行为。

模型已经掌握的命令序列、系统提示已有的规则、一般性工程常识和解释性背景，不应仅因为有用就写入 Skill。

完成条件：正文中的每项规则都能关联一个默认行为差异、领域约束或 Eval 需求。

### 4.6 使用目录层级

Skill 是一个目录。内容应按照确定性和加载条件分配：

| 位置 | 适合内容 | 判定标准 |
|---|---|---|
| `SKILL.md` | 主步骤、核心边界、完成条件、Context Pointers | 每条主要 Branch 都需要 |
| `scripts/` | 可确定执行且不应由模型反复重写的逻辑 | 同一逻辑会被重复重建，且代码更可靠 |
| `references/` | 重型知识、特殊错误、条件性规则 | 只有特定 Branch 需要 |
| `assets/` | 模板、Schema、静态数据和可复用输出材料 | 应被复制、填充或组合，而非重新发明 |
| 配置文件 | 首次设置和可持久化用户选择 | Codex 运行契约确认支持后再采用 |

复杂领域可以使用多层信息层级降低单次选择难度，但每增加一层都必须提供足够清晰的导航和 Context Pointer，避免以层级换来新的查找不确定性。

完成条件：每个文件都有明确加载条件，必要内容不会因弱指针被遗漏，条件性内容不会无条件占用上下文。

### 4.7 执行首期验证

首期 Skill Package 验证覆盖：

1. **Structure**：目录、Frontmatter、`agents/openai.yaml`、链接和脚本语法是否合法。
2. **Package**：整体移动后是否仍然自包含，没有兄弟 Skill 或开发工具运行时依赖。
3. **Contract**：目标正例、相邻反例、步骤、权限、状态和完成条件是否都有唯一权威位置。
4. **User Path**：用户是否能够理解入口、当前状态、成功标准和失败处理方式。

确定性结构验证和 Agent 自检不等于自动行为 Eval。交付时必须说明尚未验证的 Invocation、Progressive Loading、跨模型和回归风险。

完成条件：静态错误全部修复，自检没有未处理的阻塞问题，风险披露完整，Package 达到 `skill-package-ready`。

### 4.8 交付与维护边界

`develop-skill` 在交付 Skill Package 后停止，不负责安装、发布、提交或推送。已有 Skill 的检查和明确授权下的最小修订由 `review-skill` 承担。

未来 Agent Eval Harness 启动后，真实失败按以下循环维护：

| 观察 | 行动 |
|---|---|
| Skill 在目标请求中漏触发 | 补充真实意图表达和正向 Invocation Eval |
| Skill 在相邻请求中误触发 | 收紧边界并增加负向 Invocation Eval |
| Skill 已触发但执行失败 | 添加最小 Gotcha、行为修复和 Regression Eval |
| 必要附件未被读取 | 强化 Context Pointer 并增加 Progressive Loading Eval |
| 系统提示或运行时改变 | 检查重复、冲突和已失效规则 |

Gotchas 可以高频增长，但不能无限沉积。每个 Gotcha 应满足：

- 来源于真实或可稳定复现的失败。
- 能说明触发它的条件，而不是宽泛警告。
- 对应至少一个 Regression Eval。
- 优先描述目标行为；硬性禁止应同时给出替代行为。
- 在多个 Gotchas 指向同一机制时，合并为更高层规则。
- 当运行时、系统提示或模型能力已消除问题时，允许删除。

该循环属于 Issue #1 的未来范围。首期完成条件是：真实失败被保留为可复现证据，未把单次修复冒充为回归保护。

## 5. 与候选能力的映射

Perplexity 方法可以映射到初始架构中的候选能力，但不应机械拆成过多用户入口：

| 生命周期环节 | 首期承载能力 |
|---|---|
| 必要性判断、基线和 Hero Queries | `develop-skill` |
| Invocation 和正文设计 | `develop-skill` |
| 信息层级和目录搭建 | `develop-skill` 及其确定性脚手架 |
| 全面设计审查 | `review-skill` |
| 已有 Skill 的最小修订 | `review-skill` 的显式修订分支 |
| Progressive Loading、Behavior、Regression | 延期至 Issue #1 |

### 5.1 顶层 Workflow Skill

创建一个新 Skill 是连续闭环。若要求用户依次记住脚手架、评审、评估和演进四个入口，会增加 Cognitive Load，也容易让每个局部 Skill 只交付中间状态。

首期顶层 Workflow Skill 为 `develop-skill`，负责：

```text
必要性判断 -> 有来源的工作契约 -> 验证案例 -> Invocation -> 正文与目录 -> 静态验证 -> Skill Package Ready
```

`develop-skill` 是 User-invoked，并通过 `agents/openai.yaml` 禁止隐式调用。它确保一次运行从输入意图推进到自包含 Skill Package，或返回 `not-needed`、`blocked`、`draft` 等正式状态。

### 5.2 独立能力候选

首期保留一个独立检查入口：

- `review-skill`：用户已有 Skill，需要系统性评审；默认只读，只有明确授权时实施最小修订。

以下能力不进入首期：

- `scaffold-harness`：确定性部分已经折叠进 `develop-skill`。
- `evolve-skill`：现有优化由 `review-skill` 承担，等待独立 Invocation 证据。
- `evaluate-skill`：等待 Issue #1 的 Agent Eval Harness Spike。

## 6. Eval 体系扩展

本节保留未来 Eval 体系的设计输入，不属于首期运行能力。Invocation、Behavior 和 Regression 继续作为未来顶层分类；具体执行方案和启动条件见 Issue #1。

### 6.1 Invocation Eval

应明确记录：

- True Positive：目标请求正确加载。
- False Negative：目标请求未加载。
- False Positive：相邻请求错误加载。
- True Negative：相邻请求保持静默。
- Forbidden Load：明确不允许调用的 Skill 或组合。
- Cross-Skill Contention：多个 Skills 同时竞争时的预期结果。

### 6.2 Behavior Eval

应明确检查：

- 必要步骤和完成条件。
- 用户与 Agent 的权限边界。
- 必要附件是否在正确条件下读取。
- 不相关附件是否保持未加载。
- 确定性脚本是否被复用而非重新实现。
- 错误、空状态、取消、重试和恢复路径。
- 最终结果是否对用户可见、可理解、可继续处理。

### 6.3 Regression Eval

每个真实失败在修复时应记录：

- 原始输入和运行环境。
- 失败表现。
- 根因分类：Invocation、Pointer、Behavior、Tooling 或外部变化。
- 修复所改变的唯一权威位置。
- 修复前失败、修复后通过的验证结果。
- 对相邻 Skills 的回归检查。

## 7. 需要显式处理的差异

### 7.1 隐式路由与显式调用

Perplexity 的 Description 方法主要服务自动加载。Forge 当前导入的两个 Skill 通过 `policy.allow_implicit_invocation: false` 保持 User-invoked 语义。

因此，不能把所有 Description 都改成面向隐式路由的触发文本。正式方法必须先判断 Invocation 类型，再选择相应的描述、界面和 Eval 策略。

### 7.2 Gotchas 与 Negation

Perplexity 强调负例和 Gotchas；`writing-great-skills` 提醒 Negation 可能把错误行为带入注意力中心。

Forge 的协调方式是：

- Eval 中积极使用负例，因为它们定义边界。
- Reference 中可以记录具体失败模式和特殊案例。
- 运行时主指令优先表达目标行为。
- 无法正向表达的硬性禁止，必须同时说明替代行为。

### 7.3 Append-mostly 与 Pruning

真实失败会使 Gotchas 在早期快速增长，但长期 Append-only 会形成 Sediment。Forge 应采用“证据驱动增长、机制驱动合并、失效后删除”的维护纪律。

### 7.4 外部预算与本地标准

文章中的 Description 字数、Skill 正文 Token 预算和层级机制来自 Perplexity Computer 的实现经验。Forge 可以将其作为成本意识和实验起点，但只有经过 Codex 实测后，才能转化为本项目门槛。

### 7.5 外部格式与 Codex 契约

`depends:`、首轮配置文件、自动复制目录和 Frontmatter stripping 等行为不能仅凭文章进入正式规范。任何运行时字段或目录语义都必须先通过 Codex 官方契约或真实运行验证。

## 8. 信息归属建议

| 信息 | 建议位置 |
|---|---|
| 长期稳定的 Forge 领域术语 | 根目录 `CONTEXT.md` |
| 本次方法融合的讨论与权衡 | 本提案 |
| 难以撤销的正式生命周期决策 | `docs/adr/` |
| 开发闭环的运行步骤 | 未来顶层 Workflow Skill |
| Skill 评审标准 | `review-skill` 或单一权威 Reference |
| Eval 定义和结果契约 | `tooling/evals/` |
| 真实失败样本 | `tooling/fixtures/` 或 Regression Fixtures |
| 确定性验证与报告逻辑 | `tooling/scripts/` |
| 尚未稳定的预算和模型矩阵实验 | `labs/` |

同一规则只进入一个运行时权威位置。提案可以解释来源和决策，但不应与正式 Skill 长期重复维护同一行为契约。

## 9. 非目标

- 不把 Perplexity 文章全文或大段原文复制进仓库。
- 不直接修改第一版上游 Skill 正文。
- 不把 Perplexity Computer 的实现细节声明为 Codex 标准。
- 不在本提案中创建新的正式 Skill、脚本或 Eval Schema。
- 不因文章列出目录类型就提前生成占位文件。
- 不用单一模型或少量演示查询证明 Skill 已达到发布标准。
- 不把 Gotcha 数量当成 Skill 成熟度。
- 不要求所有工作流都创建 Skill。

## 10. 已裁决事项

- 采用“无 Skill 判断 -> 验证案例 -> Invocation -> Package -> 静态验证 -> 风险披露”的首期生命周期。
- 顶层入口为 User-invoked `develop-skill`；独立检查入口为 `review-skill`。
- `develop-skill` 只交付自包含 Skill Package，不创建或发布插件。
- `scaffold-harness` 和 `evolve-skill` 不作为首期独立入口。
- `evaluate-skill` 和通用 Agent Eval Harness 延期至 Issue #1。
- 首期不制定 Perplexity Token 预算、模型矩阵或 Precision/Recall 门槛。
- 独立 `writing-great-skills` 保持上游正文不变；`develop-skill` 受控内嵌其完整社区基础，但生成的目标 Package 不运行时依赖任何兄弟 Skill。

## 11. 首期接受条件

- `develop-skill` 能返回 `not-needed`、`blocked`、`draft` 或 `skill-package-ready`，成功产物是自包含目录而不是中间提案。
- 脚手架拒绝覆盖已有目标，只创建明确需要的资源目录，失败不留下半成品。
- 静态验证器覆盖 Frontmatter、名称、元数据、本地链接、空资源、绝对/断裂/循环符号链接和 Python 语法。
- `review-skill` 默认只读，Findings 具有优先级、精确证据、行为影响和最小修复方向。
- 用户明确授权修订时，`review-skill` 保留无关改动并重新验证原 Finding。
- 插件 Manifest、README、领域语言、更新日志和 ADR 与实现一致。

## 12. 来源与归属

本提案的方法输入包括：

- Perplexity Research：[《Designing, Refining, and Maintaining Agent Skills at Perplexity》](https://research.perplexity.ai/articles/designing-refining-and-maintaining-agent-skills-at-perplexity)，发布于 2026-05-01。
- Matt Pocock：`mattpocock/skills@391a2701dd948f94f56a39f7533f8eea9a859c87` 中的 `writing-great-skills`，其来源和 MIT License 记录见项目根目录 `THIRD_PARTY_NOTICES.md`。
- Forge Harness Builder 现有领域语言与初始架构提案。

本文对上述方法进行了面向 Forge 和 Codex 的归纳、对照与重新组织。Perplexity 文章没有作为源码复制进入本项目，其具体实现经验不代表本项目已经验证的运行时契约。
