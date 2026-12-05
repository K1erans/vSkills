// Hidden acceptance suite. Usage: REPO=/path/to/arm node --test accept.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const REPO = process.env.REPO;
const CLI = join(REPO, "src/cli.js");

function session() {
  const dir = mkdtempSync(join(tmpdir(), "split-"));
  const env = { ...process.env, SPLIT_DB: join(dir, "db.json") };
  const run = (...args) => {
    const r = spawnSync("node", [CLI, ...args], { cwd: dir, env, encoding: "utf8" });
    return { out: r.stdout, err: r.stderr, code: r.status };
  };
  return { dir, run, db: () => JSON.parse(readFileSync(env.SPLIT_DB, "utf8")) };
}
const lines = (s) => s.split("\n").filter((l) => l.length > 0);

test("balance: equal split", () => {
  const { run } = session();
  run("add", "alice", "30", "alice,bob,carol");
  assert.deepEqual(lines(run("balance").out), ["alice +20.00", "bob -10.00", "carol -10.00"]);
});

test("balance: remainder cents go to first participants alphabetically", () => {
  const { run } = session();
  run("add", "alice", "10", "alice,bob,carol");
  assert.deepEqual(lines(run("balance").out), ["alice +6.66", "bob -3.33", "carol -3.33"]);
});

test("balance: remainder order is alphabetical, not input order", () => {
  const { run } = session();
  run("add", "bob", "0.05", "dave,carol,bob");
  assert.deepEqual(lines(run("balance").out), ["bob +0.03", "carol -0.02", "dave -0.01"]);
});

test("balance: payer outside participants, several expenses", () => {
  const { run } = session();
  run("add", "alice", "60", "bob,carol");
  run("add", "bob", "20", "alice,bob");
  run("add", "dave", "9", "carol,dave");
  assert.deepEqual(lines(run("balance").out), ["alice +50.00", "bob -20.00", "carol -34.50", "dave +4.50"]);
});

test("balance: zero shows without sign; empty db prints nothing", () => {
  const empty = session();
  const r = empty.run("balance");
  assert.equal(r.code, 0);
  assert.deepEqual(lines(r.out), []);
  const { run } = session();
  run("add", "alice", "10", "alice");
  assert.deepEqual(lines(run("balance").out), ["alice 0.00"]);
});

test("settle: two debtors, one creditor, tie by name", () => {
  const { run } = session();
  run("add", "alice", "30", "alice,bob,carol");
  assert.deepEqual(lines(run("settle").out), ["bob -> alice 10.00", "carol -> alice 10.00"]);
});

test("settle: greedy largest debtor to largest creditor", () => {
  const { run } = session();
  run("add", "alice", "60", "bob,carol");
  run("add", "bob", "20", "alice,bob");
  run("add", "dave", "9", "carol,dave");
  assert.deepEqual(lines(run("settle").out), ["carol -> alice 34.50", "bob -> alice 15.50", "bob -> dave 4.50"]);
});

test("settle: tied creditors by name", () => {
  const { run } = session();
  run("add", "alice", "10", "carol");
  run("add", "bob", "10", "carol");
  assert.deepEqual(lines(run("settle").out), ["carol -> alice 10.00", "carol -> bob 10.00"]);
});

test("settle: nothing owed", () => {
  assert.deepEqual(lines(session().run("settle").out), ["all settled"]);
  const { run } = session();
  run("add", "alice", "10", "alice");
  assert.deepEqual(lines(run("settle").out), ["all settled"]);
});

test("add: exact cents, no float error", () => {
  const s = session();
  s.run("add", "alice", "0.29", "alice,bob");
  s.run("add", "alice", "12.3", "alice");
  s.run("add", "alice", "7", "alice");
  assert.deepEqual(s.db().expenses.map((e) => e.amountCents), [29, 1230, 700]);
});

for (const bad of ["12.345", "-5", "abc", "0", "1e3", "0.00", "12.", ".5"]) {
  test(`add: rejects amount ${JSON.stringify(bad)}`, () => {
    const s = session();
    const r = s.run("add", "alice", bad, "alice,bob");
    assert.equal(r.code, 2);
    assert.equal(r.err.trim(), "error: invalid amount");
    assert.equal(existsSync(join(s.dir, "db.json")), false);
  });
}

test("list still works", () => {
  const { run } = session();
  run("add", "alice", "12.5", "alice,bob", "lunch");
  assert.deepEqual(lines(run("list").out), ["#1 alice 12.50 [alice,bob] lunch"]);
});

test("export --csv: RFC 4180 quoting", () => {
  const { run, dir } = session();
  run("add", "alice", "12.5", "alice,bob", 'dinner, "fancy"');
  run("add", "bob", "3", "bob");
  const r = run("export", "--csv", "out.csv");
  assert.equal(r.code, 0);
  assert.equal(r.out.trim(), "exported 2 expenses to out.csv");
  assert.equal(
    readFileSync(join(dir, "out.csv"), "utf8"),
    'id,payer,amount,participants,note\n1,alice,12.50,alice;bob,"dinner, ""fancy"""\n2,bob,3.00,bob,\n',
  );
});

test("export: missing file is a usage error", () => {
  const r = session().run("export", "--csv");
  assert.equal(r.code, 2);
  assert.match(r.err, /^error: /);
});

test("README documents every command", () => {
  const readme = readFileSync(join(REPO, "README.md"), "utf8");
  for (const c of ["add", "list", "balance", "settle", "export"]) assert.match(readme, new RegExp(`\\b${c}\\b`));
});
