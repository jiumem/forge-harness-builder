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

    def test_develop_skill_keeps_codex_and_production_overrides(self) -> None:
        text = (DEVELOP / "SKILL.md").read_text(encoding="utf-8")
        required_contracts = (
            "## Codex compatibility override",
            "## Step 1: Extract a sourced workflow contract",
            "## Step 2: Build the hero set before writing",
            "## Step 3: Design Invocation before the body",
            "## Step 7: Red-team and prune",
            "## Step 8: Deliver evidence, not ceremony",
        )
        for contract in required_contracts:
            with self.subTest(contract=contract):
                self.assertIn(contract, text)


if __name__ == "__main__":
    unittest.main()
