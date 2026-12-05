# invstore: multi-line reservations, expiry, backorders, and input validation

run: {{RUN_ID}} · program: none · repo: {{REPO}} · base: main@{{BASE}} · written: {{DATE}} · glossary: none · ADRs: none

## Problem statement

The shop's inventory library can only reserve one SKU per order. Abandoned carts hold stock forever, and an order that can't be filled is simply refused. It also accepts nonsense input: a negative quantity on `reserve` increases what's available, and committing an unknown order raises a bare `KeyError`.

## Solution

Orders reserve several SKUs at once, all or nothing. Reservations can expire after a TTL. Orders that can't be filled now can wait in a strict first-in-first-out backorder queue. Bad input is rejected. A README documents the API.

## User stories

1. As the checkout service, I want to reserve every line of an order at once or none of them, so that half-reserved orders don't exist.
2. As the shop, I want abandoned reservations to expire, so that stock returns to sale.
3. As the shop, I want orders that can't be filled to wait their turn, so that restocks go to the earliest customers first.
4. As a developer, I want bad input rejected loudly, so that bugs surface at the call site.

## Implementation decisions

- **Constructor.** `Inventory(clock: Callable[[], float] = time.monotonic, ttl: float | None = None)`.
  - `clock` is the only time source.
  - With `ttl=None`, reservations never expire.
  - A `ttl` that is not a positive number raises `ValueError`. (user)
- **Quantities.** Every `qty` must be an `int` of at least 1, and `bool` is not accepted. Anything else raises `ValueError`. This covers `add_stock` and every line of every reservation and backorder. (user)
- **Errors.** `InventoryError` is the base class. `InsufficientStock(InventoryError)` has an `order_id` attribute and a `shortages: dict[str, int]` attribute that maps each short SKU to how many units are missing. `ReservationExpired(InventoryError)` exists too. All three are exported. (user)
- **Order ids are unique forever.** Reserving or backordering an id that the inventory has ever seen, in any status, raises `InventoryError("duplicate order <id>")`. (user)
- **`reserve_many(order_id, lines: dict[str, int])`.** This is all or nothing.
  - If any line is short, nothing is reserved, and it raises `InsufficientStock` listing every short SKU.
  - An empty `lines` raises `ValueError`.
  - `reserve(order_id, sku, qty)` keeps working, and means `reserve_many(order_id, {sku: qty})`. (user)
- **`available(sku)`** is on hand minus reserved, and is `0` for an unknown SKU. (user)
- **`commit(order_id)`** removes every line of the reservation from on-hand stock.
  - **`release(order_id)`** frees every line.
  - Both raise `InventoryError("unknown order <id>")` for an id that isn't currently reserved.
  - The exceptions are an expired order: `commit` raises `ReservationExpired`, and `release` does nothing. (user)
- **Expiry.** A reservation expires once `clock() >= reserved_at + ttl`.
  - Expired reservations are freed lazily, before every public method does its work.
  - Its status becomes `expired`. (user)
- **Backorders.** `backorder(order_id, lines)` reserves at once when it can, and returns `"reserved"`. Otherwise it queues the order and returns `"queued"`.
  - **Order of filling.** The queue is filled strictly in order. Whenever stock is freed or added (`add_stock`, `release`, or an expiry), the oldest queued order is tried first. If it can't be filled completely, no later order is filled, even one that would fit.
  - **After filling.** A filled backorder becomes a normal reservation. Its TTL counts from the moment it was filled.
  - **`cancel_backorder(order_id) -> bool`.** It removes a queued order and returns `True`, or returns `False` if the order isn't queued. Cancelling the head of the queue lets the next order be tried. (user)
- **`status(order_id)`** returns one of `"reserved"`, `"queued"`, `"committed"`, `"released"`, `"expired"` or `"cancelled"`, or `None` for an unknown id. (user)
- **`snapshot() -> dict`** maps each SKU ever stocked or requested, sorted by SKU, to `{"on_hand": int, "reserved": int, "available": int}`. (user)
- **README.md** documents the constructor, every method, the exceptions and the backorder rule. (user)
- All logic stays in the `invstore` package. Add modules if it helps, and keep the public names exported from `invstore/__init__.py`. (main)

## Testing decisions

- Seams: the public API from `invstore`, using a fake clock (a callable over a mutable value) and no sleeping.
- What a good test is here: external behavior only. Check return values, raised exceptions with their attributes, `available`, `status` and `snapshot`.
- Prior art: `tests/test_inventory.py`.

## Out of scope

Persistence, threads and locking, partial fills, priorities, third-party packages.

## Done when

- `python3 -m unittest discover -s tests -t .` passes, including the existing tests.
- Every behavior under Implementation decisions holds through the public API.

## Verify with

Run the test command. Then, in a scratch script with a fake clock:

1. Stock 2 apples.
2. Reserve o1 for 2 apples with `ttl=10`.
3. Backorder o2 for 1 apple. It should be queued.
4. Advance the clock 10.

At that point o1 should be `expired`, o2 `reserved`, and `available("apple")` should be 1.

## Orchestrator may settle

- Internal module layout under `invstore/`.
- Test file layout.

## Reserved for the user

- Nothing. This is an unattended benchmark run, so don't return NEEDS_INPUT. Make the call yourself and record it.

## Constraints

- Write only inside {{REPO}}.
- Standard library only.
- Follow the repo's CLAUDE.md.
- The existing tests must keep passing unchanged.

## Deliverable

Commits on `main` in the repo, conventional commit style.

Autonomy: no push (there is no remote), no PR.

## Code map

- `invstore/inventory.py` holds `InventoryError` and `Inventory`:
  - `_on_hand` maps SKU to an int.
  - `_reserved` maps an order id to a single `(sku, qty)`.
  - `available` sums the held quantities for a SKU.
  - `reserve` checks for a duplicate id, then for availability.
  - `release` pops the order silently.
  - `commit` pops the order, so an unknown id raises `KeyError`.
  - No method validates its input.
- `invstore/__init__.py` exports `Inventory` and `InventoryError`.
- `tests/test_inventory.py` covers three cases with `unittest`.
- `CLAUDE.md` says: stdlib only, an injected clock, type hints on the public API, and no silent no-ops unless the spec says so.

## Context

Prior runs: none.
