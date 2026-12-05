// Hidden acceptance tests for the tasklog bench. Run: REPO=<path> node --test accept.test.js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const REPO = process.env.REPO;
const CLI = join(REPO, 'src/cli.js');

function seed(entries, nextId = (entries || []).length + 1) {
  const dir = mkdtempSync(join(tmpdir(), 'tl-accept-'));
  const db = join(dir, 'db.json');
  if (entries) writeFileSync(db, JSON.stringify({ nextId, entries }));
  const run = (now, ...args) => {
    const r = spawnSync('node', [CLI, ...args], { env: { ...process.env, TASKLOG_DB: db, TASKLOG_NOW: now }, encoding: 'utf8' });
    return { out: r.stdout, err: r.stderr, code: r.status };
  };
  const read = () => JSON.parse(readFileSync(db, 'utf8'));
  return { run, read, db, done: () => rmSync(dir, { recursive: true, force: true }) };
}
const e = (id, project, start, end, note = '') => ({ id, project, start, end, note });
const NOW = '2026-01-10T12:00:00Z';

function with_(entries, fn) {
  const s = seed(entries);
  try { fn(s); } finally { s.done(); }
}

test('existing behavior: start, stop, list, report', () => with_(null, (s) => {
  assert.equal(s.run('2026-01-05T09:00:00Z', 'start', 'alpha', 'spec').out, 'started #1 alpha at 09:00\n');
  assert.equal(s.run('2026-01-05T10:30:00Z', 'stop').out, 'stopped #1 alpha after 1h30m\n');
  assert.equal(s.run(NOW, 'list').out, '#1 2026-01-05 09:00-10:30 alpha 1h30m spec\n');
  assert.equal(s.run(NOW, 'report').out, 'alpha 1h30m\ntotal 1h30m\n');
}));

test('duration floors to whole minutes', () => with_([
  e(1, 'a', '2026-01-05T09:00:00Z', '2026-01-05T09:59:59Z'),
  e(2, 'b', '2026-01-05T10:00:00Z', '2026-01-05T11:59:40Z'),
], (s) => {
  assert.equal(s.run(NOW, 'report').out, 'a 0h59m\nb 1h59m\ntotal 2h59m\n');
}));

test('stop prints floored duration', () => with_(null, (s) => {
  s.run('2026-01-05T09:00:00Z', 'start', 'a');
  assert.equal(s.run('2026-01-05T09:59:59Z', 'stop').out, 'stopped #1 a after 0h59m\n');
}));

test('totals floor the sum, not the sum of floors', () => with_([
  e(1, 'a', '2026-01-05T09:00:00Z', '2026-01-05T09:00:40Z'),
  e(2, 'a', '2026-01-05T10:00:00Z', '2026-01-05T10:00:40Z'),
], (s) => {
  assert.equal(s.run(NOW, 'report').out, 'a 0h01m\ntotal 0h01m\n');
}));

test('report counts a running entry up to now', () => with_([
  e(1, 'a', '2026-01-10T10:00:00Z', null),
], (s) => {
  assert.equal(s.run(NOW, 'report').out, 'a 2h00m\ntotal 2h00m\n');
}));

test('report --since/--until clips entries to the window', () => with_([
  e(1, 'a', '2026-01-04T22:00:00Z', '2026-01-05T02:00:00Z'),
  e(2, 'b', '2026-01-06T10:00:00Z', '2026-01-06T11:00:00Z'),
  e(3, 'c', '2026-01-07T23:00:00Z', '2026-01-08T01:00:00Z'),
], (s) => {
  assert.equal(s.run(NOW, 'report', '--since', '2026-01-05', '--until', '2026-01-07').out, 'a 2h00m\nb 1h00m\nc 1h00m\ntotal 4h00m\n');
}));

test('report --since alone leaves the end open', () => with_([
  e(1, 'a', '2026-01-04T10:00:00Z', '2026-01-04T11:00:00Z'),
  e(2, 'b', '2026-01-08T10:00:00Z', '2026-01-08T11:00:00Z'),
], (s) => {
  assert.equal(s.run(NOW, 'report', '--since', '2026-01-05').out, 'b 1h00m\ntotal 1h00m\n');
}));

test('report --until alone leaves the start open', () => with_([
  e(1, 'a', '2026-01-04T10:00:00Z', '2026-01-04T11:00:00Z'),
  e(2, 'b', '2026-01-08T10:00:00Z', '2026-01-08T11:00:00Z'),
], (s) => {
  assert.equal(s.run(NOW, 'report', '--until', '2026-01-05').out, 'a 1h00m\ntotal 1h00m\n');
}));

test('empty window prints total 0h00m', () => with_([
  e(1, 'a', '2026-01-04T10:00:00Z', '2026-01-04T11:00:00Z'),
], (s) => {
  assert.equal(s.run(NOW, 'report', '--since', '2026-01-06', '--until', '2026-01-06').out, 'total 0h00m\n');
}));

test('bad date is rejected', () => with_([], (s) => {
  const r = s.run(NOW, 'report', '--since', '2026/01/05');
  assert.equal(r.err, 'error: invalid date: 2026/01/05\n');
  assert.equal(r.code, 2);
}));

