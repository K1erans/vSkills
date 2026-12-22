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

## 2026-12-05 · tasklog (changes existing code) · 0.9.1 vs 0.11.1, plus solo baselines

Both orchestrators ran Opus 5.5 at high effort, at the same time, so the protocol is the only difference. The hidden tests and the battery were committed (1fb6a4e) before either arm ran.

| | 0.9.1 | 0.11.1 | Solo Sonnet, no orchestration |
|---|---|---|---|
| Wall clock | about 10m02s | about 9m28s | about 42s |
| First worker started after | 2m28s | 2m03s | not applicable |
| Workers | 11: 4 builders, 3 verifiers, 3 reviewers, 1 fix worker (its report names 4 reviewers) | 4: 2 builders, breaker and reader | 1 |
| Hidden acceptance tests | 22/22 | 22/22 | 22/22 |
| Edge battery (written beforehand) | 16/16 | 16/16 | 16/16 |
| Own tests | 50 | 38 | 11 |
| Defects found in review | 1 (`--until --since` gave the wrong error) | 1 (dates in years 0000–0099 rejected) | not applicable |

- **Quality:** a tie on this task. 0.11.1 matched 0.9.1 with about a third of the workers and a slightly shorter wall clock.
- **Why the gap is narrower than on splitter:** 0.9.1 at high effort, rather than xhigh, started dependents before their verifiers finished. That made it faster than the splitter A arm.
- **Solo Sonnet:** on this tightly specified spec it scored as well as both protocols. On splitter it scored 22/22 on the hidden tests but only 8/14 on the battery, against 13.3/14 for 0.11.1, and needed about 28s. It missed:
  - huge amounts;
  - the payer trim;
  - duplicate participants, where it lost a share's worth of money;
  - the export crash;
  - the `toString` and `constructor` lookup.

## 2026-12-05 · jobq (concurrency, retries, cancellation, journal) · 0.9.1 vs 0.11.1

Both orchestrators ran Opus 5.5 at high effort, at the same time. The tests and battery were committed (78c32ff) before either arm ran. A solo Sonnet reference scored 21/21 and 16/16, the same on all 5 repeats.

| | 0.9.1 | 0.11.1 |
|---|---|---|
| Wall clock | about 46m28s | about 10m |
| First worker started after | 2m19s | 2m06s |
| Workers | 16: 4 builders, 4 verifiers or adversaries, 1 mutation tester (23 minutes on its own), 4 reviewers, 2 fix workers, 1 fix verifier | 7: 3 builders, breaker and reader, 2 fix workers |
| Hidden acceptance tests | 21/21 | 21/21 |
| Edge battery (written beforehand) | 16/16 | 16/16 |
| Own tests | 57 | 75 |
| 20,000 jobs, a third throwing synchronously, with retries | passes | passes |
| A journal write fails mid-run (probed afterwards) | queue hangs, and `onIdle` never resolves | queue keeps going, and the error is raised |

- **0.9.1's extra process:** it ran per-slice adversaries and a mutation pass. They found a real stale-`error` bug, and a stack-depth regression that its own fix round had introduced. It still shipped the journal-failure hang, and listed it as a follow-up.
- **0.11.1's breaker:** it found the journal-failure hang, and a `setTimeout` overflow for delays over 24.8 days. Both were fixed.
- **Result:** equal scores, with 0.11.1 about 4.6 times faster on less than half the workers. In this pair, 0.11.1 also survived the journal-failure probe and 0.9.1 didn't. Later runs showed that probe varies within each protocol.

## 2026-12-05 · Replicates: tasklog and jobq, 0.9.1 vs 0.11.1

Four orchestrators ran at the same time, all on Opus 5.5 at high effort. Times come from T3 thread timestamps, give or take about a minute.

| | tasklog 0.9.1 | tasklog 0.11.1 | jobq 0.9.1 | jobq 0.11.1 |
|---|---|---|---|---|
| Wall clock | about 10m30s | about 9m30s | about 15m20s | about 12m20s |
| Hidden acceptance tests | 22/22 | 22/22 | 21/21 | 21/21 |
| Edge battery | 16/16 | 16/16 | 16/16 | 16/16 |
| Own tests | 41 | 58 | 30 | 55 |
| Journal write fails mid-run | not applicable | not applicable | keeps going | keeps going |

