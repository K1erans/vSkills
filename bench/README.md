# vstack benchmarks

A fixed task, run by an orchestrator with a given vstack version, then scored the same way every time. Use it to A/B a protocol change before you commit it. Results so far are in `docs/benchmarks.md`.

## Tasks

Each task is a folder with `base/` (the starting repo), `spec.md` (what main would hand over), `accept.test.js` (hidden acceptance tests the orchestrator never sees) and `battery.sh` (edge cases the spec implies but doesn't spell out).

- **splitter** (new features): a small Node CLI gains `balance`, `settle`, `export --csv`, strict amount parsing and a README. The spec has one trap: it gives a float formula for money, which the repo's CLAUDE.md forbids. Its battery was written after the first A/B, so it favours the fixes that A/B prompted.
- **tasklog** (changes existing code): a time tracker gains report windows, a per-day breakdown that splits entries at midnight, and an `amend` command with overlap checks. It also fixes a duration bug that the existing tests don't catch. Its tests and battery were written and committed before any arm ran. A single Sonnet agent, working from the spec with no orchestration, scored 22/22 and 16/16, which shows the spec is unambiguous.

- **jobq** (concurrency and recovery): an in-process job queue gains a concurrency limit, retries with backoff, cancellation through an AbortSignal, and a crash-safe journal. Its battery (`battery.test.js`, run by `battery.sh`) probes races: slots held by cancelled jobs, retries waiting for slots, `onIdle` during backoff, and cancel from inside another handler. Its tests and battery were committed before any arm ran. A solo Sonnet reference scored 21/21 and 16/16.

- **invstore** (Python): an inventory library gains all-or-nothing multi-line reservations, TTL expiry on an injected clock, a strict first-in-first-out backorder queue, and input validation. It uses the standard library's `unittest` (`accept_test.py`, `battery_test.py`). Its tests and battery were committed before any arm ran. A solo Sonnet reference scored 22/22 and 16/16.
- **jrepglob** (Go, real codebase): a throwaway clone of a real Go CLI (`source` names the local repo and commit) gains brace alternation in globs and `.gitignore`-style negated excludes, with a README update. `accept_test.go` and `battery_test.go` are copied into the repo's `walk/` package by `gotest.sh`. Its tests and battery were committed before any arm ran. A solo Sonnet reference scored 17/17 and 13/13.
- **cronx** (Python): a cron library gains full cron syntax, wall-clock time-zone evaluation with daylight-saving rules (including a 30-minute-shift zone), an 8-year search limit and a speed bound. Expected answers come from a brute-force oracle that steps real minutes in UTC. A solo Sonnet reference scored 22/22 and 19/19. `fuzz.py` adds a differential score: 1,500 random expressions and start times, many near clock changes, checked against the oracle. The reference scored 1500/1500.
- **pager** (Python, small fix): a pagination helper's page count, last page, past-the-end pages and input checks. It is sized for the 0.12.0 fast path. A reference implementation scored 7/7 and 8/8.

## Steps

1. **Set up each arm.** Run `bench/setup.sh <task> <arm> [vstack-dir]`. It creates `~/dev/playground/vstack-bench/<task>-<arm>` and a run folder, then prints the kickoff. To test an older protocol, check out a worktree of this repo at that commit and pass its `vstack/` as `vstack-dir`.
2. **Start the arms.** Start each arm's orchestrator with `delegate_task`, using the printed kickoff and the same model and effort for every arm. Start them at the same time, so load affects them equally.
3. **Score the arms.** When they finish, run `bench/score.sh <task> <arm>`, or pass a repo path instead of an arm. It reports:
   - the commits and diff size;
   - the arm's own tests;
   - the hidden acceptance tests;
   - the edge battery. On splitter, the duplicate-name item is a policy the spec leaves open, so read it as a judgment call, not a bug.
4. **Time the arms and count workers.** Take wall-clock time from the orchestrator thread's createdAt and updatedAt. Count workers with `t3_thread_list includeSubagents`. Record the exact model ID and effort each role ran on (the aliases move to the newest model).
   - **Tokens by billing class, per arm.** Sum `usage` over every transcript the arm produced (the orchestrator and each worker), counting each assistant message once: `jq -s '[.[] | select(.type == "assistant") | .message] | group_by(.id) | map(max_by(.usage.output_tokens)) | map(.usage) | {input: (map(.input_tokens // 0) | add), cache_write: (map(.cache_creation_input_tokens // 0) | add), cache_read: (map(.cache_read_input_tokens // 0) | add), output: (map(.output_tokens // 0) | add)}' <transcript>.jsonl`. Price each class per model and report cost per arm next to wall clock, so a protocol that is faster but spends more shows it.
5. **Judge quality.** Optionally, give a fresh reviewer the anonymised trees and diffs, and ask it to rank them blind.

A single run is n=1. Re-run before you trust a small difference.
