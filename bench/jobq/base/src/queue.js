// A serial in-process job queue: one job at a time, in the order added.
export function createQueue({ handler }) {
  if (typeof handler !== 'function') throw new TypeError('handler must be a function');
  const jobs = new Map();
  const pending = [];
  let nextId = 1;
  let active = false;
  let idleWaiters = [];

  function settleIdle() {
    if (active || pending.length) return;
    const waiters = idleWaiters;
    idleWaiters = [];
    for (const resolve of waiters) resolve();
  }

  async function pump() {
    if (active) return;
    const id = pending.shift();
    if (id === undefined) return settleIdle();
    active = true;
    const job = jobs.get(id);
    job.status = 'running';
    try {
      job.result = await handler(job.payload);
      job.status = 'done';
    } catch (err) {
      job.error = err;
      job.status = 'failed';
    }
    active = false;
    pump();
  }

  return {
    add(payload) {
      const id = nextId++;
      jobs.set(id, { id, payload, status: 'queued', result: undefined, error: undefined });
      pending.push(id);
      queueMicrotask(pump);
      return id;
    },
    status(id) {
      return jobs.get(id)?.status;
    },
    result(id) {
      return jobs.get(id)?.result;
    },
    error(id) {
      return jobs.get(id)?.error;
    },
    onIdle() {
      return new Promise((resolve) => {
        idleWaiters.push(resolve);
        queueMicrotask(settleIdle);
      });
    },
  };
}
