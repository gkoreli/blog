import type { HeadlessTerminal } from '@gkoreli/ghostty-vt-js/headless';

export type Example = 'footer' | 'menu';

// The program controls these conventions. Ghostty interprets the control sequences.
export function drawExample(terminal: HeadlessTerminal, example: Example, changed: boolean) {
  if (example === 'menu') {
    terminal.write(changed
      ? '\x1b[Hunit\r\n\x1b[7mintegration\x1b[0m'
      : '\x1b[H\x1b[7munit\x1b[0m\r\nintegration');
  } else {
    const gray = '\x1b[48;5;238m';
    const eraseRow = '\x1b[2K';
    const reset = '\x1b[0m';
    const padding = (changed ? reset : gray) + eraseRow + reset;
    terminal.write('\x1b[H' + padding + '\r\n' + gray + eraseRow + ' > try again' + reset + '\r\n' + padding);
  }
  const { lines } = terminal.screen();
  const grayRows = lines.filter(line => line.spans.some(span => span.style.background === 238));
  const highlighted = lines.flatMap(line => line.spans).find(span => span.style.inverse);
  return {
    lines,
    text: lines.map(line => line.text).join('\n'),
    result: example === 'menu' ? 'Highlighted test: ' + highlighted?.text : 'Gray rows: ' + grayRows.length,
  };
}
