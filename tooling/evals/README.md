# Harness Evals

评估分为三类：

- `invocation/`：是否在正确请求中触发，以及是否避免错误触发。
- `behavior/`：触发后是否遵守预期过程、边界和完成条件。
- `regression/`：Skill 修改后是否破坏已经验证的行为。

Eval 需要验证过程可预测性，不要求每次生成完全相同的自然语言输出。
