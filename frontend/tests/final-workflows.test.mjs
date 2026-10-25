import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { supportCategories, validateSupportDetails } from '../src/utils/supportRequest.js';
const data={title:'Synthetic campus access',category:'transport',custom_support:'',amount:'100.10',urgency:'medium',explanation:'Synthetic disability-related barrier affects campus travel.',functional_impact:''};
const read=file=>readFileSync(new URL('../src/'+file,import.meta.url),'utf8');

test('one primary support category and optional distinct impact',()=>{
  assert.equal(Object.keys(supportCategories).length,7);
  assert.deepEqual(validateSupportDetails(data),{});
  assert.ok(validateSupportDetails({...data,category:'other'}).custom_support);
  assert.deepEqual(validateSupportDetails({...data,category:'other',custom_support:'Adapted workbench'}),{});
  for(const change of [{amount:'1.001'},{amount:'0'},{amount:'1e3'},{urgency:'urgent'},{explanation:'short'},{category:'invalid'}])assert.ok(Object.keys(validateSupportDetails({...data,...change})).length);
});
test('wizard saves server revisions and keeps explicit publication consent separate',()=>{
  const source=read('pages/SupportRequestWizard.jsx');
  for(const text of ['Support Request Details','Verification Evidence','Public Campaign Information','Review & Submit','institutional_verification','/students/support-draft/prepare','/students/support-draft/submit','Submit Support Request','role="alert"','aria-describedby','aria-current','heading.current?.focus()'])assert.ok(source.includes(text),text);
  assert.match(source, /const initial\s*=\s*\{[^}]*\bpublic_consent:\s*false\b/);
  assert.ok(!source.includes('student_bank_name'));
  assert.ok(!source.includes('localStorage.setItem'));
  assert.ok(source.includes('Upload / retry private evidence'));
  assert.ok(read('pages/AdminRequestReview.jsx').includes('Historical supporting statement:'));
  assert.ok(read('pages/StudentDashboard.jsx').includes('savedDraft?.revision > 0'));
});
test('enquiry UI supports private saved messages, attachment recovery and notification links',()=>{
  const source=read('pages/Enquiries.jsx');
  for(const text of ['Retry saved message attachment','role="alert"','role="status"','minLength={10}','/status','evidence/access'])assert.ok(source.includes(text),text);
  assert.match(source, /client_key:\s*key\.current/);
  assert.ok(read('pages/NotificationsPage.jsx').includes('to={`/enquiries/${n.enquiry_id}`}'));
  assert.ok(read('pages/DonationHistory.jsx').includes('Report a Payment Issue'));
  assert.ok(read('pages/StudentDashboard.jsx').includes('Ask about my support'));
});
test('new payout controls prohibit student options and document purpose and recipient checks',()=>{
  const source=read('pages/AdminDashboard.jsx');
  assert.ok(!source.includes('<option value="student_exception">'));
  for(const text of ['recipient_confirmed: recipientConfirmed','payment_reason: disbursementNotes.trim()','recipient_verification: recipientVerification.trim()','Actual external payment date and time (UTC)','Awaiting evidence: funds reserved','Upload Receipt Evidence (Required)'])assert.ok(source.includes(text),text);
});

test('student status does not infer delivery from a financially closed campaign',()=>{
  const source=read('pages/RequestStatus.jsx');
  assert.ok(source.includes('Your request is awaiting university verification'));
  assert.ok(source.includes('Fundraising Financially Closed: Delivery Tracked Separately'));
  assert.ok(!source.includes('Support Completed!'));
  assert.match(read('pages/StudentDashboard.jsx'), /\[\s*["']submitted["']\s*,\s*["']awaiting_institutional_verification["']\s*,\s*["']changes_requested["']\s*,?\s*\]\.includes\(r\.application_status\)/);
});
