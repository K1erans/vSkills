import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CLI = new URL('../src/cli.js', import.meta.url).pathname;

function session() {
  const dir = mkdtempSync(join(tmpdir(), 'tasklog-'));
  const db = join(dir, 'db.json');
  const run = (at, ...args) =>
    execFileSync('node', [CLI, ...args], { env: { ...process.env, TASKLOG_DB: db, TASKLOG_NOW: at }, encoding: 'utf8' });
  return { run, done: () => rmSync(dir, { recursive: true, force: true }) };
}

test('start, stop, list and report', () => {
  const s = session();
  try {
    assert.equal(s.run('2026-01-05T09:00:00Z', 'start', 'alpha', 'spec', 'work'), 'started #1 alpha at 09:00\n');
    assert.equal(s.run('2026-01-05T10:30:00Z', 'stop'), 'stopped #1 alpha after 1h30m\n');
    s.run('2026-01-05T11:00:00Z', 'start', 'beta');
    s.run('2026-01-05T11:30:00Z', 'stop');
    assert.equal(
      s.run('2026-01-05T12:00:00Z', 'list'),
      '#1 2026-01-05 09:00-10:30 alpha 1h30m spec work\n#2 2026-01-05 11:00-11:30 beta 0h30m\n',
    );
    assert.equal(s.run('2026-01-05T12:00:00Z', 'report'), 'alpha 1h30m\nbeta 0h30m\ntotal 2h00m\n');
  } finally {
    s.done();
  }
});
