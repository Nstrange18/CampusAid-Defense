import test from 'node:test';
import assert from 'node:assert/strict';
import { cents, sumMoney, formatMoney } from '../src/utils/money.js';
import { saveThenUpload } from '../src/utils/financialUpload.js';

test('API Decimal strings sum and format exactly, including fractional cents boundaries', () => {
  assert.equal(formatMoney(sumMoney(['100.10', '49.90'])), '150.00');
  assert.equal(sumMoney(['0.10', '0.20']), 30n);
  assert.equal(formatMoney('1234.50'), '1,234.50');
  assert.equal(formatMoney(sumMoney(Array(1000).fill('0.01'))), '10.00');
  assert.equal(formatMoney(sumMoney(['9999999999.99', '0.01'])), '10,000,000,000.00');
  assert.throws(() => cents('10.001'));
});

test('only verified donations contribute to the donor total', () => {
  const donations = [{amount:'100.10',verification_status:'verified'}, {amount:'49.90',verification_status:'verified'},
    {amount:'900.00',verification_status:'pending'}, {amount:'800.00',verification_status:'rejected'}];
  assert.equal(formatMoney(sumMoney(donations.filter(d => d.verification_status === 'verified').map(d => d.amount))), '150.00');
});

test('failed evidence upload exposes saved state and retry does not recreate payment', async () => {
  let creates = 0, uploads = 0, saved = null;
  const options = {
    create: async () => { creates++; return {donation_id:42}; },
    onSaved: record => { saved = record; },
    upload: async () => { uploads++; throw new Error('Synthetic outage'); }
  };
  await assert.rejects(saveThenUpload(options), error => error.savedRecord.donation_id === 42 && /Record saved/.test(error.message));
  const result = await saveThenUpload({...options,saved,upload:async () => { uploads++; }});
  assert.equal(result.donation_id,42);
  assert.equal(creates,1);
  assert.equal(uploads,2);
});

test('ambiguous create response can recover the existing reference without creating again', async () => {
  let saved;
  const result = await saveThenUpload({create:async () => { throw new Error('Lost response'); },
    findExisting:async () => ({disbursement_id:9}), onSaved:record => { saved=record; }, upload:async () => {}});
  assert.equal(result.disbursement_id,9);
  assert.equal(saved.disbursement_id,9);
});
