import { createHeadlessTerminal } from '@gkoreli/ghostty-vt-js/headless';

// Match the fields read by this particular test. Its footer uses palette entry 238.
export async function createGhosttyVt(columns = 110, rows = 40) {
  const terminal = await createHeadlessTerminal({ columns, rows, scrollback: 2000 });
  function snapshot() {
    const { lines, cursor, rows } = terminal.screen({ scrollback: 2000 });
    const firstVisibleRow = lines.length - rows;
    return {
      text: lines.map(line => line.text.trimEnd()).join('\n'),
      grayRows: lines.flatMap((line, row) =>
        line.spans.some(span => span.style.background === 238) ? [row] : []),
      // The old helper reports viewport coordinates. screen() indexes the returned rows.
      cursor: cursor && { x: cursor.x, y: cursor.y - firstVisibleRow },
    };
  }
  return { terminal, snapshot };
}
