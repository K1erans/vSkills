# Orchestration patterns

The orchestrator picks how each work item is built and checked, writes it in `contract.md`, and shows it in `RUN/COORDINATOR.md`. These four patterns are the usual answers, not a menu: when the work fits none of them, describe what you'll do in one line instead. Patterns compose. Best of N can settle a fork before lanes fan out, each lane can run as builder + verifier, and a team of reviewers closes the run.

```
               +--> 1. builder + verifier: builder --> adversarial verifier ---+
               +--> 2. split into lanes:   lane A | lane B | ...  (disjoint)   -+
orchestrator --+--> 3. best of N:          N builders, same brief --> checks pick one --+--> COORDINATOR.md
               +--> 4. team of reviewers:  one lens each, on the integrated result ----+
```

| Pattern | Use it when | pstack underneath |
|---|---|---|
| 1. Builder + verifier | A risky foundation that other items build on: shared types, the data model, concurrency, security. Other items are built test-first and left to the end review. | interrogate, for big or risky diffs |
| 2. Split into lanes | The work splits into parts whose files don't overlap | `VSTACK/skills/swarm`, for checks across many slices |
| 3. Best of N | One hard-to-get-right piece with an objective check: a flaky fix, a perf target, a tricky parser. Also what poteto-mode's "bakeoff" means here. | replaces arena |
| 4. Team of reviewers | Every run, after integration and before delivery, sized to the change: one combined reviewer for a small fix, a breaker and a reader by default beyond that, more or other lenses where the change can fail in other ways | interrogate, blast-radius, `VSTACK/skills/simplify`, `VSTACK/skills/api-design`, `coding-standards.md` |

