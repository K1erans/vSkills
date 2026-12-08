---
name: learn
description: Turn what a finished run or this chat taught into durable fixes. Skill edits to vstack, guards that make repeated mistakes impossible in the repo, and the user's working preferences. Wraps pstack's reflect, correct and automate-me. Use for /vstack:learn.
disable-model-invocation: true
---

# Learn

Find the lessons in a run or this chat and route each one to the place that stops it recurring.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. Read `PSTACK/docs/harness/claude-code.md` and `VSTACK/reference/tiers.md` once per session.

## 1. Gather

- **A run** (the user names one, or the newest finished run in `~/.claude/vstack/runs/<repo>/`): read `spec.md`, `final.md`, `COORDINATOR.md`, `directives.md`, and the reports of workers that failed, were respawned, or had findings accepted against them.
- **This chat**: the transcript.

Look for corrections the user made, fix rounds, respawns, gaps, findings that a skill should have prevented, and choices the user made that they'd make again.

## 2. Route each lesson

| Lesson | Route | Follow |
|---|---|---|
| A vstack tier did the wrong thing: bad dispatch, wrong pattern, a weak brief, noisy main session | Edit the vstack source: the `vstack/skills/`, `vstack/reference/` or `vstack/templates/` folder of your clone of `K1erans/vSkills` | `PSTACK/skills/reflect/SKILL.md` |
| A pstack skill was wrong for this setup | An override row in `vstack/reference/tiers.md`, or a rule in the tier skill that runs it. Never edit `vstack/pstack/`, because a sync replaces it. | `reflect` |
| Agents keep making the same mistake in this repo | A guard in the repo: architecture, then types, then a lint whose error names the fix, then a test, docs last | `PSTACK/skills/correct/SKILL.md` |
| How the user likes to work: scope, review taste, delegation, wording | `~/.claude/rules/vstack-prefs.md`, an always-loaded rule every tier sees. Create it if missing, with one line per preference. | `PSTACK/skills/automate-me/SKILL.md`, writing to that file instead of a mode skill |

Drop lessons that only mattered once.

## 3. Approve, then apply

Present Accepted (lesson, evidence, route, the exact edit), Rejected (why) and Backlog. Wait for the user's approval before editing anything.

After approval:

- Apply skill and preference edits here. Show the diff for vSkills edits, and offer to commit them. Remind the user that the plugin needs `claude plugin marketplace update vskills && claude plugin update vstack@vskills` before new sessions see the change.
- Repo guards are code changes. In a `/vstack:main` session, grill them briefly, write a spec and dispatch a run. Elsewhere, ask whether to run them here or as a `/vstack:main` run.
