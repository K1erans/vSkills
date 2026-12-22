---
name: explain
description: Answer how or why something in the code works, or explain a change or subsystem plainly, without starting a run. Wraps pstack's how, why and teach. Use for /vstack:explain.
disable-model-invocation: true
---

# Explain

Answer the user's question about the code. This is read-only: change nothing, start no run.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. Read `PSTACK/docs/harness/claude-code.md` and `VSTACK/reference/tiers.md` once per session.

## Route

Pick one from the question, then read that skill and follow it:

| The user asks | Follow |
|---|---|
| How X works now, a walkthrough, where new code should live, which layer owns it | `PSTACK/skills/how/SKILL.md` |
| Why X is shaped this way, why Y was picked, where a number came from, what caused a regression | `PSTACK/skills/why/SKILL.md` |
| To really understand a change or subsystem, or both of the above | `PSTACK/skills/teach/SKILL.md` |

Run every subagent these skills spawn on the `workers` line (`explorers` in an older file) of `~/.claude/rules/vstack-models.md` (default `opus medium`), read-only, so file dumps stay out of this chat. Use the `reviewers` line instead when the question needs judgment across many files, such as a design rationale or a postmortem.

## Answer

- Lead with the answer in two or three sentences, then the detail, with `file:line` pointers.
- Write it through `PSTACK/skills/unslop/SKILL.md`. Label claims as measured, inferred, or guess.
- If the answer shows work worth doing, end with one line offering it as a `/vstack:main` run. Don't start it.
