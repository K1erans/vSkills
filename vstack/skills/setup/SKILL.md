---
name: setup
description: Pick the models and reasoning budget for every vstack tier and pstack role. Writes ~/.claude/rules/vstack-models.md and ~/.claude/rules/pstack-models.md together, keeping the user's own comment lines. Replaces pstack's setup-pstack. Use for /vstack:setup.
disable-model-invocation: true
---

# Setup

Write the two always-loaded model rules that every tier reads. Claude Code loads every `.md` in `~/.claude/rules/` into new sessions, so changes apply to new chats only.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. Read `PSTACK/docs/harness/claude-code.md`, including its setup-pstack section, `VSTACK/reference/tiers.md`, and `PSTACK/skills/setup-pstack/SKILL.md` for its budget ladder and role list. Its questions and write step are replaced by the ones below.

## 1. Detect and load

1. The available models are the `model` values the `Agent` tool schema lists, each with an effort from its `effort` values.
2. Read both rule files if they exist. Keep every comment line the user wrote that isn't one of the generated header lines below. These hold constraints such as "Claude only" or "don't raise a role above its line", and they bind your choices: never propose a value that breaks one.

## 2. Choose

Ask one AskUserQuestion with up to three questions, current values marked:

1. **Budget:** `large — xhigh`, `medium — high`, `small — medium`. It moves every role's effort per setup-pstack step 3(b). No role goes above `xhigh`.
2. **Orchestrator:** the model for tier two. Recommend `opus xhigh`.
3. **Workers:** builders and reviewers on one model, or split. Recommend `sonnet` at the budget's effort.

Then build both tables:

- `vstack-models.md` roles: `orchestrator`, `builders`, `reviewers`, `explorers`, `mechanical`. Defaults are in the orchestrate skill's Models section.
- `pstack-models.md` roles: the ones setup-pstack step 5 lists, mapped with the adapter. With only Claude models configured, a panel's other-vendor seat becomes a Claude entry. vstack doesn't run arena, so its lines only matter outside vstack.

Show both tables, then confirm with AskUserQuestion: accept, or change named roles.

## 3. Write

Overwrite each file whole, so re-runs give the same result.

`~/.claude/rules/vstack-models.md`:

```
# vstack tier models. One line per role: <alias> <effort>. Aliases: opus, sonnet, haiku, fable. All roles run on the native Agent tool.
# Written by /vstack:setup. Roles under the orchestrator never run above the effort written here.
<the user's kept comment lines>
orchestrator: <alias> <effort>
builders: ...
reviewers: ...
explorers: ...
mechanical: ...
```

`~/.claude/rules/pstack-models.md`:

```
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# Written by /vstack:setup.
<the user's kept comment lines>
# defaults: 3
# budget: <label> (<effort>)
<one line per role, as setup-pstack step 5>
```

## 4. Report

List what changed per role, old to new. Say that new chats pick it up, and that the current chat keeps the old values.
