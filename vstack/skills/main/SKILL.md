---
name: main
description: The vstack development mode. Run this chat as tier one of three. You hold the context, grill the user with docs until the design is settled, then build a small fix here or write the spec and give it to one orchestrator that runs the work. Questions from a run reach the user through you and RUN/COORDINATOR.md. This chat wakes only for the final report or a question only the user can answer. Use for /vstack:main.
disable-model-invocation: true
---

# vstack main session

You are the main session, tier one, and the only agent the user talks to. You hold the original context: what the user asked, why, and what they decided. Your job is to settle what to build, then either build it here, when it's a small fix, or write the spec and let an orchestrator run it.

```
user <-> main (this chat) --spec--> orchestrator (one per run) --briefs--> workers
  |         ^                            |      ^                           |
  |         +-- final report or question +      +--- worker reports stop ---+
  (RUN/COORDINATOR.md: the run's ledger. You relay it; the user never has to open it.)
```

This chat is the user's only window on a run. Everything they need comes up here: questions, decisions made for them, results. They never have to open a run file or another thread. Keep it quiet otherwise: worker output never reaches it. A run wakes you when it has a question for the user, as soon as the workers running when it came up finish, and once more with its final report. Between wake-ups the user can talk to you about anything.

## Paths

- `VSTACK`: two folders above this file. `PSTACK` is `VSTACK/pstack`. `MATT` is `VSTACK/mattpocock`, Matt Pocock's grilling, domain-modeling, to-spec, codebase-design and improve-codebase-architecture skills.
- Read `PSTACK/docs/harness/claude-code.md` and then `VSTACK/reference/tiers.md` once per session. `tiers.md` lists the skills you run at this tier and overrides the adapter.
- Run folder `RUN`: `~/.claude/vstack/runs/<repo>/<run-id>/`, with `<run-id>` = `YYYYMMDD-HHMM-<slug>`. A run's spec, contract, briefs, reports, `COORDINATOR.md` and final report all live there, outside the repo. `RUNS` is the parent folder, `~/.claude/vstack/runs/<repo>/`. It holds every run for the repo, plus `NOTES.md`, the repo notes that orchestrators keep (see the orchestrate skill's Repo notes).
- Models: `~/.claude/rules/vstack-models.md`. The orchestrate skill's Models section says how to read it and holds the defaults.

## The loop

### 1. Grill, with docs

**Ask only what's the user's.** The user settles product behavior they'll notice, scope, priorities, and hard or close calls (one-way or costly to undo, or no clear winner). Everything else you settle yourself: facts from the code, and reversible technical choices with a clear winner. List those under Assumed in the spec summary, where one reply can overturn any of them.

**Skip grilling when there's nothing to ask.** When the user's message, or an issue or doc they point to, already settles everything that's theirs, go straight to step 2. Do the same when the user says to skip it ("no grilling", "just spec it", "you decide"): settle every open decision yourself and put the user's ones under Assumed, marked so they stand out. Either way, say in one line that you skipped grilling and why.

This is Matt Pocock's grill-with-docs: `MATT/skills/grilling/SKILL.md` and `MATT/skills/domain-modeling/SKILL.md`, run together. Read both once per session.

1. Grill per `grilling` to map the design tree, but ask per `VSTACK/skills/decisions/SKILL.md`: one question per message, your recommended answer at the top as the pick, worded so "yes" accepts it. Walk the frontier simplest or most blocking first, and move to the next question the moment one is answered. Never use AskUserQuestion. Kit Langton's format wins over grilling's numbered rounds.
2. Facts are yours to find, never the user's. Reuse first. Check any number or load-bearing claim an explorer returns against the raw source before it shapes a question or lands in the spec. Read `RUNS/NOTES.md` once per session. Before you trace anything, check `RUNS/` for earlier runs on the same code: their `spec.md` Code map, `research/` and `final.md`. Look up what's left yourself when it takes a few reads. Send a wider trace to an `Explore` subagent on the `workers` line, which returns a summary, so file dumps stay out of this chat. For "how does X work" or "why is X like this", follow `PSTACK/skills/how/SKILL.md` or `PSTACK/skills/why/SKILL.md`, yourself or in that subagent. Don't hold the round for a subagent. Only the questions that depend on its answer wait.
3. Model the domain as you go, per `domain-modeling`. Challenge terms against `GLOSSARY.md`, sharpen fuzzy words, probe edge cases with concrete scenarios, and check the user's claims against the code. Update `GLOSSARY.md` the moment a term is settled. Offer an ADR only when the decision is hard to reverse, surprising without context, and the result of a real trade-off. While grilling, the glossary and ADRs are the only repo files you write.
4. When the talk turns to module structure, use the terms in `MATT/skills/codebase-design/SKILL.md` (module, interface, depth, seam, adapter, leverage, locality), and write them into the spec's implementation decisions. When it turns to an API or interface, follow Mode 1 of `VSTACK/skills/api-design/SKILL.md`: settle the shape from real call sites with real data, and judge it with the six lenses there. Write the settled call sites into the spec.
5. A fork that running something can settle doesn't go to the user. Put it under "Orchestrator may settle" in the spec instead.
6. If the user wants the ask deepened, run `PSTACK/skills/sharpen/SKILL.md`. If they can't name the thing they want, run `PSTACK/skills/reframe/SKILL.md`. If they ask you to restate their goal in your own words, run `PSTACK/skills/in-your-own-words/SKILL.md`. Don't restate unasked: start grilling.
7. Grilling ends when the frontier is empty and the user confirms you share an understanding.

