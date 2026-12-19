# Terminal traces

Real programs emitted all three byte streams. The source files and keystrokes come from `capture.py`. Each program ran on a fresh Linux pseudo-terminal with 100 columns, 28 rows, `TERM=xterm-256color` and `LC_ALL=C`.

| File | Program | Bytes | ESC bytes per KiB |
| --- | --- | ---: | ---: |
| `traces/gcc.bin` | GCC 14.2.0 | 50,096 | 0.00 |
| `traces/git-diff.bin` | Git 2.56.1 | 76,890 | 38.12 |
| `traces/nano.bin` | GNU nano 8.4 | 47,187 | 130.86 |

ESC density counts bytes equal to `0x1b` per 1,024 bytes. It excludes other control characters such as carriage returns. The files preserve the PTY output in order, including line endings and screen updates. They omit timing and read boundaries. Replay measures how code handles the bytes. It excludes the time the original programs spent generating them.

## Inputs

- **GCC** checks 140 generated C functions. Each compares a signed index with an unsigned count and declares an unused variable. GCC prints 280 warnings with source excerpts. Color and diagnostic hyperlinks are off.
- **Git** compares two temporary file trees with `git diff --no-index --color=always`. One TypeScript table changes 450 of 600 command labels from Open to Preview. Git supplies the edit markers, colors and context. This requires no repository history.
- **nano** opens the updated table in view mode with line numbers and ignores config files. The driver pages down 16 times, searches for `action_0520`, pages up 15 times and quits. It waits for each redraw to go quiet for 50 ms before sending the next action.

These fixtures cover plain diagnostics, colored lines and cursor movement. Their text is repetitive and ASCII. They carry no human shell history, private code or live session data. Results say little about Unicode-heavy output or how often users encounter each workload.

## Reproduce

Run `python3 capture.py` from this directory on Linux with Python 3.11 or newer, Git, GCC, nano and xterm-256color terminfo. The script sets up temporary home directories, passes a short list of environment variables and disables system and user Git config. It rejects unexpected exit codes, suspicious local paths and missing workload markers.

The PTY child resolves Git, GCC and nano on `/usr/local/bin:/usr/bin:/bin`. Check that these match the versions on the parent PATH used for the host record.

Each run generates all three traces twice in separate directories. The script requires a byte-for-byte match before writing to `traces/`. Four independent captures matched on the reference host. Changes in tool versions, ncurses or terminfo can change the bytes across hosts. Generate the files locally and compare digests before comparing runtimes. Git contains the generators and measurements only. Inspect them with a hex viewer to avoid applying terminal commands to your current screen.

### Reference SHA-256 digests

| File | SHA-256 |
| --- | --- |
| `gcc.bin` | `047edb45e60df36abee719818705679316e2f6fe012859eb188d0a15dd786b53` |
| `git-diff.bin` | `d61426afcb08f0d3980ffecba6d078750664897b40c03217284041e2798eeee0` |
| `nano.bin` | `8d4a90e00a5bf9a89e2bd1351e09e298c9476398614ed4041c773c2d0afa9343` |

## Matched color and real source checks

[pairs.py](pairs.py) captures the same generated edits with Git color off and the same 280 warnings with GCC color on. Git adds 2,862 color sequences. GCC adds 4,200 color and 4,200 erase-to-end-of-line sequences. Removing those specific control sequences restores each plain counterpart byte for byte, including CRLF.

The [additional workload](holdout.py) uses the TypeScript files in [this public revision](https://github.com/gkoreli/blog/tree/92740a2baf70e834fc6d0b9aed4c88f2686a1cba/packages/blog/src). Git reads a temporary index from the pinned commit. A search for imports, exports and async code emits 957 lines, with both color settings. The script compares two runs of each and checks that removing styling recovers the uncolored bytes. This workload came after the first five, without further parser tuning. Its [metadata](results/holdout.json) records byte counts and hashes.

## Where reads ended

One extra pass through the same programs recorded the length of each successful PTY read. The [schedule](read-sizes.json) preserves these lengths in order, without timestamps or payload. [reads.py](reads.py) checks the stored lengths against the traces and writes a fresh observation to `build/new-read-sizes.json`. Expect different boundaries from a new capture. [schedule.py](schedule.py) always uses the stored lengths for the comparison in [READS.md](READS.md).
