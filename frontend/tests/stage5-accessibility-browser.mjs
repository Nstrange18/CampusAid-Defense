// Focused synthetic-only follow-up; reuses Stage 3's rendered contrast scanner.
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import assert from 'node:assert/strict';

const folder = path.resolve(process.argv[2] || '');
assert.equal(path.dirname(folder), path.resolve(os.tmpdir()));
assert.ok(path.basename(folder).startsWith('campusaid-stage1b-browser-'));
const source = readFileSync(new URL('./stage3-browser-review.mjs', import.meta.url), 'utf8');
let scan = source.match(/const scan = `([\s\S]*?)`;\r?\nconst roles/)[1];
scan = scan.replace('const lowContrast=[];', 'const lowContrast=[], badgeChecks=[];')
  .replace('measured++;if(ratio<required)', "measured++;if(text==='funded'||text==='closed')badgeChecks.push({text,ratio:+ratio.toFixed(2),required});if(ratio<required)")
  .replace('return {url:location.pathname', 'return {badgeChecks,url:location.pathname');
function cli(...args) {
  const raw = execFileSync('agent-browser', ['--session', 'campusaid-a11y-final', '--json', ...args],
    { encoding: 'utf8', shell: process.platform === 'win32', timeout: 30000 });
  const response = JSON.parse(raw);
  assert.equal(response.success, true, response.error);
  return response.data;
}
const evaluate = script => cli('eval', '-b', Buffer.from(script).toString('base64')).result;
const results = [];
for (const [role, route] of [['admin', '/admin/dashboard'], ['donor', '/campaigns/3']]) {
  cli('state', 'load', path.join(folder, role + '-state.json'));
  cli('open', 'http://127.0.0.1:5178' + route);
  cli('wait', '--load', 'networkidle');
  for (const width of [360, 768, 1280]) {
    cli('set', 'viewport', String(width), '900');
    for (const theme of ['light', 'dark']) {
      evaluate(`(async()=>{document.documentElement.classList.toggle('dark',${theme === 'dark'});await new Promise(resolve=>setTimeout(resolve,400));})()`);
      const result = evaluate(scan);
      assert.equal(result.url, route);
      if (role === 'admin') assert.ok(result.badgeChecks.some(b => b.text === 'funded'), 'Funded state must actually be rendered');
      if (role === 'donor') assert.equal(evaluate(`document.querySelector('button[aria-label="Back to campaigns"]')?.getAttribute('aria-label')`), 'Back to campaigns');
      results.push(result);
      console.log(JSON.stringify({route,width,theme,badges:result.badgeChecks,contrastFailures:result.lowContrast.length,unnamedButtons:result.unnamedButtons.length}));
    }
  }
  if (role === 'donor') {
    writeFileSync(path.join(folder, 'stage5-accessibility-followup.json'), JSON.stringify({results, backButtonKeyboardNavigation:false}, null, 2));
    const snapshot = cli('snapshot', '-i');
    const ref = Object.entries(snapshot.refs).find(([,item]) => item.role === 'button' && item.name === 'Back to campaigns')?.[0];
    assert.ok(ref, 'Back button must be named in the browser accessibility tree');
    cli('scrollintoview', '@' + ref);
    cli('focus', '@' + ref);
    cli('press', 'Enter');
    cli('wait', '--load', 'networkidle');
    assert.equal(evaluate('location.pathname'), '/campaigns');
  }
}
writeFileSync(path.join(folder, 'stage5-accessibility-followup.json'), JSON.stringify({results, backButtonKeyboardNavigation:true}, null, 2));
assert.ok(results.every(r => !r.bodyOverflow && !r.mainOverflow && !r.unnamed.length && !r.unnamedButtons.length), 'Inspect saved layout/name failures');
assert.ok(results.filter(r => r.url === '/admin/dashboard').every(r => r.badgeChecks.every(b => b.ratio >= b.required) && !r.lowContrast.length), 'Funded contrast correction failed');
console.log('PASS: requested badge contrast and button-name corrections across 12 viewport/theme executions; keyboard back navigation');
console.log('Separate out-of-scope campaign-detail contrast observations:', results.filter(r => r.url.startsWith('/campaigns/')).reduce((n,r) => n+r.lowContrast.length,0));
