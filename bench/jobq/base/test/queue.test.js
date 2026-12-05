import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createQueue } from '../src/queue.js';

test('runs jobs one at a time in order and records results', async () => {
  const seen = [];
  const q = createQueue({ handler: async (p) => { seen.push(p); return p * 2; } });
  const a = q.add(1);
  const b = q.add(2);
  await q.onIdle();
  assert.deepEqual(seen, [1, 2]);
  assert.equal(q.status(a), 'done');
  assert.equal(q.result(b), 4);
});

test('a throwing handler marks the job failed', async () => {
  const q = createQueue({ handler: async () => { throw new Error('boom'); } });
  const id = q.add('x');
  await q.onIdle();
  assert.equal(q.status(id), 'failed');
  assert.equal(q.error(id).message, 'boom');
});
