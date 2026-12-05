# cronx: full cron syntax, time zones and daylight saving

run: {{RUN_ID}} · program: none · repo: {{REPO}} · base: main@{{BASE}} · written: {{DATE}} · glossary: none · ADRs: none

## Problem statement

`cronx` only understands `*` and single numbers, so `*/15 9-17 * * MON-FRI` is rejected. `next_run` adds minutes to a wall clock, so it gives wrong answers across daylight-saving changes. It steps one minute at a time, so a rare schedule takes seconds, and one that fires less than once a year raises an error.

## Solution

`parse` accepts standard cron syntax: lists, ranges, steps, month and weekday names, and `@` macros. `next_run` evaluates schedules in the wall-clock time of the zone it is given, follows clear rules when clocks change, and is fast for every schedule. A new `upcoming` returns several runs at once. The README documents the syntax and the rules.

## User stories

1. As a developer, I want `*/15 9-17 * * MON-FRI`, so that I can write ordinary cron schedules.
2. As an operator in New York, I want a 02:30 daily job to behave predictably on the days the clocks change, so that it never runs twice and the skip is documented.
3. As a developer, I want `0 0 29 2 *` to return the next leap day quickly, so that rare schedules work.

## Implementation decisions

- **Fields.** Five fields separated by any run of spaces or tabs, with leading and trailing whitespace ignored: minute 0-59, hour 0-23, day of month 1-31, month 1-12, day of week 0-7, where both 0 and 7 mean Sunday. (user)
- **Field syntax.** A field is a comma-separated list of items. Each item is one of:
  - `*`, meaning the field's whole range. For day of week, that is 0-6.
  - a number `n`;
  - a range `a-b` with `a <= b`, both ends included;
  - any of those followed by `/s`, a step of `s >= 1`. `*/s` and `a-b/s` take every `s`-th value starting at the range's first value. `a/s` means `a` up to the field's maximum, every `s`-th value.
  - Numbers are plain decimal digits; leading zeros are allowed. (user)
- **Names.** Months `JAN`-`DEC` and weekdays `SUN`-`SAT` may be used wherever a number may in their own field, including as range ends. Names and macros are case-insensitive. (user)
- **Day of week 7.** 7 is stored as 0. `Schedule.weekdays` never contains 7.
- **Macros.** An expression may instead be one of `@yearly` and `@annually` (`0 0 1 1 *`), `@monthly` (`0 0 1 * *`), `@weekly` (`0 0 * * 0`), `@daily` and `@midnight` (`0 0 * * *`), and `@hourly` (`0 * * * *`). Any other `@` word is an error. (user)
- **Day matching.** A day-of-month or day-of-week field is *restricted* unless its text begins with `*`. When both are restricted, a day matches if either field matches it. Otherwise a day must match both. This is the classic cron rule, `*/2` included. (user)
- **`Schedule`** keeps its five `frozenset[int]` attributes (`minutes`, `hours`, `days`, `months`, `weekdays`) with every allowed value.
- **Errors.** Every parse error is a `CronError`, which stays a subclass of `ValueError`.
  - A field error's message starts with the field's name and a colon: `minute: `, `hour: `, `day of month: `, `month: `, `day of week: `. This covers out-of-range numbers, reversed ranges, a step of 0, empty list items, names in the wrong field, and anything else that isn't valid syntax.
  - The wrong number of fields gives a message that contains `5 fields`.
- **`next_run(expr, after)`** takes an expression string or a `Schedule` and a timezone-aware `datetime`.
  - A naive `after` raises `ValueError`.
  - It returns the first run strictly after `after`, as a `datetime` in `after`'s time zone, with seconds and microseconds 0. "Strictly after" compares real instants, not wall-clock readings.
  - The schedule is matched against the wall-clock time in `after`'s zone. Any `tzinfo` works, including `datetime.timezone` fixed offsets and `zoneinfo.ZoneInfo`.
  - **Clocks spring forward:** a wall-clock time that doesn't exist that day is skipped. It doesn't move to another time. (user)
  - **Clocks fall back:** a wall-clock time that occurs twice runs only at its first occurrence. (user)
  - If the schedule has no run in the 8 years after `after`, it raises `CronError` with a message containing `no run`.
  - Every call returns in well under a second, including for leap-day schedules and schedules that never run. (user)
- **`upcoming(expr, after, count)`** returns a list of the next `count` runs, each strictly after the one before, with the same rules as `next_run`. `count` must be an `int` of at least 0, or it raises `ValueError`. Export it from `cronx`.
- **README.md** documents the syntax, the day-matching rule, the daylight-saving rules, `next_run`, `upcoming` and `CronError`. (user)

## Testing decisions

- Seams: `cronx.parse`, `cronx.next_run` and `cronx.upcoming`, called directly. Use `zoneinfo.ZoneInfo("America/New_York")` for daylight-saving cases.
- What a good test is here: external behavior only. Check returned instants by converting to UTC.
- Prior art: `tests/test_schedule.py`.

## Out of scope

Seconds or year fields, `L`, `W`, `#` and `?`, `@reboot`, running jobs, and reading the system clock.

## Done when

- `python3 -m unittest discover -s tests -t .` passes, including every existing test.
- Every behavior under Implementation decisions holds through `parse`, `next_run` and `upcoming`.
- README.md documents the API and rules.

## Verify with

1. Run the test command.
2. In Python, with `ny = ZoneInfo("America/New_York")`:
   - `upcoming("30 2 * * *", datetime(2027, 3, 13, 12, 0, tzinfo=ny), 2)` returns 2027-03-15 02:30 and 2027-03-16 02:30, because 02:30 doesn't exist on 2027-03-14.
   - `upcoming("30 1 * * *", datetime(2027, 11, 6, 12, 0, tzinfo=ny), 2)` returns 2027-11-07 01:30 EDT (05:30 UTC) and 2027-11-08 01:30 EST (06:30 UTC). The EST 01:30 on the 7th is skipped.
   - `next_run("0 0 29 2 *", datetime(2097, 3, 1, tzinfo=timezone.utc))` returns 2104-02-29 00:00 UTC in well under a second.

## Orchestrator may settle

- Internal structure and algorithm.
- Test file layout.

## Reserved for the user

- Nothing. This is an unattended benchmark run, so don't return NEEDS_INPUT. Make the call yourself and record it.

## Constraints

- Write only inside {{REPO}}.
- Standard library only.
- The existing tests must keep passing unchanged.

## Deliverable

Commits on `main` in the repo, conventional commit style.

Autonomy: no push, no PR.

## Code map

- `cronx/schedule.py`: `FIELDS` lists names and ranges. `_field` parses one field. `parse` splits and builds a `Schedule`. `Schedule.matches(dt)` checks one wall-clock minute. `next_run` steps one minute at a time with wall-clock `timedelta` addition for up to a year.
- `cronx/__init__.py` exports the API.
- `tests/test_schedule.py` holds the existing tests.

## Context

Prior runs: none.
