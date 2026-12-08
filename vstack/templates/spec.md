# <title>

run: <run-id> · program: <program id, or none> · repo: <absolute path> · base: <branch>@<sha> · written: <date> · glossary: <path or none> · ADRs: <paths written or touched this session>

<!-- Part 1 follows MATT/skills/to-spec/SKILL.md. Use the glossary's terms throughout. No file paths or code snippets in part 1, except a prototype snippet that pins a decision. -->

## Problem statement

<The problem from the user's point of view.>

## Solution

<The solution from the user's point of view.>

## User stories

1. As a <actor>, I want <feature>, so that <benefit>

## Implementation decisions

- <module built or changed, its interface, schema or API contract, architectural choice> (<user | main>: <why>)

## Testing decisions

- Seams: <the highest seam(s) to test at, as agreed with the user>
- What a good test is here: <external behavior only>
- Prior art: <similar tests in the codebase>

## Out of scope

<...>

<!-- Part 2 is for the orchestrator. Every line is something it would otherwise have to ask. -->

## Done when

<An observable predicate: commands that pass, and behavior seen on the real artifact.>

## Verify with

<Exact commands, and how to prove the change on the real artifact.>

Known on the base: <checks that already fail, lint debt in files this run will touch, steps that can't run here (no network, no key), from main's preflight. Recipes: RUNS/NOTES.md.>

Depth: <thorough | light> (<why>)

## Orchestrator may settle

- <fork>: prototype it, or run best of N when an objective check decides. Pick one and record why.

## Patterns (optional)

- <work item>: <builder + verifier | split into lanes | best of N>. Leave this out and the orchestrator picks. Every run ends with a review sized to the change.

## Reserved for the user

- <choice or action>: raise it as a Question before doing it.

## Constraints

<Files or folders not to touch, performance or security bars, style rules, and the repo CLAUDE.md rules that matter here.>

## Deliverable

<Uncommitted changes in the checkout | commits on branch <name> | a ready PR against <base>.>

Autonomy: <May it push the branch? Open a PR? It never merges, deploys, deletes data or force-pushes a shared branch unless this line says so.>

Allow: <none | any of push, pr, merge, deploy. Match Autonomy. While the run is open, vstack's guard hook blocks every push, PR, merge or deploy in this repo that this line doesn't name. Only the main session edits it, and only on the user's word.>

## Code map

<What grilling already found in the code, so the orchestrator doesn't trace it again. One line each: `path` (or `path:symbol`) and what it does for this change. Cover the entry points, the modules to change, existing patterns to copy, and test prior art. Full explorer summaries: RUN/research/.>

## Context

<Links and ADRs. Give pointers, not pasted content.>

Prior runs: <run folders under ~/.claude/vstack/runs/<repo>/ that touched this code, one line each. Mark the one this run follows up, if any, and its head sha.>

Siblings (split programs only): <run-id>: <its scope, one line each>. Don't touch their scope.
