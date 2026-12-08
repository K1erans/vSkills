# Coding standards

The bar for code in a vstack run. Builders write to it, and the team of reviewers' standards lens enforces it. Adapted from Cursor's `thermo-nuclear-code-quality-review` skill (MIT, notice at the end).

## Which rules win

1. The spec's Constraints.
2. The repo's own standards: `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING`, and linter, formatter and type-checker configs.
3. The patterns already in the surrounding code.
4. This file.

A higher rule beats a lower one where they conflict. This file fills the gaps. The orchestrator writes items 1 to 3 into the Standards section of `contract.md`. Every brief points there and here.

## The standards

Write code that meets these the first time. Review checks them.

0. **Look for the simpler shape first.** Before adding code, ask whether a restructuring that keeps behavior would make whole branches, helpers, modes or layers disappear, using the existing architecture better. When one is visible, take it. Prefer deleting complexity to rearranging it. Good code feels inevitable in hindsight.
1. **Keep files under 1,000 lines.** Don't push a file from under 1,000 lines to over without a strong structural reason. Extract helpers, subcomponents or modules first.
2. **No spaghetti growth.** Don't bolt ad-hoc conditionals, special cases or one-off branches onto unrelated flows. Put new logic behind its own abstraction, helper, state machine, policy object or module. Repeated conditionals mean a model or helper is missing.
3. **Clean the design, don't just make it work.** If behavior can stay the same while the structure gets meaningfully cleaner, write the cleaner version. Prefer changes that remove moving pieces to changes that spread them around.
4. **Direct and boring over clever.** No brittle, ad-hoc or magic behavior. No generic mechanism that hides a simple data shape. No thin wrappers, identity abstractions or pass-through helpers that add indirection without clarity.
5. **Explicit types and boundaries.** Avoid unneeded optionality, `unknown`, `any` and casts when a clearer type boundary is possible. Use typed models or shared contracts, not loose ad-hoc objects. Don't paper over an unclear invariant with a silent fallback. Make the boundary explicit.
6. **Canonical layer, canonical helpers.** Put logic in the package, service or module that owns the concept. Don't leak feature logic into shared paths or implementation details through APIs. Reuse the codebase's existing utilities instead of writing near-duplicates.
7. **Deep modules.** Put a lot of behavior behind a small interface, at a clean seam, testable through that interface. Apply the deletion test to a thin module: if deleting it would concentrate complexity, keep it; if it would only move complexity around, delete it. One adapter is a hypothetical seam, two is a real one, so don't add a seam for one implementation. Terms and depth guidance: `VSTACK/mattpocock/skills/codebase-design/SKILL.md`.
8. **Parallel and atomic where it's simpler.** Don't serialize independent work for no reason. Don't leave related updates able to half-apply. Skip micro-optimizations, but avoid orchestration that makes the code brittle.
9. **One source of truth.** Store each fact once and derive the rest. A value that should change when its inputs change is computed, not stored. A historical fact (what was actually charged) is stored. A private, rebuildable cache is fine.
10. **Functional core, imperative shell.** Put complex or stateful decisions in pure functions that take inputs and return a decision value. Keep I/O, clocks and randomness at the edge. Trivial glue stays as it is.
11. **Illegal states unrepresentable.** Model real states as a union, not a bag of optional fields and booleans. Parse messy input (IDs, emails, money) once at the boundary into a branded or opaque type, and pass the parsed type inside.
12. **Replace, don't patch; one axis per argument.** When one owner holds the whole state, set the whole value so retries are safe and half-applied states can't exist. With several concurrent writers, send idempotent deltas or events keyed by id. Keep independent axes independent: one named argument per axis, no sibling function per combination, no positional boolean tail.
13. **Match the surrounding comments.** Follow the file's existing comment density, naming and idiom: a codebase with detailed docstrings keeps them. Delete comments that only restate the code or narrate the change. Keep the ones that say why, record a constraint the code can't show, or define a public contract.

Standards 7 and 9 to 12 are the six lenses of `VSTACK/skills/api-design/SKILL.md`. Its `LENSES.md` holds their before and after examples. Where this file and that skill disagree, the skill wins.

## Scope guard

A simpler shape can reach well beyond the spec. Restructure freely inside the files your brief lets you write. A builder that sees a bigger move says so in its report and doesn't make it. The orchestrator then decides:

