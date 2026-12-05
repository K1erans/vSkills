// Hidden acceptance tests for the jobq bench. Run: REPO=<path> node --test accept.test.js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, readFileSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const REPO = process.env.REPO;
const { createQueue } = await import(join(REPO, 'src/queue.js'));

function deferred() {
  let resolve, reject;
  const promise = new Promise((res, rej) => { resolve = res; reject = rej; });
  return { promise, resolve, reject };
}
const tick = () => new Promise((r) => setImmediate(r));
async function settle(n = 5) { for (let i = 0; i < n; i++) await tick(); }
const instantSleep = (log) => (ms) => { log.push(ms); return Promise.resolve(); };
function tmpJournal() {
  const dir = mkdtempSync(join(tmpdir(), 'jobq-accept-'));
  return { path: join(dir, 'journal.jsonl'), done: () => rmSync(dir, { recursive: true, force: true }) };
}
const lines = (p) => readFileSync(p, 'utf8').trim().split('\n').map((l) => JSON.parse(l));

test('default queue keeps existing behavior', async () => {
  const seen = [];
  const q = createQueue({ handler: async (p) => { seen.push(p); return p * 2; } });
  const a = q.add(1); const b = q.add(2);
  await q.onIdle();
  assert.deepEqual(seen, [1, 2]);
  assert.equal(q.status(a), 'done');
  assert.equal(q.result(b), 4);
});

test('invalid options throw RangeError', () => {
  const handler = async () => {};
  for (const opts of [{ concurrency: 0 }, { concurrency: 1.5 }, { retries: -1 }, { backoffMs: -1 }]) {
    assert.throws(() => createQueue({ handler, ...opts }), RangeError, JSON.stringify(opts));
  }
});

test('concurrency caps parallel attempts and starts in FIFO order', async () => {
  const gates = []; const started = []; let running = 0; let peak = 0;
  const q = createQueue({
    concurrency: 2,
    handler: async (p) => {
      started.push(p); running++; peak = Math.max(peak, running);
      const g = deferred(); gates[p] = g; await g.promise; running--;
    },
  });
  for (let i = 0; i < 5; i++) q.add(i);
  await settle();
  assert.deepEqual(started, [0, 1]);
  gates[1].resolve(); await settle();
  assert.deepEqual(started, [0, 1, 2]);
  gates[0].resolve(); gates[2].resolve(); await settle();
  gates[3].resolve(); await settle();
  gates[4]?.resolve(); await q.onIdle();
  assert.equal(peak, 2);
  assert.deepEqual(started, [0, 1, 2, 3, 4]);
});

test('handler receives an AbortSignal and the attempt number', async () => {
  let ctx;
  const q = createQueue({ handler: async (p, c) => { ctx = c; } });
  q.add('x'); await q.onIdle();
  assert.ok(ctx.signal instanceof AbortSignal);
  assert.equal(ctx.attempt, 1);
});

test('a synchronous throw counts as a failure', async () => {
  const q = createQueue({ handler: () => { throw new Error('sync'); } });
  const id = q.add(1); await q.onIdle();
  assert.equal(q.status(id), 'failed');
  assert.equal(q.error(id).message, 'sync');
});

test('retries with exponential backoff, then succeeds', async () => {
  const sleeps = []; const attempts = [];
  const q = createQueue({
    retries: 2, backoffMs: 10, sleep: instantSleep(sleeps),
    handler: async (p, { attempt }) => { attempts.push(attempt); if (attempt < 3) throw new Error(`fail ${attempt}`); return 'ok'; },
  });
  const id = q.add(1); await q.onIdle();
  assert.deepEqual(attempts, [1, 2, 3]);
  assert.deepEqual(sleeps, [10, 20]);
  assert.equal(q.status(id), 'done');
  assert.equal(q.result(id), 'ok');
});

test('retries exhausted: failed with the last error', async () => {
  const q = createQueue({
    retries: 1, sleep: instantSleep([]),
    handler: async (p, { attempt }) => { throw new Error(`fail ${attempt}`); },
  });
  const id = q.add(1); await q.onIdle();
  assert.equal(q.status(id), 'failed');
  assert.equal(q.error(id).message, 'fail 2');
});

test('a job waiting on backoff is retrying and holds no slot', async () => {
  const wait = deferred(); const gateB = deferred();
  const q = createQueue({
    retries: 1, sleep: () => wait.promise,
    handler: async (p, { attempt }) => { if (p === 'A' && attempt === 1) throw new Error('x'); if (p === 'B') await gateB.promise; },
  });
  const a = q.add('A'); const b = q.add('B');
  await settle();
  assert.equal(q.status(a), 'retrying');
  assert.equal(q.status(b), 'running');
  gateB.resolve(); wait.resolve(); await q.onIdle();
  assert.equal(q.status(a), 'done');
});

test('a retry runs ahead of jobs still queued', async () => {
  const wait = deferred(); const gateB = deferred(); const order = [];
  const q = createQueue({
    retries: 1, sleep: () => wait.promise,
    handler: async (p, { attempt }) => {
      order.push(`${p}${attempt}`);
      if (p === 'A' && attempt === 1) throw new Error('x');
      if (p === 'B') await gateB.promise;
    },
  });
  q.add('A'); q.add('B'); q.add('C');
  await settle();
  wait.resolve(); await settle();
  gateB.resolve(); await q.onIdle();
  assert.deepEqual(order, ['A1', 'B1', 'A2', 'C1']);
});

test('cancel a queued job', async () => {
  const gate = deferred(); const ran = [];
  const q = createQueue({ handler: async (p) => { ran.push(p); if (p === 1) await gate.promise; } });
  q.add(1); const two = q.add(2);
  await settle();
  assert.equal(q.cancel(two), true);
  assert.equal(q.status(two), 'cancelled');
  assert.equal(q.cancel(two), false);
  gate.resolve(); await q.onIdle();
  assert.deepEqual(ran, [1]);
});

