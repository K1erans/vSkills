import { test } from "node:test";
import assert from "node:assert/strict";
import { addExpense } from "../src/store.js";

test("addExpense assigns increasing ids", () => {
  const db = { nextId: 1, expenses: [] };
  addExpense(db, { payer: "alice", amountCents: 1000, participants: ["alice", "bob"] });
  const second = addExpense(db, { payer: "bob", amountCents: 500, participants: ["bob"] });
  assert.equal(second.id, 2);
  assert.equal(db.expenses.length, 2);
});
