---
name: catchup
description: "Catch the user up in three seconds of plain English: open vstack runs, this chat since their last message, or recent work on a topic. Theme-grouped, deltas only, phone-safe Markdown, and every item waiting on them. Use for /vstack:catchup, 'catch me up', 'where are we', 'what's left', 'open threads', 'status'."
---

# Catch up

Catch the user up and list everything waiting on them. Read-only: change no code, start no run, post nothing.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. Read `PSTACK/skills/ketchup/SKILL.md` once per session for what to gather and how to write the waiting items. This skill wins wherever the two disagree. Keep the status short, and still give every call waiting on the user its own line.

## 1. Scope

Take the scope from the user's words. With none, cover open runs if there are any, then this chat.

| Scope | How |
|---|---|
| **Runs** | List run folders in `~/.claude/vstack/runs/<repo>/`, where `<repo>` is this checkout's folder name. A run is open when it has no `final.md`, or when its `COORDINATOR.md` has an unchecked Question or Answer. For each open run, read `COORDINATOR.md` and `run.md`: the phase, what's done with its proof, and every open Question with its recommendation. |
| **This chat** | Gather per ketchup: your work since the user's last message, subagent reports, the current state of every PR, CI run or agent the chat touched. Check each number against its source. |
| **A topic or "my recent work"** | Follow `PSTACK/skills/recall/SKILL.md`. Run its history subagents on the `workers` line (`explorers` in an older file) of `~/.claude/rules/vstack-models.md` (default `opus medium`). Include runs whose spec mentions the topic. |

## 2. The reply

- **Three-second orientation.** Lead with one bold headline and a short italic window or count joined by `·` (`**Search rebuild is on track** · *2 runs, nothing stuck*`). Then the single biggest win or blocker in one or two plain sentences.
- **Group by theme, never worker by worker.** With 4 or more runs, lanes, PRs or workers in flight, group them into 2 or 3 plain-English goals with counts (`Speed (3)`, `Fixes (2)`). With 2 or 3 runs, a one-line-per-run table is fine.
- **Status that reads at a glance.** A few one-line bullets, each a change the user would act on or want to know. The "Waiting on you" list comes after and is never shortened to fit.
- **Deltas only.** Say what changed since the user's last check-in. Collapse what didn't into one italic line (*4 other items unchanged*).
- **No internal exhaust.** Leave out run ids, worker ids, branch names, hashes, model labels, `file:line` paths and symbol names. Keep them to hand for when the user drills in. An open Question's run id and Q id are the exception, because the answer has to land on it.
- **0 or 1 inline code token per bullet,** preferably none.
- **Checkboxes only for real tracking items.** A healthy fleet with nothing needing the user gets plain bullets or a compact table.
- **Tables and Mermaid when they beat prose.** Tables for before and after numbers or side-by-side runs, 2 or 3 columns. Mermaid for what unblocks what. Never draw a status list.
- **Ketchup's voice.** Plain words, what changed for the user, not how. "The tests pass", not "CI is green".
- **All clear is one line.** `**All clear.** Nothing needs you. <the one fact that matters>.`
- **Depth on demand.** Expand one item when the user asks. For a big audit or a multi-run breakdown, keep the reply short and link one page with the detail.

End with a list headed **Waiting on you**, one line per item, each answerable from the reply alone: the call, your pick, and why. Never collapse these into a count.

Markdown rules: plain Markdown, bold labels instead of `###` headings, no `---`, no `>` except quotes, no emoji bullets or em dashes, `PR #123` and never a bare `#123` at line start, and lists or blank lines for breaks, never stacked bare `Label: value` lines.

### Example

```markdown
**Checkout rewrite is moving** · *3 runs, 9 items landed since this morning*

Card payments now retry safely, so a dropped connection can no longer charge twice.

**In flight**
- **Payments (2):** refunds and the receipt email.
- **Cleanup (1):** removing the old cart code.

**Waiting on you**
- [ ] **Old receipts:** keep them in the new format or leave them as they are? My pick: leave them, because rewriting touches 40k stored rows. Run checkout-payments, Q2.
```

## 3. Answers

When the user wants to work through the waiting items, switch to `VSTACK/skills/decisions/SKILL.md`: one decision per message, your pick first. When the user answers a run's Question, write the answer as a `> ` line under that item in `COORDINATOR.md` and append it to that run's `directives.md`. Then, if the run is parked on that question, resume its orchestrator per `VSTACK/skills/main/SKILL.md` step 6, or tell the user to answer in the run's main session.

---

Built on Kit Langton's `catch-up` skill ([skills.kitlangton.com](https://skills.kitlangton.com/)) and pstack's `ketchup` and `recall`.
