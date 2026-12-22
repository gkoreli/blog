# How ghostty-vt-js Powers CLI Tests and Shared Terminals

[Published article](https://gkoreli.com/ghostty-vt-js) · [Clip](picker.mp4) · [First frame](poster.png)

## X

Reviewed copy for Goga to post. No account access, composer check or posting. The first post stands alone. The other two are optional replies if publishing the thread. Attach the silent clip only to the first post. All three use ASCII. Counts include line breaks and 23 characters per URL under [X’s counting rules](https://docs.x.com/fundamentals/counting-characters).

### 1 · 249 weighted characters

```text
Which test will Enter run?

Move the highlight and both the text and the cursor position stay the same. An agent reading plain text has no way to tell.

With ghostty-vt-js you can read the style of each span. Try the picker.

https://gkoreli.com/ghostty-vt-js
```

**Video description**

A terminal menu and a plain-text view both list unit and integration. The highlight moves down to integration, then back to unit. The label below follows the span with reversed colors. The plain-text view never changes.

### 2 · 209 weighted characters

```text
xiaok-cli checks the background color of its prompt after a resize. It even checks the blank rows.

I tried skipping those rows in my test helper. 7 of 11 tests failed. Two of the three gray rows were padding.
```

### 3 · 270 weighted characters

```text
Why does Pika run a second terminal beside the shell?

A program can ask where the cursor is and wait for a reply. The daemon can answer even after you close the tab.

I tried this with Bash, then tested what happens when a viewer misses output.

https://gkoreli.com/ghostty-vt-js
```

## Node Weekly

Draft editorial suggestion, unsent. Use the [Cooperpress editorial address](https://cooperpress.com/contact/) once if authorized. No attachment.

**Subject**

Testing a CLI with Ghostty’s headless terminal in Node.js

**Body**

Hi Node Weekly team,

I maintain ghostty-vt-js, a JavaScript library that runs Ghostty’s terminal engine in WebAssembly. I tried replacing a CLI’s test helper with the public headless API. All 11 footer tests passed. When I skipped blank lines in the background-color check, seven failed. The padding around the prompt was part of the UI.

The article includes a runnable Node.js example, the isolated test and a pair of browser demos. It also shows how Pika keeps answering a program after the browser disconnects.

https://gkoreli.com/ghostty-vt-js

Goga Koreli