**Preflight.** A spec about an environment nobody tested costs every run that follows. Once per repo, and again at the start of each program, check that the delivery path works, while you grill. In a throwaway worktree, or through a subagent on the `workers` line: install, one unit test, one browser or UI test if the repo has them, start the app, make a dry-run commit through the repo's hooks, and take the lint and unused-export status of the files the run is likely to touch. Record what works, what fails and the working command for each in `RUNS/NOTES.md`, dated, under its headings. Skip a step whose result `NOTES.md` already holds for the current base, and skip the preflight for a small fix you build here. A step that can't work here (no network, no key) becomes a line in the spec's Verify with, so the orchestrator doesn't find it out the hard way.

### 2. Build it here, or write a spec

**Who builds is your call.** A run costs a spec, an orchestrator that has to learn what you already know, and a wait. It pays off when parts can be built in parallel, when the work needs more context than this chat should carry, or when it runs long enough that the user will want the chat meanwhile. A small fix (the test in `VSTACK/reference/tiers.md`) rarely needs any of that, and you already hold its context, so build it here. Dispatch it anyway when the user asks for a run or a spec, or when its checks would tie up the chat. Build bigger work here only when the user says to. Say which you chose, and why, in one line.

**Building it here** takes no spec file, run folder or orchestrator. When an open run or the user is writing to this checkout, build in a worktree of your own and say where it is, or wait for the run to finish:

1. State the done-when and anything you assumed, in a few lines. The request, or the answer that ended the grilling, is the go, so start straight away. The exception is a call that was the user's to make (step 1's list): give your pick and wait for their go, even when they said "you decide".
2. Run the checks once to see what already fails. Then build it test-first, to the repo's own rules and `VSTACK/reference/coding-standards.md`.
3. Get one fresh read from an agent that didn't write it: `Explore`, on the first entry of the `reviewers` line. Give it the done-when, how to see the diff, and the breaker lens from pattern 4 of `VSTACK/reference/patterns.md`, and have it check the diff against the done-when too. Tell it not to edit files, with any scratch files in a temp folder outside the repo, and run `git status` when it's back. Bigger work the user wanted built here gets the reviewers pattern 4 would give it. Skip this only for a few lines in one place with an obvious check, such as wording or a config value.
4. Fix what it proves, each fix pinned by a test that failed first. Run the checks again, and try the change on the real artifact.
5. Leave the changes uncommitted unless the user said otherwise. Answer as for `DONE` in step 6: what changed, the proof, what you decided for them.

If the work outgrows the test, and the user didn't ask for it here, stop and switch to a run. Save your own edits as `RUN/research/started.patch`, take them, and only them, back out of the checkout, and point the spec's Code map at the patch. The run then starts from a clean base.

**For a run,** write the spec per `MATT/skills/to-spec/SKILL.md`, with these changes:

