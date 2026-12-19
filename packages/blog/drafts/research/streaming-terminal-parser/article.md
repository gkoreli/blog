---
title: "When Bun AOT Stops Beating the JIT"
seoTitle: "Bun 1.5 AOT vs JIT, Rust and Go on Terminal Output"
date: "2026-12-19"
description: "Bun AOT won 15 short jobs and lost 15 long ones with the original parser. A different loop moved the crossover and reversed Rust and Go."
section: engineering
series:
  id: bun-aot-field-notes
  title: Bun AOT field notes
  order: 3
tags: [bun, typescript, performance, rust, go, terminal]
---

# When Bun AOT Stops Beating the JIT

Bun 1.5 compiled my TypeScript terminal parser into a program that finished a short job in 4.72 ms. The JIT took 9.44 ms. AOT won all 15 rounds.

I gave each process enough work to parse the same Git diff 1,024 times. With the original loop, the JIT won all 15.

Then I changed how the parser counts bytes and reads plain text. At 256 passes, the AOT build went from winning one round to winning every round. When I taught the Go and Rust versions to scan a run of text, they switched places on a warmed replay.

[Source, measurements and reproduction instructions](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/README.md)

## A read can end in the middle of a color

I captured Git printing a colored diff to a Linux pseudo-terminal. Near the end, [read 293](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/READS.md) stopped in the middle of a style reset.

```text
read 293 ends       \x1b[32m+\x1b
read 294 starts     [m\x1b[32m  action_0581
```

Git turned the plus sign green. The final `\x1b` starts a new instruction. Only when the next read supplies `[m` does the terminal know to reset the style. A parser that starts over on each read could print `[m` on the screen.

I wanted a piece of terminal work small enough to implement several ways and precise enough to catch a wrong optimization. The [parser](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/SPEC.md) identifies spans of text and control sequences. It emits the kind of each span and the byte offset where it ends. That reset ends at offset 74,598, whether Git's output comes in 294 reads or one.

That choice leaves out most of a terminal. The parser never decodes a glyph or moves a cursor. Its consumer counts events and updates a digest. A real renderer may spend more time drawing the result than this code spends finding it.

## How much work happens before exit?