Models come from `~/.claude/rules/vstack-models.md` (`workers`, `reviewers`; the orchestrate skill's Models section says how to match effort to the job) and `~/.claude/rules/pstack-models.md` (`interrogate reviewers`, `swarm workers`). Never run an agent above its line.

## 1. Builder + verifier

Builders work test-first, and the team of reviewers checks everything at the end, so most items don't need this. Use it where a mistake would spread into the items built on top. The verifier runs alongside those dependents and never holds them up: they start when the builder reports PASS with its tests green.

1. The builder works from its brief.
2. A fresh verifier on the `reviewers` line, spawned as `Explore` with "don't edit files" in its brief, gets only the diff, `contract.md` and the done-when. It never sees the builder's reasoning. Its job is to break the change. Every finding needs a failing run or a quoted line.
3. When the diff is big (about 200 or more lines, or 5 or more files) and the risk warrants it, make the verifier a panel: follow `PSTACK/skills/interrogate/SKILL.md`. A big diff that's mostly mechanical (translations, generated code, renames) doesn't need one.
4. You judge each finding. Accepted findings go to a fresh builder with the original brief, the finding and the prior report. After two failed fix rounds on one issue, apply the attack-the-premise principle. If that fails too, record a gap.

## 2. Split into lanes

Cut lanes where running them in parallel pays for the extra briefs and results to judge (the orchestrate skill's Splits inside a run). A file that two lanes touch is not a reason to queue one of them behind the other.

1. Give every writable file one owner in `contract.md`, per the separate-before-serializing-shared-state principle. Shared types and interfaces go in the contract before any lane starts.
2. **Checkout lanes.** Lanes whose files don't overlap share the checkout.
3. **Worktree lanes.** When two or more lanes must change the same file, list that file in the contract as shared, with the lanes that touch it and a merge order. Each of those lanes runs in its own worktree (`isolation: "worktree"`). Take a checkpoint commit first (see the orchestrate skill's Checkpoints), because a worktree starts from the last commit. Prefer cuts where the shared file only gets additions, such as a registry, an index or a routes table.
4. Spawn every lane, checkout and worktree alike, in one message, each at the effort its slice calls for.
5. Merge each worktree lane when its builder reports PASS, in the contract's order, with `git merge --no-ff <its branch>`. Resolve a conflict of about 10 lines or fewer yourself. Give a bigger one to a fresh merge worker with both branches, the contract and the lanes' reports. Re-run the contract's checks after the last merge.
6. For checks across many slices rather than builds (coverage, audits, races, a gauntlet), follow `VSTACK/skills/swarm/SKILL.md`, not pstack's swarm. Its output folder is `RUN/research/swarm-<slug>/`.
7. Lanes are built test-first and left to the end review, unless a lane is a risky foundation for others (see builder + verifier).

## 3. Best of N

1. Write one brief and one objective check: a test command, a benchmark with a target, a repro that must stop failing. No check, no best of N. Without one, settle the fork with a prototype or raise it as a Question.
2. Take a checkpoint commit (see the orchestrate skill's Checkpoints), then spawn N builders (default 3) on the first `workers` entry, at its full effort, in one message, each in its own worktree (`isolation: "worktree"`) so they can't collide. Same brief for all. Ask each for a short rationale.
3. Run the check against every candidate yourself. Keep the ones that pass. Among those, pick the smallest diff that a maintainer can extend, per the Laziness Protocol. Vet any performance number with `PSTACK/skills/benchmark-checklist/SKILL.md` first.
4. Merge the winner. Discard the rest; don't graft.
5. If none pass, the brief or the check was wrong. Fix it and re-run once, or record it in `COORDINATOR.md`.

## 4. Team of reviewers

Runs once on the integrated result, after every lane is in and before delivery. It's the run's main review: builders' own tests cover each slice, and the team checks the whole. You size the team and pick its lenses: the ones this change can actually fail on. The lenses below are a starting set, not a roster to fill, and you can write one of your own when the change can fail in a way none of them covers. A small fix (the test in `tiers.md`) can get one reviewer with its lenses combined. Beyond that, the default is a **breaker** and a **reader** in parallel, because a single combined reviewer reads more than it runs and misses edge cases that a dedicated breaker finds. Leave the breaker out only when there is nothing to run, such as a docs change. Swap the reader for a lens that fits better when there is one, such as blast radius for a refactor, and give its check against the spec and CLAUDE.md to another reviewer. Someone always covers that check. A wide or risky change adds lenses.

1. Spawn the team in one message, while you run the contract's checks yourself. Every reviewer is fresh and read-only (`Explore`, "don't edit files"), on the `reviewers` line, taking its entries in turn, and none reviews code it wrote.
2. The lenses, one per reviewer, or combined in one reviewer for a small change:
   - **Breaker (correctness):** run the real artifact (CLI, API, UI or library entry point), not just the diff, with hostile input. Try boundaries, huge values, whitespace-padded and duplicate values, empty input, malformed input, names that collide with built-ins, and every error path. Each finding is a command you ran and the output it gave. Keep scratch programs and their output in the run folder's `research/` (with no run folder, a temp folder of their own), never loose in `/tmp` or in the repo, and delete scratch programs when done. When the change has two or more surfaces that fail independently, use one breaker per surface, in parallel, each with its own hostile-input list.
   - **Reader (contract fit and standards):** does it match `contract.md`, and the spec's done-when, user stories and scope? Does it follow the repo's CLAUDE.md? Flag every place where the spec's literal wording conflicts with CLAUDE.md or the domain's rules (for example, a float formula for money), and say which one the code followed. On a small team, this reviewer also takes the Standards lens.
   - **Blast radius:** what outside the diff could this break? Follows `PSTACK/skills/blast-radius/SKILL.md`.
   - **Standards:** apply the Review section of `VSTACK/reference/coding-standards.md` against the contract's Standards section. Its blocking findings are fix items unless you record a justification. A restructuring outside the spec's scope follows that file's scope guard.
   - **Minimalism:** what can be deleted? Follow `VSTACK/skills/simplify/SKILL.md`, read-only: every lens there, the inversion question included, reported with a quoted line. Removing a feature goes to you as a scope-guard Question, never a fix. A pass with no findings is a good result.
   - Add **security** or **performance** when the change touches auth, input handling, secrets, or a hot path.
3. For a large or contested diff with real risk (about 200 or more lines, or 5 or more files), consider replacing the correctness and contract lenses with `PSTACK/skills/interrogate/SKILL.md`.
4. Each finding needs a failing run or a quoted line. Keep only the proven ones. When several reviewers flag the same spot, rank it higher: convergence is the strongest signal. Start fixing an area as soon as its findings are in. Batch accepted findings into as few fresh builders as file ownership allows, then run one fresh re-check of all the fixes together (small fixes pinned by a test that failed first: the orchestrator checks them itself). Run the whole team again only when a fix changed behavior broadly. A re-check reads the current files and their callers fresh, not only the fix diff, because a fix can expose new redundancy.
5. Run `git status` afterward to confirm no reviewer edited anything.
