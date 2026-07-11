#!/usr/bin/env python3
"""验证 develop-skill 的确定性 Skill Package 工具。"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "plugins" / "harness-builder" / "skills" / "develop-skill" / "scripts"
INIT = SCRIPTS / "init_skill.py"
VALIDATE = SCRIPTS / "validate_skill.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        check=False,
        capture_output=True,
        text=True,
    )


def init_args(parent: Path, name: str = "sample-skill") -> list[str]:
    return [
        str(INIT),
        name,
        "--path",
        str(parent),
        "--description",
        "在用户要求生成示例结果时使用。",
        "--display-name",
        "示例 Skill",
        "--short-description",
        "生成一个可观察结果以验证自包含 Skill Package 的创建流程",
        "--default-prompt",
        f"使用 ${name} 生成一个示例结果。",
    ]


class SkillPackageToolsTest(unittest.TestCase):
    def test_init_creates_minimal_user_invoked_package(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            result = run(*init_args(parent))

            self.assertEqual(result.returncode, 0, result.stderr)
            package = parent / "sample-skill"
            self.assertTrue((package / "SKILL.md").is_file())
            openai_yaml = (package / "agents" / "openai.yaml").read_text(
                encoding="utf-8"
            )
            self.assertIn("allow_implicit_invocation: false", openai_yaml)
            self.assertFalse((package / "scripts").exists())

    def test_init_creates_only_requested_resources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            result = run(
                *init_args(parent),
                "--resources",
                "scripts,references",
                "--allow-implicit",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            package = parent / "sample-skill"
            self.assertTrue((package / "scripts").is_dir())
            self.assertTrue((package / "references").is_dir())
            self.assertFalse((package / "assets").exists())
            openai_yaml = (package / "agents" / "openai.yaml").read_text(
                encoding="utf-8"
            )
            self.assertIn("allow_implicit_invocation: true", openai_yaml)

    def test_init_rejects_existing_target_without_modifying_it(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            target = parent / "sample-skill"
            target.mkdir()
            sentinel = target / "keep.txt"
            sentinel.write_text("keep", encoding="utf-8")

            result = run(*init_args(parent))

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep")
            self.assertEqual(list(parent.glob(".sample-skill-*")), [])

    def test_init_requires_default_prompt_to_name_skill(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            args = init_args(Path(directory))
            args[-1] = "生成示例结果。"

            result = run(*args)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("$sample-skill", result.stderr)

    def test_init_rejects_multiline_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            args = init_args(Path(directory))
            description_index = args.index("--description") + 1
            args[description_index] = "第一行\n第二行"

            result = run(*args)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("单行文本", result.stderr)

    def test_init_allows_todo_as_domain_word(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            args = init_args(Path(directory))
            description_index = args.index("--description") + 1
            args[description_index] = "在用户要求整理 TODO 管理流程时使用。"

            result = run(*args)

            self.assertEqual(result.returncode, 0, result.stderr)

    def test_validator_accepts_completed_package(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            skill_md = parent / "sample-skill" / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察的示例步骤。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(parent / "sample-skill"), "--json")

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertTrue(json.loads(result.stdout)["valid"])

    def test_validator_reports_draft_and_empty_resource(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(
                run(*init_args(parent), "--resources", "scripts").returncode, 0
            )

            result = run(str(VALIDATE), str(parent / "sample-skill"), "--json")
            payload = json.loads(result.stdout)
            codes = {item["code"] for item in payload["findings"]}

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("body.empty", codes)
            self.assertIn("resource.empty", codes)

    def test_validator_reports_broken_and_external_links(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            skill_md = parent / "sample-skill" / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8")
                + "\n读取[缺失参考](references/missing.md)和[外部文件](../outside.md)。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(parent / "sample-skill"), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("link.broken", codes)
            self.assertIn("link.external_path", codes)

    def test_validator_reports_python_syntax_without_creating_cache(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(
                run(*init_args(parent), "--resources", "scripts").returncode, 0
            )
            package = parent / "sample-skill"
            (package / "SKILL.md").write_text(
                (package / "SKILL.md").read_text(encoding="utf-8")
                + "\n运行确定性脚本。\n",
                encoding="utf-8",
            )
            (package / "scripts" / "broken.py").write_text(
                "if True print('broken')\n", encoding="utf-8"
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("script.python_syntax", codes)
            self.assertFalse((package / "scripts" / "__pycache__").exists())

    def test_validator_reports_invalid_short_description(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )
            openai_yaml = package / "agents" / "openai.yaml"
            openai_yaml.write_text(
                openai_yaml.read_text(encoding="utf-8").replace(
                    "生成一个可观察结果以验证自包含 Skill Package 的创建流程",
                    "太短",
                ),
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("openai.short_description", codes)

    def test_validator_rejects_ambiguous_frontmatter_scalar(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            text = skill_md.read_text(encoding="utf-8")
            skill_md.write_text(
                re.sub(
                    r"^description:.*$",
                    "description: foo: bar",
                    text,
                    flags=re.MULTILINE,
                )
                + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("frontmatter.scalar", codes)

    def test_validator_rejects_implicit_numeric_scalar(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            text = skill_md.read_text(encoding="utf-8")
            skill_md.write_text(
                re.sub(
                    r"^description:.*$", "description: 123", text, flags=re.MULTILINE
                )
                + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("frontmatter.scalar", codes)

    def test_validator_rejects_case_insensitive_boolean_description(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            text = skill_md.read_text(encoding="utf-8")
            skill_md.write_text(
                re.sub(
                    r"^description:.*$", "description: True", text, flags=re.MULTILINE
                )
                + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("description.type", codes)

    def test_validator_rejects_invalid_yaml_single_quote(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            text = skill_md.read_text(encoding="utf-8")
            skill_md.write_text(
                re.sub(
                    r"^description:.*$",
                    "description: 'can't'",
                    text,
                    flags=re.MULTILINE,
                )
                + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("frontmatter.scalar", codes)

    def test_validator_requires_openai_fields_in_interface_block(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )
            openai_yaml = package / "agents" / "openai.yaml"
            openai_yaml.write_text(
                openai_yaml.read_text(encoding="utf-8").replace(
                    "interface:\n", "metadata:\n"
                ),
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            payload = json.loads(result.stdout)
            codes = {item["code"] for item in payload["findings"]}

            self.assertIn("openai.interface", codes)
            self.assertIn("openai.required", codes)

    def test_validator_rejects_unknown_openai_top_level_block(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )
            openai_yaml = package / "agents" / "openai.yaml"
            openai_yaml.write_text(
                openai_yaml.read_text(encoding="utf-8")
                + "extra:\n    invalid content\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("openai.top_level", codes)

    def test_validator_accepts_supported_mcp_dependency_shape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )
            openai_yaml = package / "agents" / "openai.yaml"
            text = openai_yaml.read_text(encoding="utf-8")
            dependency = (
                "dependencies:\n"
                "  tools:\n"
                '    - type: "mcp"\n'
                '      value: "github"\n'
                '      description: "GitHub MCP server"\n'
                '      transport: "streamable_http"\n'
                '      url: "https://api.githubcopilot.com/mcp/"\n'
            )
            openai_yaml.write_text(
                text.replace("policy:\n", dependency + "policy:\n"), encoding="utf-8"
            )

            result = run(str(VALIDATE), str(package), "--json")

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_validator_rejects_invalid_mcp_dependency_semantics(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )
            openai_yaml = package / "agents" / "openai.yaml"
            text = openai_yaml.read_text(encoding="utf-8")
            dependency = "dependencies:\n  tools:\n    - type: false\n"
            openai_yaml.write_text(
                text.replace("policy:\n", dependency + "policy:\n"), encoding="utf-8"
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("openai.dependencies", codes)

    def test_validator_rejects_duplicate_dependency_tools_key(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )
            openai_yaml = package / "agents" / "openai.yaml"
            text = openai_yaml.read_text(encoding="utf-8")
            dependency = (
                "dependencies:\n"
                "  tools:\n"
                '    - type: "mcp"\n'
                '      value: "github"\n'
                "  tools:\n"
            )
            openai_yaml.write_text(
                text.replace("policy:\n", dependency + "policy:\n"), encoding="utf-8"
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("openai.duplicate", codes)

    def test_validator_rejects_body_with_only_empty_fence_and_comment(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(run(*init_args(parent)).returncode, 0)
            package = parent / "sample-skill"
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8")
                + "\n```text\n```\n<!-- 尚无行为 -->\n---\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("body.empty", codes)

    def test_validator_accepts_parentheses_in_markdown_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(
                run(*init_args(parent), "--resources", "references").returncode, 0
            )
            package = parent / "sample-skill"
            (package / "references" / "a(b).md").write_text(
                "# 参考\n", encoding="utf-8"
            )
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8")
                + "\n需要规则时读取[括号参考](references/a(b).md)。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_validator_rejects_absolute_and_broken_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(
                run(*init_args(parent), "--resources", "references").returncode, 0
            )
            package = parent / "sample-skill"
            target = package / "references" / "target.md"
            target.write_text("# 目标\n", encoding="utf-8")
            (package / "references" / "absolute.md").symlink_to(target)
            (package / "references" / "broken.md").symlink_to("missing.md")
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            codes = {item["code"] for item in json.loads(result.stdout)["findings"]}

            self.assertIn("symlink.absolute", codes)
            self.assertIn("symlink.broken", codes)

    def test_validator_reports_symlink_loop_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(
                run(*init_args(parent), "--resources", "references").returncode, 0
            )
            package = parent / "sample-skill"
            (package / "references" / "loop.md").symlink_to("loop.md")
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\n执行一个可观察步骤。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            payload = json.loads(result.stdout)
            codes = {item["code"] for item in payload["findings"]}

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("symlink.invalid", codes)

    def test_validator_reports_markdown_link_to_symlink_loop(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            self.assertEqual(
                run(*init_args(parent), "--resources", "references").returncode, 0
            )
            package = parent / "sample-skill"
            (package / "references" / "loop.md").symlink_to("loop.md")
            skill_md = package / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8")
                + "\n需要规则时读取[循环参考](references/loop.md)。\n",
                encoding="utf-8",
            )

            result = run(str(VALIDATE), str(package), "--json")
            payload = json.loads(result.stdout)
            codes = {item["code"] for item in payload["findings"]}

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("link.invalid", codes)
            self.assertIn("symlink.invalid", codes)


if __name__ == "__main__":
    unittest.main()
