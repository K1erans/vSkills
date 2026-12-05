# Benchmark results

How each protocol change measured on `bench/` (see `bench/README.md`). Same task, same orchestrator model (Opus 5.5), and the arms ran at the same time unless noted.

## 2026-12-05 · splitter · old vs 0.11.0 vs 0.11.1

| | A: 0.9.1 (0fbc20d), Opus xhigh | B: 0.11.0, Opus high | C: 0.11.1, Opus high |
|---|---|---|---|
| Wall clock | 17m37s | 4m38s | about 6m35s |
| First worker started after | 3m23s | 1m26s | 1m34s |
| Workers | 20: 5 builders, 4 verifiers, 3 fix workers, 7 reviewers, 1 baseline | 4: 3 builders, 1 combined reviewer | 6: 3 builders, breaker and reader, 1 fix worker |
| Builder models | Sonnet | Sonnet | Opus medium for the pure modules, Sonnet for the rest |
| Hidden acceptance tests | 22/22 | 22/22 | 22/22 |
| Edge battery | 11/14 | 10/14 | 14/14 |
| Own tests | 69 | 36 | 62 |
| Diff | +733 / -6 | +647 / -5 | +609 / -7 |
| Blind three-way rank | 2nd | 3rd | 1st (about 85% confidence) |

- **A's misses:** export to a missing directory crashes with a stack trace, and `toString` and `constructor` run as commands and exit 0.
- **B's misses:**
  - It stores the wrong cents for a huge amount, because it used the spec's float formula.
  - The payer isn't trimmed.
  - Duplicate participants each get a share.
  - Export to a missing directory crashes.
- **C's breaker:** it caught the payer trim, the export crash and the `toString` lookup. The reader flagged the float formatting as conflicting with CLAUDE.md. One fix worker fixed all four. The orchestrator checked the fixes itself, because each one was pinned by a test that failed first.

**What changed from B to C:**
- The end review for anything beyond a small fix is now a breaker, who runs the artifact with hostile input, and a reader, who checks the spec and CLAUDE.md, in parallel.
- Briefs ask for edge-case tests.

C costs about 2 minutes and 2 workers more than B, and has the best quality of the three. It is about 2.7 times faster than A, with about a third of the workers.

**Replicates of 0.11.1.** c2 and c3 were set up with `bench/splitter/setup.sh` and ran at the same time:

| | C | c2 | c3 | 0.11.1 mean |
|---|---|---|---|---|
| Wall clock | about 6m35s | about 7m24s | about 7m56s | about 7m18s |
| First worker started after | 1m34s | 1m50s | 2m05s | 1m50s |
| Workers | 6 | 6 | 7 | 6.3 |
| Hidden acceptance tests | 22/22 | 22/22 | 22/22 | 22/22 |
| Edge battery | 14/14 | 14/14 | 12/14 | 13.3/14 |
| Own tests | 62 | 84 | 90 | 79 |

- Every replicate split the pure ledger logic onto an Opus medium builder and kept the rest on Sonnet. Every one ran the breaker and the reader, plus one fix worker that the orchestrator checked itself.
- Every reader flagged the spec's float formula against CLAUDE.md, and every arm formats money with integer math.
- c3 missed the `toString` and `constructor` lookup. That bug was already in the base, and A missed it too.
- c2's CLI tests left about 2,000 temp folders in `/tmp`. Its reader caught this, and the fix came too late for the folders already made. I deleted them afterwards.

**Across the replicates:** 0.11.1 matched or beat A's edge score in all three runs (14, 14, 12 against 11). Its wall clock was about 2.4 times faster (7m18s against 17m37s), with about a third of the workers.

**Caveats:**
- n=3 for 0.11.1 and n=1 for A and B, on a small greenfield task.
- I wrote the edge battery after seeing A's and B's bugs, so it favors the fixes C was tuned for. The blind judge's ranking is the more independent signal.
- C ran alone. A and B ran at the same time, as did c2 and c3.
