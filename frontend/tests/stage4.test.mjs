import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { recordsQuery, snapshotTotals } from '../src/utils/recordFilters.js';

test('archive filters retain zero offset and encode dates, statuses and literal matric/reference searches',()=>{
 const query = recordsQuery({kind:'donations',q:'20XX/012345 & REF+2',state:'verified',start:'2026-01-01',end:'2026-01-31',offset:0,faculty:'',department:null});
 const parsed=new URLSearchParams(query);
 assert.equal(parsed.get('q'),'20XX/012345 & REF+2');assert.equal(parsed.get('offset'),'0');
 assert.equal(parsed.get('state'),'verified');assert.equal(parsed.has('faculty'),false);
});
test('saved calculated snapshot projects only valid monetary fields, not medical or identity details',()=>{
 const totals={verified:'150.00',pending:'25.00',rejected:'10.00',recorded_disbursed:'75.00',reserved:'0.00',remaining_verified:'75.00',available_verified:'75.00'};
 assert.deepEqual(snapshotTotals(JSON.stringify({schema_version:1,totals,medical:'PRIVATE',bank:'PRIVATE'})),totals);
 assert.equal(snapshotTotals('narrative report note'),null);
 assert.equal(snapshotTotals(JSON.stringify({schema_version:1,totals:{}})),null);
 assert.equal(snapshotTotals(JSON.stringify({schema_version:1,totals:{...totals,verified:'=HYPERLINK(x)'}})),null);
});
test('new reports/archive UI has labelled filters, announcements, CSV action and keyboard scroll regions',()=>{
 const source=readFileSync(new URL('../src/pages/AdminRecords.jsx',import.meta.url),'utf8');
 for(const marker of ['htmlFor=','role="alert"','role="status"','Export financial CSV','tabIndex={0}','Search archive','Review student assistance history'])assert.ok(source.includes(marker),marker);
 assert.ok(source.includes('does not connect to external university systems'));
 const review=readFileSync(new URL('../src/pages/AdminChecklist.jsx',import.meta.url),'utf8');
 assert.ok(review.includes('duplicate_review_note: duplicateReviewNote'));
 assert.ok(review.includes('htmlFor="duplicate-review-note"'));
});
