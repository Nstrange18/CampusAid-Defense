import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const source = path => readFileSync(new URL(`../src/${path}`, import.meta.url), 'utf8');
test('enquiries distinguish saved conversation senders without fake receipt status',()=>{
  const text=source('pages/Enquiries.jsx');
  assert.ok(text.includes('ml-auto') && text.includes('mr-auto'));
  assert.ok(text.includes('not live chat'));
  assert.ok(text.includes('Administrator resolution'));
});
test('unread badges derive from backend state and do not mark on navigation',()=>{
  const text=source('layouts/DashboardLayout.jsx');
  assert.ok(text.includes("api.get('/notifications')"));
  assert.ok(text.includes('!row.is_read'));
  assert.ok(text.includes('unread > 0'));
  assert.ok(!text.includes('/read`'));
  assert.ok(source('pages/NotificationsPage.jsx').includes('campusaid-notifications-changed'));
});
test('upload and authentication presentation remain local and keyboard native',()=>{
  const upload=source('components/PrivateUpload.jsx');
  assert.ok(upload.includes('type="file"'));
  assert.ok(upload.includes('Remove selected file'));
  assert.ok(upload.includes('maximum 5 MB'));
  const auth=source('components/AuthWelcome.jsx');
  assert.ok(!auth.includes('https://'));
  assert.ok(auth.includes('institution-managed'));
});