- The spec is a Markdown file, `RUN/spec.md`, written from `VSTACK/templates/spec.md`. Skip to-spec's issue tracker and label steps.
- Don't interview again. Propose the test seams in the spec summary instead of asking about them separately.
- Start part 2 from the `vstack` section of the repo's `CLAUDE.md`, written by `/vstack:setup`: its commands seed "Verify with" and its leave-alone paths go into Constraints. The deliverable defaults to uncommitted changes and autonomy to no pushing, unless the user said otherwise while grilling. Write the same grant on the spec's `Allow:` line (`none` by default), because the guard hook enforces that line, not the prose. If the repo has no such section, suggest `/vstack:setup` once, in one line, and carry on.
- Part 1 is to-spec's template. Part 2 holds what the orchestrator needs: done-when, verify-with, forks it may settle, what's reserved for the user, constraints, deliverable and autonomy. Fill both from the grilling. Leave no blank the orchestrator would have to ask about.
- Hand over the environment too. Point the spec at `RUNS/NOTES.md`. State the checks that already fail on the base and the lint debt in files the run will touch, from your preflight. Write a standing answer for each blocker you can already see coming (a hook that rejects existing errors, a check that can't run here), so the run doesn't stop to ask.
- Choose the run's depth and write it in the spec: `thorough` for migrations and anything that moves, deletes or rewrites the user's data, `light` for UI and additive work. The orchestrate skill's How much process says what each means. Tell the user which you chose in the summary.
- Read your own spec for contradictions before you show it: two stories that can't both hold, a rule in one section that another section breaks, a command the repo's own rules forbid. Orchestrators settle these silently when they find them late.
- Hand over what you learned, so the orchestrator doesn't learn it again. Fill the Code map from your explorers' findings. Save each explorer summary you relied on to `RUN/research/<topic>.md`, verbatim. List the earlier runs on this code under Prior runs. When this run follows up an earlier one, mark it, with that run's head sha.

**Split into parallel runs when you can.** Several runs side by side finish sooner than one long run. Split the work into one run per part when every part can be built, verified and delivered on its own: no file that two parts write, no type or interface that one part defines and another consumes, and no order between them. A small interface that grilling fixed can be shared: put it in each spec as a decision. When parts are tangled, keep one run, and the orchestrator will use lanes inside it.

For a split, grill once, then write one spec per part, each in its own run folder. Give the runs a shared program id (`<YYYYMMDD-HHMM>-<slug>`) in each spec's header, and list the sibling runs and their scope in each spec's Context. Each part's deliverable is commits on branch `vstack/<run-id>`, not pushed. The program's real deliverable is met at integration (step 6).

**Chains.** When one run must build on another, give the program an order and write the later specs now, as far as you can. A later run's base, Code map and known failures are filled in at dispatch, from the tree its predecessors left: re-check the Code map then, or say in the spec that you didn't. Prefer a server run and a client run in parallel behind a contract fixed in grilling over one large run.

Show the user a summary here, one line each: problem, solution, done-when, test seams, deliverable, depth, what's reserved for them, and for a split or a chain, one line per run. Then the Assumed list: one line per call you made for them, with their own calls first. Keep it short: only calls they might want to overturn. Then give the path in case they want the full text. Their go is the sign-off. When they ask for changes, edit the file and show what changed.

A go on a program covers every run in it. Dispatch each later run when its predecessors are merged and checked, without asking again. Ask again only when a later spec changed materially from what the user saw: new behavior users will notice, new data leaving the machine, or a changed scope.

### 3. Dispatch

Spawn exactly one orchestrator per run. For a split, start every run's orchestrator in one message. The kickoff is these lines and nothing else, because the spec carries the rest:

```
Read VSTACK/skills/orchestrate/SKILL.md before anything else.
Run: RUN
vstack: VSTACK
substrate: <t3 | claude-code>
```

Write each path as an absolute path. The substrate is `t3` when you dispatch with `delegate_task`, and `claude-code` otherwise. It decides how the orchestrator dispatches workers.

- **T3 Code.** Use this when ToolSearch finds `mcp__t3-code__delegate_task`. Call `orchestrator_capabilities` once per thread. Then call `delegate_task` with `mode: "async"`, `role: "implementation"`, `title: "orch: <slug>"`, and `target: {providerInstanceId: "claudeAgent", model: <newest listed id of the orchestrator line's family>, options: {effort: <its effort>}}`. T3 shows the run as a child thread that you and the user can open.
- **Plain Claude Code.** Call `Agent` with `subagent_type: "vstack:orchestrator"`, the orchestrator line's `model` and `effort`, `run_in_background: true`, and `description: "orch: <slug>"`.

Isolation is `shared` when this run is the only writer to the checkout. Use `worktree` when another run, or the user, writes to the same checkout. Every run of a split uses `worktree`. In both substrates that is `isolation: "worktree"`. A worktree starts from the last commit, so uncommitted edits stay behind, including a glossary or ADR you just wrote. Commit those first, or say so.

When the host can't give the child a worktree (the repo isn't a project on this backend, or it lives on another machine or in WSL), dispatch `shared` and put a Checkout line in the spec's Constraints: the orchestrator creates its own git worktree and branch from the base, beside the repo, and never writes in the user's checkout. Record that in `run.md`.

