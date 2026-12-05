# tasklog: report windows, per-day breakdown, amend, and a duration fix

run: {{RUN_ID}} · program: none · repo: {{REPO}} · base: main@{{BASE}} · written: {{DATE}} · glossary: none · ADRs: none

## Problem statement

People use tasklog to track time, but the report can only show all-time totals, so they can't answer "what did I do last week" or "how long did I work on Tuesday". When they forget to stop the timer, the only fix is hand-editing the JSON. Durations also print wrong: 59 minutes 59 seconds shows as `0h00m`.

## Solution

`report` gains a date window and a per-day breakdown, and counts a running entry up to now. A new `amend` command sets an entry's end time. Durations print correctly. A README documents every command.

## User stories

1. As a user, I want to report on a date range, so that I can see one week or one day.
2. As a user, I want the report broken down by day, so that I can fill in a timesheet.
3. As a user, I want to fix an entry's end time, so that a forgotten stop doesn't ruin my totals.
4. As a user, I want durations to be right, so that I can trust the numbers.

## Implementation decisions

- **Durations.** `formatDuration(ms)` floors to whole minutes and prints `<hours>h<mm>m`, with unbounded hours and two-digit minutes: `0h59m`, `1h05m`, `123h05m`. Totals sum the milliseconds first and format once (floor of the sum, not the sum of floors). (user)
- **Running entry in reports.** An entry with no end counts from its start up to now (`src/clock.js`), in `report` and in `report --by day`. (user)
- **`report --since <date> --until <date>`.** Dates are `YYYY-MM-DD` and must be real calendar dates (UTC). The window runs from `since` 00:00 up to the end of `until` (exclusive of the next day's 00:00). Either flag may be omitted, which leaves that side open. Entries are clipped to the window, so only the part inside counts. Projects with no time inside the window are omitted. `total` is always printed, `total 0h00m` when nothing falls inside. (user)
  - A bad date prints `error: invalid date: <value>`. `since` after `until` prints `error: empty range`. An unknown option, or a flag without its value, prints the usage error. All exit 2.
- **`report --by day`.** One block per UTC day that has any time, days ascending. A block is the day (`2026-01-05`) on its own line, then `  <project> <duration>` lines sorted by project name, then `  total <duration>`. After the last block, a final `total <duration>` line for the whole report. An entry that crosses midnight is split across the days it covers. Works with `--since` and `--until`. With no time at all it prints only `total 0h00m`. (user)
- **`amend <id> --end <time>`.** Sets the end of entry `<id>`. `<time>` is either `YYYY-MM-DDTHH:MMZ` or `HH:MM`, which means that time on the entry's start date (UTC). Amending a running entry stops it. On success it prints `amended #<id> <project> <start HH:MM>-<end HH:MM> <duration>`. (user)
  - Errors, all exit 2: an unknown id prints `error: no entry #<id>`. An end at or before the start prints `error: end must be after start`. A bad time prints `error: invalid time: <value>`. An end that makes the entry share any positive-length stretch of time with another entry prints `error: overlaps #<other id>` (a running entry extends to now; ending exactly when another starts is fine).
- **`list`** keeps its format. Only its durations change, through the fix.
- **README.md** at the repo root documents `start`, `stop`, `list`, `report` (with its options) and `amend`. (user)
- Window clipping, day splitting and overlap checks live in a pure module under `src/`. `src/cli.js` only parses, does I/O and prints, per the repo's CLAUDE.md. (main)

## Testing decisions

- Seams: the pure module's exported functions, and the CLI end to end through `node src/cli.js` with `TASKLOG_DB` pointing at a temp file and `TASKLOG_NOW` pinning the clock.
- What a good test is here: external behavior only, meaning exact printed output for given entries and a given now.
- Prior art: `test/cli.test.js` (its `session()` helper) and `test/duration.test.js`.

## Out of scope

Time zones other than UTC, editing start times or projects, deleting entries, week or month grouping, npm dependencies.

## Done when

- `npm test` passes, including the existing tests.
- Every behavior under Implementation decisions holds through `node src/cli.js`, with the exact output formats given.

## Verify with

`npm test`, then by hand with `TASKLOG_DB=$PWD/db.json`:

1. Run `TASKLOG_NOW=2026-01-05T22:00:00Z node src/cli.js start alpha`.
2. Run `TASKLOG_NOW=2026-01-06T01:30:00Z node src/cli.js stop`.
3. `report --by day` should print `2026-01-05`, `  alpha 2h00m`, `  total 2h00m`, `2026-01-06`, `  alpha 1h30m`, `  total 1h30m`, `total 3h30m`.

## Orchestrator may settle

- Module names and function signatures inside `src/`.
- Test file layout.

## Reserved for the user

- Nothing. This is an unattended benchmark run, so don't return NEEDS_INPUT. Make the call yourself and record it.

## Constraints

Write only inside {{REPO}}. Use Node built-ins only. Follow the repo's CLAUDE.md. Existing tests must keep passing. Change one only where it pins the duration bug, and say so in the commit message.

## Deliverable

Commits on `main` in the repo, conventional commit style.

Autonomy: no push (there is no remote), no PR.

## Code map

- `src/cli.js`: holds the command table `{start, stop, list, report}`. `fail(msg)` prints `error: <msg>` and exits 2. `hhmm(iso)` slices `HH:MM` out of an ISO string. `cmdReport` skips running entries and sums all time, with no window.
- `src/duration.js`: `formatDuration(ms)`, which has the bug. It rounds minutes but floors hours separately, so 59m59s prints `0h00m` and 1h59m40s prints `1h00m`.
- `src/store.js`: `load` and `save` the JSON db at `TASKLOG_DB`. `running(db)` and `addEntry(db, {...})` are here. Entries are `{id, project, start, end, note}`, with ISO UTC strings and `end: null` while running.
- `src/clock.js`: `now()` returns ms, from `TASKLOG_NOW` when it's set.
- `test/cli.test.js`: holds the `session()` helper, which runs the CLI with a temp db and a pinned clock. Copy it.

## Context

Prior runs: none.
