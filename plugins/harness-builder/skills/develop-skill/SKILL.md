---
name: develop-skill
description: 将已经明确的真实工作方法从零开发为自包含、可移动的 Codex Skill 文件 Package。仅在用户明确要求新建或开发一个不存在的 Skill，或把工作流沉淀为 Skill 目录时使用；已有 Skill 的评审、修订和优化不属于此 Skill。
---

<!-- BEGIN VENDORED WRITING-GREAT-SKILLS BODY -->
A skill exists to wrangle determinism out of a stochastic system. **Predictability** — the agent taking the same _process_ every run, not producing the same output — is the root virtue; every lever below serves it.

**Bold terms** are defined in [`GLOSSARY.md`](GLOSSARY.md); look them up there for the full meaning.

## Invocation

Two choices, trading different costs:

- A **model-invoked** skill keeps a **description**, so the agent can fire it autonomously _and_ other skills can reach it (you can still type its name too). It contributes to **context load** — the description sits in the window every turn. Mechanics: omit `disable-model-invocation`, and write a model-facing description with rich trigger phrasing ("Use when the user wants…, mentions…").
- A **user-invoked** skill strips the description from the agent's reach: only you, typing its name, can invoke it — and no other skill can. Zero context load, but it spends **cognitive load**: _you_ are the index that must remember it exists. Mechanics: set `disable-model-invocation: true`; the `description` becomes human-facing — a one-line summary, trigger lists stripped.

Pick model-invocation only when the agent must reach the skill on its own, or another skill must. If it only ever fires by hand, make it user-invoked and pay no context load.

When user-invoked skills multiply past what you can remember, that piled-up cognitive load is cured by a **router skill**: one user-invoked skill that names the others and when to reach for each.

## Writing the description

A model-invoked **description** does two jobs — state what the skill is, and list the **branches** that should trigger it. Every word increases **context load**, so a description earns even harder pruning than the body:

- **Front-load the skill's leading word** — the description is where it does its invocation work.
- **One trigger per branch.** Synonyms that rename a single branch are **duplication** — "build features using TDD … asks for test-first development" is one branch written twice. Collapse them; keep only genuinely distinct branches.
- **Cut identity that's already in the body.** Keep the description to triggers, plus any "when another skill needs…" reach clause.

## Information hierarchy

A skill is built from two content types — **steps** and **reference** — that mix freely: a skill can be all steps, all reference, or both. The core decision is which to use and where each sits on the **information hierarchy**, a ladder ranked by how immediately the agent needs the material:

1. **In-skill step** — an ordered action in `SKILL.md`, the primary tier: what the agent does, in order. Each step ends on a **completion criterion**, the condition that tells the agent the work is done. Make it _checkable_ (can the agent tell done from not-done?) and, where it matters, _exhaustive_ ("every modified model accounted for", not "produce a change list") — a vague criterion invites **premature completion**.
2. **In-skill reference** — a definition, rule, or fact in `SKILL.md`, consulted on demand. Often a legitimately flat peer-set (every rule of a review on one rung) — a fine arrangement, not a smell. _This skill is all reference._
3. **External reference** — reference pushed out of `SKILL.md` into a separate file, reached by a **context pointer**, loaded only when the pointer fires. (Spans _disclosed_ reference — a sibling file like `GLOSSARY.md`, still part of the skill — through fully **external reference** that lives outside the skill system and any skill can point at.)

A demanding completion criterion drives thorough **legwork** — the digging the agent does within the work — whether the skill has steps or not, since "every rule applied" binds flat reference just as "every step done" binds a sequence.

Push too little down and the top bloats; push too much and you hide material the agent actually needs. That tension is the whole decision.

**Progressive disclosure** is the move down the ladder — out of `SKILL.md` into a linked file — so the top stays legible. Mechanics: a linked `.md` file in the skill folder, named for what it holds (this skill discloses its full definitions to `GLOSSARY.md`). Some skills are used in more than one way, and each distinct way is a **branch** — different runs taking different paths through the skill. Branching is the cleanest disclosure test: inline what every branch needs, and push behind a pointer what only some branches reach. A **context pointer**'s _wording_, not its target, decides when and how reliably the agent reaches the material.

Where the ladder decides _how far down_ a piece sits, **co-location** decides _what sits beside it_ once there: keep a concept's definition, rules, and caveats under one heading rather than scattered, so reading one part brings its neighbours with it.

