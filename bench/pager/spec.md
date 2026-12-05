# pager: fix page counts, the last page, and input checks

run: {{RUN_ID}} · program: none · repo: {{REPO}} · base: main@{{BASE}} · written: {{DATE}} · glossary: none · ADRs: none

## Problem statement

`page_window(total, page, per_page)` rounds the page count down, so 25 items at 10 per page report 2 pages and page 3 claims there's no page. The last page's `end` runs past `total`. Nonsense input such as `per_page=0` crashes with `ZeroDivisionError` or returns garbage.

## Solution

Fix the page count and the last page, define pages past the end, and reject bad input.

## User stories

1. As a list view, I want 25 items at 10 per page to give 3 pages with the last showing items 20-25, so that no items are lost.
2. As a developer, I want bad arguments rejected loudly, so that bugs surface at the call site.

## Implementation decisions

- **Inputs.** `total` must be an `int` of at least 0. `page` and `per_page` must be `int`s of at least 1. `bool` is not accepted. Anything else raises `ValueError` naming the argument. (user)
- **`pages`** is the number of pages needed to show `total` items, and is at least 1, so 0 items give 1 empty page. (user)
- **`start`** is `(page - 1) * per_page`, and **`end`** is `start + per_page`, both capped at `total`. `end` is exclusive. (user)
- **A page past the last** returns `start == end == total`, with `has_prev` true and `has_next` false. (user)
- **`has_prev`** is `page > 1`. **`has_next`** is `page < pages`.
- Exact for any size of `int`.
- The return value stays a dict with the same five keys.

## Testing decisions

- Seam: `pager.page_window`, called directly.
- Prior art: `tests/test_window.py`.

## Out of scope

Cursor pagination, new functions, and any change outside `pager/window.py` and the tests.

## Done when

- `python3 -m unittest discover -s tests -t .` passes, including the existing tests.
- Every behavior under Implementation decisions holds.

## Verify with

1. Run the test command.
2. `page_window(25, 3, 10)` returns start 20, end 25, pages 3, has_prev True, has_next False.

## Orchestrator may settle

- Nothing beyond test layout.

## Reserved for the user

- Nothing. This is an unattended benchmark run, so don't return NEEDS_INPUT. Make the call yourself and record it.

## Constraints

- Write only inside {{REPO}}. Standard library only. Existing tests keep passing unchanged.

## Deliverable

Commits on `main` in the repo, conventional commit style.

Autonomy: no push, no PR.

## Code map

- `pager/window.py`: `page_window` computes `pages` with floor division and doesn't cap `end` or check input.
- `tests/test_window.py`: the existing tests.

## Context

Prior runs: none.
