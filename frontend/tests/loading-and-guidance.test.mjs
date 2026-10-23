import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const source = path => readFileSync(new URL(`../src/${path}`, import.meta.url), 'utf8');

test('support field guidance is associated with controls and is not duplicated as a placeholder', () => {
  const text = source('pages/SupportRequestWizard.jsx');
  assert.ok(text.includes('aria-describedby'));
  assert.ok(text.includes('{hint}</p>'));
  assert.ok(!text.includes('placeholder={hint}'));
  assert.ok(text.includes('Try loading again'));
  assert.ok(text.includes('if(loadFailed)return'));
});

test('page loader is branded and content skeletons expose one accessible status', () => {
  const text = source('components/Loading.jsx');
  for (const part of ['BrandMark', 'CampusAid', 'role="status"', 'aria-live="polite"', 'aria-hidden="true"', "variant === 'form'", "variant === 'cards'"]) assert.ok(text.includes(part));
  assert.ok(source('App.jsx').includes('<PageLoader fullScreen />'));
  assert.ok(source('pages/SupportRequestWizard.jsx').includes('<ContentSkeleton variant="form"'));
  assert.ok(!text.includes('setInterval'));
});

test('loading motion is optional and uses transform rather than layout animation', () => {
  const css = source('index.css');
  const motion = css.slice(css.indexOf('/* Branded page loading'));
  assert.ok(motion.includes('@media (prefers-reduced-motion: no-preference)'));
  assert.ok(motion.includes('@media (prefers-reduced-motion: reduce)'));
  assert.ok(motion.includes('.dark .aid-skeleton-shape'));
  assert.ok(motion.includes('transform: translateX(100%)'));
});
