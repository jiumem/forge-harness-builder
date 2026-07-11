# Skill Review Practices

Review a Skill as a context system for an Agent, not as ordinary prose or conventional application code. Use the quality model below as a set of lenses. Report a Finding only when evidence shows a behavioral, routing, safety, portability, or meaningful maintenance consequence.

## Contents

- [Necessity and context tax](#necessity-and-context-tax)
- [Predictability and completion](#predictability-and-completion)
- [Invocation and ecosystem boundaries](#invocation-and-ecosystem-boundaries)
- [Information hierarchy and Package resources](#information-hierarchy-and-package-resources)
- [Instruction signal and domain judgment](#instruction-signal-and-domain-judgment)
- [Leading words, splitting, and pruning](#leading-words-splitting-and-pruning)
- [Gotchas and maintenance](#gotchas-and-maintenance)
- [Language conventions](#language-conventions)
- [Runtime and validation evidence](#runtime-and-validation-evidence)
- [Finding severity and threshold](#finding-severity-and-threshold)
- [Sources](#sources)

## Necessity and context tax

First ask whether the Skill earns its existence:

- Would the default Agent already perform the task reliably without this context?
- Would one sentence in the request, a global instruction, ordinary documentation, or a deterministic tool solve the problem more directly?
- Is the knowledge durable enough to maintain, or will it drift faster than the Skill can be updated?
- Does the Skill provide domain knowledge, expert judgment, organization-specific process, or consistency that the model otherwise lacks?

Apply the same tax sentence by sentence. If removing a sentence would not change Agent behavior, it is a No-op. If most of the Package is default knowledge or repeated global context, the whole Skill may be unnecessary.

## Predictability and completion

Predictability means guiding the Agent through a stable process, not forcing identical wording on every run. Check whether the Skill makes important choices, boundaries, and results observable while leaving legitimate output variation intact.

For workflow instructions, inspect whether major phases have completion conditions the Agent can actually observe. A vague condition invites early exit. An excessively prescriptive output snapshot mistakes determinism of prose for predictability of process.

Watch for Premature Completion: later visible steps may pull attention away from unfinished work. Recommend a sequence split only when a real step cannot be protected by a sharper completion condition and there is evidence that later steps cause rushing.

## Invocation and ecosystem boundaries

Determine whether the Skill is Model-invoked or User-invoked, then check that metadata expresses one coherent contract.

For a Model-invoked Skill:

- Description should act as a routing trigger and normally begin with `Load when...`.
- It should use intent language found in real requests rather than summarize the workflow or advertise value.
- Distinct trigger branches should be represented without synonym duplication.
- Similar but out-of-scope requests should remain outside the boundary.
- The permanent context cost should be justified by autonomous discovery or cross-Skill reach.

For a User-invoked Skill, check whether the human-facing name, Description, interface metadata, and default prompt make deliberate selection clear. Do not require an automatic-routing Description when implicit invocation is disabled.

Compare Description, invocation policy, interface metadata, and body for contradictions. Treat Description edits as ecosystem changes: they may cause missed loads, off-target loads, or competition with neighboring Skills even when no other file changed.

## Information hierarchy and Package resources

Review the Package as a directory whose files have different loading costs:

- Verify machine identity exactly: the Package directory basename must equal the `SKILL.md` Frontmatter name, and every `$skill-name` reference must use that same name.
- Verify interface metadata semantically: `display_name` may use a natural human-facing label and need not equal the Package directory basename. `short_description` and `default_prompt` must describe the same capability, while `default_prompt` must reference the exact `$skill-name`. If the canonical machine name cannot be determined from the user request, Package history, or authoritative references, report the ambiguity instead of guessing.

- Keep instructions and reference required by every run in `SKILL.md`.
- Put heavy or conditional knowledge in `references/` behind a clear context pointer that says when to read it.
- Put deterministic logic the Agent would otherwise reconstruct in `scripts/`.
- Put templates, schemas, and static output material in `assets/`.

Every resource needs a runtime consumer and loading condition. Flag empty directories, placeholders, orphan files, broken pointers, duplicated truth, private development paths, or undeclared external dependencies.

One reference level is usually easiest to navigate. Deeper topical hierarchies can help large domains, but only when curated navigation or search reduces the choice space. Unstructured depth trades context cost for retrieval failure.

Check portability by considering the Package after it is moved as a whole. Required behavior must not depend on sibling Skills, hidden Workspace state, or repository-relative files that are not part of the Package.

## Instruction signal and domain judgment

The body should contain what the model is missing: decisions, domain taste, permissions, boundaries, failure-sensitive knowledge, and observable outcomes.

Flag human-oriented walkthroughs that spell out familiar commands without adding judgment. Prefer intent-level direction that lets the Agent adapt when the environment differs. A long command transcript is justified only when the exact sequence is fragile and authoritative.

Look for the expert choices that make the Skill valuable: what to select, reject, compare, preserve, or escalate. A polished structure without this domain signal may still be an empty Skill.

Prohibitions can make the unwanted behavior more salient. Prefer a positive target and safe alternative. Keep a hard prohibition only when it protects a real boundary, and pair it with what the Agent should do instead.

## Leading words, splitting, and pruning

A Leading Word is useful when a compact, pretrained concept consistently anchors behavior or routing. Look for verbose repeated explanations that could collapse into one stable term. Do not invent terminology merely to make the Skill sound designed.

Split only for a real reason:

- By Invocation when a distinct capability needs independent discovery or cross-Skill reach.
- By sequence when hiding later work is necessary to protect an earlier step from Premature Completion.
- By conditional context when a branch should not pay for unrelated heavy material.

Apply the complete pruning model:

- **Duplication:** the same meaning has multiple authoritative locations.
- **Sediment:** obsolete rules remain after behavior or platform changes.
- **Sprawl:** content is too large even when individually relevant and unique.
- **No-op:** a sentence does not change default Agent behavior.
- **Negation:** the text foregrounds an unwanted behavior without a positive target.

Pruning advice must identify the repeated, stale, excessive, inert, or counterproductive content and explain the effect of removing or relocating it.

## Gotchas and maintenance

Gotchas should grow from observed failures, missed loads, off-target loads, or high-cost edge cases. Flag speculative lists that were added to appear comprehensive but have no evidence or plausible consequence.

When a known failure exists, check that the smallest durable lesson lives in the right place. Repeatedly lengthening general instructions is often worse than adding one precise Gotcha.

Maintenance should follow the kind of change:

- A new execution failure may justify a Gotcha or focused instruction.
- An off-target load should tighten Description and add a neighboring negative case.
- A missed load should improve intent language and add a positive routing case.
- A changed system prompt or platform contract should trigger checks for duplication, contradiction, and stale runtime assumptions.

## Language conventions

Skills should use English by default because model-facing instructions, tools, and pretrained terminology transfer most broadly in English. Another language is appropriate when the user explicitly requested it or domain correctness requires the Skill itself to operate in that language.

Do not flag a justified language choice. Flag accidental mixed-language metadata, References, or instructions that create inconsistent terminology or routing. The Skill's instruction language does not need to match the language of its outputs.

## Runtime and validation evidence

Do not treat implementation details from one Agent runtime as universal requirements. Review against the contracts exposed by the current environment and distinguish portability problems from platform-specific choices.

Keep evidence levels separate:

- Static validation proves syntax, basic metadata, and structure only.
- A contract walkthrough checks internal consistency but not actual Agent behavior.
- Routing cases probe positive loads, neighboring false positives, and forbidden loads.
- Real Agent execution reveals end-to-end behavior and resource use.
- Cross-model stability requires independent repeated Evals.

During read-only review, do not execute target-owned code merely to gain confidence. Inspect its interface, tests, and declared effects; use safe environment-owned validators when available. If the user authorizes modification and execution is safe, run the smallest relevant validation needed to verify the change.

Never convert missing behavioral evidence into a claim that behavior is correct. State the untested boundary instead.

## Finding severity and threshold

Use severity to express impact, not confidence or writing preference:

- `P0`: data loss, security failure, or the entire Skill is unusable.
- `P1`: the core path, Invocation boundary, or primary completion condition fails.
- `P2`: an important edge case, uncertainty, portability problem, or maintenance risk has a concrete effect.
- `P3`: a local improvement has clear value but does not block normal use.

Each Finding must include:

1. A short severity-tagged title.
2. The exact file and smallest useful line range.
3. The reproducible mechanism or observable evidence.
4. The impact on users, Agent behavior, or neighboring Skills.
5. The smallest effective fix.

Do not report preference-only wording edits, generic praise, or hypothetical failures without a plausible mechanism. If no actionable issue exists, say so and name the behavioral evidence that was unavailable.

## Sources

- Matt Pocock: [`writing-great-skills`](https://github.com/mattpocock/skills/tree/391a2701dd948f94f56a39f7533f8eea9a859c87/skills/productivity/writing-great-skills).
- Perplexity Research: [“Designing, Refining, and Maintaining Agent Skills at Perplexity”](https://research.perplexity.ai/articles/designing-refining-and-maintaining-agent-skills-at-perplexity), published May 1, 2026.

This reference is an evaluative projection of those design and production principles. It does not copy their workflows or treat source-runtime implementation details as universal standards.
