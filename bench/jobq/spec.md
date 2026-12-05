# jobq: concurrency, retries with backoff, cancellation, and a crash-safe journal

run: {{RUN_ID}} · program: none · repo: {{REPO}} · base: main@{{BASE}} · written: {{DATE}} · glossary: none · ADRs: none

## Problem statement

jobq runs one job at a time, gives up on the first error, can't stop a job, and forgets everything when the process dies. Services that use it need parallel work, retries for flaky calls, a way to cancel, and jobs that survive a crash.

## Solution

`createQueue` gains a concurrency limit, retries with exponential backoff, cancellation through an AbortSignal, and an append-only journal that re-queues unfinished jobs on restart. A README documents the API.

## User stories

1. As a service author, I want N jobs to run at once, so that slow I/O doesn't serialize.
2. As a service author, I want failed jobs retried with backoff, so that transient errors heal.
3. As a service author, I want to cancel a job, so that work nobody needs stops.
4. As a service author, I want unfinished jobs to resume after a crash, so that nothing is lost.

## Implementation decisions

- **Options.** `createQueue({ handler, concurrency = 1, retries = 0, backoffMs = 0, sleep, journal })`.
  - `concurrency` must be an integer ≥ 1, and `retries` and `backoffMs` integers ≥ 0. Anything else throws `RangeError` from `createQueue`.
  - `sleep(ms)` returns a promise and defaults to a real `setTimeout`. Tests inject it.
  - `journal` is a file path, or omitted for no journal. (user)
- **Handler.** It is called as `handler(payload, { signal, attempt })`. `signal` is an `AbortSignal` for this attempt, and `attempt` starts at 1. A synchronous throw counts the same as a rejection. (user)
- **Concurrency.** At most `concurrency` attempts run at once. Queued jobs start in the order they were added. (user)
- **Retries.** A failed attempt is retried while attempts so far ≤ `retries`.
  - Before retry k (k = 1, 2, …) the job waits `sleep(backoffMs * 2 ** (k - 1))`. While it waits, its status is `retrying` and it does not hold a concurrency slot.
  - When the wait ends, the retry runs as soon as a slot is free, ahead of jobs that are still queued.
  - After the last failed attempt, the status is `failed` and `error(id)` is the last error. (user)
- **Statuses.** `queued`, `running`, `retrying`, `done`, `failed`, `cancelled`. `status(id)` returns `undefined` for an unknown id. `result(id)` is the resolved value of a `done` job. (user)
- **`cancel(id)`.** Returns `true` if it changed the job and `false` otherwise (unknown id, or already `done`, `failed` or `cancelled`).
  - A `queued` or `retrying` job becomes `cancelled` at once and never runs again.
  - A `running` job has its signal aborted. It becomes `cancelled` when the handler settles, whatever the handler returns or throws, and it is never retried. (user)
- **`onIdle()`.** Resolves once no job is `queued`, `running` or `retrying`. If that is true when called, it resolves right away. Jobs added later need a new `onIdle()` call. (user)
- **Journal.** One JSON object per line, appended synchronously:
  - `{"op":"add","id":<n>,"payload":<payload>}` when a job is added;
  - `{"op":"end","id":<n>,"status":"done"|"failed"|"cancelled"}` when it reaches a final status.

  Payloads must be JSON-serializable. When `createQueue` opens an existing journal:
  - every added job with no `end` is queued again, with the same id, in the original order, and with a fresh retry budget;
  - every ended job keeps its final status for `status(id)`, while `result` and `error` aren't restored;
  - new ids continue after the largest id seen;
  - a last line that isn't valid JSON (a torn write from a crash) is ignored, but invalid JSON on any earlier line throws;
  - an `end` for an id with no `add` is ignored. (user)
- **README.md** documents `createQueue`, its options, the handler contract, every method and the journal format. (user)
- Keep the scheduling state in one place. The journal is a separate module under `src/`. (main)

## Testing decisions

- Seams: the public API from `src/queue.js`, with an injected `sleep` that you control, plus a temp-file journal.
- What a good test is here: external behavior only. Check observed order, peak concurrency, statuses, sleep durations requested, and journal contents. No real-time waits.
- Prior art: `test/queue.test.js`.

## Out of scope

Priorities, delayed jobs, persisting results or errors, multiple processes sharing one journal, npm dependencies.

## Done when

- `npm test` passes, including the existing tests.
- Every behavior under Implementation decisions holds through the public API.

## Verify with

Run `npm test`. Then, in a scratch script: create a queue with `concurrency: 2` over 5 jobs whose handlers wait on promises you resolve by hand, and check that at most 2 run at once. Then journal 3 jobs, stop after 1 finishes, and reopen. The other 2 should run with their original ids.

## Orchestrator may settle

- Internal module layout and names under `src/`.
- Test file layout.

## Reserved for the user

- Nothing. This is an unattended benchmark run, so don't return NEEDS_INPUT. Make the call yourself and record it.

## Constraints

Write only inside {{REPO}}. Node built-ins only. Follow the repo's CLAUDE.md. The existing tests must keep passing unchanged.

## Deliverable

Commits on `main` in the repo, conventional commit style.

Autonomy: no push (there is no remote), no PR.

## Code map

- `src/queue.js` contains `createQueue({ handler })`:
  - a `jobs` Map of `{id, payload, status, result, error}`, plus a `pending` id array;
  - one `active` flag, and `pump()`, which runs one job and then calls itself again;
  - `onIdle` waiters, settled by `settleIdle()`;
  - the methods `add`, `status`, `result`, `error` and `onIdle`.
- `test/queue.test.js` holds two tests: ordering with results, and failure recording.
- `CLAUDE.md` asks for no real-time waits in tests (inject `sleep`) and no silently swallowed handler errors.

## Context

Prior runs: none.