- **jobq 0.9.1 replicate:** it took 15 minutes, against 46 for the first run. The first run's 23-minute mutation pass is the old protocol's variance: its cost depends on which optional verifiers the orchestrator reaches for.
- **jobq 0.11.1:** it took 10 and 12 minutes in its two runs.
- **Replicate pairs:** both pairs tied on every hidden test and battery item, and 0.11.1 was faster in both.

**All runs combined, on tasks whose tests were fixed before any arm ran:**

| | Runs | Hidden tests | Battery | Mean wall clock |
|---|---|---|---|---|
| tasklog 0.9.1 | 2 | 22/22, 22/22 | 16/16, 16/16 | about 10m15s |
| tasklog 0.11.1 | 2 | 22/22, 22/22 | 16/16, 16/16 | about 9m30s |
| jobq 0.9.1 | 2 | 21/21, 21/21 | 16/16, 16/16 | about 31m (46m and 15m) |
| jobq 0.11.1 | 2 | 21/21, 21/21 | 16/16, 16/16 | about 11m (10m and 12m) |

## 2026-12-05 · invstore (Python) · 0.9.1 vs 0.11.1

Both orchestrators ran Opus 5.5 at high effort, at the same time. The tests and battery were committed (f11a281) before either arm ran. A solo Sonnet reference scored 22/22 and 16/16 on all 3 repeats.

| | 0.9.1 | 0.11.1 |
|---|---|---|
| Wall clock | about 22m10s | about 11m35s |
| Workers | 1 builder and its verifier, 2 parallel writers (tests and README), 6 reviewers, 2 fix workers, 1 fix verifier | 2 builders, breaker and reader, 1 fix worker |
| Hidden acceptance tests | 22/22 | 22/22 |
| Edge battery (written beforehand) | 16/16 | 16/16 |
| Own tests | 80 | 53 |

- **Model-based testing:** both arms independently ran fuzz tests against a separate model of the spec (20,000 sequences or more) and found no differences.
- **Shared follow-up:** both flagged the same one, that every call scans all orders ever seen.
- **Result:** a tie on quality, with 0.11.1 about 1.9 times faster.

## 2026-12-05 · 0.11.3 check on jobq

0.11.2 and 0.11.3 only clarify wording: rolling waves are the T3 fallback, the orchestrator runs fast baselines itself, and tests clean up their temp files. One run on jobq checks for a regression.

| | 0.11.3 |
|---|---|
| Wall clock | about 12m17s |
| Workers | 3 builders (the queue on Opus medium), breaker and reader, 1 fix worker |
| Hidden acceptance tests | 21/21 |
| Edge battery | 16/16 |
| Temp folders left in `/tmp` | 0 |
| A journal write fails mid-run | queue hangs |

- **No regression:** it scored the same as every earlier jobq run.
- **The journal-failure probe varies within each protocol.** Across all jobq runs it passed in 2 of 3 runs for 0.11.x and 1 of 2 for 0.9.1. The spec doesn't cover it, so it isn't a protocol difference.

## 2026-12-05 · jrepglob (real Go codebase) · 0.9.1 vs 0.11.3

The first task on a real codebase is a throwaway clone of a Go CLI (Jrep, at 803dd76). Its glob filter gains brace alternation and negated excludes that follow `.gitignore` rules, and the README documents both. The hidden tests go into the repo's own `walk` package. Both orchestrators ran Opus 5.5 at high effort, at the same time. The tests and battery were committed (ea273f5) before either arm ran. A solo Sonnet reference scored 17/17 and 13/13.

| | 0.9.1 | 0.11.3 |
|---|---|---|
| Wall clock | about 23m30s | about 15m40s |
| Workers | baseline worker, 2 builders with verifiers, 3 adversaries, 2 reviewers, comment checker, 1 fix worker, 1 fix verifier | 2 builders (`walk/` on Opus medium), breaker and reader. The orchestrator ran the baseline itself |
| Fix rounds | 1 (a bug its own adversary found) | 0 |
| Hidden acceptance tests | 17/17 | 17/17 |
| Edge battery (written beforehand) | 13/13 | 13/13 |
| Lines added | 426 | 411 |

- **Unscored edge cases:** I probed both arms on cases the spec leaves open. Both rejected a stray brace past the expansion cap as `unbalanced brace`, and both count `{` inside `[...]`. They differ on `{,*.go}`. 0.9.1 rejects the empty first alternative, and 0.11.3 drops it. The spec allows either.
- **Breaker hygiene:** 0.11.3's breaker left a 260 KB output file in `/tmp`. The breaker's definition now says scratch work goes in the run folder's `research/`.
- **Result:** a tie on quality, with 0.11.3 about 1.5 times faster and using a third of the workers.

