import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';

function run(...args) {
  return spawnSync(process.execPath, ['cli.js', ...args], {encoding: 'utf8'});
}

test('demo reports mixed verdicts and cites policy', () => {
  const result = run('--demo');
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /1 of 3 supported/);
  assert.match(result.stdout, /CONTRADICTED/);
  assert.match(result.stdout, /Policy: You cannot return gift cards/);
  assert.match(result.stdout, /UNSUPPORTED/);
});

test('missing answer shows usage and fails', () => {
  const result = run('Shipping is free.');
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Usage/);
});
