# Bundled skills inside vstack

vstack bundles pstack at `VSTACK/pstack` and five Matt Pocock skills at `VSTACK/mattpocock` as libraries. None of their skills are slash commands. Each tier reads the `SKILL.md` it needs and follows it. Read this file after `PSTACK/docs/harness/claude-code.md`. Where the two disagree, this file wins.

## Adapter overrides

| A bundled skill or its adapter says | In vstack |
|---|---|
| `<pstack>` | `VSTACK/pstack`, written `PSTACK` in vstack files |
| Tell the user to type `/pstack:<name>` | pstack has no commands here. Name the vstack command from the next table, or run the skill yourself if your tier owns it. |
| `pstack:poteto-agent`, `pstack:comment-sicko` | `vstack:poteto-agent`, `vstack:comment-sicko` |
| `setup-pstack` writes `~/.claude/rules/pstack-models.md` | `/vstack:setup` writes it, together with `vstack-models.md` |
| `AskQuestion` / `AskUserQuestion` | Only tier 1 asks the user. Tier 2 writes a Question item in `RUN/COORDINATOR.md`. Tier 3 puts the question in its report. |
| Edit a skill under `.cursor/skills/` or the plugin cache | Edit the vstack source repo (`~/projects/vSkills/vstack/`), never `vstack/pstack/`, because a sync replaces that folder |
| poteto-mode's "Bakeoff → arena" | Best of N, from `VSTACK/reference/patterns.md`. vstack doesn't run `arena`. |
| Matt Pocock's "Call the Skill tool with X" | Read `MATT/skills/X/SKILL.md` and follow it. |
| to-spec's issue tracker, `ready-for-agent` label, `/setup-matt-pocock-skills` | Drop them. The spec is the Markdown file `RUN/spec.md`. |
| pstack's planning or spec steps | The main session's spec (`RUN/spec.md`) is the plan. Don't re-plan what it settled. |
| `poteto-help`, `make-bot-ui` | Not used |

## Manual skills

The user types these. There are no others.

| Command | What it does | pstack inside |
|---|---|---|
| `/vstack:main` | The development mode. Tier 1 grills you with docs, writes the spec, relays questions, checks the final report. | Matt Pocock's grilling, domain-modeling, to-spec; pstack's in-your-own-words, sharpen, reframe, ketchup |
| `/vstack:explain` | Answer how or why something works, without starting a run | how, why, teach |
| `/vstack:architecture` | Find deepening opportunities across the codebase, grill one, then spec and run it | Matt Pocock's improve-codebase-architecture, codebase-design, grilling, domain-modeling, to-spec |
| `/vstack:catchup` | Catch up on open runs, this chat, or recent work on a topic | ketchup, recall |
| `/vstack:ketchup-video` | Catch up as a short subtitled video of slides | ketchup-video |
| `/vstack:learn` | Turn what a run or chat taught into skill edits, repo guards and mode preferences | reflect, correct, automate-me |
| `/vstack:setup` | One pass: pick the models for every tier and pstack role, make sure the repo is ready to work in, and write its `vstack` section in CLAUDE.md with commands, standards and leave-alone paths | setup-pstack |

## Routing by tier

A skill listed under a tier is run by that tier. A skill that spawns its own subagents runs at tier 1 or 2, never inside a worker, because workers don't start agents.

### Tier 1: main session

`MATT` is `VSTACK/mattpocock`, vendored from Matt Pocock's skills by `scripts/sync-mattpocock.sh`.

| When | Read and follow |
|---|---|
| The user asks you to restate their goal (never unasked) | `in-your-own-words` |
| Settling the design with the user (grill-with-docs) | `MATT/skills/grilling` and `MATT/skills/domain-modeling`, together |
| Writing the spec for the orchestrator | `MATT/skills/to-spec`, as the Markdown file `RUN/spec.md` |
| Talking about module structure while grilling | `MATT/skills/codebase-design` terms: module, interface, depth, seam, adapter, leverage, locality |
| The user wants the ask deepened | `sharpen` |
| The user can't name the thing they want | `reframe` |
| "How does X work", "where should this live" | `how`, through an explorer subagent |
| "Why is X like this", "where did this number come from" | `why`, through an explorer subagent |
| A plain explanation of a change or subsystem | `teach` |
| The wake report, and any catch-up | `ketchup` voice, `bro` when asked to say it plainer |
| Any prose for the user | `unslop` |

### Tier 2: orchestrator

How poteto-mode is used: the orchestrator is the agent that "receives `/poteto-mode`". It reads `poteto-mode/SKILL.md` in full at the start of every run and works under it. That means its non-negotiables, the Principles index (it reads a leaf `principle-*` skill before it cites one), the Autonomy and Subagents rules, and the playbook that fits the work, copied into its todo list. The orchestrate skill's own rules win where they conflict, such as never asking the user and sending one report. Workers don't run poteto-mode. They read its `worker.md`, the operator rules every spawned agent gets. A playbook step that wants a delegate in poteto style spawns `vstack:poteto-agent`, which reads poteto-mode itself.

| When | Read and follow |
|---|---|
| Every run | `poteto-mode`, its Principles index, and the playbook that fits (`poteto-mode/playbooks/`) |
| Picking how to dispatch workers | `VSTACK/reference/patterns.md`: builder + verifier, split into lanes, best of N, team of reviewers. It uses `swarm`, `interrogate`, `blast-radius` and `no-comments`. |
| Large, cross-cutting or unattended work | `figure-it-out` |
| Types and module shape before fan-out | `architect`, in `MATT/skills/codebase-design` terms. Use its design-it-twice pattern when the interface is contested. |
| A fork that changes the contract | `poteto-mode/playbooks/prototype.md`, or best of N |
| Runs longer than one sitting | `show-me-your-work` |
| Any performance number before it's reported | `benchmark-checklist` |
| A verification harness the repo lacks or that has drifted | `create-verification-skill`, `maintain-verification-skill`, `create-formal-verification-skill`, `maintain-formal-verification-skill` |
| The contract's Standards section, and the reviewers' standards lens | `VSTACK/reference/coding-standards.md` |
| Commits and PRs | `poteto-mode/playbooks/opening-a-pr.md`. `babysit` and `shipping` only when the spec's autonomy line grants them. |

### Tier 3: workers

The orchestrator names the paths that apply in each brief. Every brief names `worker.md`.

| When | Read and follow |
|---|---|
| Every worker | `poteto-mode/worker.md` |
| Every builder | The contract's Standards section, then `VSTACK/reference/coding-standards.md` |
| Every builder of logic | Test-first at the spec's seams, per the brief's Tests line |
| A bug with a cheap local test target | `tdd` |
| Any `.ts` or `.tsx` file | `typescript-best-practices` |
| Docs, a README, a PR body or a commit message | `technical-writing`, then `unslop` |
| Showing a TLA+ model or Lean proof | `statechart` |
| Applying a principle the brief names | `principle-<name>` |