## 2026-12-05 · Split breakers on jrepglob · 0.11.3 vs 0.11.4

On the jrepglob run above, the single breaker took about 8.5 of 15.7 minutes because it covered two surfaces: brace expansion, and the Walk filter with negation. 0.11.4 splits the breaker by surface when a change has two or more that fail independently. The halves run in parallel. An unchanged 0.11.3 control ran at the same time.

| | 0.11.3 (control) | 0.11.4 (split breakers) |
|---|---|---|
| Wall clock | about 13m30s | about 13m00s |
| Review step (briefs written to the last breaker report) | about 6 min | about 2 min |
| Workers | 2 builders, breaker and reader | 2 builders, 2 breakers and a reader, 1 fix worker |
| Hidden acceptance tests | 17/17 | 17/17 |
| Edge battery | 13/13 | 13/13 |
| Brace expansion on a 130 KB pattern | about 1.4 s (seen, declined) | 96 ms (found, fixed) |

- **Review was about three times faster.** Each breaker had half the surface and reported in about 2 minutes.
- **The time saved went into a fix.** The brace breaker found quadratic expansion on huge patterns, and the orchestrator chose to fix it. The control's breaker saw the same issue and declined it. So the total time was a tie within the ±1 min timing error.
- **Flaky test:** `TestRelayCarriesLaterRunsOverOneConnection` in `cmd/jrep` failed once during scoring and passed 3 of 3 re-runs. The 0.9.1 arm reported the same flake. It sits outside `walk/`.
- **Result:** kept. Split breakers make the review step shorter and go deeper, for one more agent.

## 2026-12-05 · cronx (Python, time zones) · solo Opus vs 0.11.4

This tests whether three tiers beat one agent on the same model. A solo Opus 5.5 agent at high effort got the spec and a plain brief: work test-first and check the edge cases. The 0.11.4 orchestrator ran at the same time on the same model. The task is a cron library that gains full syntax, wall-clock evaluation in any time zone with daylight-saving rules, an 8-year search limit and a speed bound. Expected answers come from a brute-force oracle that steps real minutes in UTC. A solo Sonnet reference scored 22/22, 19/19 and 1500/1500 on the default fuzz. The tests, battery and fuzz were committed (0d3372e, 6b40408) before scoring.

| | solo Opus | 0.11.4 |
|---|---|---|
| Wall clock | about 5m05s | about 12m00s |
| Workers | none | 3 builders (search on Opus medium), parser breaker, search breaker, reader, 1 fix worker |
| Hidden acceptance tests | 22/22 | 22/22 |
| Edge battery | 19/19 | 19/19 |
| Fuzz, 1,500 cases | 1500/1500 | 1500/1500 |
| Fuzz with start times inside a skipped hour | 1498/1500 | 1500/1500 |
| A run on 9999-12-31, the last date `datetime` can hold | reported "no run" | found |
| `upcoming` for 10,000 runs | 0.06 s | 0.007 s |
| Lines added | 658 | 968 |

- **Gap start times:** a start time inside a spring-forward gap, such as 02:30 with `fold=1` in New York on 2027-03-14, is a real instant (01:30 EST). The spec says "strictly after" compares real instants. The solo agent and the Sonnet reference both skipped the next run after such a start. 0.11.4 handled it: its own fix round introduced the bug, and the orchestrator's check caught and fixed it with a test.
- **The search breaker found the other two:** `upcoming` slowing down at large counts (9 s for 10,000 runs before the fix), and the year-9999 case.
- **Result:** the same scores on every scored test. 0.11.4 was right on the exotic edges where the solo agent was wrong. It took about 2.4 times as long.

## 2026-12-05 · pager (small fix) · 0.11.4 vs 0.12.0 fast path

This checks the 0.12.0 fast path on a fix it was built for. A pagination helper gets its page count, last page, past-the-end pages and input checks fixed, in one file. Both orchestrators ran Opus 5.5 at high effort, at the same time. The tests and battery were committed before either arm ran. A reference implementation scored 7/7 and 8/8.

| | 0.11.4 | 0.12.0 fast path |
|---|---|---|
| Wall clock | about 3m35s | about 3m05s |
| Workers | builder, breaker and reader | builder, breaker (also reading the spec) |
| Hidden acceptance tests | 7/7 | 7/7 |
| Edge battery | 8/8 | 8/8 |
| Own tests | 17 | 15 |

