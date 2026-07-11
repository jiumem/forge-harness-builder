# 确定性脚本

此目录用于放置不应由模型每次临时重写的确定性操作，例如插件校验、Eval 执行、Fixture 初始化和报告汇总。

当前脚本：

- `test_skill_package_tools.py`：使用 Python 标准库验证 `develop-skill` 的脚手架和静态验证器，覆盖成功创建、按需资源、拒绝覆盖、元数据边界、草稿、空资源、断链、符号链接、严格 YAML 类型与层级和 Python 语法错误。

运行方式：

```bash
python3 -m unittest tooling.scripts.test_skill_package_tools -v
```

不放置占位脚本；每个脚本必须由正式 Skill 契约或 Eval 需求驱动后再创建。
