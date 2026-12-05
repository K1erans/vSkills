// Edge battery for jobq: races and cases the spec implies but doesn't spell out. Written before any arm ran.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const { createQueue } = await import(join(process.env.REPO, 'src/queue.js'));
function deferred() { let resolve, reject; const promise = new Promise((a, b) => { resolve = a; reject = b; }); return { promise, resolve, reject }; }
const tick = () => new Promise((r) => setImmediate(r));
async function settle(n = 6) { for (let i = 0; i < n; i++) await tick(); }
const withTimeout = (p, ms = 500) => Promise.race([p.then(() => 'resolved'), new Promise((r) => setTimeout(() => r('timeout'), ms))]);
function tmpJournal() { const d = mkdtempSync(join(tmpdir(), 'jobq-bat-')); return { path: join(d, 'j.jsonl'), done: () => rmSync(d, { recursive: true, force: true }) }; }

test('a cancelled running job keeps its slot until its handler settles', async () => {
  const gate = deferred(); const started = [];
  const q = createQueue({ handler: async (p) => { started.push(p); if (p === 1) await gate.promise; } });
  const one = q.add(1); q.add(2); await settle();
  q.cancel(one); await settle();
  assert.deepEqual(started, [1]);
  gate.resolve(); await q.onIdle();
  assert.deepEqual(started, [1, 2]);
});

test('a retry waits for a free slot', async () => {
  const wait = deferred(); const gateB = deferred(); let running = 0; let peak = 0;
  const q = createQueue({ retries: 1, sleep: () => wait.promise, handler: async (p, { attempt }) => {
    running++; peak = Math.max(peak, running);
    try { if (p === 'A' && attempt === 1) throw new Error('x'); if (p === 'B') await gateB.promise; } finally { running--; }
  } });
  q.add('A'); q.add('B'); await settle();
  wait.resolve(); await settle();
  gateB.resolve(); await q.onIdle();
  assert.equal(peak, 1);
});

test('onIdle does not resolve while a job is retrying', async () => {
  const wait = deferred();
  const q = createQueue({ retries: 1, sleep: () => wait.promise, handler: async (p, { attempt }) => { if (attempt === 1) throw new Error('x'); } });
  q.add(1); await settle();
  assert.equal(await withTimeout(q.onIdle(), 100), 'timeout');
  wait.resolve();
  assert.equal(await withTimeout(q.onIdle()), 'resolved');
});

test('cancelling the only retrying job lets onIdle resolve', async () => {
  const q = createQueue({ retries: 1, sleep: () => new Promise(() => {}), handler: async () => { throw new Error('x'); } });
  const id = q.add(1); await settle();
  q.cancel(id);
  assert.equal(await withTimeout(q.onIdle()), 'resolved');
});

test('two concurrent onIdle calls both resolve', async () => {
  const gate = deferred();
  const q = createQueue({ handler: async () => gate.promise });
  q.add(1); await settle();
  const a = q.onIdle(); const b = q.onIdle();
  gate.resolve();
  assert.deepEqual(await Promise.all([withTimeout(a), withTimeout(b)]), ['resolved', 'resolved']);
});

test('onIdle waits for jobs added while it is pending', async () => {
  const gates = [deferred(), deferred()]; const done = [];
  const q = createQueue({ handler: async (p) => { await gates[p].promise; done.push(p); } });
  q.add(0); await settle();
  const idle = q.onIdle();
  q.add(1); gates[0].resolve(); await settle();
  assert.equal(await withTimeout(idle, 100), 'timeout');
  gates[1].resolve(); await idle;
  assert.deepEqual(done, [0, 1]);
});

test('a handler returning a plain value is done', async () => {
  const q = createQueue({ handler: (p) => p + 1 });
  const id = q.add(1); await q.onIdle();
  assert.equal(q.status(id), 'done'); assert.equal(q.result(id), 2);
});

