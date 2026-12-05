import { readFileSync, writeFileSync, existsSync } from 'node:fs';

const path = () => process.env.TASKLOG_DB || 'tasklog.json';

export function load() {
  if (!existsSync(path())) return { nextId: 1, entries: [] };
  return JSON.parse(readFileSync(path(), 'utf8'));
}

export function save(db) {
  writeFileSync(path(), JSON.stringify(db, null, 2) + '\n');
}

export function running(db) {
  return db.entries.find((e) => e.end === null);
}

export function addEntry(db, { project, start, note }) {
  const entry = { id: db.nextId++, project, start, end: null, note };
  db.entries.push(entry);
  return entry;
}
