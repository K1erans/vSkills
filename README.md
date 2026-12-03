# vSkills

Two Claude Code plugins in one local marketplace (`vskills`):

- **`pstack/`** is Lauren Tan (poteto)'s [pstack](https://github.com/cursor/plugins/tree/main/pstack), the Claude Code build from `cursor/plugins` at `harness/pstack/claude-code`. It is vendored unchanged. `pstack/UPSTREAM` records the commit. MIT, see `pstack/LICENSE`.
- **`vstack/`** is the three-tier workflow on top of pstack.

## The workflow

```
you <-> main session --handoff--> orchestrator --briefs--> workers
             ^                         |    ^                  |
             +-- final report/question +    +-- results stop --+
```

1. **Spec in the main chat.** Type `/vstack:main`, then describe the work. Main asks only what is yours to decide and gathers codebase facts through subagents.
2. **Handoff.** Main writes `~/.claude/vstack/runs/<repo>/<run-id>/handoff.md` and shows you a summary. Your go dispatches it.
3. **Compact.** Main gives you a `/compact ...` line to paste. The handoff holds the spec, so the chat can drop it.
4. **Talk through main.** One orchestrator per run (Opus 5.5, xhigh) writes a contract and worker briefs and fans out builders. It runs reviewers alongside its own checks, then sends fixes to fresh workers. Worker results stop at the orchestrator. Main wakes once, for the final report, checks one decisive thing, and answers you. It wakes earlier only for a question that is yours to answer.

Main sees every tier without waking anything:

- `RUN/status.md` has the live worker table.
- `briefs/`, `reports/` and `final.md` sit in the same folder.
- In T3, each tier is a child thread you can open. In plain Claude Code, each tier is a subagent transcript.

In T3 Code, the orchestrator is a `delegate_task` child thread. In plain Claude Code, it is the `vstack:orchestrator` background subagent. Workers are native `Agent` subagents under the orchestrator.

pstack works on its own too. `/pstack:poteto-mode` runs a task in the current chat, and `/pstack:poteto-help` lists everything else.

## Models

Everything runs on Claude:

| tier | model |
|---|---|
| main session | Opus 5.5 xhigh. This is the CLI default in `~/.claude/settings.json`. In T3, pick it per thread. |
| orchestrator | Opus 5.5 xhigh |
| builders, reviewers | Sonnet 5.5 high |
| explorers, mechanical edits, verifiers | Haiku medium |

Two always-loaded rule files hold the worker models. `~/.claude/rules/vstack-models.md` sets the tier roles. `~/.claude/rules/pstack-models.md` sets pstack's own roles and panels. `/pstack:setup-pstack` rewrites `pstack-models.md`, so restore its lines after running it.

## Install and update

```bash
claude plugin marketplace update vskills
claude plugin install pstack@vskills
claude plugin install vstack@vskills
```

To refresh pstack from upstream, run `scripts/sync-pstack.sh [ref]`, then `claude plugin update pstack@vskills`. Keep your own changes in `vstack/`, because the sync replaces `pstack/` wholesale.

The previous `engineering` plugin (v0.5.0) is archived at `~/projects/vSkills-archive/engineering-0.5.0-2026-12-03.tar.gz`.
