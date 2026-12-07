# Design lenses: tests and examples

The six lenses of `SKILL.md`, each with its test and a before and after. Examples are TypeScript. The principles hold in any language.

## 1. Single source of truth

Store each fact once and derive everything else. *Test:* if the inputs change later, should this value change too? Yes: compute it. No: it is a historical fact (the price on a past receipt), so store it. A private, rebuildable cache is fine.

```ts
// Before: total is a second copy of items, free to disagree
type Cart = { items: Item[]; total: number }

// After: derived on demand; the receipt freezes what was actually charged
type Cart = { items: Item[] }
const total = (cart: Cart) => cart.items.reduce((sum, i) => sum + i.price * i.qty, 0)
type Receipt = { items: Item[]; paid: number }
```

## 2. Functional core, imperative shell

Put complex or stateful decisions in pure functions: inputs in, a decision value out, I/O at the edge. Property tests, state-machine tests and simulations then cost almost nothing. Trivial glue stays as it is.

```ts
// Before: the rule can't run without a database, a clock and a mailer
async function remind(id: string) {
  const inv = await db.invoices.get(id)
  if (inv.paid || Date.now() < inv.dueAt) return
  await mailer.send(inv.email, Date.now() < inv.dueAt + 7 * DAY ? "nudge" : "final")
}

// After: the core decides, the shell fetches and acts
const reminder = (inv: Invoice, now: number): "none" | "nudge" | "final" =>
  inv.paid || now < inv.dueAt ? "none" : now < inv.dueAt + 7 * DAY ? "nudge" : "final"

async function remind(id: string) {
  const inv = await db.invoices.get(id)
  const kind = reminder(inv, Date.now())
  if (kind !== "none") await mailer.send(inv.email, kind)
}
```

## 3. Make illegal states unrepresentable (parse, don't validate)

Model real structural states as a union. Parse messy value invariants (IDs, emails, card numbers) once at the boundary into a branded or opaque type, so the inside works with proof instead of re-validating raw values.

```ts
// Before: 8 combinations, 3 legal; every function taking an email re-checks it
type Signup = { loading: boolean; user?: User; error?: string }
declare function invite(email: string): void

// After: only the legal states exist; holding an Email proves it parsed
type Signup = { state: "loading" } | { state: "done"; user: User } | { state: "failed"; error: string }
type Email = string & { readonly __brand: "Email" }
declare function parseEmail(raw: string): Email | undefined
declare function invite(email: Email): void
```

## 4. Declarative replace over incremental mutation

Say what the state is, not the steps to reach it. When one owner holds the whole state, replacing the whole value makes retries safe, undo trivial and half-applied states impossible. When several writers each contribute (counters, spend, logs), send idempotent deltas or events instead.

```ts
// Before: a retry inserts twice; a crash between the calls leaves half a change
await layout.insert(dashboard, 1, chart)
await layout.remove(dashboard, 3)

// After, single owner: set the whole value
await layout.set(dashboard, [header, chart, table])

// After, concurrent writers: send an event deduplicated by id
await spend.record({ id: chargeId, account, cents: 500 })
```

## 5. Orthogonality

Keep independent axes independent. Tangling shows up as sibling functions copy-pasted per variant, two concerns braided into one flag, or a positional boolean tail. Prefer one explicit, regular call shape over convenience wrappers.

```ts
// Before: a sibling per combination, then a boolean tail for the rest
exportUsersCsv(); exportUsersJson(); exportOrdersCsv()
exportData("orders", true, false)

// After: one named argument per axis
exportData({ table: "orders", format: "csv", gzip: true })
```

## 6. Encapsulation

Each module hides one decision that may change, its secret: storage, wire format, key layout, TTL, retry policy. *Test:* change that decision and count the callers outside the module that must change. Each one is a leak. A module that hides nothing is a fake seam: delete it. This is codebase-design's depth and deletion test from the other side.

```ts
// Before: every caller knows the store, the key layout, the encoding and the TTL
await redis.set(`session:${user.id}`, JSON.stringify(session), "EX", 3600)

// After: all four can change inside one module
await sessions.save(user.id, session)

// Fake seam: hides nothing, so delete it and call the client
const getUser = (id: string) => userClient.getUser(id)
```
