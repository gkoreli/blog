// A real host and viewer from the npm package, with in-memory transport and a PTY stub.
import assert from 'node:assert/strict';
import { createHeadlessTerminal } from '@gkoreli/ghostty-vt-js/headless';
import { SessionViewer } from '@gkoreli/ghostty-vt-js/protocol';
import { TerminalSessionHost } from '@gkoreli/ghostty-vt-js/server';

const viewport = { cols: 16, rows: 2 };
const input = [];
const sessionId = 'tests';
const host = await TerminalSessionHost.create({
  sessionId, initialGeometry: viewport,
  pty: { write(data) { input.push(data); }, resize() {}, kill() {} },
});
const terminal = await createHeadlessTerminal({ columns: viewport.cols, rows: viewport.rows });
const viewer = new SessionViewer({ sessionId, onTypingLost() { assert.fail('Typing lost'); } });
const up = [];
const down = [];
const client = { send(frame) { down.push(frame); } };
const attach = () => {
  const connection = viewer.connect(frame => up.push(frame));
  connection.attach({ viewport, canDeferQueries: true });
  host.handle(client, up.shift());
  const frame = down.shift();
  assert.equal(frame.kind, 'attached');
  assert.equal(connection.receive(frame), true);
  // This client deliberately omitted engine, so the host sends replay bytes.
  assert.equal(typeof frame.replay, 'string');
  terminal.reset();
  terminal.write(frame.replay);
  return connection;
};

try {
  const first = attach();
  host.ingest('unit');
  host.ingest('\r\n');
  host.ingest('integration');
  assert.equal(down.length, 3);
  const [start, dropped, end] = down.splice(0);
  assert.equal(first.receive(start), true);
  terminal.write(start.data);
  assert.equal(dropped.data, '\r\n');
  assert.equal(first.receive(end), false);
  assert.deepEqual(terminal.screen().lines.map(line => line.text), ['unit', '']);
  host.detach(client);
  const second = attach();
  assert.deepEqual(terminal.screen().lines.map(line => line.text), ['unit', 'integration']);
  assert.equal(first.receive(dropped), false);
  console.log('Rejected output after a dropped line break. Reattached with two rows.');

  viewer.input('test ', 'keyboard');
  host.handle(client, up.shift());
  // Lose the acknowledgement, disconnect, then type while away.
  host.ingest('!');
  const withheld = down.shift();
  assert.equal(withheld.inputApplied, 1);
  assert.equal(input.join(''), 'test ');
  second.detach();
  host.detach(client);
  viewer.input('unit', 'keyboard');
  attach();
  while (up.length) host.handle(client, up.shift());
  assert.equal(input.join(''), 'test unit');
  console.log('PTY stub received "test unit" once.');
} finally {
  terminal.dispose();
  host.dispose();
}
