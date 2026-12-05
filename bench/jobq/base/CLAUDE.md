# jobq

An in-process job queue library. Node built-ins only, no npm dependencies.

## vstack

- Test: `npm test` (node:test). Run one file with `node --test test/<file>`.
- Public API is whatever `src/queue.js` exports. Keep it small, and document it in README.md.
- Tests must not depend on wall-clock timing: inject `sleep` instead of waiting on real timers.
- Don't swallow errors from user code silently: a handler's error is recorded on the job.
