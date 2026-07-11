#!/usr/bin/env python3
"""锁定 review-skill 的路由、权限和评审质量模型。"""

from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REVIEW = ROOT / "plugins" / "harness-builder" / "skills" / "review-skill"
REFERENCE = REVIEW / "references" / "skill-review-practices.md"


class ReviewSkillContractTest(unittest.TestCase):
    def test_description_is_a_concise_load_when_trigger(self) -> None:
        text = (REVIEW / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"^description: (.+)$", text, re.MULTILINE)
        self.assertIsNotNone(match, "review-skill 缺少 Description")
        description = match.group(1)
        self.assertEqual(
            description,
            "Load when the user asks to review an existing Skill or apply improvements "
            "to a Skill Package. Do not load for creating a new Skill, ordinary code "
            "review, or general document editing.",
        )
        self.assertEqual(description.count("Load when "), 1)
        self.assertEqual(description.count("Do not load for "), 1)
        self.assertLessEqual(len(description.split()), 50)

    def test_package_contains_only_justified_runtime_resources(self) -> None:
        self.assertTrue((REVIEW / "SKILL.md").is_file())
        self.assertTrue((REVIEW / "agents" / "openai.yaml").is_file())
        self.assertTrue(REFERENCE.is_file())
        self.assertFalse((REVIEW / "scripts").exists())
        self.assertFalse((REVIEW / "assets").exists())

    def test_workflow_preserves_read_only_and_explicit_edit_boundaries(self) -> None:
        text = (REVIEW / "SKILL.md").read_text(encoding="utf-8")
        required_contracts = (
            "Review read-only by default",
            "Requests for findings, suggestions, or optimization ideas remain read-only",
            "do not execute target-owned scripts or commands",
            "apply the smallest effective change",
            "reapply every relevant review lens to the complete Package",
            "closed, remaining, or newly discovered issue",
            "Do not install, publish, commit, or push",
        )
        for contract in required_contracts:
            with self.subTest(contract=contract):
                self.assertIn(contract, text)

    def test_workflow_selects_reference_sections_progressively(self) -> None:
        text = (REVIEW / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Use the Contents", text)
        self.assertIn("Always assess necessity", text)
        self.assertIn("Load the remaining lenses only when", text)
        self.assertNotIn("Read [Skill Review Practices]", text)

    def test_reference_covers_the_full_skill_quality_model(self) -> None:
        text = REFERENCE.read_text(encoding="utf-8")
        required_sections = (
            "## Contents",
            "## Necessity and context tax",
            "## Predictability and completion",
            "## Invocation and ecosystem boundaries",
            "## Information hierarchy and Package resources",
            "## Instruction signal and domain judgment",
            "## Leading words, splitting, and pruning",
            "## Gotchas and maintenance",
            "## Language conventions",
            "## Runtime and validation evidence",
            "## Finding severity and threshold",
        )
        required_concepts = (
            "Premature Completion",
            "Load when...",
            "Model-invoked",
            "User-invoked",
            "Leading Word",
            "Duplication",
            "Sediment",
            "Sprawl",
            "No-op",
            "Negation",
            "Cross-model stability",
            "Verify machine identity exactly",
            "Package directory basename must equal the `SKILL.md` Frontmatter name",
            "Verify interface metadata semantically",
            "`display_name` may use a natural human-facing label",
            "report the ambiguity instead of guessing",
        )
        for value in (*required_sections, *required_concepts):
            with self.subTest(value=value):
                self.assertIn(value, text)

    def test_runtime_package_is_english_and_vendor_neutral(self) -> None:
        cjk = re.compile(r"[\u3400-\u9fff]")
        for path in REVIEW.rglob("*"):
            if not path.is_file() or path.suffix not in {".md", ".yaml", ".yml"}:
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.relative_to(REVIEW)):
                self.assertIsNone(cjk.search(text))
                self.assertNotIn("codex", text.lower())
                if path == REFERENCE:
                    practices, separator, attribution = text.partition("## Sources")
                    self.assertTrue(separator, "评审 Reference 缺少 Sources 段")
                    self.assertNotIn("perplexity", practices.lower())
                    self.assertIn("perplexity", attribution.lower())
                else:
                    self.assertNotIn("perplexity", text.lower())

    def test_interface_metadata_matches_invocation_contract(self) -> None:
        text = (REVIEW / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "Review Skill"', text)
        self.assertIn("$review-skill", text)
        self.assertIn("allow_implicit_invocation: true", text)


if __name__ == "__main__":
    unittest.main()
