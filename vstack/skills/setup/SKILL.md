---
name: setup
description: Set up vstack in one pass. Picks the models for each tier and for pstack, makes sure the current repo is ready to be worked in, and writes a vstack section in its CLAUDE.md with the repo's commands, standards and paths to leave alone. Use for /vstack:setup.
disable-model-invocation: true
---

# Setup

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. Read `PSTACK/docs/harness/claude-code.md` and `VSTACK/reference/tiers.md` once per session.

One pass, three steps, one question round. Re-running it is safe: every step either finds its work done or redoes it the same way. Setup never changes code, tooling or config. The only files it writes are the two model rules and the repo's `vstack` section.

Start step 2's explorer at the same time as step 1's question, so detection runs while the user picks models.

## 1. Models

Claude Code loads every `.md` in `~/.claude/rules/` into new sessions, so model changes apply to new chats only.

1. The available models are the `model` values the `Agent` tool schema lists, each with an effort from its `effort` values. Read `PSTACK/skills/setup-pstack/SKILL.md` for its budget ladder and role list. Its questions and write step are replaced by this one.
2. Read `~/.claude/rules/vstack-models.md` and `~/.claude/rules/pstack-models.md` if they exist. Keep every comment line the user wrote. The generated ones, which you replace, start `# vstack tier models.`, `# Written by /vstack:setup.`, `# pstack model configuration.`, `# defaults:` or `# budget:`. The user's comments hold constraints such as "Claude only" or "don't raise a role above its line", and they bind your choices: never offer a value that breaks one.
3. Ask one AskUserQuestion with three questions. When the files exist, the first option of each is "Keep current", with the current value in its label. A `vstack-models.md` with `hard builders`, `builders`, `explorers` or `mechanical` lines is an older shape: its current `workers` value is the `hard builders` entry, then the `builders` entry if it differs. When its `explorers` or `mechanical` entry is lower than that, say in the option that those jobs may now use up to the `workers` effort.
   - **Budget:** `large — xhigh`, `medium — high`, `small — medium`. It moves every role's effort per setup-pstack step 3(b). No role goes above `xhigh`.
   - **Orchestrator:** the model for tier two. Recommend `opus high`.
   - **Workers and reviewers:** recommend `opus medium` for `workers`, and `opus medium, sonnet medium` for `reviewers`, so a review team mixes the two models. `workers` can hold a second, cheaper entry for routine jobs.
4. If every answer is "Keep current" and `vstack-models.md` already has the lines below, write nothing. Otherwise overwrite each file whole, so re-runs give the same result:

`~/.claude/rules/vstack-models.md` (what each line covers, and its default, are in the orchestrate skill's Models section):

```
# vstack tier models. Each line: <alias> <effort>, or several comma-separated. Reviewers take several in turn; workers take the first for hard jobs. Aliases: opus, sonnet, haiku, fable. All run on the native Agent tool.
# Written by /vstack:setup. The effort is a ceiling: agents run at it or below, never above.
<the user's kept comment lines>
orchestrator: <alias> <effort>
workers: ...
reviewers: ...
```

`~/.claude/rules/pstack-models.md` (roles from setup-pstack step 5, mapped with the adapter; with only Claude models configured, a panel's other-vendor seat becomes a Claude entry):

```
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# Written by /vstack:setup.
<the user's kept comment lines>
# defaults: 3
# budget: <label> (<effort>)
<one line per role, as setup-pstack step 5>
```

## 2. Repo ready

Find the repo root with `git rev-parse --show-toplevel`. If this isn't a git repo, finish step 1, say that the repo steps were skipped, and stop.

Send one `Explore` subagent on the `workers` line (`explorers` in an older file) of `~/.claude/rules/vstack-models.md` to report, with a path for every claim:

- **Stack:** languages, frameworks, package manager, monorepo layout and workspaces.
- **Commands:** install, build, test, a fast test subset if one exists, lint, format check, type-check, and how to run the app or CLI for a real check. Take them from `package.json` scripts, `Makefile`, `justfile`, `pyproject.toml`, `Cargo.toml`, `go.mod`, task runners and CI config, preferring what CI runs.
- **Standards:** `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING`, style guides, and linter, formatter and type-checker configs, each summarized in a line.
- **Paths to leave alone:** generated code, vendored folders, lockfiles, migrations that must not be edited, anything a doc marks hands-off.
- **Domain docs:** `GLOSSARY.md` or `GLOSSARY-MAP.md`, and `docs/adr/`, or where ADRs live if elsewhere.

Then make sure the repo can be worked in:

- **Dependencies.** If the stack has an install step and its output is missing (no `node_modules`, no virtualenv, and so on), run the install command from the lockfile, such as `npm ci`, `pnpm install --frozen-lockfile`, `uv sync` or `cargo fetch`. Never add, upgrade or remove a dependency. If the install fails, report it and carry on.
- **Working tree.** Report uncommitted changes and the current branch in one line. Don't touch them.

Don't run the build or tests. The orchestrator runs the checks on the base commit during every run, which is fresher than anything setup could record.

## 3. Write the vstack section

Write the section between markers in the repo-root `CLAUDE.md`, creating the file if it's missing. On a re-run, replace only what's between the markers and leave the rest of the file untouched. If the repo keeps its agent instructions in `AGENTS.md` and has no `CLAUDE.md`, create `CLAUDE.md` with the line `@AGENTS.md` above the markers, so both stay in use.

```
<!-- vstack:begin -->
## vstack

Read by /vstack:main and the vstack orchestrator. Rewrite with /vstack:setup.

### Commands
| Purpose | Command |
|---|---|
| Install | `<cmd>` |
| Build | `<cmd>` |
| Test | `<cmd>` |
| Fast tests | `<cmd>` |
| Lint | `<cmd>` |
| Format check | `<cmd>` |
| Type-check | `<cmd>` |
| Run for real | `<how to start the app or CLI and see the change>` |

### Standards
- <the repo's own rules, one line each, with the file they come from>
- Where this repo is silent, vstack's coding standards apply.

### Leave alone
- <path>: <why>

### Domain docs
Glossary: `<path>`. ADRs: `<path>`. Created when the first term or decision settles.
<!-- vstack:end -->
```

Drop a Commands row the repo has no command for. Don't create an empty `GLOSSARY.md` or `docs/adr/`: Matt Pocock's domain-modeling creates them the first time a term or decision settles.

## Report

At most 10 lines: the model changes per line (old to new, or "kept"), whether dependencies were installed, the working-tree line, and the diff of `CLAUDE.md`. Say that new chats pick up the model changes. Then offer to commit the section in one line, because a run in a worktree starts from the last commit and won't see it otherwise.