test('each attempt gets a fresh signal', async () => {
  const signals = [];
  const q = createQueue({ retries: 1, sleep: () => Promise.resolve(), handler: async (p, { signal, attempt }) => { signals.push(signal); if (attempt === 1) throw new Error('x'); } });
  q.add(1); await q.onIdle();
  assert.equal(signals.length, 2); assert.notEqual(signals[0], signals[1]); assert.equal(signals[1].aborted, false);
});

test('a thrown non-Error value is recorded', async () => {
  const q = createQueue({ handler: async () => { throw 'plain'; } });
  const id = q.add(1); await q.onIdle();
  assert.equal(q.status(id), 'failed'); assert.equal(q.error(id), 'plain');
});

test('backoffMs 0 still sleeps 0 before a retry', async () => {
  const sleeps = [];
  const q = createQueue({ retries: 1, sleep: (ms) => { sleeps.push(ms); return Promise.resolve(); }, handler: async (p, { attempt }) => { if (attempt === 1) throw new Error('x'); } });
  q.add(1); await q.onIdle();
  assert.deepEqual(sleeps, [0]);
});

test('peak concurrency is exact under load', async () => {
  let running = 0; let peak = 0;
  const q = createQueue({ concurrency: 7, handler: async () => { running++; peak = Math.max(peak, running); await tick(); await tick(); running--; } });
  const ids = []; for (let i = 0; i < 100; i++) ids.push(q.add(i));
  await q.onIdle();
  assert.equal(peak, 7); assert.ok(ids.every((id) => q.status(id) === 'done'));
});

test('journal records a cancelled end', async () => {
  const j = tmpJournal();
  try {
    const gate = deferred();
    const q = createQueue({ journal: j.path, handler: async (p) => { if (p === 1) await gate.promise; } });
    q.add(1); const two = q.add(2); await settle();
    q.cancel(two); gate.resolve(); await q.onIdle();
    const ends = readFileSync(j.path, 'utf8').trim().split('\n').map((l) => JSON.parse(l)).filter((l) => l.op === 'end');
    assert.ok(ends.some((l) => l.id === two && l.status === 'cancelled'));
  } finally { j.done(); }
});

test('recovered final statuses stay final', async () => {
  const j = tmpJournal();
  try {
    writeFileSync(j.path, [{ op: 'add', id: 1, payload: 'a' }, { op: 'end', id: 1, status: 'failed' }].map((l) => JSON.stringify(l)).join('\n') + '\n');
    const q = createQueue({ journal: j.path, handler: async () => {} });
    await q.onIdle();
    assert.equal(q.status(1), 'failed'); assert.equal(q.cancel(1), false);
  } finally { j.done(); }
});

test('recovered jobs get a fresh retry budget', async () => {
  const j = tmpJournal();
  try {
    writeFileSync(j.path, JSON.stringify({ op: 'add', id: 5, payload: 'a' }) + '\n');
    const attempts = [];
    const q = createQueue({ journal: j.path, retries: 2, sleep: () => Promise.resolve(), handler: async (p, { attempt }) => { attempts.push(attempt); if (attempt < 3) throw new Error('x'); } });
    await q.onIdle();
    assert.deepEqual(attempts, [1, 2, 3]); assert.equal(q.status(5), 'done'); assert.equal(q.add('b'), 6); await q.onIdle();
  } finally { j.done(); }
});

test('a missing journal file is created on first add', async () => {
  const j = tmpJournal();
  try {
    const q = createQueue({ journal: j.path, handler: async () => {} });
    q.add('a'); await q.onIdle();
    assert.ok(readFileSync(j.path, 'utf8').includes('"op":"add"'));
  } finally { j.done(); }
});

test('cancel inside the handler of another job is safe', async () => {
  const ran = [];
  const q = createQueue({ concurrency: 2, handler: async (p) => { ran.push(p); if (p === 'killer') q.cancel(3); await tick(); } });
  q.add('killer'); q.add('x'); q.add('victim'); await q.onIdle();
  assert.equal(q.status(3), 'cancelled'); assert.ok(!ran.includes('victim'));
});
