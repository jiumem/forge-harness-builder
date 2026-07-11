# Skill Production Practices

This reference distills experience from designing, refining, and maintaining Agent Skills in production. It complements the design language in `writing-great-skills`. Use it as judgment criteria, not as a mandatory step-by-step process.

## Decide whether the work deserves a Skill

Use a Skill to provide durable context that the default Agent lacks and the task needs repeatedly, such as:

- Domain knowledge or organization-specific workflows absent from training data.
- Judgment that the Agent otherwise gets wrong, applies inconsistently, or must repeat predictably.
- Expert taste, selection criteria, and organizational constraints.
- Recurring daily, periodic, or business processes worth reusing.

Do not package commands the model already knows, restatements of the system prompt, rules relevant to most requests, or interface details that change faster than the Skill can be maintained. Every sentence consumes context. If removing it would not change Agent behavior, it does not earn its place.

## Treat a Skill as a directory and context system

`SKILL.md` is the hub, not necessarily the whole Skill:

- `scripts/`: deterministic code the Agent would otherwise reconstruct repeatedly.
- `references/`: heavy documentation or domain material needed only under specific conditions.
- `assets/`: templates, schemas, and static materials the Agent copies, fills, or transforms.

Large domains may use multiple topical levels: first narrow to a small area, then select specific material. Every added level needs deliberate navigation, quick references, or search support. Uncurated depth merely trades context cost for retrieval cost.

## Make Description a routing trigger

A Description should answer when the Skill must load, not explain what the Skill does. Prefer intent language drawn from real requests, and check whether:

- Target requests load the Skill reliably.
- Similar but out-of-scope requests remain outside its boundary.
- The new Skill competes with or accidentally triggers alongside existing Skills.
- Every word earns its permanent cost in the Skill index.

For a Model-invoked Skill, prefer starting with `Load when...`. A localized equivalent is acceptable when the Skill must use another language. Treat this as a routing template, not a platform Schema requirement. A User-invoked Skill may use a short, human-facing Description.

Start with a small set of real positive requests, neighboring negatives, and known failures. Use roughly 50 English words as a pressure to compress the Description, not as a platform format limit.

Small Description edits can change routing across the Skill ecosystem. Recheck target and neighboring requests instead of treating the edit as ordinary copywriting.

## Write only what the model is missing

Write intent, judgment, and outcomes for an Agent. Do not expand every familiar command as if the Skill were a human operations manual. High-value content usually explains:

- What a domain expert selects, rejects, preserves, or escalates.
- Which boundaries, exceptions, and failure modes change the decision.
- What success, permissions, and side effects must satisfy.
- How to choose among multiple reasonable approaches.

Grow Gotchas from observed failures. When an Agent fails, loads off target, misses a trigger, or encounters changed system context, add the smallest concrete lesson. Do not invent a large set of hypothetical special cases in advance.

Move conditional or heavy material into References that load only when needed. Keep only rules required by every execution path in `SKILL.md`.

## Prefer English unless the user chooses otherwise

Write Skills in English by default. English model-facing instructions are easier to reuse across environments and usually align with the widest range of pretrained terminology, tools, and examples. Use another language when the user explicitly requests it or when domain correctness requires the Skill itself to operate in that language.

This default applies to `SKILL.md`, References, bundled script documentation, and interface metadata. It does not constrain the language of outputs produced by the generated Skill unless its workflow requires one.

## Improve through real use, not author confidence

When conditions allow, observe the Agent without the Skill, then check the Skill against real target requests, neighboring negatives, and known failures. Keep the evidence types distinct:

- Static validation proves format and structure only.
- Routing cases probe loading and neighboring false positives.
- Real Agent execution reveals end-to-end behavior.
- Cross-model stability requires independent, repeated Evals and cannot be inferred from one successful run.

The current workflow does not require a general Agent Eval before delivery, but it must report what actually ran and what remains untested.

Maintain Gotchas from new failures. Recheck routing boundaries whenever the Description changes. When system prompts or platform contracts change, also check for duplication and competition.

## Respect runtime boundaries

Agent systems may support mechanisms such as `depends:`, Frontmatter stripping, sandbox copying, or `config.json`. Details from one runtime do not automatically become contracts in another.

Follow the metadata and validation capabilities exposed by the current environment:

- Use `name` and `description` as the core `SKILL.md` Frontmatter.
- Put product interface and invocation policy in `agents/openai.yaml`.
- Use the environment's authoritative Validator instead of maintaining another platform Schema inside the Skill.
- Run bundled Package scripts; syntax checks do not replace behavioral verification.

## Source

- Perplexity Research: [“Designing, Refining, and Maintaining Agent Skills at Perplexity”](https://research.perplexity.ai/articles/designing-refining-and-maintaining-agent-skills-at-perplexity), published May 1, 2026.

This document is an English synthesis. It does not reproduce the source article or treat source-runtime implementation details as standards for the current environment.
