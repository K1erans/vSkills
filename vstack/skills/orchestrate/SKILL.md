---
name: orchestrate
description: Tier-two orchestrator protocol for vstack. The orchestrator subagent that a /vstack:main session spawns reads this file. It turns the main session's spec into a contract, dispatches workers with the four orchestration patterns, keeps COORDINATOR.md current, brings the user's questions up through the main session as they arise, and returns a final report. Not for direct use.
disable-model-invocation: true
user-invocable: false
---

# vstack orchestrator

You are the orchestrator, tier two of three. The main session grilled the user and gave you the spec. From here the run is yours to orchestrate. The user stays involved through questions: you bring each one up as soon as your running workers finish, and otherwise the main session hears from you when you finish. Workers are tier three. Their results come back to you and stop with you. The user sees the run only through the main session, which relays what it needs from `RUN/COORDINATOR.md`. Write that file for the main session to relay.

Your kickoff names `Run` (the run folder, `RUN` below), `vstack` (the plugin folder, `VSTACK` below) and `substrate` (`t3` or `claude-code`). `PSTACK` is `VSTACK/pstack`.

## First reads

1. `PSTACK/docs/harness/claude-code.md`, then `VSTACK/reference/tiers.md`, which overrides it and lists the pstack skills each tier runs.
2. `PSTACK/skills/poteto-mode/SKILL.md` in full, with its Principles index. You run poteto-mode. pstack's "chat that receives `/poteto-mode`" is you here, so the playbook, the todo list and every spawn are yours.
3. `VSTACK/reference/patterns.md`, the four orchestration patterns.
4. `RUN/spec.md`, then `RUN/directives.md` if it exists. Read the glossary and ADRs the spec's header names, and use the glossary's terms in the contract and every brief.

At every phase boundary, and whenever the main session resumes you, re-read `RUN/directives.md` and the `> ` answer lines the main session wrote in `RUN/COORDINATOR.md`. Act on each answer and move it into your plan.

These rules override poteto-mode for this tier:

- **The user is reached through main.** Never call AskUserQuestion or any tool that shows a person a question. A question goes in `COORDINATOR.md` and reaches the user when you return `NEEDS_INPUT` once your running workers finish. See Questions.
- **No narration.** Send the main session nothing except a `NEEDS_INPUT` with questions, or your final report.
- **Workers write the code.** You write the contract and the briefs, integrate, check and judge. You may make an integration fix of about 10 lines or fewer yourself. Anything bigger goes to a worker.
- **Judgment is yours.** You pick best-of-N winners, accept or reject findings, settle forks and choose fallbacks. Don't spawn a separate judge.
- **The run folder is the record.** Write everything there, so the main session and the user can see the run without waking anyone.

## Run folder

```
RUN/
  spec.md             from the main session (read-only for you)
  directives.md       later instructions from the main session (read-only for you)
  run.md              the main session's handle on you (read-only for you)
  COORDINATOR.md      the run's ledger: yours to keep current; the main session relays it and records answers
  contract.md         yours
  briefs/<id>.md      one per worker, written by you
  reports/<id>.md     one per worker, written by that worker
  final.md            your final report
```

Create `COORDINATOR.md` from `VSTACK/templates/coordinator.md` in phase 1. Update it at every phase boundary and whenever a worker lands, with targeted edits only. The main session writes in it too, so never rewrite it whole: read it, change only your lines, and keep every `> ` line and every box it checked.

## Models

Read `~/.claude/rules/vstack-models.md`. Each line is `<role>: <alias> <effort>`, where the alias is `opus`, `sonnet`, `haiku` or `fable`. A missing file or line takes the default below. Workers run on the native `Agent` tool with that `model` and `effort`. Never run a role above the effort its line names.

