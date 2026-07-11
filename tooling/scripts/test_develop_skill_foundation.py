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
    def test_develop_skill_embeds_exact_upstream_body(self) -> None:
        text = (DEVELOP / "SKILL.md").read_text(encoding="utf-8")
        match = VENDORED_BODY_RE.search(text)
        self.assertIsNotNone(match, "develop-skill 缺少社区基础边界标记")
        self.assertEqual(match.group(1).rstrip("\n"), skill_body(UPSTREAM / "SKILL.md"))

    def test_develop_glossary_matches_upstream_snapshot(self) -> None:
        expected = (UPSTREAM / "GLOSSARY.md").read_bytes()
        self.assertEqual((DEVELOP / "GLOSSARY.md").read_bytes(), expected)

    def test_develop_skill_keeps_concise_forge_workflow(self) -> None:
        text = (DEVELOP / "SKILL.md").read_text(encoding="utf-8")
        required_contracts = (
            "[Skill Production Practices](references/skill-production-practices.md)",
            "Build the complete Package in the system temporary directory",
            "<current-workspace>/<skill-name>/",
            "Write the generated Skill in English unless the user explicitly requests another language",
            "Do not install, publish, commit, or push it automatically",
        )
        for contract in required_contracts:
            with self.subTest(contract=contract):
                self.assertIn(contract, text)

        forge_body = text.split("# Forge Skill Package Development", maxsplit=1)[1]
        self.assertNotIn("## Step 0", forge_body)
        self.assertNotIn("scripts/init_skill.py", forge_body)
        self.assertNotIn("scripts/validate_skill.py", forge_body)

    def test_description_is_a_load_when_routing_trigger(self) -> None:
        text = (DEVELOP / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"^description: (.+)$", text, re.MULTILINE)
        self.assertIsNotNone(match, "develop-skill 缺少 Description")
        self.assertTrue(match.group(1).startswith("Load when "))
        self.assertIn("Do not load for reviewing", match.group(1))
        self.assertLessEqual(len(match.group(1).split()), 50)

    def test_production_reference_is_present_and_attributed(self) -> None:
        reference = DEVELOP / "references" / "skill-production-practices.md"
        text = reference.read_text(encoding="utf-8")
        self.assertIn("Make Description a routing trigger", text)
        self.assertIn("`Load when...`", text)
        self.assertIn("Grow Gotchas from observed failures", text)
        self.assertIn("Write Skills in English by default", text)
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
                    practices, separator, attribution = text.partition("## Source")
                    self.assertTrue(separator, "生产实践 Reference 缺少 Source 段")
                    self.assertNotIn("perplexity", practices.lower())
                    self.assertIn("perplexity", attribution.lower())
                else:
                    self.assertNotIn("perplexity", text.lower())

    def test_runtime_package_is_written_in_english(self) -> None:
        cjk = re.compile(r"[\u3400-\u9fff]")
        for path in DEVELOP.rglob("*"):
            if not path.is_file() or path.suffix not in {".md", ".yaml", ".yml"}:
                continue
            with self.subTest(path=path.relative_to(DEVELOP)):
                self.assertIsNone(cjk.search(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
