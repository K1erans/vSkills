# vstack guide

This guide explains how vstack works from your first message to the result, which skill does what, and where to change things.

![vstack run flow](vstack-flow.png)

Both charts show a run. A small fix skips most of it (see [step 2](#2-build-it-or-write-a-spec-main)). The same run step by step, from `/vstack:setup` to the result:

![vstack start to end](end-to-end-flow.png)

The interactive version is [`end-to-end-flow.html`](end-to-end-flow.html).

## The three tiers

| Tier | Who | Model | Job |
|---|---|---|---|
| 1 | Main thread (`/vstack:main`) | Opus 5.5 high | Holds the original context. Grills you, then builds a small fix itself or writes the spec for a run, relays questions, checks the result. It's your only window on a run. |
| 2 | Orchestrator, one per run | Opus 5.5 high | Owns the run from the spec onward. Writes the contract, dispatches workers, judges their work, delivers. |
| 3 | Workers | Up to Opus 5.5 medium, with lower effort for routine jobs. Review teams mix Opus 5.5 medium and Sonnet 5.5 medium | Build, verify and review. They report to the orchestrator only. |

In T3 Code, the orchestrator is a `delegate_task` child thread. In plain Claude Code, it is the `vstack:orchestrator` background subagent. Workers are native `Agent` subagents under the orchestrator.

## A run, step by step

### 1. Grill with docs (main)

Type `/vstack:main` and describe the task. Main asks only what you alone can decide: product behavior, scope, priorities and hard or close calls. It settles the rest itself and lists those calls as Assumed in the spec summary, where one reply overturns any of them. When your message already settles your part, or you say "no grilling" or "just spec it", main skips grilling and goes straight to step 2. Otherwise it grills you, using Matt Pocock's grilling and domain-modeling skills together:

- **One question at a time.** Main maps the decisions as a tree, then asks them one per message, simplest or most blocking first, with its pick at the top (`/vstack:decisions`, built on Kit Langton's skill). Answering "yes" accepts the pick.
- **Facts are main's job.** When a question needs a fact from the code, main looks it up, or sends an explorer subagent for a wide trace, instead of asking you. Only the questions that depend on that fact wait for it.
- **Docs as you go.** Main checks your terms against `GLOSSARY.md` and updates it the moment a term settles. It offers an ADR only for a decision that is hard to reverse, surprising without context, and the result of a real trade-off. While grilling, the glossary and ADRs are the only repo files main writes.
- **Forks main leaves alone.** A fork that running something can settle goes to the orchestrator, not to you.

Grilling ends when no question is left open and you agree you share an understanding. Main runs these pstack skills only when you ask: in-your-own-words to restate your goal, sharpen to deepen the ask, and reframe when you can't name what you want.

### 2. Build it, or write a spec (main)

Main decides who builds and tells you in one line. A small fix (one area, under about 100 changed lines of logic, nothing risky such as outside input, money, auth, stored data or concurrency) it builds itself: test-first, then one fresh reviewer tries to break it, then it runs the checks and answers. There's no spec file, run folder or orchestrator, and the steps below don't apply. Ask for a run if you'd rather keep the chat free. Ask main to build it here if you want no run for something bigger.

For anything else, main writes the spec as a Markdown file, `RUN/spec.md`, using Matt Pocock's to-spec. It confirms the test seams with you first. The spec has two parts:

- **Part 1, to-spec's template:** problem, solution, user stories, implementation decisions, testing decisions, out of scope.
- **Part 2, for the orchestrator:** done when, verify with, forks it may settle, optional patterns, what's reserved for you, constraints, deliverable, and what it may do on its own (push, open a PR). It also hands over what grilling learned. A code map lists the files and entry points main's explorers found. The explorers' full summaries are saved in `research/`, and earlier runs on the same code are listed, so nothing gets traced twice.

**Parallel runs.** When the work splits into parts that share no files, no interfaces one part defines for another, and no order, main writes one spec per part. Each part gets its own orchestrator in its own worktree, and all of them start at once. Each run delivers commits on its own `vstack/<run-id>` branch. When every run is done, main merges the branches and runs every spec's checks. If that's clean, it delivers what you asked for. Otherwise it starts one integration run. Tangled work stays one run and gets lanes inside it.

Main shows you a summary of one line per field, with one line per run for a split. Your go is the sign-off. When you ask for changes, main edits the file and shows you what changed.

### 3. Dispatch and compact (main)

Main starts one orchestrator per run, with a short kickoff that names the run folder and the substrate (`t3` or `claude-code`). For a split, it starts every run's orchestrator at once, each in its own worktree. A single run uses a worktree only when something else writes to the same checkout. Main then gives you a `/compact` line to paste, because the spec now holds the conversation.

### 4. Frame, brief and build (orchestrator)

The orchestrator reads pstack's poteto-mode in full and works under it. That means poteto-mode's non-negotiables, its principles, its subagent rules, and the playbook that fits the task (feature, bug-fix, refactoring, and so on). Where poteto-mode conflicts with the orchestrate skill, the orchestrate skill wins.

Before tracing any code, it reads what's already known: the repo notes, the spec's code map, `research/`, and the final reports of earlier runs on the same code. If this run starts where an earlier run finished, it reuses that run's check results instead of re-running the baseline.

It then:

1. **Frames:** writes `contract.md`, which adds only what the spec doesn't already say. It writes the plan in two passes. It starts the first builders as soon as the shared types, file ownership and their briefs exist, then finishes the rest while they work. The contract holds the shared types and interfaces, the work items with a pattern for each, and the dependency graph (`api: needs db`). It also gives one owner per writable file, or a shared file with its worktree lanes and merge order, plus the checks and the worker roster.
2. **Briefs:** writes one self-contained brief per worker, naming the skills that apply, such as tdd or typescript-best-practices. Each brief names the files to start from and the `research/` notes that cover them, so builders don't re-explore.
3. **Builds:** starts all ready work along the dependency graph (see [Parallelism](#parallelism)). Every worker first reads pstack's `worker.md`. Before starting a worktree worker, the orchestrator commits a checkpoint of the finished files, because a worktree starts from the last commit. At delivery, the checkpoints become whatever the spec asked for: uncommitted changes or clean commits.

### 5. Questions come up as they arise

Each time a worker finishes, the orchestrator checks for questions that are yours:

- items you reserved in the spec
- product, UX or scope calls the spec doesn't settle
- irreversible actions the spec didn't grant, such as deploying, merging or deleting data
- contradictions in the spec
- hard or close calls, even technical ones: anything one-way or costly to undo (a data format, a public API, a new dependency, a deletion), and anything without a clear winner. Neither the orchestrator nor main settles these.

If there are any, it starts nothing new, lets the running workers finish, then parks and returns `NEEDS_INPUT`. Main tells you where the run stands, checks every decision the orchestrator made for you since the last stop (anything you reserved, anything you'd notice, any hard or close call, any hedged "if you'd rather" comes to you as its own question with the option to reverse it), lists the rest in a line each, and asks the questions one per message, each with its pick, the fact that would flip it, and whether it can be undone. Your answers resume the same orchestrator, with its context intact. This can happen several times in a run.

Technical choices the spec leaves open are the orchestrator's: code structure, naming, test layout, libraries already in use. It tells you about the ones you'd want to know as decisions at the next stop.

### 6. Review, fix, prove (orchestrator)

Builders work test-first, so a slice is done when its own tests pass, and the work built on it starts straight away. Only a risky foundation, such as shared types or the data model, gets an early verifier, and that verifier doesn't hold anything up. When every work item is done, a review checks the integrated result while the orchestrator runs the checks itself. The orchestrator sizes the review to the change and picks what each reviewer looks for. A small fix that main sent anyway takes the fast path: a contract of a few lines, then one breaker. Beyond that, the default is two reviewers in parallel. A breaker runs the real thing with hostile input, and a reader checks the spec and the repo rules. The orchestrator can swap one for a better fit, such as a check of what else a refactor could break, and says why in the contract. When the change has two parts that can fail independently, each part gets its own breaker. A wide or risky change gets more reviewers. It keeps only findings proven with a failing run or a quoted line, and batches them into as few fix workers as it can.

How much process a run gets is the orchestrator's call. A few things are fixed: a fresh reviewer who didn't write the code reads the final diff, every claimed check was actually run, and the spec's "verify with" runs against the real thing. Verifiers per slice, review size, fix batching, when the baseline runs, and time limits on stuck steps are judged per run and listed in the report. Then it runs the spec's "verify with" against the real thing and delivers what the spec names, within the autonomy you granted.

### 7. Result (main)

The orchestrator returns `DONE`, or `FAILED` with evidence. On `DONE`, main re-runs one decisive check itself, such as the tests, the diff or the PR checks, before it answers. Then it tells you what changed, the proof, the decisions made for you, and anything still open. If its check fails, it says so, then makes a small fix itself or starts a fix run.

While a run works, you can talk to main about anything. "How's it going?" gets an answer from the run's ledger. A new requirement goes to the orchestrator as a directive.

## Parallelism

vstack runs as much in parallel as the work allows, at every level:

| Level | What runs at once |
|---|---|
| Grilling | Explorer subagents look up facts while main keeps asking the questions that don't depend on them. |
| Runs | A spec whose parts share no files, no interfaces and no order becomes several runs, one orchestrator each, in separate worktrees. Main merges their branches at the end. |
| Lanes | Builders work in parallel. Lanes that need the same file each get a worktree instead of queueing, and the orchestrator merges them in a set order. |
| Dispatch | In T3, each item starts the moment the items it needs pass their own tests. In plain Claude Code, rolling waves start everything that's ready at once. |
| Review | The team of reviewers runs together, alongside the orchestrator's own checks. |

Parallel runs and worktree lanes, on a task with two independent halves where two lanes share `routes.ts`:

![Parallel runs and lanes](runs-and-lanes.png)

Splitting into runs and giving the shared-file lanes worktrees brings 26 minutes down to 18. The interactive version is [`runs-and-lanes.html`](runs-and-lanes.html).

The dispatch difference comes from a test. A T3 orchestrator is told as each background worker finishes. A plain Claude Code subagent isn't: its workers' notices go to the main session. Here is the same five-item run both ways:

![Waves vs dependency graph](waves-vs-graph.png)

The graph wins on chains (db → api → e2e here), because each step starts as soon as the last is done, instead of waiting for the slowest worker in a wave. With no dependencies, both finish together. The interactive version is [`waves-vs-graph.html`](waves-vs-graph.html).

## Orchestration patterns

The orchestrator picks a pattern for each work item. Patterns combine, and every run ends with pattern 4. The full rules are in `vstack/reference/patterns.md`.

| Pattern | When | How |
|---|---|---|
| 1. Builder + verifier | A risky foundation others build on: shared types, the data model, concurrency, security. Everything else is built test-first and left to the end review. | A fresh verifier sees only the diff, the contract and the done-when, and tries to break the change. Big, risky diffs can get pstack's interrogate panel instead. |
| 2. Split into lanes | The work splits into parts, even when some parts touch the same file | Parallel builders. Lanes with separate files share the checkout. Lanes that share a file each get a worktree, and the orchestrator merges them in a set order. |
| 3. Best of N | One hard piece with an objective check: a flaky fix, a perf target, a tricky parser | N builders get the same brief in separate worktrees. The check picks the winner, and the rest are discarded. |
| 4. Team of reviewers | Every run, after integration, sized to the change | Lenses: correctness, contract fit, blast radius, standards, minimalism, plus security or performance when relevant. The default is a breaker and a reader. A small fix can get one reviewer covering the lenses it can fail on. |

## Coding standards

`vstack/reference/coding-standards.md` is the bar for code in every run. It's adapted from Cursor's thermo-nuclear code quality review (MIT). It applies in three places:

- **Framing:** the orchestrator writes a Standards section into the contract. The spec's constraints come first, then the repo's own rules (CLAUDE.md, AGENTS.md, CONTRIBUTING, lint, format and type configs), then the patterns in nearby code. `coding-standards.md` fills the gaps.
- **Writing:** every brief points builders at that section and the file. The rules include: look for a simpler shape first, keep files under 1,000 lines, no special-case branches in unrelated flows, direct code over clever code, explicit types and boundaries, logic in the layer that owns it, deep modules, and parallel, atomic flows.
- **Review:** a standards lens on the team of reviewers quotes the line and the rule it breaks for each finding. Its blocking findings get fixed unless the orchestrator records a reason.

A big restructuring that reaches outside the spec doesn't happen quietly. It comes to you as a question, because scope is your call.

## The run folder

Each run lives outside the repo, in `~/.claude/vstack/runs/<repo>/<run-id>/`:

| File | Written by | Holds |
|---|---|---|
| `spec.md` | main | The spec you signed off |
| `run.md` | main | The orchestrator's handle, substrate and isolation |
| `directives.md` | main | Your answers and new requirements, timestamped |
| `contract.md` | orchestrator | Shared interfaces, work items and patterns, file ownership, checks |
| `briefs/<id>.md` | orchestrator | One brief per worker |
| `reports/<id>.md` | each worker | What it did, its checks, and anything the contract got wrong |
| `COORDINATOR.md` | orchestrator and main | The ledger: Question, Answer, In progress, Done, and a worker table |
| `research/<topic>.md` | main and orchestrator | What explorers found in the code, reused by builders and later runs |
| `final.md` | orchestrator | The final report, including the head sha and each check's result there |

Beside the run folders, `~/.claude/vstack/runs/<repo>/NOTES.md` holds the repo notes. Every run reads them at startup and adds what it learned the hard way: commands, flaky tests, recipes for the real app, traps. The next run doesn't pay for the same lesson twice.

You never have to open these. Main relays what you need.

## The other commands

- **`/vstack:architecture`** looks for places where the codebase's structure causes friction: shallow modules, leaky seams, code that's hard to test. It runs Matt Pocock's improve-codebase-architecture: hot spots from git history, then a visual report of opportunities shown in the thread, each with a before and after. You pick one, it grills you through it using codebase-design's terms (module, interface, depth, seam, adapter, leverage, locality), then it carries on as `/vstack:main` from step 2.
- **`/vstack:explain`** answers "how does X work" (pstack's how), "why is X like this" (why), or "help me understand X" (teach). It is read-only and starts no run.
- **`/vstack:catchup`** covers open runs and this chat by default, or your recent work on a topic. Kit Langton's catch-up shape (headline, deltas only, runs grouped by goal, phone-safe) with pstack's ketchup and recall underneath. It ends with everything waiting on you.
- **`/vstack:decisions`, `/vstack:swarm`, `/vstack:simplify`, `/vstack:api-design`, `/vstack:first-principles`** are built on Kit Langton's skills and work without a run. The tiers use them too: main asks through decisions, `/vstack:architecture` audits through api-design and swarm, the orchestrator handles a `BLOCKED` limit through first-principles, and the review's minimalism lens is simplify. Kit's version wins wherever it and a bundled skill disagree.
- **`/vstack:ketchup-video`** gives the same catch-up as a short subtitled video of slides, built with SVG, `rsvg-convert` and `ffmpeg`. It saves to `<Project>/` in your videos folder: `~/Movies` on macOS, `~/Videos` on Linux, the Windows `Videos` folder in WSL, or the folder a `videos:` line in `~/.claude/rules/vstack-prefs.md` names.
- **`/vstack:learn`** turns lessons from a run or chat into fixes, and asks for your approval before it edits anything. Tier mistakes become edits to vstack. Repeated agent mistakes in a repo become guards there, made through `/vstack:main` (pstack's correct). Your working preferences go to `~/.claude/rules/vstack-prefs.md`.
- **`/vstack:setup`** does everything in one pass, with one question round:
  1. **Models.** It asks your budget, orchestrator model and worker model, with "keep current" offered first. It writes `~/.claude/rules/vstack-models.md` (tier models) and `~/.claude/rules/pstack-models.md` (pstack panels) together, and keeps your own comment lines.
  2. **Repo ready.** It detects the stack, commands, standards, paths to leave alone, and where the glossary and ADRs live. It installs dependencies from the lockfile if they're missing, and reports uncommitted changes. It doesn't run the build or tests: the orchestrator does that on the base commit at the start of every run.
  3. **The `vstack` section.** It writes a marked section in the repo's `CLAUDE.md` with the commands, the repo's standards, paths to leave alone and the domain-doc locations. Main seeds every spec from it, and the orchestrator takes its checks from it. Then it offers to commit the section.

  Setup never changes code, tooling or config.

## Where things live

| To change | Edit |
|---|---|
| How main grills, specs or relays | `vstack/skills/main/SKILL.md` |
| How the orchestrator runs | `vstack/skills/orchestrate/SKILL.md` |
| The patterns | `vstack/reference/patterns.md` |
| The coding standards | `vstack/reference/coding-standards.md` |
| The Kit Langton hybrids | `vstack/skills/{catchup,decisions,swarm,simplify,api-design,first-principles}/SKILL.md` |
| Which bundled skill each tier runs, and overrides of bundled skills | `vstack/reference/tiers.md` |
| The spec or ledger layout | `vstack/templates/spec.md`, `vstack/templates/coordinator.md` |
| Models | `/vstack:setup`, or the two rule files directly |

After editing, bump the plugin version and update the plugin, as the [README](../README.md#install) describes. Don't edit `vstack/pstack/` or `vstack/mattpocock/`. The sync scripts replace them.

## Credits

pstack is by Lauren Tan (poteto), MIT, from [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack). The grilling, domain-modeling, to-spec, codebase-design and improve-codebase-architecture skills are by Matt Pocock, MIT, from [mattpocock/skills](https://github.com/mattpocock/skills).
