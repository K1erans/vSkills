# Bundled skills inside vstack

vstack bundles pstack at `VSTACK/pstack` and five Matt Pocock skills at `VSTACK/mattpocock` as libraries. None of their skills are slash commands. Each tier reads the `SKILL.md` it needs and follows it. Read this file after `PSTACK/docs/harness/claude-code.md`. Where the two disagree, this file wins.

**Kit Langton's skills come first.** vstack's `catchup`, `decisions`, `swarm`, `simplify`, `api-design` and `first-principles` are built on Kit Langton's skills. Where one of them and a bundled pstack or Matt Pocock skill disagree, the vstack skill wins: `catchup` over ketchup's shape, `decisions` over grilling's numbered rounds and AskUserQuestion, `swarm` over pstack's swarm, `simplify` over no-comments' scope, `api-design` over codebase-design's exploration, and `first-principles` before attack-the-premise gives up.

## Adapter overrides

| A bundled skill or its adapter says | In vstack |
|---|---|
| `<pstack>` | `VSTACK/pstack`, written `PSTACK` in vstack files |
| Tell the user to type `/pstack:<name>` | pstack has no commands here. Name the vstack command from the next table, or run the skill yourself if your tier owns it. |
| `pstack:poteto-agent` | `vstack:poteto-agent` |
| poteto-mode's "Before review → no-comments", and `comment-sicko` | Not used. A fixed no-comments rule is wrong for code with detailed docstrings. Comments match the surrounding code (standard 13 of `VSTACK/reference/coding-standards.md`), and the Minimalism lens flags ones that only restate the code. |
| `setup-pstack` writes `~/.claude/rules/pstack-models.md` | `/vstack:setup` writes it, together with `vstack-models.md` |
| `AskQuestion` / `AskUserQuestion` | Only tier 1 asks the user. Tier 2 writes a Question item in `RUN/COORDINATOR.md`. Tier 3 puts the question in its report. Tier 1 uses the widget only for `/vstack:setup`. Grilling, run questions, `[product]` reversals and the architecture pick go one decision per message, per `VSTACK/skills/decisions/SKILL.md`. |
| `ketchup`'s reply shape | `VSTACK/skills/catchup/SKILL.md` wins: headline, deltas only, runs grouped by goal, phone-safe Markdown. |
| pstack's `swarm` | `VSTACK/skills/swarm/SKILL.md` |
| Edit a skill under `.cursor/skills/` or the plugin cache | Edit the vstack source repo (the `vstack/` folder of your clone of `K1erans/vSkills`), never `vstack/pstack/`, because a sync replaces that folder |
| poteto-mode's "Bakeoff → arena" | Best of N, from `VSTACK/reference/patterns.md`. vstack doesn't run `arena`. |
| Matt Pocock's "Call the Skill tool with X" | Read `MATT/skills/X/SKILL.md` and follow it. |
| to-spec's issue tracker, `ready-for-agent` label, `/setup-matt-pocock-skills` | Drop them. The spec is the Markdown file `RUN/spec.md`. |
| pstack's planning or spec steps | The main session's spec (`RUN/spec.md`) is the plan. Don't re-plan what it settled. |
| `principle-never-block-on-the-human` | Applies to reversible calls with a clear winner only. Hard calls (one-way or costly to undo) and close calls (no clear winner, or the deciding fact is the user's) always go to the user, tagged `[hard]` or `[close]`. Keep building what they don't block. |
| poteto-mode's Autonomy: "Use any MCP tool", and external actions (team chat, ticket updates, kicking off evals) proceed without asking | Only what the spec's Autonomy line grants. Anything outward-facing (a message, a ticket update, a job on an outside service) is the user's: raise it as a Question. Reading through an MCP tool is fine. |
| `poteto-help`, `make-bot-ui` | Not used |
| poteto-mode's Subagents section: `poteto-agent` for every spawn, its model list, the Fable exception, `run_in_background: true` by default | The orchestrate skill's Models and Build sections. Workers are `general-purpose` on the `vstack-models.md` lines, and `vstack:poteto-agent` only when a playbook step wants a poteto-style delegate. |
| Copy a playbook's steps into the todolist tool (poteto-mode, and the adapter's `TodoWrite` row) | Tier 2 tracks the steps in `RUN/COORDINATOR.md`, and keeps a todo list only where the host shows it to someone. |
| `/deslop`, `control-ui`, `control-cli` from `cursor-team-kit` | Not installed here. Skip them. The Minimalism lens and the real-artifact proof cover the same ground. |

## Small fix

Tier 1 and tier 2 both use this test when they decide who builds and how much review a change gets. A small fix is one area, under about 100 changed lines of logic, with behavior stated plainly enough to pin with tests, and no outside input, money, auth, persisted data or concurrency.

## Manual skills

The user types these, or one of the six in the second table. There are no others.

| Command | What it does | pstack inside |
|---|---|---|
| `/vstack:main` | The development mode. Tier 1 grills you with docs, then builds a small fix itself or writes the spec for a run, relays questions and checks the final report. | Matt Pocock's grilling, domain-modeling, to-spec; pstack's in-your-own-words, sharpen, reframe, ketchup |
| `/vstack:explain` | Answer how or why something works, without starting a run | how, why, teach |
| `/vstack:architecture` | Find deepening opportunities across the codebase, grill one, then spec and run it | Matt Pocock's improve-codebase-architecture, codebase-design, grilling, domain-modeling, to-spec |
| `/vstack:catchup` | Catch up on open runs, this chat, or recent work on a topic | Kit's catch-up, ketchup, recall |
| `/vstack:ketchup-video` | Catch up as a short subtitled video of slides | ketchup-video |
| `/vstack:learn` | Turn what a run or chat taught into skill edits, repo guards and mode preferences | reflect, correct, automate-me |
| `/vstack:setup` | One pass: pick the models for every tier and pstack role, make sure the repo is ready to work in, and write its `vstack` section in CLAUDE.md with commands, standards and leave-alone paths | setup-pstack |

