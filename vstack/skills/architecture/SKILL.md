---
name: architecture
description: Scan the codebase for deepening opportunities (shallow modules, leaky seams, hard-to-test code), show them as a visual report in this thread, grill the user through the one they pick, then spec it and run it as a vstack run. Wraps Matt Pocock's improve-codebase-architecture and codebase-design. Use for /vstack:architecture.
disable-model-invocation: true
---

# Architecture

Find where the codebase's structure causes friction, let the user pick what to fix, and turn the pick into a vstack run.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. `MATT` is `VSTACK/mattpocock`. Read `PSTACK/docs/harness/claude-code.md` and `VSTACK/reference/tiers.md` once per session.

Read `MATT/skills/improve-codebase-architecture/SKILL.md`, `MATT/skills/codebase-design/SKILL.md` and `VSTACK/skills/api-design/SKILL.md`, and follow them with the changes below. Use codebase-design's terms exactly: module, interface, depth, seam, adapter, leverage, locality.

## Changes to improve-codebase-architecture

- **"Call the Skill tool with X"** means read `MATT/skills/X/SKILL.md` and follow it.
- **Explore.** Run the codebase walk as Mode 2 (audit) of `VSTACK/skills/api-design/SKILL.md`, in place of improve-codebase-architecture's single explorer. Its workers run on the `reviewers` line of `~/.claude/rules/vstack-models.md` (default `opus medium, sonnet medium`, taken in turn), because spotting shallow modules takes judgment. Use the swarm's output folder `~/.claude/vstack/reports/<repo>/architecture-<YYYYMMDD-HHMM>/`. The candidates are its ranked refactors.
- **Report.** Build the HTML report per `MATT/skills/improve-codebase-architecture/HTML-REPORT.md`. Save it to `~/.claude/vstack/reports/<repo>/architecture-<YYYYMMDD-HHMM>.html`, outside the repo. Show it in this thread instead of opening a browser: in T3, use `html_preview` and then `html_render`. Elsewhere, give the absolute path. The user shouldn't have to leave the thread.
- **Pick.** Put the pick to the user as one decision per `VSTACK/skills/decisions/SKILL.md`, not with AskUserQuestion: your top candidate as the pick, the others in a compact table (candidate, what gets deeper, what it touches), and the hinge that would make another one better.
- **Design it twice.** Run the parallel interface-design subagents on the `reviewers` line, all in one message.

## After the grilling

When the grilling loop ends with the user confirming a shared understanding, the work is a normal vstack task. Continue with `VSTACK/skills/main/SKILL.md` from step 2 (Spec): write the spec, get the user's go, dispatch the orchestrator, and act as the main session from then on. Put the chosen candidate's before and after diagram in the spec's Context as a pointer to the report.

If the user picks nothing or stops after the report, end there. The report stays in `~/.claude/vstack/reports/<repo>/` for later.