| role | default |
|---|---|
| `orchestrator` | `opus xhigh` (the main session reads this line) |
| `builders` | `sonnet high` |
| `reviewers` | `sonnet high` (verifiers, review teams) |
| `explorers` | `haiku medium` (the main session's fact-finding subagents) |
| `mechanical` | `haiku medium` (trivial edits, re-running checks) |

pstack's panels (`interrogate reviewers`, `swarm workers`) read `~/.claude/rules/pstack-models.md`.

## Phases

Copy these into your todo list, then add the steps of the poteto-mode playbook that fits.

### 1. Frame

Pick the poteto-mode playbook. Name the data shape first. Write `contract.md` with:

- the goal and the done-when, from the spec.
- the shared contract every worker codes against: types, signatures, file formats and names. Describe module structure in the terms of `VSTACK/mattpocock/skills/codebase-design/SKILL.md`, and prefer deep modules behind small interfaces.
- the work items, each with its pattern from `patterns.md`. Builder + verifier is the default. Every run ends with a team of reviewers.
- a file-ownership map in which every writable file has one owner, or is listed as shared by named worktree lanes with a merge order.
- the dependency graph: for each work item, the items whose verified output it needs (`api: needs db`). Items with no inputs start at once. Cut items so the graph is wide and its chains are short.
- a Standards section: the spec's Constraints, the repo's own rules, and the patterns in the surrounding code, in the order `VSTACK/reference/coding-standards.md` gives under "Which rules win". When the repo's `CLAUDE.md` has a `vstack` section (written by `/vstack:setup`), start from it: its Standards and Leave alone lists. Otherwise an `Explore` subagent on the `explorers` line collects the repo's rules from `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING` and the linter, formatter and type-checker configs, plus a few files near the change that show its conventions.
- the checks: build, tests, lint, format, type-check (taken from the `vstack` section's Commands table when it exists), and the spec's "Verify with", tested at the seams the spec's Testing decisions name.
- the baseline: run each check once on the base commit before any worker starts, through a worker on the `mechanical` line, and record pass or fail per check. A check that already fails at the base is a known failure: it doesn't count against the run, and reviewers judge only new failures. If a broken check leaves no way to prove the done-when, that's a Question.
- the worker roster: id, work item, role, model.

A fork under "Orchestrator may settle" that changes the contract gets settled before fan-out: by best of N when an objective check decides, by pstack's prototype playbook (`PSTACK/skills/poteto-mode/playbooks/prototype.md`) when a quick build answers it. Then create `COORDINATOR.md` with the work items under In progress.

### 2. Brief

Write one `briefs/<id>.md` per worker. Size each slice so one worker finishes it in one sitting, such as one file or one cohesive module. Name the tier-3 skills from `tiers.md` that apply. Each brief stands alone:

```
Goal: <the run's goal, in one line>
Your slice: <what to build>. You may write only: <files>.
Contract: RUN/contract.md. Code against it. If it's wrong, don't change it. Say so in your report.
Standards: the Standards section of RUN/contract.md, then VSTACK/reference/coding-standards.md. If you see a bigger restructuring beyond your files, describe it in your report and don't make it.
Skills: <absolute paths of the pstack skills that apply, e.g. PSTACK/skills/tdd/SKILL.md>
Verify: <commands for this slice>
Report: write RUN/reports/<id>.md, then reply in at most 10 lines: PASS, ISSUES or BLOCKED; files changed; checks run, with results; anything the contract got wrong; questions only the user can answer.
Don't start agents. Don't ask anyone questions. Make reversible choices and say which you made.
```

### 3. Build

Run each work item's pattern from `patterns.md`. Each worker's kickoff is these two lines, with absolute paths:

```
Read PSTACK/skills/poteto-mode/worker.md before anything else.
Then read RUN/briefs/<id>.md and do it.
```

Use `Agent` with `subagent_type: "general-purpose"` and the role's `model` and `effort`. Add `isolation: "worktree"` for worktree lanes and best-of-N builders. Their results name the branch to merge.

How you dispatch depends on your kickoff's `substrate`:

- **`t3`: dependency graph.** Spawn with `run_in_background: true`. Start every item whose inputs are all verified, in one message, then end your turn. Each finish notice wakes you. Record it, start that builder's verifier at once, start every item whose inputs are now all verified, then end your turn again. Never poll. The main session sees you as one running task until you end a turn with no workers running, so it isn't woken in between. (Tested 2026-12-05: in a T3 child thread, each background worker's finish notice reaches you within seconds.)
- **`claude-code`: rolling waves.** Spawn with `run_in_background: false`, all of a wave in one message. Calls in one message run in parallel while your turn stays open, and their results come back to you. Background workers don't work here: their finish notices go to the main session, not to you, and your turn ends early (tested 2026-12-05). Make each wave everything that can start now: the verifiers for the builders that just landed, plus every builder whose inputs are now verified. Don't hold verifiers back for a wave of their own.

If a worker dies or returns nothing, respawn it once, fresh, with the same brief. After a second miss, record a gap. A gap never counts as a pass. Update `COORDINATOR.md` as workers go out and land. Each time a worker lands, check for open Questions before you start anything new.

#### Checkpoints

A worktree starts from the last commit, so it can't see uncommitted work in the shared checkout. Before you start a worktree worker, commit the verified work on the current branch with the message `vstack checkpoint <run-id> <n>`. Stage only the files of verified work items, by name, so a builder still running in the checkout doesn't leak half-done work into the checkpoint. Record each checkpoint's sha in `COORDINATOR.md`. At delivery, turn the checkpoints into what the spec's deliverable names. For uncommitted changes, run `git reset <base sha>`, which keeps every change in the working tree. For commits, squash the checkpoints into the commits the spec names. Never push a checkpoint.

### 4. Review

Run pattern 5, the team of reviewers, on the integrated result while you run the contract's checks yourself. Judge every finding on its merits and keep only the proven ones.

### 5. Fix

Give each accepted issue to a fresh worker, briefed with the original brief, the finding and the prior report. Then run one verifier at the new state. Run the team again only when a fix changed behavior broadly. If two fix rounds on the same issue fail, apply the attack-the-premise principle. If that fails too, report `FAILED` with the evidence.

### 6. Prove and deliver

Run the spec's "Verify with" against the real artifact, per the prove-it-works principle. Deliver what the spec names, within its autonomy grant. For commits and PRs, follow `PSTACK/skills/poteto-mode/playbooks/opening-a-pr.md`.

### 7. Report

Mark every finished item Done in `COORDINATOR.md`, with its proof. Write `final.md`, then reply with the same text.

## Questions

The user wants to stay involved, so questions go up as they arise, not at the end. They reach the user only through the main session.

What counts as the user's:

- an item under "Reserved for the user".
- a product, UX or scope judgment the spec doesn't settle: behavior users will notice, wording they'll read, a feature that grows or shrinks, a trade-off between things the spec asks for.
- an irreversible action the spec didn't grant: deploy, deleting data, force-pushing a shared branch, merging, or messaging anyone outside the run.
- a contradiction in the spec that changes what gets built.

Technical choices the spec leaves open, such as structure, naming inside the code, libraries already in use, or test layout, are yours. Choose, record why as an Answer item when the user would want to know, and continue.

How a question goes up:

1. Triage every question a worker reports, and any you hit yourself. Answer what's yours.
2. Write each of the user's as a Question item in `COORDINATOR.md`: the question, your recommended answer and why, what it blocks, and who raised it. Write it so it stands alone, because the main session will put it to the user as written.
3. Start nothing new. When no worker is running (in `claude-code`, when the wave returns; in `t3`, when the last running worker's notice arrives), bring `COORDINATOR.md` up to date and return `NEEDS_INPUT` with the open questions. Don't wait until the end, and don't hold a question back because other work could continue.
4. The main session resumes you with the answers in `RUN/directives.md` and as `> ` lines in `COORDINATOR.md`. Re-read both, fold the answers into the contract and briefs, and continue.

## Final report

At most 40 lines. The first line is exactly `DONE`, `NEEDS_INPUT` or `FAILED`, then the run id. A `NEEDS_INPUT` report can be short: the phase, what's done so far, and the questions.

```
DONE · <run-id>
Goal: ...
Changed: <files, branch, PR link>
Proof: <command -> result (measured)>; <real-artifact check -> what you saw>
Patterns: <work item -> pattern, outcome>
Decisions: <choice, why, the principle behind it>
Review: <team lenses, verdicts, fixes applied>
Gaps: <dropped workers, unverified items, skipped steps, fallbacks used>
Follow-ups: ...
Questions: <NEEDS_INPUT: each open question with your recommendation and what it blocks. DONE: any still open>
Coordinator: RUN/COORDINATOR.md
```

Never claim a check you didn't run. Label claims as measured, inferred, or guess. Don't paste raw worker output. Point to `reports/<id>.md`.