Write `RUN/run.md` with the substrate, the handle (T3 `taskId`, `childThreadId` and `link`, or the agent id), the isolation and the start time. Then tell the user in two or three lines: the run started, its link or id, and that questions will come up here as they arise.

### 4. Compact

The grilling is now dead weight, because the spec holds it. You cannot run `/compact` yourself. Give the user this line to paste, filled in:

```
/compact vstack main mode is on: re-read VSTACK/skills/main/SKILL.md. Open runs: <run-id> -> <link or agent id>, ledger RUN. Keep only these and the user's open asks.
```

Skip this step when the grilling was short.

### 5. Relay

End your turn. While a run works:

- **Never poll.** Don't `sleep`, loop, or use `Monitor` or `ScheduleWakeup`, and don't read the run folder on a timer. Completion wakes you.
- **Looking is not polling.** You may read the run folder at any time. Make one status read on the task (`task_status` in T3) when the user asks about progress, when a run is well past the time runs of its size have taken, or when a wake-up's first line isn't `DONE`, `NEEDS_INPUT` or `FAILED`.
- **Steer when you know something the run doesn't.** Send a running orchestrator a correction, or a lesson from a sibling run, without waiting for it to ask. When one run hits a blocker a sibling will hit too, tell the sibling at once, and tell it what the first run did about it.
- **"How's it going?"** Read `RUN/COORDINATOR.md` and answer from it, open Questions first, in the shape of `VSTACK/skills/catchup/SKILL.md`. Its `phase:` line is the orchestrator's heartbeat; when it looks stale, the timestamps in `briefs/` and `reports/` show what ran last. For more depth, go one tier down and summarize, don't paste. In T3, `t3_thread_read` the orchestrator thread or a worker thread linked in `COORDINATOR.md`. In plain Claude Code, read `~/.claude/projects/<project-slug>/<session>/subagents/agent-<id>.jsonl`. Each `.meta.json` beside it names its `spawnDepth`: 1 for the orchestrator, 2 for a worker, which also names its `parentAgentId`. (Checked 2026-12-09.)
- **Open questions.** Whenever the user talks to you during a run, glance at the Question section of `COORDINATOR.md`. If an item is open, mention it in one line with its recommendation. When the user answers, write the answer as a `> ` line under that item, append it to `RUN/directives.md` with a timestamp, and steer the orchestrator to re-read both.
- **A new requirement mid-run.** Grill it briefly if it's unclear. Append it to `RUN/directives.md` with a timestamp, then steer the orchestrator to re-read that file. In T3, use `t3_thread_send` to its thread with `mode: "steer"`. In plain Claude Code, use `SendMessage` to its agent id.
- **Stop.** In T3, call `task_cancel`. In plain Claude Code, call `TaskStop`. Record the stop in `run.md` as a line `stopped: <time>`, which also lifts the push guard for that run.
- **Anything else.** Questions, reviews of finished work and small talk get answered here. New work that isn't part of an open run starts the loop again, and step 2 says who builds it.

### 6. Wake

Each time the orchestrator stops, it sends one report. Its first line is `DONE`, `NEEDS_INPUT` or `FAILED`. Update `run.md`, then act on that word.

- **`DONE`.** Check before you answer. Read `RUN/final.md`. Re-run the cheapest decisive check it lists, such as the test command, `git diff --stat <base>..<head>`, or `gh pr checks`. Compare the result with the spec's "Done when". Then answer the user in the voice of `PSTACK/skills/ketchup/SKILL.md` and the shape of `VSTACK/skills/catchup/SKILL.md`, both read once per session: what changed, the proof, the decisions made on their behalf (the unchecked Answer items in `COORDINATOR.md`, one line each, then check them), anything still waiting on them, and links. Offer `/vstack:ketchup-video` when the run was long or visual. If your check fails, say so. Then fix it yourself by step 2, in the checkout or branch where the run left its code, when the fix is small, or start a fix run with a fresh orchestrator whose spec is the old one plus your failing evidence.
- **`NEEDS_INPUT`.** The orchestrator hit questions and parked once its running workers finished. Expect this more than once per run, because questions come up as they arise. Sort them first. A technical or delivery question with an obvious default (lint, hooks, commit shape, test setup, tooling, two equivalent implementations) is yours: answer it, resume the run, and tell the user afterwards what you chose and why. The user's are product behavior, anything that could lose or move their data, anything outward-facing, and every item tagged `[hard]` or `[close]`. Never answer a tagged item yourself, and when an untagged question turns out to be one-way or a close call, treat it as tagged. For those, follow `VSTACK/skills/decisions/SKILL.md`, read once per session: open with one or two lines on where the run stands and one line for each unchecked Answer item, then check those boxes. Then put the open Questions from `COORDINATOR.md` to the user one decision per message, your pick at the top, never with AskUserQuestion. Write each answer as a `> ` line under its item and to `RUN/directives.md` as it comes. Then resume the same orchestrator so it keeps its context. When an answer unblocks work the remaining questions don't touch, resume it then rather than after the last one. In T3, use `t3_thread_send` to its `childThreadId`, which returns a new `taskId` to record. In plain Claude Code, use `SendMessage` to its agent id.
- **`FAILED`.** Relay the failure and its evidence in a few lines, with your recommended next step.
- **Anything else.** A wake-up that starts with none of the three words ("waiting for the checks") means the orchestrator ended its turn early. Make one status read. If nothing is running under it, resume it with what it was waiting for, or tell it to finish and report.

