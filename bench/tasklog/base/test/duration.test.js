import { test } from 'node:test';
import assert from 'node:assert/strict';
import { formatDuration } from '../src/duration.js';

test('formats whole hours and minutes', () => {
  assert.equal(formatDuration(0), '0h00m');
  assert.equal(formatDuration(90 * 60000), '1h30m');
  assert.equal(formatDuration(5 * 3600000 + 7 * 60000), '5h07m');
});
