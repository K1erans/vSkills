---
name: first-principles
description: "Break through an apparent tool, API, library or platform limit, or a run of fixes that keep failing on one premise, by finding where the limit really lives and testing a way under it against a measurable gate. Use for /vstack:first-principles, 'it can't do X', 'is that really impossible', 'we keep hitting the same wall', or when a worker reports BLOCKED on a limit."
---

# First principles

A "can't" is a hypothesis, not a fact. Find the layer where the limit really lives, then decide from evidence whether to work within it, go under it, or rebuild that layer.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`.

Reference case: "the speech model has no custom vocabulary" looked final. Reading the phrase-boosting paper and the decoder source showed greedy decoding ends in a plain argmax on the host, so a gated boost for the user's terms was a few hundred lines with no retraining.

## When

- **A limit.** A library, API, tool or platform supposedly can't do something the work needs.
- **A wall.** Two or more fixes that share one premise failed the same gate. Start with `PSTACK/skills/principle-attack-the-premise/SKILL.md`: write the premise down and test it. When the premise is a limit of something you depend on, continue here.

Skip it when the limit is already accepted (the spec or the user said so), or when working within it costs less than the research.

## 1. State the limit precisely

One line: what we want, what blocks it, and who says it's blocked (docs, an error, an agent's assumption, folklore). Done when the blocker is a specific claim someone could check. Save it to a research file: `RUN/research/limit-<slug>.md` inside a vstack run, otherwise `~/.claude/vstack/research/<repo>/limit-<slug>.md`.

## 2. Research both ends

Cover the three angles below. Take an angle yourself when it's a few reads. Otherwise spawn 2 or 3 read-only `Explore` subagents in one message, on the `workers` line (`explorers` in an older file) of `~/.claude/rules/vstack-models.md` (default `opus medium`), one angle each:

- **Primary sources:** the dependency's source code, specs, release notes and papers, old and new.
- **Prior art:** how other projects solved it, and what users ask for in its issues.
- **The mechanism:** trace the data path to the exact line where the limit is enforced.

Each cites a `file:line`, spec clause or URL for every claim. Append their summaries to the research file, and check the load-bearing claims against the source yourself. Done when you can point at where the limit lives, or show that it doesn't exist. For a wide question, run this step as `VSTACK/skills/swarm/SKILL.md` instead.

## 3. Find the seam

Ask in order:

1. Is the limit real, or only in the wrapper or API surface we use?
2. Is there a lower layer we control (decoder loop, raw buffers, protocol, build step, config) where the goal becomes easy?
3. Would a small purpose-built implementation beat the general one? Name what ours would do differently and the size of a first version. Agents make rewrites cheap, so a from-scratch layer is a real option.

Done when you have 2 or 3 candidate approaches, at least one of which goes under or replaces the blocking layer.

## 4. Gate it

Pick a measurable gate that decides go or no-go: a test, a benchmark with a target, a repro that must stop failing. Run one short spike first that proves or kills the riskiest assumption. When several candidates survive and the gate is objective, race them: inside a vstack run that's Best of N (`VSTACK/reference/patterns.md`, pattern 3); outside one, build each in its own worktree and run the gate on each.

## 5. Decide

**On your own (no vstack run).** Tell the user the limit, where it really lives, the approach the evidence supports, and the gate, as one decision per `VSTACK/skills/decisions/SKILL.md`. Build the spike when the change is in your lane. Bring anything outward-facing, costly or adding a dependency to the user first. For a larger build, offer it as a `/vstack:main` run.

**As the orchestrator in a run.**

- A candidate passes the gate inside the spec's scope and Constraints: use it. Record an Answer item with the limit, where it really lived, the approach and the evidence. Mark it `[product]` if users will notice.
- The only way through adds a dependency, changes scope, or costs more than the spec allows: raise a Question with the research file as evidence, the candidates, your pick and the gate.
- No candidate passes: record the evidence and fall back to the spec's behavior, or report `FAILED` when there is none.

---

Built on Kit Langton's `first-principles` skill ([skills.kitlangton.com](https://skills.kitlangton.com/)) and pstack's attack-the-premise principle.