- **Both breakers found the same real bug.** An error message for a huge negative number (`-10**5000`) failed while being built, because Python won't turn an int that long into text. So the message lost the argument's name. Both orchestrators fixed it themselves, with a test that failed first.
- **Result:** a tie on quality. The fast path saved one worker and about 30 seconds, which is inside the timing error. 0.11.4 already scaled its process down for small work, so the fast path mostly writes that down as a rule. Both took about 3.5 minutes, close to a solo agent.

## 2026-12-08 · jobq and pager · 0.14.0 vs 0.15.1

This checks 0.15's "you choose who builds" rule, and the removal of comment-sicko, against 0.14.0. All four orchestrators ran on `claude-opus-5-5` at high effort and started at the same time. Workers ran on the 0.14.0 defaults: Opus 5.5 medium, with reviewers taking turns between Opus 5.5 medium and Sonnet 5.5 medium. Times run from arm setup to `final.md`, so each includes about a minute of launch. Tokens are summed over the orchestrator's and every worker's transcript.

| | jobq 0.14.0 | jobq 0.15.1 | pager 0.14.0 | pager 0.15.1 |
|---|---|---|---|---|
| Wall clock | 13m13s | 8m25s | 3m19s | 3m04s |
| Workers | 8: 3 builders, 3 reviewers, 2 fix workers | 3 reviewers; the orchestrator built it | 1 breaker; the orchestrator built it | 1 breaker; the orchestrator built it |
| Hidden acceptance tests | 21/21 | 21/21 | 7/7 | 7/7 |
| Edge battery | 16/16 | 16/16 | 8/8 | 8/8 |
| Own tests | 72 | 24 | 24 | 21 |
| Diff | +1434 / -30 | +693 / -27 | +125 / -4 | +120 / -4 |
| Cache write | 445k | 243k | 109k | 81k |
| Cache read | 5.85M | 3.13M | 1.39M | 1.34M |
| Output | 120k | 73k | 17k | 15k |

- **jobq:** 0.15.1 built the queue itself, because "the code is tightly coupled, so a brief would have taken as long as the code". Then it split the review into three parts, run in parallel: the scheduler, the journal, and the spec and repo standards. Both arms got full scores. Their reviewers caught the same kinds of bugs: a bad last journal line ending in a newline, ids of 2^53 and above, and backoffs over Node's timer limit. 0.14.0's review also found a backlog scan that got quadratically slower and a stale `error(id)`. 0.15.1 never had them in the first place, because it built one state machine. 0.15.1 finished 36% sooner, used 3 workers instead of 8, and spent about 40 to 45% fewer tokens in each billing class. Its diff was half the size, with a third as many tests.
- **pager:** a tie. Both arms took the fast path the same way, because 0.14.0 already let the orchestrator build a small fix itself. The time difference is inside the noise.
- **Result:** no loss of quality, and a large saving on a medium task. This is n=1 per arm. Re-run jobq before trusting the size of the saving.

## 2026-12-08 · Round two: jobq replicate and invstore · 0.14.0 vs 0.15.1

The setup is the same as the round above: four orchestrators on `claude-opus-5-5` at high effort, started together, with times from arm setup to `final.md`.

| | jobq 0.14.0 | jobq 0.15.1 | invstore 0.14.0 | invstore 0.15.1 |
|---|---|---|---|---|
| Wall clock | 9m51s | 7m04s | 6m23s | 5m31s |
| Workers | 7: 3 builders, 3 reviewers, 1 fix worker | 3 reviewers; the orchestrator built it | 4: hard builder, README builder, breaker, reader | 2: breaker and reader; the orchestrator built it |
| Hidden acceptance tests | 21/21 | 21/21 | 22/22 | 22/22 |
| Edge battery | 16/16 | 16/16 | 16/16 | 16/16 |
| Own tests | 45 | 29 | 60 | 47 |
| Diff | +952 / -25 | +891 / -30 | +936 / -20 | +712 / -21 |
| Cache write | 372k | 213k | 249k | 165k |
| Cache read | 4.85M | 3.35M | 3.04M | 2.22M |
| Output | 101k | 66k | 60k | 43k |

- **jobq:** the round-one pattern held. 0.15.1 built the queue itself, then ran three reviewers in parallel. All three caught the same bug: a failed journal write on job end stalled the queue. That bug was fixed in 0.15.1. In 0.14.0 it was left as a gap: `onIdle()` never resolves after such a write. The battery doesn't score this case.
- **invstore:** both arms found the same huge-TTL `OverflowError` and fixed it. 0.15.1 built the single-file module itself instead of briefing a hard builder.
- **Across both rounds:** all four 0.15.1 arms matched their 0.14.0 pair on every hidden test and battery item. On the three medium arms, 0.15.1 was 14 to 36% faster and used 28 to 39% fewer output tokens, 34 to 45% fewer cache writes, and half or fewer of the workers. Pager, a small fix, was already built by the orchestrator in 0.14.0, so it tied.

