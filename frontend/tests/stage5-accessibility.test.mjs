import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

test('funded and closed badges use the valid themed dark background utility', () => {
  const source = readFileSync(new URL('../src/pages/AdminDashboard.jsx', import.meta.url), 'utf8');
  assert.match(source, /\[\s*["']funded["']\s*,\s*["']closed["']\s*,?\s*\]\.includes\(r\.campaign_status\)\s*\?\s*["']bg-blue-50 dark:bg-blue-950\/20 text-blue-700 dark:text-blue-400/);
  assert.ok(!source.includes('dark:bg-blue-955/20'));
});

test('campaign back button has an explicit accessible name and retains its destination', () => {
  const source = readFileSync(new URL('../src/pages/CampaignDetails.jsx', import.meta.url), 'utf8');
  assert.match(source, /<button\s+aria-label="Back to campaigns"\s+onClick=\{\(\) => navigate\('\/campaigns'\)\}/);
});