These six also work on their own, with no run, and trigger from plain words. Each is built on a Kit Langton skill. The tiers read them too.

| Command | What it does | Built on |
|---|---|---|
| `/vstack:decisions` | Walk through open decisions one per message, pick first | Kit's decisions, pstack's never-block-on-the-human |
| `/vstack:swarm` | Scouts, cheap parallel workers, one strong lossless pass, optional spikes, as a Workflow | Kit's swarm, pstack's swarm framing |
| `/vstack:simplify` | Delete concepts, state, indirection and work, keeping every contract | Kit's simplify, `coding-standards.md`, codebase-design's deletion test |
| `/vstack:api-design` | Design or audit an API or module boundary with six lenses | Kit's api-design, Matt Pocock's codebase-design and design-it-twice |
| `/vstack:first-principles` | Test a "can't" against the source and find a way under it | Kit's first-principles, pstack's attack-the-premise |
| `/vstack:catchup` | (above) | Kit's catch-up, pstack's ketchup and recall |

## Routing by tier

A skill listed under a tier is run by that tier. A skill that spawns its own subagents runs at tier 1 or 2, never inside a worker, because workers don't start agents.

### Tier 1: main session

`MATT` is `VSTACK/mattpocock`, vendored from Matt Pocock's skills by `scripts/sync-mattpocock.sh`.

| When | Read and follow |
|---|---|
| The user asks you to restate their goal (never unasked) | `in-your-own-words` |
| Settling the design with the user (grill-with-docs) | `MATT/skills/grilling` and `MATT/skills/domain-modeling`, together |
| Building a small fix in this chat (main's step 2) | `VSTACK/reference/coding-standards.md`, `tdd`, and the breaker lens in `VSTACK/reference/patterns.md` for its one reviewer |
| Writing the spec for the orchestrator | `MATT/skills/to-spec`, as the Markdown file `RUN/spec.md` |
| Talking about module structure while grilling | `MATT/skills/codebase-design` terms: module, interface, depth, seam, adapter, leverage, locality |
| The user wants the ask deepened | `sharpen` |
| The user can't name the thing they want | `reframe` |
| "How does X work", "where should this live" | `how`, yourself, or through an explorer subagent when the trace is wide |
| "Why is X like this", "where did this number come from" | `why`, yourself, or through an explorer subagent when the trace is wide |
| A plain explanation of a change or subsystem | `teach` |
| The wake report, and any catch-up | `ketchup` voice in the shape of `VSTACK/skills/catchup/SKILL.md`, `bro` when asked to say it plainer |
| Putting a run's Questions, a `[product]` reversal or a pick to the user | `VSTACK/skills/decisions/SKILL.md`, one decision per message |
| Designing an API or interface with the user | Mode 1 of `VSTACK/skills/api-design/SKILL.md` |
| Any prose for the user | `unslop` |

### Tier 2: orchestrator

How poteto-mode is used: the orchestrator is the agent that "receives `/poteto-mode`". It reads `poteto-mode/SKILL.md` in full at the start of every run except a fast-path run (the orchestrate skill's First reads) and works under it. That means its non-negotiables, the Principles index (it reads a leaf `principle-*` skill before it cites one), the Autonomy and Subagents rules, and the playbook that fits the work, tracked in `COORDINATOR.md`. The orchestrate skill's own rules win where they conflict, such as never asking the user and sending one report. Workers don't run poteto-mode. They read its `worker.md`, the operator rules every spawned agent gets. A playbook step that wants a delegate in poteto style spawns `vstack:poteto-agent`, which reads poteto-mode itself.

| When | Read and follow |
|---|---|
| Every run | `poteto-mode`, its Principles index, and the playbook that fits (`poteto-mode/playbooks/`) |
| Picking how to dispatch workers | `VSTACK/reference/patterns.md`: builder + verifier, split into lanes, best of N, team of reviewers. It uses `VSTACK/skills/swarm`, `VSTACK/skills/simplify`, `interrogate` and `blast-radius`. |
| Large, cross-cutting or unattended work | `figure-it-out` |
| Types and module shape before fan-out | `architect`, in `MATT/skills/codebase-design` terms. Use its design-it-twice pattern when the interface is contested. |
| A fork that changes the contract | `poteto-mode/playbooks/prototype.md`, or best of N |
| Runs longer than one sitting | `show-me-your-work` |
| Any performance number before it's reported | `benchmark-checklist` |
| A verification harness the repo lacks or that has drifted | `create-verification-skill`, `maintain-verification-skill`, `create-formal-verification-skill`, `maintain-formal-verification-skill` |
| The contract's Standards section, and the reviewers' standards lens | `VSTACK/reference/coding-standards.md`, with `VSTACK/skills/api-design/SKILL.md` for the six lenses |
| A worker reports `BLOCKED` on a library, API or tool limit, or fix rounds keep hitting one | `VSTACK/skills/first-principles/SKILL.md` |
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
