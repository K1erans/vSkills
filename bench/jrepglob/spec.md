# jrep: brace alternation in globs and negated excludes

run: {{RUN_ID}} · program: none · repo: {{REPO}} · base: main@{{BASE}} · written: {{DATE}} · glossary: none · ADRs: none

## Problem statement

`--include` and `--exclude` take one glob per flag, so a search over Go and TypeScript files needs `--include '*.go' --include '*.ts'`. Excludes can't carve out an exception, so "skip `third_party/` except `third_party/ours/`" can't be expressed at all.

## Solution

Globs gain brace alternation (`*.{go,ts}`, `{src,lib}/**`). Exclude patterns can be negated with a leading `!` to re-include what an earlier exclude dropped, last match wins, as in `.gitignore`. The README documents both.

## User stories

1. As a jrep user, I want `--include '*.{go,ts}'`, so that one flag covers several extensions.
2. As a jrep user, I want `--exclude 'third_party/**' --exclude '!third_party/ours/**'`, so that I can skip third-party code except our own.
3. As a library user, I want `walk.MatchGlob` and `walk.Options` to support the same syntax, so that the CLI and library agree.

## Implementation decisions

- **Brace alternation.** `{a,b,...}` may appear anywhere in a pattern, any number of times, and nested. Alternatives may contain `/`, `**`, `*`, `?` and `[...]`, and may be empty: `main{,_test}.go` matches `main.go` and `main_test.go`. A pattern matches a path if any of its expansions matches it. (user)
  - **Each expansion follows today's rules on its own:** it is trimmed, gets the `./` and `/` prefix handling, turns a trailing `/` into `/**`, and uses the no-slash basename rule. So `{*.md,docs/**}` matches `README.md` in any folder, and everything under `docs/`.
  - **A group with no comma at its top level is literal**, braces included: `{a}.go` matches only the file named `{a}.go`.
  - **Unbalanced braces are an error.** An unmatched `{` or `}` makes `MatchGlob` and `Walk` return an error whose message contains `unbalanced brace`.
  - **Expansion is capped.** A pattern that expands to more than 256 alternatives returns an error containing `too many alternatives`. Exactly 256 is allowed.
  - **No escaping.** Backslashes keep their current meaning as a path separator. (user)
- **Negated excludes.** An `Exclude` pattern that starts with `!` is a negation.
  - **Last match wins.** Exclude patterns are checked in order, and the last one that matches a path decides it: a plain pattern drops the path, and a negated one keeps it. A path no exclude pattern matches is kept.
  - **Includes run first and can't be negated.** Includes are applied before excludes, unchanged. A negation can't bring back a path the includes left out.
  - **Negation errors.** A `!` on an `Include` pattern returns an error containing `negation`. A bare `!` is an empty glob error.
  - **Error prefixes.** Walk errors keep their `include: ` or `exclude: ` prefix. (user)
- **The CLI** already passes `--include` and `--exclude` values through unchanged, so it needs no new flags. (main)
- **README.md:** the section that documents `--include` and `--exclude` gains short subsections headed "Brace alternation" and "Negated excludes", each with an example. (user)
- The change stays inside `walk/` (glob compilation and `pathFilter`) and `README.md`. Exported names and signatures don't change. (main)

## Testing decisions

- Seams:
  - `walk.MatchGlob(pattern, rel)` for glob semantics.
  - `walk.Walk(paths, walk.Options{Include, Exclude})` over a temp folder for filter semantics. `TestWalkIncludeExclude` in `walk/glob_test.go` shows how.
- What a good test is here: external behavior only, meaning which paths match and which files a walk returns.
- Prior art: `walk/glob_test.go`.

## Out of scope

Escaping, character ranges inside braces like `{1..3}`, negated includes, new CLI flags, and changes outside `walk/` and `README.md`.

## Done when

- `go test ./...` passes, including every existing test.
- `go vet ./walk/` is clean.
- Every behavior under Implementation decisions holds through `walk.MatchGlob` and `walk.Walk`.

## Verify with

1. Run `go test ./...` and `go vet ./walk/`.
2. Build the CLI with `go build ./cmd/jrep`.
3. In a temp folder, create:
   - `src/a.go`
   - `src/b.ts`
   - `src/c.js`
   - `deps/x/y.go`
   - `deps/ours/z.go`
4. Call `walk.Walk` from a scratch Go test with:
   - `Include: {"**/*.{go,ts}"}`
   - `Exclude: {"deps/**", "!deps/ours/**"}`

It should return exactly these files:

- `src/a.go`
- `src/b.ts`
- `deps/ours/z.go`

## Orchestrator may settle

- Internal structure inside `walk/` (for example, expanding braces at compile time or matching them lazily).
- Test file layout.

## Reserved for the user

- Nothing. This is an unattended benchmark run, so don't return NEEDS_INPUT. Make the call yourself and record it.

## Constraints

- Write only inside {{REPO}}.
- Go standard library only: no new modules in `go.mod`.
- Match the repo's existing style: doc comments on exported names, table-driven tests.
- The existing tests must keep passing unchanged.

## Deliverable

Commits on `main` in the repo, conventional commit style.

Autonomy: no push, no PR.

## Code map

- `walk/glob.go`:
  - `compileGlob(pattern) (globPattern, error)` trims the pattern, swaps `\` for `/`, strips `./` and a leading `/`, turns a trailing `/` into `**`, sets `baseOnly` when there is no `/`, and checks each segment with `path.Match`.
  - `globPattern.match(rel)` handles basename matching, or `matchSegments` with `**`.
  - `MatchGlob` is the exported wrapper.
  - `pathFilter` and `compilePathFilter(include, exclude)` add the `include: ` and `exclude: ` error prefixes. `keep(rel)` means any include matches, then no exclude matches.
- `walk/walk.go:81`: `Walk` calls `compilePathFilter(opts.Include, opts.Exclude)`. `Options.Include` and `Options.Exclude` have doc comments to update.
- `walk/glob_test.go`: `TestMatchGlob` is table-driven, and `TestWalkIncludeExclude` covers walks over a temp folder.
- `cmd/jrep/args.go:195-198` copies the flag values into `cfg.Include` and `cfg.Exclude`.
- `README.md` documents the flags.

## Context

Prior runs: none.
