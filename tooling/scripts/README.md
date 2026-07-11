# 确定性脚本

此目录用于放置不应由模型每次临时重写的确定性操作，例如插件校验、Eval 执行、Fixture 初始化和报告汇总。

当前脚本：

- `test_develop_skill_foundation.py`：比较固定上游快照与 `develop-skill` 内嵌正文和 Glossary，并锁定英文运行 Package、精简 Forge 工作流与生产实践 Reference，防止运行契约静默漂移。
- `test_review_skill_contract.py`：锁定 `review-skill` 的 `Load when...` 路由、默认只读与显式修订边界、英文运行 Package，以及完整 Skill 质量模型的评审覆盖。

运行方式：

```bash
python3 -m unittest tooling.scripts.test_develop_skill_foundation -v
```

不放置占位脚本；每个脚本必须由正式 Skill 契约或 Eval 需求驱动后再创建。
