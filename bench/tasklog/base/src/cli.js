#!/usr/bin/env node
import { load, save, running, addEntry } from './store.js';
import { now } from './clock.js';
import { formatDuration } from './duration.js';

const USAGE = 'usage: tasklog <start <project> [note] | stop | list | report>';

function fail(msg) {
  process.stderr.write(`error: ${msg}\n`);
  process.exit(2);
}

function hhmm(iso) {
  return iso.slice(11, 16);
}

function cmdStart([project, ...noteWords]) {
  if (!project) fail(USAGE);
  const db = load();
  const current = running(db);
  if (current) fail(`already tracking ${current.project}`);
  const entry = addEntry(db, { project, start: new Date(now()).toISOString(), note: noteWords.join(' ') });
  save(db);
  console.log(`started #${entry.id} ${project} at ${hhmm(entry.start)}`);
}

function cmdStop() {
  const db = load();
  const current = running(db);
  if (!current) fail('nothing running');
  current.end = new Date(now()).toISOString();
  save(db);
  const ms = Date.parse(current.end) - Date.parse(current.start);
  console.log(`stopped #${current.id} ${current.project} after ${formatDuration(ms)}`);
}

function cmdList() {
  const db = load();
  for (const e of db.entries) {
    const end = e.end ? hhmm(e.end) : '…';
    const ms = (e.end ? Date.parse(e.end) : now()) - Date.parse(e.start);
    const note = e.note ? ` ${e.note}` : '';
    console.log(`#${e.id} ${e.start.slice(0, 10)} ${hhmm(e.start)}-${end} ${e.project} ${formatDuration(ms)}${note}`);
  }
}

function cmdReport() {
  const db = load();
  const totals = {};
  let all = 0;
  for (const e of db.entries) {
    if (!e.end) continue;
    const ms = Date.parse(e.end) - Date.parse(e.start);
    totals[e.project] = (totals[e.project] || 0) + ms;
    all += ms;
  }
  for (const p of Object.keys(totals).sort()) console.log(`${p} ${formatDuration(totals[p])}`);
  console.log(`total ${formatDuration(all)}`);
}

const commands = { start: cmdStart, stop: cmdStop, list: cmdList, report: cmdReport };
const [command, ...args] = process.argv.slice(2);
if (!command || !Object.hasOwn(commands, command)) fail(USAGE);
commands[command](args);
