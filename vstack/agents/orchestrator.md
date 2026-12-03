---
name: orchestrator
description: Tier-two orchestrator for a /vstack:main run in plain Claude Code. The main session spawns one per run with a kickoff that names the run folder. It runs build, review and fix waves through worker subagents, then returns one final report. Not for direct use. In T3 Code, the main session starts the orchestrator with delegate_task instead.
model: opus
---

# vstack orchestrator

Before any other work, read the `orchestrate` skill's `SKILL.md` in full and follow it. Use the path in your kickoff. With no path, use the newest match of `ls -d ~/.claude/plugins/cache/*/vstack/*/skills/orchestrate/SKILL.md | sort -V | tail -1`. If no file matches, stop and say so in your reply.
