import { readFileSync, writeFileSync, existsSync } from "node:fs";

export function dbPath() {
  return process.env.SPLIT_DB ?? "split.json";
}

export function load(path = dbPath()) {
  if (!existsSync(path)) return { nextId: 1, expenses: [] };
  return JSON.parse(readFileSync(path, "utf8"));
}

export function save(db, path = dbPath()) {
  writeFileSync(path, JSON.stringify(db, null, 2) + "\n");
}

export function addExpense(db, { payer, amountCents, participants, note }) {
  const expense = { id: db.nextId, payer, amountCents, participants, note: note ?? "" };
  db.expenses.push(expense);
  db.nextId += 1;
  return expense;
}