test('since after until is an empty range', () => with_([], (s) => {
  const r = s.run(NOW, 'report', '--since', '2026-01-07', '--until', '2026-01-05');
  assert.equal(r.err, 'error: empty range\n');
  assert.equal(r.code, 2);
}));

test('unknown report option is a usage error', () => with_([], (s) => {
  const r = s.run(NOW, 'report', '--weekly');
  assert.equal(r.code, 2);
  assert.match(r.err, /^error: usage/);
}));

test('report --by day splits across midnight', () => with_([
  e(1, 'alpha', '2026-01-05T22:00:00Z', '2026-01-06T01:30:00Z'),
], (s) => {
  assert.equal(
    s.run(NOW, 'report', '--by', 'day').out,
    '2026-01-05\n  alpha 2h00m\n  total 2h00m\n2026-01-06\n  alpha 1h30m\n  total 1h30m\ntotal 3h30m\n',
  );
}));

test('report --by day sorts projects and days, omits empty days', () => with_([
  e(1, 'beta', '2026-01-07T09:00:00Z', '2026-01-07T10:00:00Z'),
  e(2, 'alpha', '2026-01-07T11:00:00Z', '2026-01-07T11:30:00Z'),
  e(3, 'alpha', '2026-01-05T09:00:00Z', '2026-01-05T09:15:00Z'),
], (s) => {
  assert.equal(
    s.run(NOW, 'report', '--by', 'day').out,
    '2026-01-05\n  alpha 0h15m\n  total 0h15m\n2026-01-07\n  alpha 0h30m\n  beta 1h00m\n  total 1h30m\ntotal 1h45m\n',
  );
}));

test('report --by day with a window', () => with_([
  e(1, 'a', '2026-01-05T22:00:00Z', '2026-01-06T01:00:00Z'),
  e(2, 'a', '2026-01-07T09:00:00Z', '2026-01-07T10:00:00Z'),
], (s) => {
  assert.equal(
    s.run(NOW, 'report', '--by', 'day', '--since', '2026-01-06').out,
    '2026-01-06\n  a 1h00m\n  total 1h00m\n2026-01-07\n  a 1h00m\n  total 1h00m\ntotal 2h00m\n',
  );
}));

test('report --by day with nothing prints only the total', () => with_([], (s) => {
  assert.equal(s.run(NOW, 'report', '--by', 'day').out, 'total 0h00m\n');
}));

test('amend sets the end with HH:MM on the start date', () => with_([
  e(1, 'a', '2026-01-05T09:00:00Z', '2026-01-05T17:00:00Z'),
], (s) => {
  const r = s.run(NOW, 'amend', '1', '--end', '10:15');
  assert.equal(r.out, 'amended #1 a 09:00-10:15 1h15m\n');
  assert.equal(s.read().entries[0].end.slice(0, 16), '2026-01-05T10:15');
}));

test('amend accepts a full UTC time and stops a running entry', () => with_([
  e(1, 'a', '2026-01-09T22:00:00Z', null),
], (s) => {
  assert.equal(s.run(NOW, 'amend', '1', '--end', '2026-01-10T00:30Z').out, 'amended #1 a 22:00-00:30 2h30m\n');
  assert.equal(s.run(NOW, 'report').out, 'a 2h30m\ntotal 2h30m\n');
}));

test('amend errors: unknown id, end before start, bad time', () => with_([
  e(1, 'a', '2026-01-05T09:00:00Z', '2026-01-05T10:00:00Z'),
], (s) => {
  let r = s.run(NOW, 'amend', '7', '--end', '10:00');
  assert.equal(r.err, 'error: no entry #7\n'); assert.equal(r.code, 2);
  r = s.run(NOW, 'amend', '1', '--end', '09:00');
  assert.equal(r.err, 'error: end must be after start\n'); assert.equal(r.code, 2);
  r = s.run(NOW, 'amend', '1', '--end', 'soon');
  assert.equal(r.err, 'error: invalid time: soon\n'); assert.equal(r.code, 2);
}));

test('amend rejects an overlap and allows touching', () => with_([
  e(1, 'a', '2026-01-05T09:00:00Z', '2026-01-05T10:00:00Z'),
  e(2, 'b', '2026-01-05T11:00:00Z', '2026-01-05T12:00:00Z'),
], (s) => {
  const r = s.run(NOW, 'amend', '1', '--end', '11:30');
  assert.equal(r.err, 'error: overlaps #2\n'); assert.equal(r.code, 2);
  assert.equal(s.read().entries[0].end, '2026-01-05T10:00:00Z');
  assert.equal(s.run(NOW, 'amend', '1', '--end', '11:00').code, 0);
}));

test('amend checks overlap against a running entry', () => with_([
  e(1, 'a', '2026-01-10T08:00:00Z', '2026-01-10T09:00:00Z'),
  e(2, 'b', '2026-01-10T10:00:00Z', null),
], (s) => {
  const r = s.run(NOW, 'amend', '1', '--end', '10:30');
  assert.equal(r.err, 'error: overlaps #2\n'); assert.equal(r.code, 2);
}));

test('README documents every command and the report options', () => {
  const p = join(REPO, 'README.md');
  assert.ok(existsSync(p));
  const text = readFileSync(p, 'utf8');
  for (const w of ['start', 'stop', 'list', 'report', 'amend', '--since', '--until', '--by day']) assert.ok(text.includes(w), w);
});
