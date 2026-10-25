import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
test('account status badge keeps Active and Suspended on one line',()=>{
  const source=readFileSync(new URL('../src/pages/AdminUsers.jsx',import.meta.url),'utf8');
  const badge=source.slice(source.indexOf('const getAccountStatusBadge'),source.indexOf('const renderActionContent'));
  assert.ok(badge.includes('whitespace-nowrap'));
  assert.ok(badge.includes('w-max'));
  assert.ok(!badge.includes('w-full'));
});