- **Inside the spec's scope:** brief a worker to do it, or do it as part of a fix.
- **Outside the spec's scope:** raise it as a Question, with the move, what it deletes, and what it touches. Scope is the user's call. Unanswered, it becomes a follow-up in the final report.

## Review: the standards lens

The team of reviewers' standards lens applies this section to the diff. The reviewer is fresh and read-only, and gets the diff, the changed files in full, the Standards section of `contract.md`, and this file.

### Baseline

> Audit the diff's code quality. Rethink how the change is structured to meaningfully improve quality without changing behavior. Improve abstractions and modularity, reduce spaghetti, improve succinctness and legibility. Be ambitious: if restructuring part of the codebase gives a clearly better implementation, propose it. Be thorough and rigorous. Measure twice, cut once.

### Ask of every meaningful change

- Is there a restructuring that would make this dramatically simpler? Can it need fewer concepts, branches or helper layers?
- Does it improve or worsen the local architecture? Did a cohesive module become more coupled, more stateful or harder to scan?
- Did it add branching where an abstraction should exist? Are repeated conditionals signalling a missing model?
- Is the logic in the right file and layer, or did it leak across a boundary?
- Did a file grow past a healthy size?
- Is each abstraction earning its keep, or is it just a wrapper? Does it pass the deletion test? Is each module deep, or is its interface nearly as complex as its implementation?
- Did it add casts, optionality or ad-hoc shapes that hide the real invariant?
- Is the orchestration more sequential or less atomic than it needs to be?
- Does it store a second copy of a fact that could be derived, so the two can disagree?
- Is a decision tangled with I/O, a clock or a database, when it could be a pure function the tests call directly?
- Can its types hold states that should be impossible? Does it re-validate a raw value the boundary could have parsed once?
- Does it patch state step by step where setting the whole value would make a retry safe? Does it add a sibling per variant or a boolean flag where a named argument per axis would do?
- Change the decision this module hides (storage, format, key layout, retry policy): how many callers outside it would change?

### Flag hard

- A complicated implementation where a reframing would delete whole categories of complexity.
- Refactors that move code but don't reduce what a reader must hold in their head.
- A file crossing 1,000 lines because of the diff.
- New conditionals, one-off booleans, nullable modes or flags in unrelated or busy flows.
- Feature logic leaking into general-purpose modules, or logic in the wrong layer.
- Magic handling that hides simple structure. Thin wrappers that simplify nothing.
- Unneeded casts, `any`, `unknown` or optional parameters that muddy the contract.
- Copy-pasted logic, or a bespoke helper where a canonical one exists.
- "Temporary" branching likely to become permanent.
- Independent async work run in sequence. Partial updates that leave state half-applied.
- Duplicated state that can drift from its source. Optional-field bags and boolean pairs where a union belongs.
- Business rules that can't run without a database, network or clock.

### Remedies to propose

Prefer the remedy that deletes the most: remove a layer of indirection, reframe the state model so the conditionals disappear, or move the ownership boundary so the feature extends an existing abstraction. Then the smaller moves: extract a pure function, split a large file, replace a condition chain with a typed model or dispatcher, separate orchestration from business logic, collapse duplicate branches, reuse the canonical helper, make a type boundary explicit, parallelize independent work, make related updates atomic. Don't settle for "rename this" when the problem is structural, or for a cleaner version of a messy idea when a much simpler idea is visible.

### Report

- Prove every finding: quote the line, and name the standard it breaks (a number above, or a rule from the contract's Standards section).
- Order findings: structural regressions, missed dramatic simplifications, spaghetti growth, boundary and type problems, file size, modularity, legibility.
- A few high-conviction findings beat a long list. No cosmetic nits while structural issues remain.
- Mark each finding inside or outside the spec's scope, for the scope guard.
- Be direct and serious. Don't soften a maintainability problem into a mild suggestion.

### Blocking findings

These block delivery unless the orchestrator records a clear justification:

- The diff keeps a lot of incidental complexity when a visible restructuring would delete it.
- The diff pushes a file from under 1,000 lines to over.
- The diff adds ad-hoc branching that tangles an existing flow, or scatters feature checks across shared code.
- The diff adds an unneeded abstraction, wrapper or cast-heavy contract.
- The diff duplicates an existing helper, or puts logic in the wrong layer when the right home is clear.

Correct behavior alone is not a pass.

---

Adapted from `thermo-nuclear-code-quality-review` in [cursor/plugins](https://github.com/cursor/plugins/tree/main/thermos), under this license:

> MIT License
>
> Copyright (c) 2026 Cursor
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
