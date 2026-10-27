import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
const source = path => readFileSync(new URL(`../src/${path}`, import.meta.url), 'utf8');

test('portal actions replace bare underlines without changing destinations', () => {
  const student = source('pages/StudentDashboard.jsx');
  const enquiries = source('pages/Enquiries.jsx');
  const notifications = source('pages/NotificationsPage.jsx');
  assert.ok(student.includes('aid-support-action'));
  assert.ok(student.includes('/enquiries?type=support_delivery&related=${r.request_id}'));
  assert.ok(enquiries.includes('aid-enquiry-card'));
  assert.ok(enquiries.includes('aid-enquiry-summary'));
  assert.match(enquiries, /\(id\s*\|\|\s*creating\)\s*&&/);
  assert.ok(notifications.includes('View enquiry'));
  assert.ok(notifications.includes('aria-label={`Mark ${n.title} as read`}'));
  assert.ok(!notifications.includes('className="underline"'));
});

test('report form sticks only when desktop viewport leaves space for the form', () => {
  const css = source('index.css');
  assert.ok(source('pages/AdminReports.jsx').includes('aid-report-note'));
  assert.match(css, /min-width:\s*1024px\)\s+and\s+\(min-height:\s*600px/);
  assert.match(css, /\.aid-report-note\s*\{\s*position:\s*sticky;\s*top:\s*1rem;\s*align-self:\s*start;\s*\}/);
  assert.ok(!/\.aid-report-note[^}]*overflow/.test(css));
});

test('approved request copy is distinct from pending review and preserves draft reset', () => {
  const wizard = source('pages/SupportRequestWizard.jsx');
  assert.match(wizard, /draft\.application_status\s*===\s*["']approved["']\s*\?/);
  assert.ok(wizard.includes('Track funding, institution-managed payments and delivery'));
  assert.ok(wizard.includes('setData(initial)'));
  assert.match(wizard, /A new request can only be submitted after existing support is\s+closed\./);
});

test('application source copy does not contain literal or escaped em dashes', () => {
  const walk = folder => readdirSync(folder, { withFileTypes:true }).flatMap(entry => {
    const path = new URL(entry.name + (entry.isDirectory() ? '/' : ''), folder);
    return entry.isDirectory() ? walk(path) : /\.(jsx?|css)$/.test(entry.name) ? [path] : [];
  });
  for (const path of walk(new URL('../src/', import.meta.url))) {
    assert.ok(!/\u2014|\\u2014|&mdash;|&#8212;|&#x2014;/.test(readFileSync(path, 'utf8')), path.pathname);
  }
});
