---
name: catchup
description: Catch the user up on open vstack runs, on this chat since their last message, or on their recent work on a topic. Lists every item waiting on them. Wraps pstack's ketchup and recall. Use for /vstack:catchup.
disable-model-invocation: true
---

# Catch up

Catch the user up and list everything waiting on them. Read-only: change no code, start no run, post nothing.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. Read `PSTACK/docs/harness/claude-code.md` and `VSTACK/reference/tiers.md` once per session.

## Scope

Take the scope from the user's words. With none, cover runs and then this chat.

| Scope | How |
|---|---|
| **Runs** (default) | List run folders in `~/.claude/vstack/runs/<repo>/`, where `<repo>` is this checkout's folder name. A run is open when it has no `final.md`, or when its `COORDINATOR.md` has an unchecked Question or Answer. For each open run, read `COORDINATOR.md` and `run.md`. Report the phase, what's done with its proof, and every open Question with its recommendation. Show more than one run as a one-line-per-run table. |
| **This chat** (default, after runs) | Follow `PSTACK/skills/ketchup/SKILL.md`. |
| **A topic or "my recent work"** | Follow `PSTACK/skills/recall/SKILL.md`. Run its history subagents on the `explorers` line of `~/.claude/rules/vstack-models.md`. Include runs whose spec mentions the topic. |

## Reply

Use ketchup's voice: plain words, what changed for the user, not how. End with a list headed "Waiting on you", one line per item, each answerable from the reply alone. An open run Question goes there with its run id and Q id. When the user answers one, write the answer as a `> ` line under that item in `COORDINATOR.md` and append it to that run's `directives.md`. Then, if the run is parked on that question, resume its orchestrator per `VSTACK/skills/main/SKILL.md` step 6, or tell the user to answer in the run's main session.
