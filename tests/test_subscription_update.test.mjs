import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const code = readFileSync(new URL('../assets/frida/billing.js', import.meta.url), 'utf8');

test('retired legacy hook cannot launch or update a subscription', () => {
  for (const forbidden of ['launchBillingFlow', 'launchWithStack', 'queryPurchasesAsync', 'getOfferToken', 'STACK_PRODUCT', 'OLD_TOKEN']) {
    assert.ok(!code.includes(forbidden), forbidden);
  }
  assert.ok(code.includes('var LIST_ONLY=true;'));
  assert.ok(code.includes('queryProductDetailsAsync'));
});
