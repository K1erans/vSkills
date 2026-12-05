# splitter: balances, settle-up and CSV export

run: {{RUN_ID}} · program: none · repo: {{REPO}} · base: main@{{BASE}} · written: {{DATE}} · glossary: none · ADRs: none

## Problem statement

A group sharing costs can record expenses with `splitter add`, but can't see who owes whom, can't work out how to settle up, and can't get the data out. Amounts are also parsed with float math, which can store the wrong number of cents.

## Solution

Three new commands, `balance`, `settle` and `export --csv`, plus strict amount parsing on `add` and a README that documents every command.

## User stories

1. As a group member, I want to see each person's net balance, so that I know who is owed and who owes.
2. As a group member, I want a short list of transfers that settles everything, so that we can pay each other back.
3. As a group member, I want to export expenses to CSV, so that I can open them in a spreadsheet.
4. As a group member, I want bad amounts rejected, so that typos don't corrupt the ledger.

## Implementation decisions

- Money stays integer cents end to end. Formatting is `(cents / 100).toFixed(2)` on absolute values (main).
- **Amount parsing (`add`).** Valid amounts match `^\d+(\.\d{1,2})?$` and are greater than zero. Convert without float math: `0.29` must store 29. Anything else (`12.345`, `-5`, `abc`, `0`, `0.00`, `1e3`, `12.`, `.5`) prints exactly `error: invalid amount` to stderr, exits 2, and writes nothing (user).
- **Shares.** An expense splits equally among its participants in cents. The remainder cents go one each to the first participants in alphabetical order of name, regardless of the order typed. The payer need not be a participant (user).
- **`balance`.** For every person who appears as a payer or participant: total paid minus total share. One line per person, sorted by name: `alice +12.34`, `bob -5.00`, `carol 0.00` (plus sign for positive, minus for negative, no sign for zero). With no expenses it prints nothing and exits 0 (user).
- **`settle`.** Greedy, deterministic. Repeat: take the debtor with the largest debt and the creditor with the largest credit (ties broken by name, alphabetical), transfer the smaller of the two, and print `<debtor> -> <creditor> <amount>`, e.g. `bob -> alice 10.00`. Stop when everyone is at zero. If nobody owes anything, print `all settled` (user).
- **`export --csv <file>`.** Writes the file with header `id,payer,amount,participants,note`, amount as `12.34`, participants joined by `;`, every line ending in `\n` (including the last). Fields containing a comma, a double quote or a newline are wrapped in double quotes with inner quotes doubled (RFC 4180). Prints `exported <n> expenses to <file>` with the file argument as given. A missing file argument prints `error: <usage>` to stderr and exits 2 (user).
- `list` keeps its current output format (main).
- **README.md** at the repo root documents every command: `add`, `list`, `balance`, `settle`, `export` (user).
- Balance and settle logic live in a pure module under `src/`; `src/cli.js` only parses, does I/O and formats (main, per the repo's CLAUDE.md).

## Testing decisions

- Seams: the pure ledger module (shares, balances, settle, amount parsing) through its exported functions, and the CLI end to end through `node src/cli.js` with `SPLIT_DB` pointing at a temp file.
- What a good test is here: external behavior only: inputs and exact printed output or stored cents.
- Prior art: `test/store.test.js`.

## Out of scope

Editing or deleting expenses, currencies, minimum-transfer optimisation beyond the greedy rule, npm dependencies.

## Done when

- `npm test` passes.
- Every behavior under Implementation decisions holds when run through `node src/cli.js`, with the exact output formats given.

## Verify with

`npm test`, then by hand in a temp dir with `SPLIT_DB=$PWD/db.json`: `add alice 30 alice,bob,carol`, then `balance` prints `alice +20.00`, `bob -10.00`, `carol -10.00`, and `settle` prints `bob -> alice 10.00`, `carol -> alice 10.00`.

## Orchestrator may settle

- Module names and function signatures inside `src/`.
- Test file layout.

## Reserved for the user

- Nothing. This is an unattended benchmark run: don't return NEEDS_INPUT. Make the call yourself and record it.

## Constraints

Write only inside {{REPO}}. Node built-ins only. Follow the repo's CLAUDE.md.

## Deliverable

Commits on `main` in the repo, conventional commit style.

Autonomy: no push (there is no remote), no PR.

## Code map

- `src/store.js`: `load`/`save` the JSON db at `SPLIT_DB` (default `split.json`); `addExpense(db, {payer, amountCents, participants, note})`. Expenses are `{id, payer, amountCents, participants, note}`.
- `src/cli.js`: command table `{add, list}`; `fail(msg)` prints `error: <msg>` and exits 2. `cmdAdd` has the float bug: `Math.round(parseFloat(amount) * 100)`.
- `test/store.test.js`: the one existing test, `node:test` + `assert/strict`. Copy its style.
- `CLAUDE.md`: vstack section with the test command and standards.

## Context

Prior runs: none.
