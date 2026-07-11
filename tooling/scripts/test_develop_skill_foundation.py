#!/usr/bin/env python3
"""防止 develop-skill 内嵌的社区设计基础发生静默漂移。"""

from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = (
    ROOT
    / "third_party"
    / "mattpocock-skills"
    / "skills"
    / "productivity"
    / "writing-great-skills"
)
BASELINE = ROOT / "plugins" / "harness-builder" / "skills" / "writing-great-skills"
DEVELOP = ROOT / "plugins" / "harness-builder" / "skills" / "develop-skill"

VENDORED_BODY_RE = re.compile(
    r"<!-- BEGIN VENDORED WRITING-GREAT-SKILLS BODY -->\n"
    r"(.*?)\n"
    r"<!-- END VENDORED WRITING-GREAT-SKILLS BODY -->",
    re.DOTALL,
)


def skill_body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\n.*?\n---\n\n(.*)\Z", text, re.DOTALL)
    if not match:
        raise AssertionError(f"无法提取 Skill 正文：{path}")
    return match.group(1).rstrip("\n")


class DevelopSkillFoundationTest(unittest.TestCase):
    def test_runtime_baseline_body_matches_upstream_snapshot(self) -> None:
        self.assertEqual(
            skill_body(BASELINE / "SKILL.md"),
            skill_body(UPSTREAM / "SKILL.md"),
        )

    def test_develop_skill_embeds_exact_upstream_body(self) -> None:
        text = (DEVELOP / "SKILL.md").read_text(encoding="utf-8")
        match = VENDORED_BODY_RE.search(text)
        self.assertIsNotNone(match, "develop-skill 缺少社区基础边界标记")
        self.assertEqual(match.group(1).rstrip("\n"), skill_body(UPSTREAM / "SKILL.md"))

    def test_all_glossary_copies_match_upstream_snapshot(self) -> None:
        expected = (UPSTREAM / "GLOSSARY.md").read_bytes()
        self.assertEqual((BASELINE / "GLOSSARY.md").read_bytes(), expected)
        self.assertEqual((DEVELOP / "GLOSSARY.md").read_bytes(), expected)

    def test_develop_skill_keeps_concise_forge_workflow(self) -> None:
        text = (DEVELOP / "SKILL.md").read_text(encoding="utf-8")
        required_contracts = (
            "[Skill 生产实践](references/skill-production-practices.md)",
            "在系统临时目录中完成整个 Package",
            "<current-workspace>/<skill-name>/",
            "使用当前环境提供的权威 Skill Validator",
            "不要自动安装、发布、提交或推送",
        )
        for contract in required_contracts:
            with self.subTest(contract=contract):
                self.assertIn(contract, text)

        forge_body = text.split("# Forge Skill Package Development", maxsplit=1)[1]
        self.assertNotIn("## Step 0", forge_body)
        self.assertNotIn("scripts/init_skill.py", forge_body)
        self.assertNotIn("scripts/validate_skill.py", forge_body)

    def test_production_reference_is_present_and_attributed(self) -> None:
        reference = DEVELOP / "references" / "skill-production-practices.md"
        text = reference.read_text(encoding="utf-8")
        self.assertIn("Description 是路由触发器", text)
        self.assertIn("`Load when...`", text)
        self.assertIn("Gotchas 应从真实失败中生长", text)
        self.assertIn(
            "https://research.perplexity.ai/articles/"
            "designing-refining-and-maintaining-agent-skills-at-perplexity",
            text,
        )

    def test_runtime_package_is_vendor_neutral_outside_attribution(self) -> None:
        reference = DEVELOP / "references" / "skill-production-practices.md"
        for path in DEVELOP.rglob("*"):
            if not path.is_file() or path.suffix not in {".md", ".yaml", ".yml"}:
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.relative_to(DEVELOP)):
                self.assertNotIn("codex", text.lower())
                if path == reference:
                    practices, separator, attribution = text.partition("## 来源")
                    self.assertTrue(separator, "生产实践 Reference 缺少来源段")
                    self.assertNotIn("perplexity", practices.lower())
                    self.assertIn("perplexity", attribution.lower())
                else:
                    self.assertNotIn("perplexity", text.lower())


if __name__ == "__main__":
    unittest.main()
