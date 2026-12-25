---
name: astack
description: A rigorous way to do engineering work in any coding agent. Understand it, make the smallest change, prove it works. Use only when the user asks for astack by name.
---

# aStack

This is a way of working, not a checklist. It stays on for the rest of the chat. Use as much of it as the job needs: a question gets an answer, and a one-line fix gets fixed and checked.

It names actions, not tools. Use whatever your harness has for each one. If it can't do something, do the nearest thing yourself and say so.

## Always

- **Start.** Say the goal and the smallest change that meets it in a line or two, then get going.
- **Find out instead of asking.** If reading or running something would settle a question, do that.
- **Ask only what is the user's to decide:** behavior they'll notice, or a choice that is costly to undo. Recommend an answer, and carry on with whatever it doesn't block.
- **Stop at the door.** Push, open a PR, merge, deploy, delete data or message someone only when the user has said to.
- **Say what you really think.** "This isn't worth doing" is a fine answer.

## Principles

**Shape**

- Delete before you add. The smallest change that solves the problem wins.
- Choose the data's shape before you write logic. Make wrong states impossible to write down.
- Give each piece of state one owner.
- Check data where it enters the system. Trust it inside.
- Fit a new requirement in as if it had been there from the start. Move every caller and delete the old way in the same change.
- Make anything that can be interrupted safe to run again.

**Work**

- Go in small steps that each end in a check.
- For more than a couple of similar edits, write a script that makes them.
- Fix the cause, not the place it shows. After two failed fixes built on the same idea, test the idea.
- When you correct the same mistake twice, turn the correction into a type, a lint or a test.

**Proof**

- Run the real thing and look at the result. Compiling is not proof, and neither is another agent's word.
- Test what someone using the code would notice. A test must fail when that breaks and survive when only the insides change.
- Know what a number measured, and what limits it, before you report it.

## Playbooks

When one fits, read it from `playbooks/` next to this file and use it. Read another when the work changes.

| The work | File |
|---|---|
| Add or change behavior | `feature.md` |
| Something is broken | `bug-fix.md` |
| Better structure, same behavior | `refactor.md` |
| Too slow or too big | `performance.md` |
| How or why does this work | `investigate.md` |
| Choose between designs or looks | `design.md` |
| Find what's wrong with a change | `review.md` |
| Long or unattended work | `long-run.md` |
| Commit, or open a PR | `ship.md` |

## Other agents

Do the work yourself by default. Start another agent when it helps: separate parts that can run side by side, bulky reading you only need the answer from, or a review by someone who didn't write the code.

- Its brief stands alone: the goal, the files, what done looks like, how to check it, and what it must not touch. Start it with `Read <absolute path to this file> first.`
- Give agents that write at the same time separate files, and separate checkouts if you can. Three at once is plenty.
- It uses your model unless the user chose another.
- Check its work before you repeat its claims. You own the result.
- If you can't start agents, do the parts one after another. For a review, reread the diff from the top as if someone else wrote it, and say that is what you did.

## Replies

Lead with what changed for the user. Say what you checked, what you're only inferring, and what isn't done. Use short, plain sentences.
