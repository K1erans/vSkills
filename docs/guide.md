# vstack guide

This guide explains how a vstack run works from your first message to the result, which skill does what, and where to change things.

![vstack run flow](vstack-flow.png)

## The three tiers

| Tier | Who | Model | Job |
|---|---|---|---|
| 1 | Main thread (`/vstack:main`) | Opus 5.5 xhigh | Holds the original context. Grills you, writes the spec, relays questions, checks the result. It's your only window on a run. |
| 2 | Orchestrator, one per run | Opus 5.5 xhigh | Owns the run from the spec onward. Writes the contract, dispatches workers, judges their work, delivers. |
| 3 | Workers | Sonnet 5.5 high for builders and reviewers, Haiku medium for explorers and mechanical work | Build, verify and review. They report to the orchestrator only. |

In T3 Code, the orchestrator is a `delegate_task` child thread. In plain Claude Code, it is the `vstack:orchestrator` background subagent. Workers are native `Agent` subagents under the orchestrator.

## A run, step by step

### 1. Grill with docs (main)

Type `/vstack:main` and describe the task. Main goes straight to grilling you, using Matt Pocock's grilling and domain-modeling skills together:

- **Rounds of questions.** Main maps the decisions as a tree. Each round, it asks every question it can ask now, numbered, each with a recommended answer. Answering "yes" accepts the recommendation.
- **Facts are main's job.** When a question needs a fact from the code, main sends an explorer subagent instead of asking you. Only the questions that depend on that fact wait for it.
- **Docs as you go.** Main checks your terms against `GLOSSARY.md` and updates it the moment a term settles. It offers an ADR only for a decision that is hard to reverse, surprising without context, and the result of a real trade-off. The glossary and ADRs are the only repo files main writes.
- **Forks main leaves alone.** A fork that running something can settle goes to the orchestrator, not to you.

Grilling ends when no question is left open and you agree you share an understanding. Main runs these pstack skills only when you ask: in-your-own-words to restate your goal, sharpen to deepen the ask, and reframe when you can't name what you want.

### 2. Spec (main)

Main writes the spec as a Markdown file, `RUN/spec.md`, using Matt Pocock's to-spec. It confirms the test seams with you first. The spec has two parts:

- **Part 1, to-spec's template:** problem, solution, user stories, implementation decisions, testing decisions, out of scope.
- **Part 2, for the orchestrator:** done when, verify with, forks it may settle, optional patterns, what's reserved for you, constraints, deliverable, and what it may do on its own (push, open a PR).

**Parallel runs.** When the work splits into parts that share no files, no interfaces one part defines for another, and no order, main writes one spec per part. Each part gets its own orchestrator in its own worktree, and all of them start at once. Each run delivers commits on its own `vstack/<run-id>` branch. When every run is done, main merges the branches and runs every spec's checks. If that's clean, it delivers what you asked for. Otherwise it starts one integration run. Tangled work stays one run and gets lanes inside it.

Main shows you a summary of up to 10 lines, with one line per run for a split. Your go is the sign-off. When you ask for changes, main edits the file and shows you what changed.

### 3. Dispatch and compact (main)

Main starts one orchestrator, with a three-line kickoff that points at the run folder. The run uses a worktree only when something else writes to the same checkout. Main then gives you a `/compact` line to paste, because the spec now holds the conversation.

### 4. Frame, brief and build (orchestrator)

The orchestrator reads pstack's poteto-mode in full and works under it. That means poteto-mode's non-negotiables, its principles, its subagent rules, and the playbook that fits the task (feature, bug-fix, refactoring, and so on). Where poteto-mode conflicts with the orchestrate skill, the orchestrate skill wins.

It then:

1. **Frames:** writes `contract.md` with the shared types and interfaces, the work items and the pattern for each, one owner per writable file, the checks, and the worker roster.
2. **Briefs:** writes one self-contained brief per worker, naming the skills that apply, such as tdd or typescript-best-practices.
3. **Builds:** dispatches workers along the contract's dependency graph. Every worker first reads pstack's `worker.md`.
   - **In T3:** workers run in the background. Each item starts the moment its inputs are verified, and each verifier starts the moment its builder finishes. There are no waves.
   - **In plain Claude Code:** a subagent orchestrator isn't told when its background workers finish (tested), so it runs rolling waves instead. Each wave is everything that can start now: the verifiers for builders that just landed, plus every builder whose inputs are now verified.

   [`waves-vs-graph.html`](waves-vs-graph.html) shows the difference on the same five items: 37 minutes as waves, 31 as a graph. Before any wave that uses worktrees, the orchestrator commits a checkpoint, because a worktree starts from the last commit. At delivery the checkpoints become whatever the spec asked for: uncommitted changes or clean commits.

