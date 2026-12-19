# Observed read boundaries

One additional capture per program. Each stream matched its original bytes. This experiment preserves the [read lengths](read-sizes.json) in order and omits time between reads. The PTY reader requested up to 65,536 bytes at a time. Kernel scheduling and reader behavior can change the cuts.

| Trace | Reads | Min bytes | Median bytes | Max bytes | Reads under 64 bytes |
|---|---|---|---|---|---|
| git-diff | 294 | 64 | 138 | 11682 | 0 |
| gcc | 411 | 41 | 124 | 359 | 132 |
| nano | 1588 | 3 | 18 | 1351 | 1446 |

Git read 293 ended at byte offset 74,596, immediately after ESC. The next read began with `[m`. The [capture check](reads.py) locates the split inside a style reset in the original trace.

The [driver](schedule.py) uses the same parsers and replaces the feed loop. It reads a two-byte length per feed from a prefix and submits the next span, including on the fixed-size control. The numerator counts payload bytes only. Both schedules passed full event comparisons on each build. Each pair alternates which schedule goes first between rounds. [Raw rows](results/reads.csv) include nine rounds per condition, with the same warm-up and replay budget as the [main suite](README.md).

Throughput in decimal MB/s. Ratios compare observed to fixed throughput within each round. Cells show medians. An observed ratio of 0.90 means ten percent less throughput. Results include the cost of decoding one length per feed. Compare columns inside this test. The main suite uses a simpler driver.

## gcc

| Build | Base 4 KiB | Base observed | Ratio | Scan 4 KiB | Scan observed | Ratio |
|---|---|---|---|---|---|---|
| rust | 812 | 821 | 1.03× | 1958 | 1843 | 0.97× |
| go | 994 | 962 | 0.97× | 1337 | 1321 | 0.98× |
| scriptc | 267 | 263 | 1.00× | 427 | 446 | 1.00× |
| bun-jit | 802 | 588 | 0.77× | 1143 | 1083 | 0.89× |
| bun-aot | 352 | 353 | 0.99× | 938 | 852 | 0.91× |
| node | 296 | 326 | 1.05× | 978 | 937 | 0.96× |

## git-diff

| Build | Base 4 KiB | Base observed | Ratio | Scan 4 KiB | Scan observed | Ratio |
|---|---|---|---|---|---|---|
| rust | 728 | 743 | 1.01× | 1476 | 1394 | 0.96× |
| go | 869 | 841 | 0.97× | 1038 | 1032 | 1.03× |
| scriptc | 263 | 253 | 0.96× | 409 | 393 | 0.98× |
| bun-jit | 583 | 543 | 0.93× | 874 | 680 | 0.89× |
| bun-aot | 343 | 337 | 0.98× | 768 | 725 | 0.95× |
| node | 293 | 281 | 0.96× | 729 | 701 | 0.97× |

## nano

| Build | Base 4 KiB | Base observed | Ratio | Scan 4 KiB | Scan observed | Ratio |
|---|---|---|---|---|---|---|
| rust | 583 | 540 | 0.93× | 700 | 692 | 0.99× |
| go | 582 | 528 | 0.95× | 569 | 512 | 0.89× |
| scriptc | 262 | 239 | 0.91× | 267 | 248 | 0.92× |
| bun-jit | 397 | 396 | 0.95× | 509 | 470 | 0.95× |
| bun-aot | 296 | 279 | 0.93× | 360 | 330 | 0.94× |
| node | 257 | 266 | 1.01× | 324 | 281 | 0.87× |

## Bun with the revised loop

Median microseconds per replay. AOT and JIT ran at different points in each round. The last column counts rounds where AOT finished the replay faster.

| Trace | Schedule | JIT µs | AOT µs | AOT wins / 9 |
|---|---|---|---|---|
| gcc | fixed | 43.8 | 53.4 | 2 |
| gcc | pty | 46.3 | 58.8 | 1 |
| git-diff | fixed | 88.0 | 100.2 | 3 |
| git-diff | pty | 113.0 | 106.1 | 6 |
| nano | fixed | 92.7 | 131.0 | 1 |
| nano | pty | 100.4 | 142.9 | 1 |

This additional run used logical CPU 8. It covers one observed segmentation per stream. A different schedule, even from the same tool, could give different results.