## When to split

**Granularity** is how finely you divide skills, and each cut spends one of the two loads, so split only when the cut earns it. Two cuts:

- **By invocation** — split off a **model-invoked** skill when you have a distinct **leading word** that should trigger it on its own, or another skill must reach it. You pay **context load** for the new always-loaded **description**, so that independent reach has to be worth it.
- **By sequence** — split a run of **steps** when the steps still ahead (a step's **post-completion steps**) tempt the agent to rush the one in front of it (**premature completion**). Keeping them out of view encourages the agent to do more **legwork** on the current task.

## Pruning

Keep each meaning in a **single source of truth**: one authoritative place, so changing the behaviour is a one-place edit.

Check every line for **relevance**: does it still bear on what the skill does?

Then hunt **no-ops** sentence by sentence, not just line by line: run the no-op test on each sentence in isolation, and when one fails, delete the whole sentence rather than trim words from it. Be aggressive — most prose that fails should go, not be rewritten.

## Leading words

A **leading word** is a compact concept already living in the model's pretraining that the agent thinks with while running the skill (e.g. _lesson_, _fog of war_, _tracer bullets_). Repeated throughout the text (though not necessarily - a strong leading word might only be needed once), it accumulates a distributed definition and anchors a whole region of behaviour in the fewest tokens, by recruiting priors the model already holds.

It serves predictability twice. In the body it anchors _execution_: the agent reaches for the same behaviour every time the word appears. In the description it anchors _invocation_: when the same word lives in your prompts, docs, and code, the agent links that shared language to the skill and fires it more reliably.

Hunt for opportunities to refactor skills to use leading words. A triad spelled out at three sites (**duplication**), a description spending a sentence to gesture at one idea — each is a passage begging to **collapse** into a single token. Examples include:

- "fast, deterministic, low-overhead" -> _tight_ — one quality restated across a phase — into a single pretrained word (a _tight_ loop).
- "a loop you believe in" -> _red_ — converts a fuzzy gate into a binary observable state (the loop goes _red_ on the bug, or it doesn't).

You win twice over: fewer tokens, _and_ a sharper hook for the agent to hang its thinking on. Assume every skill is carrying restatements that leading words retire — go find them.

## Failure modes

Use these to diagnose issues the user may be having with the skill.

- **Premature completion** — ending a step before it's genuinely done, attention slipping to _being done_. Defence, in order: sharpen the completion criterion first (cheap, local); only if it is irreducibly fuzzy _and_ you observe the rush, hide the post-completion steps by splitting (the sequence cut).
- **Duplication** — the same meaning in more than one place. Costs maintenance and tokens, and inflates a meaning's prominence on the ladder past its real rank.
- **Sediment** — stale layers that settle because adding feels safe and removing feels risky. The default fate of any skill without a pruning discipline.
- **Sprawl** — a skill simply too long, even when every line is live and unique. Hurts readability and maintainability and wastes tokens. The cure is the ladder: disclose **reference** behind pointers, and split by **branch** or sequence so each path carries only what it needs.
- **No-op** — a line the model already obeys by default, so you pay load to say nothing. The test: does it change behaviour versus the default? A weak leading word (_be thorough_ when the agent is already thorough-ish) is a no-op; the fix is a stronger word (_relentless_), not a different technique.
- **Negation** — steering by prohibition backfires: _don't think of an elephant_ names the elephant and makes it more available, not less. Prompt the **positive** — state the target behaviour so the banned one is never spoken; keep a prohibition only as a hard guardrail you can't phrase positively, and even then pair it with what to do instead.
<!-- END VENDORED WRITING-GREAT-SKILLS BODY -->

# Forge Skill Package Development

The foundation above is mandatory design context. Apply it while executing the production workflow below; do not merely repeat its vocabulary in the final response.

## Codex compatibility override

Preserve the upstream Invocation reasoning, but use Codex package mechanics for every generated Skill:

- Keep `SKILL.md` Frontmatter to `name` and `description`; never emit `disable-model-invocation` or `argument-hint` into a Codex Skill.
- Express User-invoked behavior with `agents/openai.yaml` and `policy.allow_implicit_invocation: false`.
- Express Model-invoked behavior with `policy.allow_implicit_invocation: true` or the Codex default.
- Treat the Claude-specific mechanics in the vendored foundation and Glossary as preserved upstream provenance; this override is authoritative for generated Codex files.

## Product contract

Deliver a self-contained, movable Skill file Package. The successful artifact is a directory, not a proposal, plugin manifest, Marketplace entry, installation, release, or claim of cross-model reliability.

```text
<skill-name>/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── scripts/       # only when deterministic code is justified
├── references/    # only when a conditional branch needs heavy context
└── assets/        # only when output reuses templates or static material
```

Use only these terminal states:

- `not-needed`: the default agent or one local prompt can already perform the process; create nothing.
- `blocked`: a missing decision would materially change the contract, or the target cannot be written safely.
- `draft`: files exist, but a named contract or validation gap remains.
- `skill-package-ready`: the Package is self-contained, statically valid, pruned, and accompanied by honest validation evidence.

If a complete target Skill existed before this invocation, stop the creation path and direct the user to `review-skill`. Resume only when the user explicitly identifies it as an unfinished draft. Never silently overwrite an existing directory.

## Step 0: Prove the Skill is needed

Start with the behavior gap, not a Skill name. Establish all of:

1. The current behavior that is wrong, missing, inconsistent, or too dependent on private taste or knowledge.
2. Why one sentence in the user's prompt, `AGENTS.md`, ordinary documentation, or a deterministic tool is insufficient.
3. At least one observed or credible failure that the Skill must prevent.

When a fresh agent or subagent can be run safely, execute representative requests without the proposed Skill and preserve the raw result as the baseline. When no clean baseline execution surface exists, perform a default-behavior analysis and label it `baseline-not-run`; do not pretend analysis is an Eval.

Return `not-needed` when the Skill only restates commands, global rules, generic best practices, or knowledge the model already applies reliably.

Completion criterion: a concrete default-behavior delta exists and the chosen Codex surface is justified.

## Step 1: Extract a sourced workflow contract

Inspect the evidence the user placed in scope before designing the Skill body: supplied documents, repository behavior, existing procedures, output examples, failure reports, and safe read-only executions. Model the real method as a contract containing:

- Entry triggers, required inputs, actors, and authority boundaries.
- States, state transitions, branch decisions, and the facts that choose each Branch.
- Outputs, side effects, persistence, and the observable acceptance result.
- Empty, error, permission, cancellation, retry, and recovery behavior that the workflow can actually enter.
- Domain judgment that an ordinary agent would not know: what experts select, reject, compare, preserve, or escalate.

Tag every high-impact rule as `user-stated`, `source-evidenced`, or `run-observed`, with a concise pointer to its source. Mark low-impact deductions as `inferred` and disclose them in the handoff. Never turn a guess into a domain rule. If a missing fact could change permissions, destructive effects, a core Branch, or the acceptance result, return `blocked` and name the missing decision.

Keep this evidence map as development material unless the target Skill needs a source at runtime. The delivered Package must contain the operational rule, not a dependency on inaccessible development notes.

Completion criterion: the core path and material edge states form a source-backed contract, and no high-impact behavior depends on Agent invention.

## Step 2: Build the hero set before writing

Create a compact design set from real user language:

- Two to five **hero queries** that represent the highest-value target behavior.
- At least two **neighbor negatives** that are lexically similar but belong outside the Skill.
- Known failure samples, when they exist.
- Forbidden loads, writes, tools, or side effects that define a hard boundary.
- The observable result and failure state for each positive case.

Do not store this set inside the delivered Package unless the target Skill needs it at runtime. Keep it as development evidence and include a concise case summary in the handoff.

Completion criterion: the set distinguishes the target domain from its nearest neighbors and exposes the original behavior gap.

## Step 3: Design Invocation before the body

Choose Model-invoked only when autonomous discovery or cross-Skill reach is worth permanent Context Load. Otherwise choose User-invoked and explicitly set `policy.allow_implicit_invocation: false`.

For a Model-invoked Skill:

- Write the Description as a routing trigger: when to load, in language users actually use.
- Front-load the leading word and give one trigger per real Branch.
- Include neighbor boundaries where omission would cause off-target loading.
- Do not summarize the workflow or advertise value.
- Use the Perplexity heuristic of roughly 50 words or fewer as a pressure to prune, not a Codex hard limit.

For a User-invoked Skill:

- Use a short human-facing Description.
- Make the display name and default Prompt sufficient for deliberate selection.
- Keep `$skill-name` explicit in `agents/openai.yaml`.

Walk every hero and neighbor case against the proposed Description. Revise the smallest words that explain misses or spillover; Description changes are ecosystem changes, not copy edits.

Completion criterion: every target Branch has a reason to load, every neighbor negative has a reason to remain out, and metadata expresses one Invocation contract.

## Step 4: Write only the missing procedural knowledge

Write the body for an agent, not a human onboarding guide:

- State decisions, state transitions, permissions, gotchas, and completion criteria the default model would otherwise miss.
- Prefer intent-level operations over brittle command transcripts. Give deterministic or fragile work to scripts.
- Put domain taste and judgment into operational choices: what to select, reject, preserve, compare, or escalate.
- Convert prohibitions into positive target behavior. Keep a hard ban only when necessary, and pair it with the safe alternative.
- Seed Gotchas only from a known failure or a strongly evidenced high-cost edge. Do not invent a long caution list to look complete.
- Cover relevant loading, empty, error, permission, retry, cancel, recovery, and persistence states; omit states the workflow cannot enter.

Every ordered step ends with a checkable Completion Criterion. If later steps cause rushing, sharpen the criterion before splitting the sequence.

Completion criterion: each sentence changes behavior versus the default, and every core user path reaches a visible result or formal failure state.

## Step 5: Build the hierarchy as a routing system

Start from the minimal Package. Add a file only when its runtime role is proven:

- `SKILL.md`: instructions and reference required by every execution path.
- `scripts/`: deterministic logic the agent would otherwise reconstruct or execute unreliably.
- `references/`: heavy or conditional material reached by a Markdown inline Context Pointer that states when to read it.
- `assets/`: templates, schemas, or static output material that should be copied or filled.

Use one level of references by default. When a domain is too large for one choice, introduce a curated hierarchy that first selects a small subject area, then a specific topic; add navigation or search support so indirection does not become a new failure mode.

The delivered Package must not depend on this `develop-skill`, `writing-great-skills`, a sibling Skill, or repository-relative files. It may declare real external tools in `agents/openai.yaml`.

Completion criterion: every file has a runtime consumer and loading condition; copying the directory preserves all local behavior.

## Step 6: Scaffold and implement

Resolve this Skill's own directory from the loaded `SKILL.md`; never assume the user's current working directory. Use the absolute path to `scripts/init_skill.py` to create the target atomically. Provide the final name, Description, UI strings, default Prompt, Invocation policy, and only the resource directories already justified.

Implement reusable scripts, references, and assets first, then write `SKILL.md` around their actual contracts. Keep Frontmatter to `name` and `description`. Use Markdown inline local links for runtime Context Pointers.

When interrupted after creation, return `draft` with the exact remaining contract gaps. Do not relabel a valid skeleton as a valuable Skill.

Completion criterion: every design-set requirement is implemented in one authoritative place and no extra capability appeared during authoring.

## Step 7: Red-team and prune

Run the absolute path to `scripts/validate_skill.py` against the target Package, then inspect behavior rather than stopping at structure:

1. Replay the hero and neighbor set as a contract walkthrough. If fresh execution is available, run it without leaking expected answers; otherwise label the result `walkthrough-only`.
2. Verify that required References are reached by strong pointers and irrelevant References remain conditional.
3. Apply every failure mode from the foundation above: Premature Completion, Duplication, Sediment, Sprawl, No-op, and Negation.
4. Ask of every sentence: would the agent get this wrong without it? Delete the sentence when the answer is no.
5. Verify user-visible success, empty, blocked, cancellation, retry, and recovery behavior where relevant.
6. Re-run static validation after every structural change.

Do not use the author's own confidence as evidence. Distinguish `static-pass`, `walkthrough-pass`, and an actually executed forward test.

Completion criterion: static validation passes, every hero and neighbor case has evidence or an explicit untested label, and no known defect remains in data safety, permissions, Invocation, the core path, or a primary completion criterion.

## Step 8: Deliver evidence, not ceremony

Return `skill-package-ready` only with:

- The absolute Package path and exact file tree.
- Invocation type and final Description.
- Hero queries, neighbor negatives, and the original failure being addressed.
- The workflow contract's evidence classes, unresolved low-impact inferences, and any unavailable source.
- Static validation commands and results.
- Forward tests actually run, including failures and revisions.
- Untested behavior, external dependencies, and recommended next real-use sample.

The Package is ready for user acceptance or a later install/publish workflow. It is not automatically installed, published, committed, or proven stable across models.
