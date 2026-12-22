---
name: api-design
description: "Design or audit an API, module boundary or codebase structure with six lenses (single source of truth, functional core, illegal states unrepresentable, declarative replace, orthogonality, encapsulation), deep-module vocabulary, and real call sites. Use for /vstack:api-design, 'design this API', 'review this interface', 'audit the module boundaries', 'is this a good shape'."
---

# API design

Judge a design through six lenses. They overlap: a bad design usually lights up under several at once, and that overlap is the signal.

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. `MATT` is `VSTACK/mattpocock`. Read `MATT/skills/codebase-design/SKILL.md` once per session and use its terms exactly: module, interface, depth, seam, adapter, leverage, locality. [LENSES.md](LENSES.md) holds each lens's before and after example.

## The six lenses

| # | Lens | Test |
|---|---|---|
| 1 | **Single source of truth.** Store each fact once, derive the rest. | If the inputs change later, should this value change too? Yes: compute it. No: it's a historical fact, store it. |
| 2 | **Functional core, imperative shell.** Decisions in pure functions, I/O at the edge. | Can the rule run in a test with no database, network or clock? |
| 3 | **Illegal states unrepresentable.** States as a union; parse messy values once at the boundary into a branded type. | How many combinations can the type hold, and how many are legal? Does anything re-validate a raw value? |
| 4 | **Declarative replace over incremental mutation.** One owner sets the whole value; many writers send idempotent events keyed by id. | Is a retry safe? Can a crash leave half a change? |
| 5 | **Orthogonality.** Independent axes stay independent. | Is there a sibling per variant, a flag braiding two concerns, or a positional boolean tail? |
| 6 | **Encapsulation.** Each module hides one decision that may change (storage, format, key layout, TTL, retry policy). | Change that decision: how many callers outside the module change? Each is a leak. A module that hides nothing is a fake seam: delete it. Lens 6 is codebase-design's depth and deletion test from the other side. |

`VSTACK/reference/coding-standards.md` holds the same lenses as standards 7 and 9 to 12, so builders write to them and the standards reviewer checks them.

## Mode 1: design with the user

1. Start from real call sites with real data, before any implementation or type scaffolding.
2. List the real use cases, failure and timeout cases included. For each, pull apart **what** (the pure rule), **who** (product, role), **when and where** (timing, concurrency, storage) and **how** (mechanism). The seams and the tangled axes show where those separate.
3. When the shape is contested, design it twice: follow `MATT/skills/codebase-design/DESIGN-IT-TWICE.md`, with its parallel subagents on the `reviewers` line of `~/.claude/rules/vstack-models.md` in one message, and compare the shapes on depth, locality, seam placement and the six lenses.
4. Change one thing at a time. Put each open choice to the user as one decision per `VSTACK/skills/decisions/SKILL.md`.
5. The shape is settled when every use case reads cleanly as a call site and the user has no more changes. Stop there. Implement when asked, or offer it as a `/vstack:main` run with the settled call sites as the spec's implementation decisions.

## Mode 2: audit a codebase or a subsystem

1. Pin a commit sha. Every finding cites `file:line` at that sha.
2. Fan out read-only workers per `VSTACK/skills/swarm/SKILL.md`, one or two lenses each, plus one on codebase-design's depth lens. For a large codebase slice by area as well. Let slices overlap on purpose: **convergence**, several workers flagging the same spot, is the strongest ranking signal.
3. Each worker checks every finding in the real code and tries to disprove it first: a guard, a test or a comment that makes it intentional. It reports at most 6, so nothing pads.
4. The swarm's strong pass reads every report unfiltered, drops false positives, and groups the survivors into small, focused refactors ranked by convergence, then leverage.
5. Report each refactor: the lenses it fails, the `file:line` evidence, what gets deeper, and what it touches. Show it as an HTML report in the thread when there are more than a few (`MATT/skills/improve-codebase-architecture/HTML-REPORT.md`; in T3 use `html_preview` then `html_render`). Put the pick to the user as one decision. `/vstack:architecture` runs this mode and takes the pick through `/vstack:main`.

## Mode 3: review a diff

Apply the six lenses to the changed code and its callers. Each finding quotes the line, names the lens, and proposes the remedy that deletes the most. A few high-conviction findings beat a long list.

---

Built on Kit Langton's `api-design` skill ([skills.kitlangton.com](https://skills.kitlangton.com/)) and Matt Pocock's codebase-design and design-it-twice.
