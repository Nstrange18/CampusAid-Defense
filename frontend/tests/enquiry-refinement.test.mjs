import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const text=readFileSync(new URL('../src/pages/Enquiries.jsx',import.meta.url),'utf8');
test('compact summary uses authorized labels and separate status events',()=>{
  for(const value of ['thread.request_title','thread.transaction_reference','is_status_event','Manage Enquiry Status','Back to Enquiries','<details','Awaiting Response'])assert.ok(text.includes(value),value);
  assert.ok(!text.includes('enquiry #${thread.enquiry_id}'));
});
test('composer preserves native picker, multiline validation and attachment retry',()=>{
  for(const value of ['type="file"','<Plus','<Send','Remove selected attachment','rows={2}','minLength={10}','maxLength={3000}','Retry saved message attachment','retry.message'])assert.ok(text.includes(value),value);
  assert.match(text, /client_key:\s*key\.current/);
  assert.ok(!text.includes('onKeyDown'));
});
