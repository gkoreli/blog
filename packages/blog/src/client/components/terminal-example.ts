import { component, html, onMount, signal } from '@nisli/core';
import { loadEngine, type HeadlessTerminal } from '@gkoreli/ghostty-vt-js/headless';
import { drawExample } from '../../lib/terminal-example.js';

const engine = loadEngine('/ghostty-vt.wasm');

component('nisli-terminal-example', (_props, host) => {
  const example = host.getAttribute('demo') === 'menu' ? 'menu' : 'footer';
  const action = signal(example === 'menu' ? 'Move highlight' : 'Remove padding');
  const report = signal('Loading Ghostty…');

  onMount(() => {
    const screen = host.querySelector('.vt-screen');
    const text = host.querySelector('.vt-text');
    const button = host.querySelector('button');
    if (!screen || !text || !button) return;
    let terminal: HeadlessTerminal | undefined;
    let changed = false;
    let cancelled = false;
    let initialText: string | undefined;

    function paint() {
      if (!terminal || !screen || !text) return;
      const frame = drawExample(terminal, example, changed);
      initialText ??= frame.text;
      screen.replaceChildren(...frame.lines.map(line => {
        const row = document.createElement('div');
        for (const span of line.spans) {
          const run = document.createElement('span');
          run.textContent = span.text;
          if (span.style.inverse) run.className = 'vt-inverse';
          if (span.style.background === 238) run.className = 'vt-gray';
          row.append(run);
        }
        return row;
      }));
      text.textContent = frame.text;
      const comparison = frame.text === initialText ? 'Same plain text' : 'Text changed';
      report.value = frame.result + ' · ' + comparison;
      host.setAttribute('data-ready', '');
      if (example === 'footer') action.value = changed ? 'Restore padding' : 'Remove padding';
    }

    const toggle = () => { changed = !changed; paint(); };
    button.addEventListener('click', toggle);
    engine.then(loaded => {
      if (cancelled) return;
      terminal = loaded.createTerminal({ columns: 16, rows: example === 'menu' ? 2 : 3 });
      paint();
      button.disabled = false;
    }).catch(() => {
      if (!cancelled) {
        button.hidden = true;
        report.value = 'The interactive example could not load. See the code below.';
      }
    });
    return () => {
      cancelled = true;
      button.removeEventListener('click', toggle);
      terminal?.dispose();
    };
  });

  return html`<figure class="vt-example" aria-label=${example === 'menu' ? 'Test picker' : 'Prompt padding'}>
    <div class="vt-views">
      <div><span class="vt-label">Terminal screen</span><div class="vt-screen"></div></div>
      <div><span class="vt-label">Plain text</span><div class="vt-text"></div></div>
    </div>
    <figcaption><button type="button" disabled>${action}</button><span role="status" aria-atomic="true">${report}</span></figcaption>
  </figure>`;
});