### 5. Questions come up as they arise

Each time a worker finishes, the orchestrator checks for questions that are yours:

- items you reserved in the spec
- product, UX or scope calls the spec doesn't settle
- irreversible actions the spec didn't grant, such as deploying, merging or deleting data
- contradictions in the spec

If there are any, it starts nothing new, lets the running workers finish, then parks and returns `NEEDS_INPUT`. Main tells you where the run stands, lists the decisions made for you since the last stop, and asks the questions, each with a recommendation. Your answers resume the same orchestrator, with its context intact. This can happen several times in a run.

Technical choices the spec leaves open are the orchestrator's: code structure, naming, test layout, libraries already in use. It tells you about the ones you'd want to know as decisions at the next stop.

### 6. Review, fix, prove (orchestrator)

When every wave is in, a team of reviewers checks the integrated result while the orchestrator runs the checks itself. It keeps only findings proven with a failing run or a quoted line, and sends each one to a fresh worker to fix. Then it runs the spec's "verify with" against the real thing and delivers what the spec names, within the autonomy you granted.

### 7. Result (main)

The orchestrator returns `DONE`, or `FAILED` with evidence. On `DONE`, main re-runs one decisive check itself, such as the tests, the diff or the PR checks, before it answers. Then it tells you what changed, the proof, the decisions made for you, and anything still open. If its check fails, it says so and starts a fix run.

While a run works, you can talk to main about anything. "How's it going?" gets an answer from the run's ledger. A new requirement goes to the orchestrator as a directive.

## Orchestration patterns

The orchestrator picks a pattern for each work item. Patterns combine, and every run ends with pattern 4. The full rules are in `vstack/reference/patterns.md`.

| Pattern | When | How |
|---|---|---|
| 1. Builder + verifier | The default. Required for logic, data, security and concurrency. | A fresh verifier sees only the diff, the contract and the done-when, and tries to break the change. Big diffs get pstack's interrogate panel instead. |
| 2. Split into lanes | The work splits into parts, even when some parts touch the same file | Parallel builders in one wave. Lanes with separate files share the checkout. Lanes that share a file each get a worktree, and the orchestrator merges them in a set order. |
| 3. Best of N | One hard piece with an objective check: a flaky fix, a perf target, a tricky parser | N builders get the same brief in separate worktrees. The check picks the winner, and the rest are discarded. |
| 4. Team of reviewers | Every run, after integration | One lens per reviewer: correctness, contract fit, blast radius, minimalism. Security or performance lenses are added when relevant. |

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
| `final.md` | orchestrator | The final report |

You never have to open these. Main relays what you need.

## The other commands

- **`/vstack:explain`** answers "how does X work" (pstack's how), "why is X like this" (why), or "help me understand X" (teach). It is read-only and starts no run.
- **`/vstack:catchup`** covers open runs and this chat by default, or your recent work on a topic (pstack's ketchup and recall). It ends with everything waiting on you.
- **`/vstack:ketchup-video`** gives the same catch-up as a short subtitled video of slides, built with SVG, `rsvg-convert` and `ffmpeg`. It saves to `C:\Users\krkea\Videos\<Project>\`.
- **`/vstack:learn`** turns lessons from a run or chat into fixes, and asks for your approval before it edits anything. Tier mistakes become edits to vstack. Repeated agent mistakes in a repo become guards there, run as a vstack run (pstack's correct). Your working preferences go to `~/.claude/rules/vstack-prefs.md`.
- **`/vstack:setup`** writes `~/.claude/rules/vstack-models.md` (tier models) and `~/.claude/rules/pstack-models.md` (pstack panels) together. It keeps your own comment lines.

## Where things live

| To change | Edit |
|---|---|
| How main grills, specs or relays | `vstack/skills/main/SKILL.md` |
| How the orchestrator runs | `vstack/skills/orchestrate/SKILL.md` |
| The patterns | `vstack/reference/patterns.md` |
| Which bundled skill each tier runs, and overrides of bundled skills | `vstack/reference/tiers.md` |
| The spec or ledger layout | `vstack/templates/spec.md`, `vstack/templates/coordinator.md` |
| Models | `/vstack:setup`, or the two rule files directly |

After editing, bump the plugin version and update the plugin, as the [README](../README.md#install) describes. Don't edit `vstack/pstack/` or `vstack/mattpocock/`. The sync scripts replace them.

## Credits

pstack is by Lauren Tan (poteto), MIT, from [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack). The grilling, domain-modeling and to-spec skills are by Matt Pocock, MIT, from [mattpocock/skills](https://github.com/mattpocock/skills).