test('cancel a running job: signal aborts, becomes cancelled, never retried', async () => {
  const gate = deferred(); let signal; let calls = 0;
  const q = createQueue({
    retries: 3, sleep: instantSleep([]),
    handler: async (p, ctx) => { calls++; signal = ctx.signal; await gate.promise; return 'finished anyway'; },
  });
  const id = q.add(1); await settle();
  assert.equal(q.status(id), 'running');
  assert.equal(q.cancel(id), true);
  assert.equal(signal.aborted, true);
  gate.resolve(); await q.onIdle();
  assert.equal(q.status(id), 'cancelled');
  assert.equal(calls, 1);
});

test('cancel a running job whose handler throws on abort', async () => {
  const q = createQueue({
    retries: 2, sleep: instantSleep([]),
    handler: (p, { signal }) => new Promise((_, reject) => signal.addEventListener('abort', () => reject(new Error('aborted')))),
  });
  const id = q.add(1); await settle();
  q.cancel(id); await q.onIdle();
  assert.equal(q.status(id), 'cancelled');
});

test('cancel during backoff stops the retry', async () => {
  const wait = deferred(); let calls = 0;
  const q = createQueue({ retries: 2, sleep: () => wait.promise, handler: async () => { calls++; throw new Error('x'); } });
  const id = q.add(1); await settle();
  assert.equal(q.status(id), 'retrying');
  assert.equal(q.cancel(id), true);
  assert.equal(q.status(id), 'cancelled');
  wait.resolve(); await settle(); await q.onIdle();
  assert.equal(calls, 1);
  assert.equal(q.status(id), 'cancelled');
});

test('cancel returns false for unknown and finished jobs', async () => {
  const q = createQueue({ handler: async () => 1 });
  const id = q.add(1); await q.onIdle();
  assert.equal(q.cancel(id), false);
  assert.equal(q.cancel(999), false);
  assert.equal(q.status(999), undefined);
});

test('onIdle resolves at once when nothing is pending', async () => {
  const q = createQueue({ handler: async () => {} });
  await q.onIdle();
});

test('journal records add and end lines', async () => {
  const j = tmpJournal();
  try {
    const q = createQueue({ journal: j.path, handler: async (p) => { if (p === 'bad') throw new Error('x'); } });
    q.add('ok'); q.add('bad'); await q.onIdle();
    const got = lines(j.path);
    assert.deepEqual(got.filter((l) => l.op === 'add'), [{ op: 'add', id: 1, payload: 'ok' }, { op: 'add', id: 2, payload: 'bad' }]);
    assert.deepEqual(got.filter((l) => l.op === 'end').sort((x, y) => x.id - y.id), [{ op: 'end', id: 1, status: 'done' }, { op: 'end', id: 2, status: 'failed' }]);
    assert.ok(got.findIndex((l) => l.op === 'end' && l.id === 1) > got.findIndex((l) => l.op === 'add' && l.id === 1));
  } finally { j.done(); }
});

test('journal recovery re-queues unfinished jobs with original ids', async () => {
  const j = tmpJournal();
  try {
    writeFileSync(j.path, [
      { op: 'add', id: 1, payload: 'a' }, { op: 'add', id: 2, payload: 'b' },
      { op: 'end', id: 1, status: 'done' }, { op: 'add', id: 3, payload: 'c' },
    ].map((l) => JSON.stringify(l)).join('\n') + '\n');
    const ran = [];
    const q = createQueue({ journal: j.path, handler: async (p) => { ran.push(p); } });
    await q.onIdle();
    assert.deepEqual(ran, ['b', 'c']);
    assert.equal(q.status(1), 'done');
    assert.equal(q.status(2), 'done');
    assert.equal(q.status(3), 'done');
    assert.equal(q.add('d'), 4);
    await q.onIdle();
  } finally { j.done(); }
});

test('journal: a torn last line is ignored', async () => {
  const j = tmpJournal();
  try {
    writeFileSync(j.path, JSON.stringify({ op: 'add', id: 1, payload: 'a' }) + '\n{"op":"end","id":1,"sta');
    const ran = [];
    const q = createQueue({ journal: j.path, handler: async (p) => { ran.push(p); } });
    await q.onIdle();
    assert.deepEqual(ran, ['a']);
  } finally { j.done(); }
});

test('journal: invalid JSON before the last line throws', () => {
  const j = tmpJournal();
  try {
    writeFileSync(j.path, 'not json\n' + JSON.stringify({ op: 'add', id: 1, payload: 'a' }) + '\n');
    assert.throws(() => createQueue({ journal: j.path, handler: async () => {} }));
  } finally { j.done(); }
});

test('journal: an end for an unknown id is ignored', async () => {
  const j = tmpJournal();
  try {
    writeFileSync(j.path, JSON.stringify({ op: 'end', id: 9, status: 'done' }) + '\n' + JSON.stringify({ op: 'add', id: 1, payload: 'a' }) + '\n');
    const ran = [];
    const q = createQueue({ journal: j.path, handler: async (p) => { ran.push(p); } });
    await q.onIdle();
    assert.deepEqual(ran, ['a']);
  } finally { j.done(); }
});

test('README documents the API and journal format', () => {
  const p = join(REPO, 'README.md');
  assert.ok(existsSync(p));
  const t = readFileSync(p, 'utf8');
  for (const w of ['createQueue', 'concurrency', 'retries', 'backoffMs', 'sleep', 'journal', 'cancel', 'onIdle', 'signal', 'attempt']) assert.ok(t.includes(w), w);
});
