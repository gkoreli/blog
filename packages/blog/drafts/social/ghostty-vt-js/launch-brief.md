# Give the reader one terminal assertion they can use

[Article](https://gkoreli.com/ghostty-vt-js) · [Copy and video description](copy.md) · [Publication and checks](metrics.md)

Developers testing command-line interfaces and building coding-agent workspaces need to know when reading plain text loses a decision. The menu changes selection while both its text and its final cursor position stay fixed. Seeing the highlight move gives a reader a reason to try the same check against their own application.

## Where it fits

- **gkoreli.com** features the article on the homepage and its Markdown counterpart. The [Engineering archive](https://gkoreli.com/engineering), [Projects list](https://gkoreli.com/about), [related article on Herdr](https://gkoreli.com/oss-radar-04-the-agent-multiplexer-is-becoming-a-runtime) and [RSS feed](https://gkoreli.com/feed.xml) give it durable discovery paths.
- **The [project](https://github.com/gkoreli/ghostty-vt-js/blob/main/README.md) and [package source](https://github.com/gkoreli/ghostty-vt-js/blob/main/packages/ghostty-vt-js/README.md)** point readers from the installation instructions to worked examples. No package release accompanies these documentation links.
- **X** has a short clip and a self-contained first post. Goga operates the account. The first reply explains the footer experiment and the second covers the daemon. The question has a visible answer in the clip.
- **Node Weekly** has covered terminal output and rendering in [issue 646](https://nodeweekly.com/issues/646). [JavaScript Weekly 683](https://javascriptweekly.com/issues/683) covered xterm.js. These placements show editorial fit, with no data about traffic or selection odds. The [publisher](https://cooperpress.com/contact/) accepts suggestions through an editorial address. Prefer one Node Weekly suggestion about testing in Node, avoiding duplicate submissions to the same publisher. No account or paid placement is needed to prepare that email.

## Clip

The [7.2-second loop](picker.mp4) uses the actual menu element from the locally built article. It runs the published 1.13.0 headless engine and displays the inverse span. The capture layout enlarges the two views and labels the inverse span. Illustrated arrow keys cue the redraws. The article button changes the fixture, without running a shell or invoking a test suite.

| Seconds | State |
| --- | --- |
| 0–1.45 | The opening question and both views are visible. The first option is highlighted and a down key appears. |
| 1.45–5.45 | The button changes the inverse span to the second row. The text stays fixed. The up key cues the return. |
| 5.45–7.2 | The first option is highlighted again. The frame settles to the initial state. |

Chromium rendered 216 deterministic frames at 30 fps after fonts and the engine loaded. Every frame checked the actual highlighted label against the expected selection and the text against the same two lines. The first and last source images matched byte for byte. The launch encoder produced silent H.264 MP4 at 1200 × 1200, yuv420p, with fast start. The decoded video was inspected at full size and at 390 pixels wide. [X video guidance](https://help.x.com/en/using-x/x-videos) covers the web upload limits. No presentation on X has been observed.
