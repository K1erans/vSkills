# tasklog

A time-tracking CLI. Node built-ins only, no npm dependencies.

## vstack

- Test: `npm test` (node:test). Run one file with `node --test test/<file>`.
- All times are UTC. Never read the machine's local time zone.
- The clock comes from `src/clock.js`. Tests pin it with `TASKLOG_NOW`.
- Keep `src/cli.js` thin: argument parsing, I/O, printing. Logic goes in pure modules under `src/`.
- Errors print `error: <message>` to stderr and exit 2.
