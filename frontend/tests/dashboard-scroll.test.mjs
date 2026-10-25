import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const layout=readFileSync(new URL('../src/layouts/DashboardLayout.jsx',import.meta.url),'utf8');
const enquiries=readFileSync(new URL('../src/pages/Enquiries.jsx',import.meta.url),'utf8');
test('dashboard allocates remaining height rather than a full-height column below mobile navigation',()=>{
  assert.ok(layout.includes('h-dvh'));
  assert.ok(layout.includes('flex-1 flex flex-col min-w-0 min-h-0 overflow-hidden'));
  assert.ok(layout.includes('flex-1 min-h-0 overflow-y-auto'));
  assert.ok(!layout.includes('min-w-0 h-full'));
  assert.ok(layout.includes('relative h-dvh'));
  assert.ok(layout.includes('className="relative flex-1 min-h-0 overflow-y-auto'));
  assert.ok(enquiries.includes('className="relative inline-flex p-3'));
});
test('conversation and expanded status management remain normal flow without their own viewport scroll',()=>{
  assert.ok(!/h-screen|h-dvh|overflow-y-auto|min-h-screen/.test(enquiries));
  for(const label of ['Manage Enquiry Status','<details','enquiry-message','enquiry-file'])assert.ok(enquiries.includes(label));
});
