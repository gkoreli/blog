# How ghostty-vt-js Powers CLI Tests and Shared Terminals

Engineering article research, December 22, 2026. [Article](https://gkoreli.com/ghostty-vt-js) · [Library revision](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/README.md) · [npm release metadata](https://registry.npmjs.org/@gkoreli%2fghostty-vt-js/1.13.0).

The reader is testing a terminal interface, adding a web terminal, or sharing a process between viewers. The opening experiment shows a mistake that a plain-text comparison misses. Search for CLI testing and links from the project are plausible routes to this article. No search volume, reader count or conversion is assumed.

## What counts as a mention

I checked GitHub's indexed code for `"ghostty-vt-js" -user:gkoreli` and public issues and pull requests for `"@gkoreli/ghostty-vt-js" -user:gkoreli is:public`. Seven outside repositories were in the 70 code matches. A separate issue search found one additional project via an automated comment. I checked source at each of the seven default-branch revisions and the comment itself. Counting by repository prevents lockfiles and repeated imports from inflating the total. This is a dated sample. Indexed content, issues and their visibility can change.

| Evidence | What the project actually does |
| --- | --- |
| Pika [version](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/pnpm-workspace.yaml#L11), [web view](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/apps/web/src/nodes/TerminalView.tsx#L417), [daemon](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/packages/pika-node/src/terminal.ts#L125-L188), [backlog limit](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/packages/protocol/src/protocol.ts#L23), [recovery](https://github.com/minhuw/pika/blob/546189643fd09c90a42164f6e752fa8825eda355/packages/pika-node/src/daemon.ts#L1034-L1078) | Uses 1.11.1 in application code. Its own protocol numbers output and resynchronizes individual viewers. |
| terminus [view](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/src/renderer/src/lib/useTerminalView.ts), [patch pin](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/pnpm-workspace.yaml#L13), [write callback](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/src/renderer/src/components/TerminalPane.vue#L56), [pause](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/src/main/terminal/terminalService.ts#L148-L155), [resume](https://github.com/foliageSea/terminus/blob/6b510c1f18512e89ee79e51ce901ca6e84001ecf/src/main/terminal/terminalService.ts#L366-L376) | Uses patched 0.6.0 in an Electron renderer. For a local terminal, the pause threshold is five times 100 KiB of unacknowledged output, checked before sending more. |
| [Third application in the project review](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/adr/038-from-a-fast-engine-to-a-terminal-in-use.md#context-who-uses-it-today) | Pre-release workspace, intentionally unnamed. Its pinned 1.11.1 integration loads the engine and reaches into the package for effects and paste handling. It supplies its own drawing code. |
| xiaok-cli [dependency](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/package.json#L124), [helper](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/tests/support/ghostty-vt.mjs), [test](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/tests/ui/scroll-region-ghostty-reflow.test.ts) | Test dependency at 0.5.0. Only the isolated test below was run. |
| webtty [decision](https://github.com/jesse23/webtty/blob/1c945ca9981e8668e220bb7bd3efaa8d9bdd5d75/docs/adrs/041.client.libghostty-vt.md), [credit](https://github.com/jesse23/webtty/blob/1c945ca9981e8668e220bb7bd3efaa8d9bdd5d75/src/client/vendor/ghostty-web/PROVENANCE.md#L51) | Declined the dependency at the time. Reused the WebAssembly callback helper with attribution. |
| [yaa decision](https://github.com/tebben/yaa/blob/aa90576f12df2ecb33a13bf53a5d03847c83fcb0/docs/decisions/0017-terminal-xterm-first.md), [rweb plan](https://github.com/lexlapax/rweb/blob/20988bbfcda7bf810ab61422a731e2fd927ef8fc/docs/PLAN.md#L115-L128) | yaa chose xterm.js. rweb listed the package as a fallback to bridge-side reconstruction. |
| [OpenClaw libterminal issue comment](https://github.com/openclaw/libterminal/issues/41#issuecomment-5118054580) | An automated account proposed evaluating the package. No adoption or maintainer recommendation inferred. |

The [1.1.0 changelog](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/CHANGELOG.md#L473-L478) explains a breaking change in a minor release. It records what was known on December 4. It gives no comparable baseline for the December 22 search. External application paths were inspected, not executed. These observations cannot establish deployment, active users, approval of a migration, or adoption of the new session API.

## Reproduce the footer comparison

Run from the blog checkout on macOS or Linux with Git, Node 24 and pnpm 9.15.4. The test itself and five implementation files are read at the pinned revision from the outside checkout. Review them before running. The script installs the named packages into fresh temporary directories with install scripts disabled. It uses the default Vitest configuration there. No project-specific test setup, network service, desktop terminal, full CLI or application build is involved.

```sh
git clone --filter=blob:none --no-checkout https://github.com/kaisersong/xiaok-cli.git /tmp/xiaok-reflow-source
node packages/blog/drafts/research/ghostty-vt-js/reflow.mjs /tmp/xiaok-reflow-source
```

[Runner](reflow.mjs) · [Replacement helper](public-helper.mjs). Tested on macOS arm64, Node 24.14.1, Vitest 3.2.6 and Vite 7.3.3. The upstream UI [sets background 238](https://github.com/kaisersong/xiaok-cli/blob/8ab371ba6471c57fcae75728761b491688d62643/src/ui/scroll-region.ts#L52-L68), the gray the old helper looks for by RGB. Another theme or a program writing a true-color equivalent would need a different check.

| Installed version | Helper | Passed | Failed |
| --- | --- | ---: | ---: |
| 0.5.0 | Original | 11 | 0 |
| 1.13.0 | Original | 11 | 0 |
| 1.13.0 | Replacement using only `/headless` | 11 | 0 |
| 1.13.0 | Replacement skipping whitespace-only rows in the background check | 4 | 7 |

Only the last run skips rows. Each failure saw one gray row where the test expected three. The first three runs were repeated with a recorder around the helper. There were 135 calls to read state in each run, including repeated reads. The comparison takes the calls in order and checks the joined, right-trimmed text of the rows, gray row indices, and cursor x and y. The helper converts y to viewport coordinates by subtracting the returned history length. Before that adjustment y matched on only 12 of 135 calls. With it, both helpers agreed on all four fields on every call at 1.13.0.

Holding the original helper fixed, 122 of the 135 text strings differed across versions. On the first read the old and new helpers at their respective versions returned 96 and 93 rows including history. The three gray rows moved from zero-based indices 92–94 to 89–91. The first difference was three extra empty rows in the old read. Other reads include differences in nonempty text too. The gray rows' offsets from the bottom matched throughout. The comparison isolates the version change without identifying which change inside the package or upstream engine explains it. The tests specify only some properties of these screens. No general compatibility or performance result follows.

## Other reproductions

With the blog dependencies installed, run the [in-memory session example](session.mjs) and the [article example tests](../../../test/terminal-example.test.ts).

```sh
node packages/blog/drafts/research/ghostty-vt-js/session.mjs
pnpm -C packages/blog exec node --import tsx --test test/terminal-example.test.ts
```

- The 1.13.0 host and viewer use in-memory queues and a stub pseudoterminal. Dropping a line break made the viewer reject the next output. Reattaching by replay returned both rows. With an acknowledgement withheld and typing during the disconnect, the stub received `test unit` once. This does not model real network timing, sustained overload or a restarted process.
- The two small [article fixtures](../../../src/lib/terminal-example.ts) feed escape sequences to the npm package. The plain-text view joins `line.text` with a newline. The styled view draws just palette entry 238 and inverse video. Both are simplified examples independent of the external projects.
- Separately, in a checkout at `67a58cf`, Bun 1.4.5 ran [the no-viewer Bash demo](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/demo/no-viewers.ts). Its real pseudoterminal returned the expected row 1, column 4 reply with no browser. The [protocol](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/src/protocol/index.ts) and [viewer](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/src/protocol/viewer.ts) explain which frames carry positions and acknowledgements.

[The headless design](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/adr/033-headless-terminal-primitives.md), [the viewer decision](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/adr/039-nothing-goes-missing-unnoticed.md) and [the proposed terminal document](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/docs/adr/037-terminal-documents-and-xterm-migration.md) distinguish the published interfaces from the longer-term idea. The upstream [engine receipt](https://github.com/gkoreli/ghostty-vt-js/blob/67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24/packages/ghostty-vt-js/wasm/release.json) identifies libghostty-vt 1.1.0. The library is an independent community project.

## Reading a changing screen

The [next implementation](https://github.com/gkoreli/ghostty-vt-js/blob/8ff7b16a7eb3c29e71a028cde368f7b5d1f1318b/docs/adr/040-pay-for-what-changed.md) changes the cost of reading the visible screen. The comparison uses a different, synthetic footer from the xiaok-cli test. The [benchmark](https://github.com/gkoreli/ghostty-vt-js/blob/8ff7b16a7eb3c29e71a028cde368f7b5d1f1318b/packages/ghostty-vt-js/scripts/bench-screen.ts) alternates both checkouts in one Bun process on macOS arm64, Apple M5, Bun 1.4.5. It redraws six rows (40 through 45 on a 160 × 48 grid) with changing text and colors and calls `screen()` once per operation. Each sample averages 20 operations, with the first quarter of samples excluded. No PTY, WebSocket, browser or GPU is involved.

From `packages/ghostty-vt-js` at `8ff7b16a7eb3c29e71a028cde368f7b5d1f1318b`, set `BASELINE` to the absolute path of `packages/ghostty-vt-js` at `67a58cfd43b3cc38e3b9fb1962a428bad2cd7a24`.

```sh
bun scripts/bench-screen.ts --seconds 8 "$BASELINE"
bun scripts/bench-screen.ts --seconds 16 "$BASELINE"
bun test test/screen-changes.test.ts
```

| Run | Retained samples per version | Baseline median / p95, ms | Follow-up median / p95, ms |
| --- | ---: | ---: | ---: |
| 8 seconds, concurrent site build | 52 | 0.8069 / 1.6625 | 0.0251 / 0.0675 |
| 16 seconds, after the build | 252 | 0.3476 / 0.4576 | 0.0113 / 0.0163 |

Both results are local and sensitive to load. Neither measures the time a person waits after typing. [The four change-tracking tests](https://github.com/gkoreli/ghostty-vt-js/blob/8ff7b16a7eb3c29e71a028cde368f7b5d1f1318b/packages/ghostty-vt-js/test/screen-changes.test.ts) passed. The article demos use the published 1.13.0 implementation. [Project benchmark for comparison](https://github.com/gkoreli/ghostty-vt-js/blob/8ff7b16a7eb3c29e71a028cde368f7b5d1f1318b/docs/benchmarks/screen.json).
