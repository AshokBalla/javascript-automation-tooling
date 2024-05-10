const test = require('node:test');
const assert = require('node:assert/strict');


test('retry returns successful value', async () => {
  const { retry } = require('../utils/retry');
  let attempts = 0;
  const value = await retry(async () => {
    attempts += 1;
    if (attempts < 2) throw new Error('transient');
    return 'ok';
  });
  assert.equal(value, 'ok');
});

test('logger keeps scope in message', () => {
  const { buildLogger } = require('../utils/logger');
  assert.match(buildLogger('api').info('ready'), /\[api\]/);
});
