import assert from 'node:assert/strict';
import test from 'node:test';
import { createHeadlessTerminal } from '@gkoreli/ghostty-vt-js/headless';
import { drawExample } from '../src/lib/terminal-example.js';

test('padding changes two blank rows without changing the text', async () => {
  const term = await createHeadlessTerminal({ columns: 16, rows: 3 });
  try {
    const padded = drawExample(term, 'footer', false);
    const flat = drawExample(term, 'footer', true);
    assert.equal(padded.text, '\n > try again\n');
    assert.equal(flat.text, padded.text);
    assert.equal(padded.result, 'Gray rows: 3');
    assert.equal(flat.result, 'Gray rows: 1');
    assert.equal(padded.lines[0]?.spans[0]?.width, 16);
    assert.deepEqual(drawExample(term, 'footer', false), padded);
  } finally {
    term.dispose();
  }
});

test('only inverse video identifies the highlighted menu entry', async () => {
  const term = await createHeadlessTerminal({ columns: 16, rows: 2 });
  try {
    const before = drawExample(term, 'menu', false);
    const after = drawExample(term, 'menu', true);
    assert.equal(before.text, 'unit\nintegration');
    assert.equal(after.text, before.text);
    assert.equal(before.result, 'Highlighted test: unit');
    assert.equal(after.result, 'Highlighted test: integration');
    assert.deepEqual(drawExample(term, 'menu', false), before);
  } finally {
    term.dispose();
  }
});
