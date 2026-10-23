import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const source = name => readFileSync(new URL(`../src/pages/${name}.jsx`, import.meta.url), 'utf8');

test('institution-assisted path retains student evidence and existing documents', () => {
  const wizard = source('SupportRequestWizard');
  assert.match(wizard, /Don't have a document to verify your disability-related support needs/);
  assert.match(wizard, /filter\(\(\[value\]\)=>!data.institutional_verification/);
  assert.match(wizard, /Previously uploaded documents are retained/);
  assert.match(wizard, /draft\?\.documents\?\.map/);
});

test('administrator checklist offers incomplete save, required summary and prior review', () => {
  const checklist = source('AdminChecklist');
  assert.match(checklist, /Save checklist without decision/);
  assert.match(checklist, /mandatory confirmations completed/);
  assert.match(checklist, /Potential duplicate assistance/);
  assert.match(checklist, /Previous Applications and Assistance/);
  assert.match(checklist, /if \(saveOnly\)/);
});

test('campaign restrictions have explanations and legacy accounts are conditional/masked', () => {
  assert.match(source('AdminCampaigns'), /Status changes unavailable/);
  assert.match(source('AdminCampaigns'), /aria-label=\{`Campaign status for/);
  const review = source('AdminRequestReview');
  assert.match(review, /Legacy Disbursement Record/);
  assert.match(review, /request.student_bank_name \|\| request.student_account_name/);
  assert.match(review, /slice\(-4\)/);
});
