---
name: simplify
description: "Simplify code by deleting concepts, state, indirection and work, not just lines, while keeping every real feature and public contract. Scales from a diff to a whole codebase with a swarm of lenses and one skeptic pass. Use for /vstack:simplify, 'simplify this', 'what can we delete', 'make this smaller', or the minimalism lens of a vstack review."
---

# Simplify

Reduce concepts, state, indirection and work, not just line count. A clean pass with zero edits is a good result.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`.

## What must survive

Real capabilities, public interfaces, error behavior and lifecycle guarantees. Removing a feature is a product call, never a cleanup: put it to the user as a decision (`VSTACK/skills/decisions/SKILL.md`), or as a scope-guard Question inside a run.

## The bar

`VSTACK/reference/coding-standards.md`, standards 0, 3, 4, 7 and 9: look for the simpler shape first, delete complexity rather than rearrange it, no thin wrappers, deep modules, one source of truth. Apply the deletion test from `VSTACK/mattpocock/skills/codebase-design/SKILL.md` to every thin module: if deleting it concentrates complexity, keep it; if it only moves complexity around, delete it.

## The lenses

1. Dead code, single-use wrappers and pass-through helpers.
2. Derivable or duplicate state, flags and caches.
3. Reimplementations of something the repo or framework already has.
4. Leaky APIs and parameter sprawl.
5. Wasted work on a hot path.
6. **Inversion:** how would we delete 40 to 50% of this and keep exactly the same behavior?
7. Comments that only restate the code or narrate a change, judged against the surrounding comment density (standard 13 of `VSTACK/reference/coding-standards.md`).

## How

1. **Scope.** The user's words, else the uncommitted diff, else the branch against its merge-base. Read the current files and their callers fresh, not only the diff, so redundancy a recent change exposed gets caught.
2. **Small scope** (a diff or a few files): take the lenses yourself.
3. **Big scope** (a PR, a subsystem, a whole codebase): run `VSTACK/skills/swarm/SKILL.md` with one worker per lens (pair the light ones), read-only. Its strong pass is the skeptic: it checks every candidate against real callers and tests and drops anything that changes behavior or only shifts complexity.
4. **Reject churn.** Skip cosmetic rewrites and edits that push complexity into a neighboring file.
5. **Apply in batches**, smallest risk first. After each batch run the affected tests and the type-check. Revert a batch that breaks either.
6. **Report:** what was deleted (concepts, not lines), what you checked, and anything you couldn't verify. Offer any bigger restructuring as a decision, or as a `/vstack:main` run.

**In a vstack review** this is the Minimalism lens of pattern 4 (`VSTACK/reference/patterns.md`). The reviewer is read-only: it reports each candidate with a quoted line and the lens, and the orchestrator's fix workers apply what it accepts.

---

Built on Kit Langton's `simplify` skill ([skills.kitlangton.com](https://skills.kitlangton.com/)), vstack's coding standards, and Matt Pocock's deletion test. Inside Claude Code the plugin namespaces it as `/vstack:simplify`, separate from the built-in `/simplify`.
