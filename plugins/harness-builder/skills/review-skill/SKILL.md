---
name: review-skill
description: Load when the user asks to review an existing Skill or apply improvements to a Skill Package. Do not load for creating a new Skill, ordinary code review, or general document editing.
---

# Review Skill

Use the Contents in [Skill Review Practices](references/skill-review-practices.md) to select every section relevant to the target. Always assess necessity, Invocation boundaries, Package identity and portability, and evidence threshold. Load the remaining lenses only when the target's behavior or resources make them relevant. Do not return a checklist; report only evidence-backed Findings that affect behavior, routing, safety, portability, or meaningful maintenance cost.

## Workflow

1. Inspect the complete Skill Package and relevant Workspace context, not only `SKILL.md`. If the target does not exist or is not an existing Skill, report that it cannot be reviewed; do not create a replacement.
2. Review read-only by default. Modify files only when the user explicitly asks to edit the Skill, apply fixes, or implement selected changes. Requests for findings, suggestions, or optimization ideas remain read-only.
3. Use the authoritative Validator available in the current environment when it is safe and relevant. During a read-only review, do not execute target-owned scripts or commands; inspect their contracts and record behavioral validation limits.
4. Report only issues supported by a precise file location, observable state, safe validation result, or missing required artifact. Do not turn preferences, generic praise, or hypothetical edge cases into Findings.
5. When modification is authorized, apply the smallest effective change in the authoritative location and preserve unrelated work and attribution. After editing, reapply every relevant review lens to the complete Package, not only to the Findings being fixed. Then run safe relevant validation and report every closed, remaining, or newly discovered issue.

## Deliverable

Put Findings first and order them by severity. Each Finding must include a short title, exact location, failure mechanism, user or ecosystem impact, and smallest effective fix. If no actionable issue exists, say so and disclose what was not behaviorally validated.

After an authorized modification, report changed files, validation evidence, closed and remaining Findings, and important untested behavior.

Do not install, publish, commit, or push the reviewed Skill automatically.