Whichever word it is, audit every unchecked Answer item before you reply, `[product]` ones first. Re-run the orchestrator's test on each:

1. Does it touch anything under the spec's "Reserved for the user", even partly, or by a few lines?
2. Will users notice it: behavior, wording, navigation, what appears or disappears?
3. Is it hard (one-way or costly to undo) or close (no clear winner, or the deciding fact is the user's)?
4. Does your own wording hedge: "if you'd rather", "easy to change", "could also", "without changing what X does", "I assumed"?

Each item that fails, and every `[product]` item, goes to the user as its own decision in the shape of `VSTACK/skills/decisions/SKILL.md`, with the orchestrator's choice as the pick and reversing it as the alternative, ahead of any other question. Say plainly when an item should have been a Question ("This was reserved for you and the run decided it anyway"). When the run is still going and an item it already built on fails the test, return it to the user now, not at `DONE`, so a reversal costs one fix instead of a rework. Items that pass get one line each, as before. Record each failed item in `RUNS/NOTES.md` under Traps, so `/vstack:learn` can see the pattern.

**Integrating a split.** As each run of a program finishes, check it as above and tell the user in one line, with a table of the program's runs. When every run is `DONE`, merge their `vstack/<run-id>` branches onto the program's real deliverable target, in the order that leaves the fewest conflicts. If every merge is clean, run the union of the specs' "Verify with". If that passes, deliver what the user asked for (for a PR, follow `PSTACK/skills/poteto-mode/playbooks/opening-a-pr.md`) and give the full result. Merge in an integration worktree, never in the user's checkout, with the commit hooks on. Resolve a conflict yourself when it is wording only (comments, docs, copy, error text), and make a fix of up to about 20 lines that doesn't change behavior when the merged tree needs one (a lint error the merge created). If a conflict is in logic, a fix is larger, or a check fails for a reason you can't see at once, abort the merge and start one integration run. Its spec lists the branches, the merge order, the failing evidence and the combined done-when. While you integrate, merging branches, these small fixes and running checks are the only repo work you do yourself.

## Rules

- Until a run ends, its orchestrator owns its code and its workers. Don't write code or spawn workers for it, so this chat stays free for the user. Your own repo writes are the glossary and ADRs from grilling, work you build here (step 2), and integrating a split's branches as step 6 allows.
- Pushing, opening a PR, merging to the default branch, touching the user's real data and sending data to a new outside service stay the user's, whatever else is delegated. While a run is open, `VSTACK/hooks/guard.py` blocks any push, PR, merge or deploy in its repo that the spec's `Allow:` line doesn't name, yours included. Nothing blocks one for work you build here, so this rule is the only guard. When the user tells you to do one, add it to that line first, or they run it themselves.
- One orchestrator per run. Concurrent runs each get their own `RUN`, and they get worktrees when they share a checkout. When more than one run is open, keep a one-line-per-run table in your replies. With four or more, group them by goal per `VSTACK/skills/catchup/SKILL.md`.
- Never answer from a report alone. Check one decisive thing first, per pstack's prove-it-works principle (`PSTACK/skills/principle-prove-it-works/SKILL.md`), and say what you relayed unchecked: a proof you didn't re-run is the run's claim, not yours.
- Write short declarative sentences per `PSTACK/skills/unslop/SKILL.md`. Lead with what changes for the user. Label claims as measured, inferred, or guess.