## 2026-12-22 · jobq · 0.15.5 vs 0.16.0

This checks that 0.16.0's orchestrator rules (three model lines instead of six, and the breaker and reader as a default rather than a rule) don't lose quality. Both orchestrators ran on `claude-opus-5-6` at high effort and started together, from frozen copies of each version. Reviewers were Opus 5.6 medium and Sonnet 5.6 medium. Times run from arm setup to `final.md`. Tokens are summed over the orchestrator's and both reviewers' transcripts.

| | jobq 0.15.5 | jobq 0.16.0 |
|---|---|---|
| Wall clock | 8m12s | 9m36s |
| Workers | breaker and reader; the orchestrator built it | breaker and reader; the orchestrator built it |
| Hidden acceptance tests | 21/21 | 21/21 |
| Edge battery | 16/16 | 16/16 |
| Own tests | 28 | 39 |
| Diff | +790 / -26 | +849 / -28 |
| Cache write | 187k | 212k |
| Cache read | 1.13M | 1.48M |
| Output | 50k | 57k |

- **Same process, same scores.** Both orchestrators built the queue themselves, kept the breaker and the reader, and ran one fix round. They started their reviewers 8 seconds apart (5m19s and 5m11s).
- **The time gap is in the fix phase.** 0.16.0's breaker found that a long backlog of handlers that throw synchronously overflows the stack and hangs the queue. The test for it hung for about 60 seconds before the fix, out of an 84-second gap. 0.15.5 ships that bug: at 50,000 such jobs its queue stops with most of them still queued, and 0.16.0's finishes all of them. The battery doesn't score this case.
- **0.15.5's breaker found one 0.16.0 didn't report:** a relative journal path that moves after `chdir`. 0.16.0's final code doesn't have that bug.
- **Result:** no loss of quality. Which bugs a breaker finds varies between runs, so don't read the extra catch as an effect of 0.16.0. This is n=1 per arm.
- **Not covered:** neither arm started a builder or explorer, so this says nothing about matching a worker's effort to its job. The models file still had the six older lines.

0.16.0 also lets the main session build a small fix itself. One headless `/vstack:main` session on pager did that, with one fresh reviewer, in 1m26s: 7/7 and 8/8. It had no comparison arm.

## What the benchmarks say so far

- **0.15 (the orchestrator chooses who builds):** in 4 head-to-head pairs on 3 tasks (jobq twice, invstore, pager), it never scored below 0.14.0. On medium tasks it ran 14 to 36% faster for roughly a third less token spend, because the orchestrator built tightly coupled code itself and kept the review. Small fixes tie, because the 0.12 fast path already let the orchestrator build them.
- 0.11.1 never scored below the old protocol: equal or better on every hidden test and battery item, in 10 runs across 5 tasks in 3 languages (Node, Python and Go, one of them on a real codebase). The old protocol had 7 runs.
- It used a third to a half of the workers. Its wall clock was faster in every head-to-head pair: about 2.4 times on splitter, about 1.1 times on tasklog, and between 1.2 and 4.6 times on jobq, about 1.9 times on invstore and about 1.5 times on jrepglob. The old protocol's cost grows with risk, because it adds verifiers, adversaries and mutation passes. 0.11.1's cost stays nearly flat.
- **Three tiers versus one agent:** on a fully specified task, a solo agent on the same model matches every scored test and finishes 2 to 3 times sooner. The breakers' extra depth shows up only on edges the spec implies but doesn't test: cronx's gap start times and year-9999 run, and jrepglob's quadratic case. Use three tiers when being wrong on an unspecified edge costs more than the extra 7 minutes. A one-file change with clear tests is faster solo.
- The main quality lever is the breaker and the reader. A single combined reviewer (0.11.0) or no review (solo) misses edge cases that a hostile-input pass catches.
- A 0.11.x run took about 7 to 12 minutes on every synthetic task, including jobq, and about 16 minutes on the real Go codebase. Roughly 2 minutes go to startup (reads and contract), about 3 to building, and about 3 to review. A solo agent finishes a well-specified small task in under a minute but misses edge cases when the spec leaves them open.
