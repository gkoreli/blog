// Run from the blog checkout with Node 24 and pnpm 9.15.4. Pass a local xiaok-cli
// checkout containing the commit below. Only the listed files enter each fixture.
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';

const checkout = resolve(process.argv[2] ?? '.');
const revision = '8ab371ba6471c57fcae75728761b491688d62643';
const test = 'tests/ui/scroll-region-ghostty-reflow.test.ts';
const helper = 'tests/support/ghostty-vt.mjs';
const paths = [test, helper, ...['scroll-region', 'text-metrics', 'terminal-cursor', 'keyboard-protocol', 'terminal-replies']
  .map(name => 'src/ui/' + name + '.ts')];
const originals = new Map(paths.map(path => [path, execFileSync('git', ['-C', checkout, 'show', revision + ':' + path], { encoding: 'utf8' })]));
const adapted = readFileSync(new URL('public-helper.mjs', import.meta.url), 'utf8');
const blind = adapted.replace('line.spans.some', 'line.text.trim() && line.spans.some');
assert.notEqual(blind, adapted);
const base = mkdtempSync(join(tmpdir(), 'ghostty-footer-'));
const pnpm = process.env.npm_execpath?.endsWith('pnpm.cjs') ? process.env.npm_execpath : 'pnpm';

function run(label, version, source) {
  const cwd = join(base, label);
  for (const [path, contents] of originals) {
    mkdirSync(join(cwd, dirname(path)), { recursive: true });
    writeFileSync(join(cwd, path), contents);
  }
  writeFileSync(join(cwd, 'package.json'), JSON.stringify({
    name: 'footer-' + label, private: true, type: 'module', packageManager: 'pnpm@9.15.4',
    dependencies: { '@gkoreli/ghostty-vt-js': version, vitest: '3.2.6', vite: '7.3.3' },
  }));
  execFileSync(pnpm, ['install', '--ignore-scripts'], { cwd, stdio: 'pipe' });
  writeFileSync(join(cwd, helper), source);
  function check() {
    const result = spawnSync(process.execPath, ['node_modules/vitest/vitest.mjs', 'run', '--reporter=json', '--outputFile=result.json', test], {
      cwd, env: { PATH: process.env.PATH, HOME: cwd }, encoding: 'utf8',
    });
    if (result.error) throw result.error;
    const report = JSON.parse(readFileSync(join(cwd, 'result.json'), 'utf8'));
    const failures = report.testResults.flatMap(file => file.assertionResults.filter(item => item.status === 'failed'));
    const expected = label === 'skip-blank' ? 7 : 0;
    assert.equal(result.status, expected ? 1 : 0, result.stderr);
    assert.equal(report.numPassedTests, 11 - expected);
    assert.equal(report.numFailedTests, expected);
    assert.equal(failures.length, expected);
    for (const failure of failures) assert.match(failure.failureMessages.join('\n'), /length of 3 but got 1/);
    return { passed: report.numPassedTests, failed: report.numFailedTests };
  }
  console.log(label, check());
  if (label === 'skip-blank') return;
  // Repeat the passing run. Observe each call without changing the values the test receives.
  const instrumented = source.replace('return { terminal, snapshot };', `return { terminal, snapshot: () => {
    const view = snapshot();
    const { text, grayRows, cursor } = view;
    appendFileSync('observations.jsonl', JSON.stringify({ text, grayRows, x: cursor?.x, y: cursor?.y })+'\\n');
    return view;
  } };`);
  assert.notEqual(instrumented, source);
  writeFileSync(join(cwd, helper), "import { appendFileSync } from 'node:fs';\n" + instrumented);
  check();
  return readFileSync(join(cwd, 'observations.jsonl'), 'utf8').trim().split('\n').map(line => JSON.parse(line));
}

try {
  const baseline = run('original', '0.5.0', originals.get(helper));
  const upgrade = run('upgrade-only', '1.13.0', originals.get(helper));
  const current = run('public-api', '1.13.0', adapted);
  run('skip-blank', '1.13.0', blind);
  assert.equal(current.length, baseline.length);
  assert.deepEqual(current, upgrade);
  const fromEnd = view => view.grayRows.map(row => view.text.split('\n').length - 1 - row);
  assert.deepEqual(baseline.map(fromEnd), current.map(fromEnd));
  console.log({
    reads: current.length,
    identicalAtSameVersion: current.length,
    textDifferentAcrossVersions: current.filter((view, i) => view.text !== baseline[i].text).length,
    firstGrayRows: [baseline[0].grayRows, current[0].grayRows],
    firstRowCounts: [baseline[0], current[0]].map(view => view.text.split('\n').length),
  });
} finally {
  rmSync(base, { recursive: true, force: true });
}
