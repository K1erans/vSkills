# <run-id> · <title>

phase: <frame | build | check | fix | deliver | done> · updated: <local time> · now: <what is running, one clause> · orchestrator: <link or agent id>

The run's ledger between the orchestrator and the main session. The user doesn't open it: main relays every Question and Answer to them. Main records each answer as a `> ` line under its Question and checks the box. It checks an Answer box once it has told the user.

## Question

Questions for the user. The orchestrator stops once its running workers finish, main asks them one per message (`VSTACK/skills/decisions/SKILL.md`), and the answers resume the run. Write each in plain English so it stands alone. Main never answers a `[hard]` or `[close]` item itself.

- [ ] Q1 · <[hard] | [close] | [product] | [scope]> <question>. Recommend: <answer>, because <reason>. Hinge: <the one fact that would flip the pick>. Undo: <easy | one-way>. Blocks: <what waits on it, or "nothing yet">. From: <worker id | orchestrator>
  <optional: a short example, a 2 to 3 column table, or a Mermaid diagram of the options>
  >

## Answer

For the user to hear: a decision made on their behalf, a best-of-N pick, a finding worth knowing. Written when the decision is made. `[product]` marks one users will notice; main puts those to the user first. Before writing an item, the orchestrator tests it (reserved for the user? users notice? hard or close? hedged wording?); a yes makes it a Question. Main re-runs the test on every item.

- [ ] A1 · <[product] if users will notice> <what>. Why: <reason or principle>. Evidence: <path or command>

## In progress

- [ ] <work item> · <builder+verifier | lanes | best-of-N | reviewers> · <worker ids> · <state>

## Done

- [x] <work item> · proof: <command> -> <result> · report: reports/<id>.md

## Workers

| id | role | pattern | slice | model | handle | state | verdict |
|---|---|---|---|---|---|---|---|
| b1 | builder | lanes | src/engine.js | opus medium | <agent id> | done | PASS |
