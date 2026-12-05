#!/usr/bin/env node
import { load, save, addExpense } from "./store.js";

function fail(message) {
  process.stderr.write(`error: ${message}\n`);
  process.exit(2);
}

function cmdAdd([payer, amount, participantList, note]) {
  if (!payer || !amount || !participantList) fail("usage: add <payer> <amount> <a,b,c> [note]");
  const amountCents = Math.round(parseFloat(amount) * 100);
  const participants = participantList.split(",").map((p) => p.trim()).filter(Boolean);
  const db = load();
  const expense = addExpense(db, { payer, amountCents, participants, note });
  save(db);
  console.log(`added #${expense.id}`);
}

function cmdList() {
  const db = load();
  for (const e of db.expenses) {
    console.log(`#${e.id} ${e.payer} ${(e.amountCents / 100).toFixed(2)} [${e.participants.join(",")}] ${e.note}`.trimEnd());
  }
}

const [command, ...args] = process.argv.slice(2);
const commands = { add: cmdAdd, list: cmdList };
if (!commands[command]) fail(`unknown command: ${command ?? "(none)"}`);
commands[command](args);
