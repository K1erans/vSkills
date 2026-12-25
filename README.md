# vSkills

**[aStack](astack)** is the newest thing here: one small skill that gives any coding agent (Claude Code, Codex, Antigravity, Cursor, Pi, Gemini CLI) a rigorous way to work. It stands alone and needs nothing else in this repo.

The rest of this page is about vstack, the earlier and much bigger Claude Code plugin.

vSkills is a local Claude Code marketplace (`vskills`) with one plugin, `vstack`. vstack is a development mode in three tiers:

1. You talk to one main thread.
2. The main thread builds a small fix itself, and hands a spec for anything bigger to an orchestrator.
3. The orchestrator runs workers.

Everything you need from a run comes back to the main thread.

![vstack run flow](docs/vstack-flow.png)

The chart shows a run. A small fix skips it: main builds it, one fresh reviewer tries to break it, and you get the result.

An interactive version of the chart is in [`docs/vstack-flow.html`](docs/vstack-flow.html). The full walkthrough is in [`docs/guide.md`](docs/guide.md).

## Start to end

One run, from `/vstack:setup` to the result, with the step each tier owns:

![vstack start to end](docs/end-to-end-flow.png)

The interactive version is [`docs/end-to-end-flow.html`](docs/end-to-end-flow.html).

## Parallel by default

vstack runs as much at once as the work allows:

- Independent parts of a spec become separate runs.
- Lanes that share a file get their own worktrees.
- In T3, each item starts the moment its inputs are verified.

![Waves vs dependency graph](docs/waves-vs-graph.png)

The same five items take 37 minutes in waves and 31 as a dependency graph.

![Parallel runs and lanes](docs/runs-and-lanes.png)

Splitting a task into parallel runs, and giving lanes that share a file their own worktrees, takes another example from 26 minutes to 18. See [Parallelism](docs/guide.md#parallelism) in the guide for every level.

## Commands

| Command | Use it to |
|---|---|
| `/vstack:main` | Start the development mode. Main grills you, then builds a small fix itself or writes the spec and runs the work through an orchestrator. |
| `/vstack:architecture` | Scan the codebase for shallow modules and leaky seams, pick one, and fix it |
| `/vstack:explain` | Ask how or why something in the code works, without starting a run |
| `/vstack:catchup` | Catch up on open runs, this chat, or your recent work on a topic |
| `/vstack:ketchup-video` | Get the same catch-up as a short subtitled video |
| `/vstack:learn` | Turn what a run taught into skill edits, repo guards and saved preferences |
| `/vstack:setup` | Pick the models, make sure the repo is ready to work in, and write its `vstack` section in CLAUDE.md, in one pass |

These work on their own too, without `/vstack:main`, and also trigger from plain words ("catch me up", "swarm this"). They're built on [Kit Langton's skills](https://skills.kitlangton.com/), which take priority over the bundled pstack and Matt Pocock skills wherever they disagree:

| Command | Use it to |
|---|---|
| `/vstack:decisions` | Make the open calls one at a time: pick first, a visual when it helps, the hinge and whether it can be undone |
| `/vstack:swarm` | Fan out cheap parallel workers, then one strong pass that reads every report, as a Claude Code Workflow |
| `/vstack:simplify` | Delete concepts, state, indirection and work while keeping every feature and contract |
| `/vstack:api-design` | Design or audit an API or module boundary with six lenses and real call sites |
| `/vstack:first-principles` | Test whether a tool or library really "can't", and find a way under the limit |

The bundled skills below are read by the tiers and never appear in your menu.

## What's bundled

| Folder | What | Source |
|---|---|---|
| `vstack/skills/`, `agents/`, `reference/`, `templates/` | The vstack mode itself | This repo |
| `vstack/pstack/` | Lauren Tan (poteto)'s [pstack](https://github.com/cursor/plugins/tree/main/pstack): poteto-mode, its playbooks and principles, and the review and verification skills | Vendored unchanged from `cursor/plugins` at `harness/pstack/claude-code`. MIT. |
| `vstack/skills/{catchup,decisions,swarm,simplify,api-design,first-principles}` | Hybrids built on Kit Langton's [skills](https://skills.kitlangton.com/), merged with their pstack and Matt Pocock counterparts | Adapted, with credit at the end of each file. Kit's version wins on any conflict. |
| `vstack/mattpocock/` | Matt Pocock's [grilling, domain-modeling, to-spec, codebase-design and improve-codebase-architecture](https://github.com/mattpocock/skills) | Vendored unchanged. MIT. |

Each vendored folder has an `UPSTREAM` file that records the commit it came from.

## Install

```bash
claude plugin marketplace add K1erans/vSkills   # first time only
claude plugin install vstack@vskills
```

After you change anything in this repo, bump `version` in `vstack/.claude-plugin/plugin.json`, then run:

```bash
claude plugin marketplace update vskills
claude plugin update vstack@vskills
```

Restart Claude Code, or open a new T3 thread, to load the new version.

## Refresh the vendored skills

```bash
scripts/sync-pstack.sh [ref]       # replaces vstack/pstack/
scripts/sync-mattpocock.sh [ref]   # replaces vstack/mattpocock/
```

After a pstack sync, compare the skill list the script prints with `vstack/reference/tiers.md`. Never edit `vstack/pstack/` or `vstack/mattpocock/` by hand, because the next sync replaces them. Put overrides in `vstack/reference/tiers.md` or in the tier skill that runs the bundled skill.

## Benchmark a protocol change

`bench/` holds a fixed task with hidden acceptance tests and an edge battery. Run an A/B of the current protocol against an older one before you commit a change. See `bench/README.md` for the steps and `docs/benchmarks.md` for past results.
