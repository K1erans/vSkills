---
name: decisions
description: "Walk the user through open decisions strictly one per message: your pick at the top, plain prose, a concrete visual when it helps, the hinge and whether it can be undone, no question widgets. Use for /vstack:decisions, 'walk me through the decisions', 'what do you need from me', or after a catch-up when the user wants to make the calls. Also how vstack's main session puts a run's questions to the user."
---

# Decisions

Walk the user through open decisions one per message, so they build the picture fast and decide in their own words, often by voice or on a phone.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`.

Everything the user decides goes through this skill: `/vstack:main`'s grilling, a run's Questions, `[product]` decisions the user may reverse, a pick between candidates, and any open calls in an ordinary chat. Where Matt Pocock's grilling asks the whole frontier in numbered rounds, ask it one question per message instead. This skill wins.

## 1. Collect and sort

Gather every open call: from this chat, from `COORDINATOR.md` Question items of open vstack runs (`~/.claude/vstack/runs/<repo>/`), or from a catch-up you just gave.

Sort before you ask. A reversible technical call with an obvious default (naming, structure, lint, test layout, two equivalent implementations) is yours, per `PSTACK/skills/principle-never-block-on-the-human/SKILL.md`: make it, and say what you chose in one line. The user's are product behavior, scope, anything that could lose or move their data, anything outward-facing, anything they reserved, and every **hard or close** call, technical ones included. Hard: one-way or expensive to undo (a data format, a public API, a new dependency, a deletion). Close: no clear winner, low confidence in your pick, or the deciding fact is one only the user knows. Ask those first, and say which it is in the opening paragraph ("This one is hard to undo" or "This is a close call").

If nothing is the user's, say so in one line and stop.

## 2. The loop

1. Open with one or two lines on where things stand, and one line per decision already made on their behalf. For a status-heavy start, use `VSTACK/skills/catchup/SKILL.md` first.
2. **One decision per message.** Never bundle two unrelated calls into one turn.
3. Order simplest first, or most time-sensitive first when one blocks more work.
4. Act on each answer at once. Confirm in one short line, then send the next decision.
5. Never re-ask a settled decision. Never use AskUserQuestion or any other question widget.

**Inside a vstack run** (main relaying `NEEDS_INPUT`): write each answer as a `> ` line under its item in `COORDINATOR.md` and to `RUN/directives.md` as it comes. Resume the orchestrator after the last answer, or sooner when an answer unblocks work the remaining questions don't touch. Read the Question item's `Hinge` and `Undo` fields for step 4 of the shape below.

## 3. The shape

1. A spacious three-line opener, with a blank line between each line:
   - `*Decision N of M*` (leave it out when there is only one)
   - `**<plain-English title>**`
   - `*My pick: **<choice>***`
2. Short connected paragraphs, the way a teammate explains a call out loud. No `Today:` / `Proposed:` / `Risk:` form fields.
3. Show the real thing when seeing beats reading: a concrete example from the user's own problem, a Mermaid diagram of the flow or the options, a compact 2 to 3 column table, a type shape, or a before and after screenshot. Don't repeat in prose what the visual shows.
4. Name the hinge and the reversibility: the one fact that would flip the pick ("Only pick B if you need X"), and whether the call is easy to undo or one-way.
5. End with a short plain question, or just stop when the pick is obvious. No `Say "1" or "2"` boilerplate.

For a decision about a branch or PR to merge, brief it first: a link, how big it is, which areas it touches, a small call-path diagram, the proof, and the risk.

### Example

````markdown
*Decision 1 of 2*

**What happens to drafts older than 30 days?**

*My pick: **Archive them***

The cleanup job needs a rule for old drafts. Deleting frees the most space, but a user who comes back after a month loses their work with no way to get it back.

| | Archive | Delete |
| --- | --- | --- |
| User can restore | Yes, from Settings | No |
| Storage saved | About 60% | About 95% |

Archiving can be switched to deleting later with one config change. Deleting can't be undone. Only pick delete if storage cost is the real problem.

Go with archive?
````

## Markdown that reads on desktop and phone

- Plain Markdown only. No custom UI blocks and no question widgets.
- No `###` headings and no `---` rules. Use bold lines and single blank lines.
- Compact tables and Mermaid diagrams are welcome. Keep table cells short.
- No `>` blockquotes, except a verbatim quote from a person. No emoji bullets, no em dashes.
- Never start a line with `#123`. Write `PR #123`. Never double-wrap inline code.
- Plain English everywhere. Translate PR numbers, hashes, flags and symbol names into what changes for the user, so they can answer cold.

---

Built on Kit Langton's `decisions` skill ([skills.kitlangton.com](https://skills.kitlangton.com/)), with pstack's never-block-on-the-human triage and vstack's run ledger.
