import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read = path => readFileSync(new URL('../src/' + path, import.meta.url), 'utf8');

test('record tables retain readable widths and independently keyboard-scrollable regions', () => {
  const css = read('index.css');
  assert.ok(!/overflow-wrap:\s*anywhere/.test(css));
  assert.match(css, /#main-content table[^}]*overflow-wrap:\s*normal/);
  assert.match(css, /table:not[^}]*min-width:\s*48rem/);
  for (const page of ['AdminRequestsList', 'AdminCampaigns', 'AdminUsers', 'DonationHistory']) {
    assert.ok(read('pages/' + page + '.jsx').includes('aria-label="Scrollable records table" tabIndex={0}'));
  }
});

test('donation status badges resist shrinking and payment issue actions have no underline', () => {
  const source = read('pages/DonationHistory.jsx');
  assert.ok(!/className="[^"]*\bunderline\b/.test(source));
  assert.equal((source.match(/shrink-0 whitespace-nowrap/g) || []).length, 4);
  assert.ok(source.includes('aid-secondary-link w-full'));
  assert.ok(source.includes('/enquiries?type=donor_payment&related='));
});

test('mobile enquiry composer has a full-width message row and explains resolved replies', () => {
  const source = read('pages/Enquiries.jsx'), css = read('index.css');
  assert.ok(source.includes('id="enquiry-reply"'));
  assert.ok(source.includes('href="#enquiry-reply"'));
  assert.ok(source.includes('Your message'));
  assert.ok(source.includes('thread.status !== "resolved"'));
  assert.ok(source.includes('Replies are closed until an Administrator reopens it'));
  assert.match(css, /\.aid-composer-message\s*\{[^}]*grid-column:\s*1 \/ -1/);
});

test('delivery panel presents funding and delivery independently without inferring fulfillment', () => {
  const source = read('pages/SupportDelivery.jsx');
  for (const text of ['Funding status', 'Delivery status', 'Latest delivery update',
    'progress?.fulfillment_status', 'request.fulfillment_status', 'historical_unknown',
    'do not themselves confirm delivery or bank settlement', 'user.is_super_admin',
    'minLength={20}', 'maxLength={1000}']) assert.ok(source.includes(text), text);
  assert.ok(!source.includes('className="underline"'));
});
