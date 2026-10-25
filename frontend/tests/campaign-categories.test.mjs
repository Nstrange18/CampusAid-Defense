import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { campaignCategoryOptions } from '../src/utils/campaignCategories.js';
import { supportCategories } from '../src/utils/supportRequest.js';

test('donor options use every canonical API purpose label, including Other', () => {
  assert.deepEqual(campaignCategoryOptions([]), Object.values(supportCategories));
  assert.ok(campaignCategoryOptions([]).includes('Other disability-related support'));
  const campaigns = Object.values(supportCategories).map(purpose => ({ purpose }));
  for (const option of campaignCategoryOptions(campaigns)) {
    assert.equal(campaigns.filter(c => c.purpose === option).length, 1);
  }
});

test('historical and custom purposes remain selectable with their exact stored values', () => {
  const campaigns = ['Tuition Fees', 'Books & Materials', 'Accommodation & Hostel',
    'Medical Aid', 'General Welfare', 'Other', 'Custom campus access support']
    .map(purpose => Object.freeze({ purpose }));
  const options = campaignCategoryOptions(Object.freeze(campaigns));
  for (const campaign of campaigns) {
    assert.ok(options.includes(campaign.purpose));
    assert.deepEqual(campaigns.filter(c => c.purpose === campaign.purpose), [campaign]);
  }
  assert.equal(options.length, Object.keys(supportCategories).length + campaigns.length);
});

test('options deduplicate canonical and historical values and omit missing/blank purposes', () => {
  assert.deepEqual(campaignCategoryOptions([
    { purpose: supportCategories.transport }, { purpose: 'Other' }, { purpose: 'Other' },
    {}, { purpose: null }, { purpose: '' }, { purpose: '   ' }, { purpose: 123 },
  ]), [...Object.values(supportCategories), 'Other']);
});

test('listing wires options to returned public campaigns and retains combined filters', () => {
  const source = readFileSync(new URL('../src/pages/CampaignListing.jsx', import.meta.url), 'utf8');
  assert.match(source, /api\.get\("\/campaigns"\)/);
  assert.match(source, /campaignCategoryOptions\(campaigns\)\.map/);
  assert.match(source, /<option key=\{category\} value=\{category\}>\{category\}<\/option>/);
  assert.match(source, /<option value="all">All Categories<\/option>/);
  assert.match(source, /categoryFilter === "all" \|\| c\.purpose === categoryFilter/);
  assert.match(source, /return matchesSearch && matchesCategory && matchesUrgency/);
});
