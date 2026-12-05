# vstack benchmarks

A fixed task, run by an orchestrator with a given vstack version, then scored the same way every time. Use it to A/B a protocol change before you commit it. Results so far are in `docs/benchmarks.md`.

## splitter

A small Node CLI, `bench/splitter/base`, plus a spec, `bench/splitter/spec.md`, that adds `balance`, `settle`, `export --csv`, strict amount parsing and a README. The spec has one deliberate trap: it gives a float formula for formatting money, which the repo's CLAUDE.md forbids.

1. **Set up each arm.** Run `bench/splitter/setup.sh <arm> [vstack-dir]`. It creates `~/dev/playground/vstack-bench/splitter-<arm>` and a run folder, then prints the kickoff. To test an older protocol, check out a worktree of this repo at that commit and pass its `vstack/` as `vstack-dir`.
2. **Start the arms.** Start each arm's orchestrator with `delegate_task`, using the printed kickoff and the same model and effort for every arm. Start them at the same time, so load affects them equally.
3. **Score the arms.** When they finish, run `bench/splitter/score.sh <arm>`. It reports:
   - the commits and diff size;
   - the arm's own tests;
   - the 22 hidden acceptance tests (`accept.test.js`; the orchestrator never sees these);
   - the 14-item edge battery (`battery.sh`), which covers what the acceptance tests miss: huge amounts, padded or duplicate names, export failures, built-in command names and malformed amounts. The duplicate-name item is a policy the spec leaves open. Read it as a judgment call, not a bug.
4. **Time the arms and count workers.** Take wall-clock time from the orchestrator thread's createdAt and updatedAt. Count workers with `t3_thread_list includeSubagents`.
5. **Judge quality.** Optionally, give a fresh reviewer the anonymised trees and diffs, and ask it to rank them blind.

A single run is n=1. Re-run before you trust a small difference.