[My earlier Bun experiment](https://gkoreli.com/oss-radar-08-bun-aot) measured a TypeScript compiler that finished 3.3 times faster with a preview of AOT. That workload gave the process a natural ending. A terminal session can last as long as the shell.

So I made the ending a parameter. Each fresh process read the 76,890-byte colored Git diff once, fed it to the parser in 4 KiB chunks and reset the parser after each pass. The clock ran from launch through exit. Both executables came from Bun 1.5 with `--trim`. I added `--no-aot` for the JIT. In the two scan columns I also moved an offset update out of the inner loop.

| Passes | JIT | AOT | JIT with text scan | AOT with text scan |
|---:|---:|---:|---:|---:|
| 1 | 9.44 ms | 4.72 ms | 9.55 ms | 4.34 ms |
| 16 | 18.01 ms | 8.42 ms | 17.97 ms | 5.70 ms |
| 64 | 25.35 ms | 18.60 ms | 23.99 ms | 11.59 ms |
| 256 | 51.86 ms | 62.26 ms | 45.73 ms | 32.92 ms |
| 1,024 | 157.34 ms | 223.46 ms | 109.92 ms | 117.36 ms |

Each cell is the median of 15 fresh processes on one logical CPU of a shared Linux VM. The [full table](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/RESULTS.md#work-per-bun-process) includes the four-pass case and win counts. With the original loop the lead changed hands between 64 and 256 passes.

I [rebuilt and ran the suite again](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/repeat/RESULTS.md#work-per-bun-process) on a different logical CPU of the same VM. The original loop gave the same answer. With the scan, AOT still won 14 of 15 rounds at 256 passes. At 1,024 the medians flipped. AOT took 113.66 ms and the JIT took 122.20 ms, yet AOT won only six of the 15 pairs. Sorting each column separately loses the pairing. I wouldn't use either run to set a cutoff for the revised loop.

Another test launched the original parser 101 times per target, one diff each. Median peak resident memory was 15.46 MiB for Bun AOT and 21.62 MiB for the JIT. Vercel's scriptc compiled the same TypeScript into a 227,456-byte executable that finished in 1.13 ms at the median. The binary sizes exclude shared libraries. I would have missed a reason to try scriptc if I'd looked only at throughput.

## The cheapest state transition

The original loop asks what state the parser is in on every byte. Once it encounters ordinary text, it could stay there for the rest of the line. The next control byte is the earliest point where the answer can change.

Inside that text branch I added this loop.

```ts
while (i + 1 < end) {
  const next = bytes[i + 1]!;
  if (next < 32 || next === 127) break;
  i++;
}
```

At a chunk boundary the parser keeps the text span open. The next feed might add more text to it. I tested [the offset change alone](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/RESULTS.md#git-diff) in a warmed replay. On the colored diff, AOT went from 379 to 366 MB/s. Adding the scan brought it to 727 MB/s. For the process timings above, I only tested the two changes together.

Then I tried to give each implementation the same opportunity. I added an indexed text loop to both native ports and ran the same TypeScript source through four different execution paths.

| Colored Git diff | Original MB/s | Text scan MB/s |
|---|---:|---:|
| Rust | 688 | 1,240 |
| Go | 816 | 1,016 |
| Bun JIT | 587 | 829 |
| Bun AOT | 377 | 747 |
| Node.js | 325 | 704 |
| Vercel scriptc | 249 | 395 |

These are [separate paired runs](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/RESULTS.md#git-diff-pairs), with startup excluded. Each process warmed up on at least 8 MiB before timing another 24 MiB. I alternated which loop went first over nine rounds. All versions passed the same checks against an independent parser that reads the entire file at once.

I can make a misleading comparison using two real numbers from that table. Bun AOT at 747 MB/s beats Rust at 688. That comparison gives only TypeScript the better algorithm. With the same idea applied on both sides, Rust processed this diff in 62 microseconds and Bun AOT took 103.

## Turn the color off

The text scan needs a run of text to skip. I tested this by asking GCC for the same 280 warnings twice. Turning on colored diagnostics added 4,200 styling instructions and 4,200 instructions to erase the rest of a line. Removing those sequences recovered the plain output byte for byte.

| Output | Mean text run | Bun AOT speedup with both edits |
|---|---:|---:|
| Plain GCC warnings | 49.1 bytes | 2.36× |
| Colored GCC warnings | 10.7 bytes | 1.22× |
| GNU nano redraws | 4.3 bytes | 1.07× |

These figures use the median ratio within each pair. Color changes both the mix of bytes and the work the event consumer does. In nano I paged through a generated file using scripted keystrokes. The editor spent much of its output telling the terminal where to put things.

After those tests, I tried a search of [the TypeScript behind this blog](https://github.com/gkoreli/blog/tree/92740a2baf70e834fc6d0b9aed4c88f2686a1cba/packages/blog/src). Git returned 957 lines. On plain output the two edits gave Bun AOT a 2.65× speedup. With color, 1.56×. Rust and Go switched places again on the colored search. Go led 721 to 647 MB/s before the change. Rust led 1,007 to 793 afterward. The reversal held for both Git workloads on the second run.

![Go led Rust before the text scan on both Git streams. Rust led Go afterward.](loop.svg)

## How big is a read?

Feed the colored diff one byte at a time and the scan can never skip the next byte. Bun AOT fell from 157 to 108 MB/s with the two changes.

How often did that happen in the capture? Never. Git's smallest read was 64 bytes. Its median was 138. For nano the median was just 18 bytes. I saved the lengths and replayed the original bytes in those exact pieces. I left out the pauses between reads.

The revised AOT parser handled Git's observed reads at 725 MB/s, up from 337 with the original loop. In the repeat it went from 337 to 697. The gain survived contact with the read sizes I actually saw.

The difference between Bun modes was harder to call. With those same reads, the revised AOT build saved about seven microseconds per diff over the JIT on the first run. On the second it cost about twelve. Both runs used a new driver that reads one length per chunk. I compared it against 4 KiB feeds through that same driver.

If I were changing a long-lived terminal, I'd start by measuring the bytes that reach the parser and the time it takes to draw the result. A seven-microsecond difference that changes sign on a rerun gives me little reason to switch runtimes.

## Same Rust source, different compiler

I handed [Anthropic's Rattle](https://github.com/anthropics/rattle) the two Rust files I had already timed. It accepted both. I could change the compiler and leave every line of the parser alone.

On the colored diff in 4 KiB chunks, rustc won all 18 pairs with the original loop. I switched both compilers to the version that skips a run of text. Rattle won all 18. These are median MB/s on two logical CPUs of the same VM.

| Loop | rustc, CPU 8 | Rattle, CPU 8 | rustc, CPU 3 | Rattle, CPU 3 |
|---|---:|---:|---:|---:|
| Original | 750 | 674 | 743 | 670 |
| Text scan | 1,257 | 1,529 | 1,281 | 1,528 |

Both compilers benefited from the change. On the first run, the faster loop more than doubled Rattle's throughput and raised rustc's by two thirds. Changing the loop also took a median 7–8 ms to rebuild with Rattle already running. Starting a fresh development build took about 19 ms. Once I asked for optimization, rustc built the program faster.

A [second set of experiments](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/rattle/README.md) tested the compiler's other promise. Could it check a proof of what the scanner does?

## A proof can pass with the wrong answer

The timed Rattle executables used its Rust dialect with proofs off. To check the scanner I wrote a separate Rattle program. I wanted to know what would happen if I let a coding agent change both the loop and the rule it had to obey.

I used [Verus](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/verus/README.md) to check one property of the Rust scan and compiled that exact function into a separate parser.

Given a valid range, the scan must stop at the first control byte or the end of the range. Verus also checked that pausing at any one split and resuming gives the same boundary as scanning once. Its proof stops at the scanner source. The code that calls it, the remaining parser states and the machine code all sit outside that guarantee.

I tried the bytes `41 7f 42`. That's A, DEL, B. The expected stopping offset is 1.

| Edit | Verus | Offset |
|---|---|---:|
| Original scanner | Passed | 1 |
| Omit DEL from the loop | Failed | — |
| Omit DEL from both loop and contract | Passed | 3 |

The last version skipped the control byte and still passed the proof for every split.

In Rattle I put the expected answer, 1, in a separate contract on the program that calls the scanner. Now when I removed DEL from both the loop and its specification, the scanner passed but the caller failed. I had to change that last expectation to 3 to get the wrong answer through.

I also tried a bug that only shows up across reads. The first chunk held A. The next started with DEL. A scanner that forgets to add the first chunk's length reports offset 0. Rattle rejected that edit against a rule that covers every pair of byte slices. The corrected two-chunk program and the earlier program with the altered rule and expectation both passed Rattle's final machine-code check. They returned 1 and 3 respectively.

I tried one state transition too. Inside a terminal control string called OSC, ESC followed by a backslash can end the string. I put the two bytes in separate reads. Clearing the pending ESC between reads left the program waiting for more input. Rattle rejected that change. I removed the expected result and changed the only example to the letters A and B. The prover still found the exact bytes that would fail, 27 and 92.

How did it know? I'd specified that the pair must act as if the parser had seen both bytes together. When I [kept only the rule for each byte](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/rattle/README.md#how-did-the-prover-find-the-bug), Rattle accepted the bug. The one-byte function behaved correctly. Its caller had given it the wrong history.

I would let an agent optimize the implementation against a fixed contract. If it needs to change what counts as a control byte, that deserves a separate review. A three-byte example with an independently chosen answer earned its place next to the proof.

---

## Sources and terms

| Reference | What it covers |
|---|---|
| [Reproduction package](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/README.md) | Programs, inputs, build flags, checks and measurement limits |
| [First run](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/RESULTS.md) and [repeat](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/repeat/RESULTS.md) | Throughput, process latency, memory, artifacts and build times |
| [Read sizes](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/READS.md) and [repeat](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/repeat/READS.md) | The same bytes divided into 4 KiB chunks and observed PTY reads |
| [Bun AOT](https://bun.com/bun-aot-how) | Ahead-of-time compilation. Bun generates machine code before launch. The JIT compiles hot code during execution. |
| [scriptc](https://github.com/vercel-labs/scriptc) | A second native TypeScript compiler that supports a narrower set of programs |
| [XTerm control sequences](https://invisible-island.net/xterm/ctlseqs/ctlseqs.html) | Terminal syntax beyond the subset used here |
| [Rattle builds and proofs](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/rattle/README.md) | Same-source compiler comparison, deliberate bugs and machine-code checks |
| [Proof and counterexamples](https://github.com/gkoreli/blog/blob/main/packages/blog/drafts/research/streaming-terminal-parser/verus/INTEGRATION.md) | The function Verus checked and what the caller must supply |
