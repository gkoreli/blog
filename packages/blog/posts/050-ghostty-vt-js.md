---
title: "How ghostty-vt-js Powers CLI Tests and Shared Terminals"
seoTitle: "Testing CLIs and Sharing Terminals With ghostty-vt-js"
date: "2026-12-22"
description: "Seven of eleven CLI tests failed when I ignored blank rows. Try two terminal examples and see how xiaok-cli, Pika and terminus use ghostty-vt-js."
section: engineering
tags: [ghostty-vt-js, ghostty, terminal, javascript, webassembly, testing, coding-agents]
featured: true
---

# How ghostty-vt-js Powers CLI Tests and Shared Terminals

I told my test helper to skip blank lines when counting the gray rows around a terminal prompt. Seven of [xiaok-cli’s eleven footer tests](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/tests/ui/scroll-region-ghostty-reflow.test.ts) failed.

The blank rows were the padding above and below the draft you’re typing.

<nisli-terminal-example demo="footer"><span class="vt-fallback">The gray background covers three rows. Clear it from the empty ones and you have one gray row and exactly the same text.</span></nisli-terminal-example>

I maintain [ghostty-vt-js](https://github.com/gkoreli/ghostty-vt-js), a JavaScript library that runs Ghostty’s terminal engine in WebAssembly. Pika puts it on both ends of a connection. The desktop app terminus uses it for local and remote shells. The developers of xiaok-cli use it to check the interface their own program draws.

I found eight outside projects that mention the library. One [import in xiaok-cli](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/tests/support/ghostty-vt.mjs#L8-L12) explains why the public API needed to change.

## Why xiaok-cli went looking inside the package

In version 0.5.0, you could feed the library a program’s output and ask for the screen as text, HTML or escape sequences. The xiaok-cli test needed to count gray rows, including the ones without a single printable character. Its helper found the installed package, constructed a path into `dist/`, loaded the WebAssembly module through a private file and walked the cells itself.

Look at [the order of operations in the test](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/tests/ui/scroll-region-ghostty-reflow.test.ts#L22-L55). It resizes the terminal **before** telling the application about the new dimensions. By the time the application gets a chance to redraw the footer, the terminal has already wrapped the old lines to fit. Reverse those calls and you’ve given your code an advantage it won’t have in a real window.

The test writes 75 lines of history, a long answer and a draft that includes Chinese characters. It narrows and widens the window, checks that the draft appears exactly once, counts three adjacent gray rows and checks where the cursor ended up. If the draft appears twice, you now know which resize to replay.

In [1.12.0](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/CHANGELOG.md#L53-L71) I made the headless terminal public. Headless means there’s a terminal in memory with no window to draw into. Its `screen()` method returns rows, and each row has both text and **spans**, runs of cells that share a style. Here’s the part of my replacement helper that finds the gray rows.

```js
const { lines } = terminal.screen({ scrollback: 2000 });
const grayRows = lines.flatMap((line, row) =>
  line.spans.some(span => span.style.background === 238) ? [row] : []
);
```

[The footer picks color 238](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/src/ui/scroll-region.ts#L53-L66) from the terminal palette. In the example above, each padding row has `text: ""` and a span sixteen columns wide with that background. Filter out the empty strings first and you’ve thrown away the answer.

### What survived the upgrade

I ran that one test file in isolation, keeping its assertions and the application’s drawing code unchanged. I tried the package upgrade and the helper rewrite separately.

| Package | How the test reads the screen | Passed |
| --- | --- | ---: |
| 0.5.0 | xiaok-cli’s original helper | 11 / 11 |
| 1.13.0 | The same helper | 11 / 11 |
| 1.13.0 | My replacement using `/headless` | 11 / 11 |
| 1.13.0 | My replacement skipping blank rows in the color check | 4 / 11 |

Then I recorded what the helpers returned. On 1.13.0 they agreed on the text, gray row numbers and cursor position in **all 135 reads**. One detail mattered. With history included, `cursor.y` indexes the returned lines. To compare it with a cursor measured from the top of the window, subtract the number of history rows you actually got.

Going from 0.5.0 to 1.13.0 with the original helper, the text differed on **122 of those 135 reads**. On the first read, the older version returned 96 rows including history and the newer one 93. The difference there was three empty rows. The gray band was the same distance from the bottom in both.

That’s how narrowly to read the eleven green tests. They cover promises the CLI makes about its footer. If your application stores scrollback and expects to retrieve the very same rows after an upgrade, give that promise a test of its own.

This was a local experiment with [a replacement helper](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/ghostty-vt-js/public-helper.mjs). xiaok-cli still pins [0.5.0](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/package.json#L124) at the revision I checked. [Run the comparison](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/ghostty-vt-js/README.md#reproduce-the-footer-comparison).

## Which test will Enter run?

Here’s the same problem for a coding agent. A menu offers `unit` and `integration`. Moving down changes the selection. The cursor ends up in the same place after both redraws, and every character on the screen stays the same.

<nisli-terminal-example demo="menu"><span class="vt-fallback">The highlight moves from unit to integration. The two lines of plain text stay identical.</span></nisli-terminal-example>

Try it in Node.js 22 or later. The package includes Ghostty’s engine, so you can run this without installing the desktop app.

```sh
pnpm add @gkoreli/ghostty-vt-js@1.13.0
```

Save this as `picker.mjs` and run `node picker.mjs`.

```js
import { createHeadlessTerminal } from "@gkoreli/ghostty-vt-js/headless";

const terminal = await createHeadlessTerminal({ columns: 16, rows: 2 });
function readPicker() {
  const { lines } = terminal.screen();
  const spans = lines.flatMap(line => line.spans);
  return {
    text: lines.map(line => line.text),
    selected: spans.find(span => span.style.inverse)?.text
  };
}

try {
  terminal.write("\x1b[7munit\x1b[0m\r\nintegration");
  console.log(readPicker());
  terminal.write("\x1b[Hunit\r\n\x1b[7mintegration\x1b[0m");
  console.log(readPicker());
} finally {
  terminal.dispose();
}
```

`\x1b[H` moves the cursor home. `\x1b[7m` swaps the foreground and background colors until the reset. This little program uses that convention to mean *selected*. Ghostty can tell you which cells are reversed. Only the program can tell you what the reversal means.

That distinction came up when I [looked at how Herdr decides an agent is done](/oss-radar-04-the-agent-multiplexer-is-becoming-a-runtime). A familiar prompt can be a good clue. For a shell command, use the command’s exit status when [shell integration](https://ghostty.org/docs/features/shell-integration) supplies it. For a particular agent request, keep the request ID and check its result. An old prompt can look just like a new one.

## A terminal still has work to do when you close the tab

[Pika](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/README.md) gives coding agents a workspace. There’s a [terminal in the web application](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/apps/web/src/nodes/TerminalView.tsx#L417) and [another in the daemon](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/packages/pika-node/src/terminal.ts#L125-L174) that runs beside the shell. Both use [1.11.1](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/pnpm-workspace.yaml#L11). Why keep two copies of the screen?

A running program can ask the terminal where the cursor is and wait for the answer. If the browser is the only thing that knows, closing the tab can leave the program waiting. Pika sends replies from the daemon back to the pseudoterminal, or PTY, the channel connecting the program to its terminal.

In [our Bash example](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/demo/no-viewers.ts), Bash printed `abc`, asked where the cursor was and read the reply from a real PTY. Row 1, column 4. No browser connected.

This is why the browser terminal and the session host in ghostty-vt-js [both run on the headless terminal](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/architecture.md#one-terminal-under-every-surface). The server can answer the program. A browser can come along later and draw the screen. Your application keeps the process alive, decides who can join and decides how much history to keep. Saving a terminal snapshot won’t bring a dead shell back.

### Should a slow viewer slow down the shell?

Two projects made different choices here. I traced the paths in their source, without running either application.

**[terminus](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/README.md)** is a desktop terminal for local shells and SSH. It uses a [patched 0.6.0](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/pnpm-workspace.yaml#L13). For a local shell, [the renderer acknowledges bytes](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/src/renderer/src/components/TerminalPane.vue#L56) from the terminal’s write callback. The main process [pauses the PTY](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/src/main/terminal/terminalService.ts#L148-L155) above 500 KiB of unacknowledged output and [resumes it](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/src/main/terminal/terminalService.ts#L366-L376) as the renderer catches up. That callback tells you the terminal has parsed the bytes. The display may still have a frame to draw.

**Pika** can have several viewers. [Its daemon](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/packages/pika-node/src/daemon.ts#L1034-L1078) can drop a lagging viewer’s queued output, send a fresh snapshot once the connection drains, and resume at the next sequence number. A slow viewer can miss intermediate screens while everyone else keeps working.

If you need every line for a build record, save the output independently of the viewer. If you need a preview of six running jobs, the latest screen may be exactly what you want.

### What a reconnect has to restore

Pika implements its own protocol. If you use ghostty-vt-js on both sides, pair [`TerminalSessionHost`](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/getting-started.md#react-and-pty-sessions) on the server with the React component or a viewer of your own. [`SessionViewer`](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/getting-started.md#without-react) became public in 1.13.0. Keep the same viewer when you replace the socket. Let the host decide the dimensions, pass frames through in order, and apply a frame only when `connection.receive(frame)` accepts it.

In [a small in-memory test](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/ghostty-vt-js/session.mjs) I dropped the line break between `unit` and `integration`. The viewer rejected the next numbered frame. After reattaching, it got both rows back. If the *last* frame disappears and the program goes quiet, there’s no next number to expose the gap. Close the connection when a send fails. [How recovery works](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/adr/039-nothing-goes-missing-unnoticed.md).

## Who else mentioned ghostty-vt-js?

On December 4, [the changelog](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/CHANGELOG.md#L473-L478) explained why I’d allowed a breaking change in a minor release. I knew of one consumer. Looking at other people’s imports makes that a poor way to judge how far a change can travel.

On December 22 I found references in **eight outside projects**. Seven turned up in code and documentation searches, one in an issue thread. Here’s where I’d draw the lines.

- **Three application integrations.** Pika, terminus and [a pre-release workspace](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/adr/038-from-a-fast-engine-to-a-terminal-in-use.md#context-who-uses-it-today) that uses the engine and draws its own canvas.
- **One test dependency.** xiaok-cli uses a terminal to check the interface it draws.
- **One piece of code reused.** [webtty](https://github.com/jesse23/webtty/blob/1c945ca9981e8668e220bb7bd3efaa8d9bdd5d75/docs/adrs/041.client.libghostty-vt.md) declined the dependency and [credited the helper it copied](https://github.com/jesse23/webtty/blob/1c945ca9981e8668e220bb7bd3efaa8d9bdd5d75/src/client/vendor/ghostty-web/PROVENANCE.md#L51) to connect JavaScript callbacks to WebAssembly.
- **Three mentions without an integration.** [yaa](https://github.com/tebben/yaa/blob/aa90576f12df2ecb33a13bf53a5d03847c83fcb0/docs/decisions/0017-terminal-xterm-first.md) chose xterm.js. [rweb](https://github.com/lexlapax/rweb/blob/20988bbfcda7bf810ab61422a731e2fd927ef8fc/docs/PLAN.md#L115-L128) listed the package as a fallback. In [OpenClaw’s libterminal issue](https://github.com/openclaw/libterminal/issues/41#issuecomment-5118054580), a bot asked whether to evaluate it.

That gives me three examples in application code and one in tests. The changelog and the search count different things, so I can’t calculate a growth rate from them. The useful comparison is between what the package offered and what people still had to build. Pika built [its own callback bridge](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/packages/pika-node/src/ghostty.ts#L91-L131) and [bounded its snapshots](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/packages/pika-node/src/snapshot.ts#L199-L227). Today `onReply` exposes replies, and `replay({ maxBytes })` trims older history first. It keeps the whole screen, even if the screen alone exceeds your budget. Pika rejects an oversized screen. If your transport has a hard limit, check the encoded size before sending.

## How much of the screen changed?

The menu above is only two lines tall. Imagine watching a full build log while the CLI redraws a few lines at the bottom. In 1.13.0, every call to `screen()` reads the entire view again.

A [follow-up change](https://github.com/gkoreli/ghostty-vt-js/blob/8ff7b16a7eb3c29e71a028cde368f7b5d1f1318b/docs/adr/040-pay-for-what-changed.md) asks Ghostty which rows changed and reuses unchanged lines. That’s useful to an agent watching a screen. It can compare line objects directly, and still notice a change in style when the text stays the same.

I ran [a synthetic six-row redraw](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/ghostty-vt-js/README.md#reading-a-changing-screen) twice on a 160-column, 48-row terminal in Bun 1.4.5 on an Apple M5. The median time to write the six rows and read the screen went from 0.81 to 0.025 ms during a site build and from 0.35 to 0.011 ms after it finished. This is a headless operation. A browser still has to draw the result. The examples on this page use 1.13.0, before that change.

## A link to the command that failed

Imagine an agent running tests in one of six panes. A test fails. I’d like to send you a link to **that command**. By the time you open it on a narrower screen, another 20,000 lines have gone by. You should land on the right command, see its exit status and copy the diagnostic. An agent opening the same link should get the same evidence. If the output has expired, the link should tell you that.

That’s [a design goal](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/adr/037-terminal-documents-and-xterm-migration.md), and a useful test for [the larger idea](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/adr/033.1-terminal-as-a-value-north-star.md). We can already read a screen and rejoin a live session. A durable link also needs an identity for the command, a way to find its output after the lines rewrap, and a decision about what survives. The application that knows who may read that output should make that decision.

If you’re building a CLI, [try the headless API](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/getting-started.md#headless-terminal) on a screen you already test. For a web terminal, [try the playground](https://gkoreli.github.io/ghostty-vt-js/playground.html) or [watch a session change hands](https://gkoreli.github.io/ghostty-vt-js/#sessions). The browser renderer still lacks a screen-reader mode, so plan for an accessible alternative if your users need one.

And if you’ve had to reach into `dist/`, [show me the import](https://github.com/gkoreli/ghostty-vt-js/issues). What did you need to know about the screen?

---

## Sources and reproduction

| Source | What to inspect |
| --- | --- |
| [Study files and exact revisions](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/ghostty-vt-js/README.md) | December 22, 2026. GitHub search scope, the isolated test, the negative control and what changed across versions. I used Codex to inspect the projects and run the examples. |
| [ghostty-vt-js 1.13.0](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/README.md) · [Demo licenses](/ghostty-vt-licenses.txt) | An unofficial community package built on Ghostty’s [libghostty-vt 1.1.0](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/wasm/release.json). Parts of the browser code derive from Coder’s ghostty-web. The write queue is a port from xterm.js. |
| [Snapshot and replay](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/getting-started.md#show-it-somewhere-else) | Same-engine snapshots can preserve an unfinished escape sequence. A replay reconstructs the display and omits some internal state. |
