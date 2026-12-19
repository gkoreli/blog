# Observed read boundaries

One additional capture per program. Each stream matched its original bytes. This experiment preserves the [read lengths](../read-sizes.json) in order and omits time between reads. The PTY reader requested up to 65,536 bytes at a time. Kernel scheduling and reader behavior can change the cuts.

| Trace | Reads | Min bytes | Median bytes | Max bytes | Reads under 64 bytes |
|---|---|---|---|---|---|
| git-diff | 294 | 64 | 138 | 11682 | 0 |
| gcc | 411 | 41 | 124 | 359 | 132 |
| nano | 1588 | 3 | 18 | 1351 | 1446 |

Git read 293 ended at byte offset 74,596, immediately after ESC. The next read began with `[m`. The [capture check](../reads.py) locates the split inside a style reset in the original trace.

The [driver](../schedule.py) uses the same parsers and replaces the feed loop. It reads a two-byte length per feed from a prefix and submits the next span, including on the fixed-size control. The numerator counts payload bytes only. Both schedules passed full event comparisons on each build. Each pair alternates which schedule goes first between rounds. [Raw rows](results/reads.csv) include nine rounds per condition, with the same warm-up and replay budget as the [main suite](../README.md).

Throughput in decimal MB/s. Ratios compare observed to fixed throughput within each round. Cells show medians. An observed ratio of 0.90 means ten percent less throughput. Results include the cost of decoding one length per feed. Compare columns inside this test. The main suite uses a simpler driver.

## gcc

| Build | Base 4 KiB | Base observed | Ratio | Scan 4 KiB | Scan observed | Ratio |
|---|---|---|---|---|---|---|
| rust | 844 | 835 | 1.02× | 1891 | 1839 | 0.99× |
| go | 972 | 875 | 0.96× | 1300 | 1309 | 0.99× |
| scriptc | 254 | 255 | 1.02× | 414 | 428 | 1.01× |
| bun-jit | 700 | 564 | 0.78× | 1127 | 784 | 0.82× |
| bun-aot | 351 | 357 | 1.00× | 963 | 913 | 0.99× |
| node | 314 | 329 | 1.04× | 940 | 916 | 0.98× |

## git-diff

| Build | Base 4 KiB | Base observed | Ratio | Scan 4 KiB | Scan observed | Ratio |
|---|---|---|---|---|---|---|
| rust | 742 | 694 | 0.96× | 1446 | 1399 | 0.96× |
| go | 831 | 809 | 1.00× | 994 | 1047 | 1.03× |
| scriptc | 262 | 259 | 0.99× | 392 | 387 | 0.98× |
| bun-jit | 531 | 515 | 0.93× | 825 | 780 | 0.91× |
| bun-aot | 343 | 337 | 0.99× | 754 | 697 | 0.93× |
| node | 322 | 300 | 1.03× | 718 | 682 | 0.98× |

## nano

| Build | Base 4 KiB | Base observed | Ratio | Scan 4 KiB | Scan observed | Ratio |
|---|---|---|---|---|---|---|
| rust | 576 | 574 | 0.97× | 716 | 635 | 0.90× |
| go | 587 | 538 | 0.92× | 572 | 508 | 0.90× |
| scriptc | 256 | 246 | 0.97× | 288 | 240 | 0.85× |
| bun-jit | 334 | 317 | 0.93× | 363 | 331 | 0.95× |
| bun-aot | 297 | 282 | 0.90× | 368 | 331 | 0.90× |
| node | 245 | 227 | 1.00× | 322 | 286 | 0.88× |

## Bun with the revised loop

Median microseconds per replay. AOT and JIT ran at different points in each round. The last column counts rounds where AOT finished the replay faster.

| Trace | Schedule | JIT µs | AOT µs | AOT wins / 9 |
|---|---|---|---|---|
| gcc | fixed | 44.5 | 52.0 | 3 |
| gcc | pty | 63.9 | 54.9 | 6 |
| git-diff | fixed | 93.2 | 101.9 | 2 |
| git-diff | pty | 98.6 | 110.3 | 2 |
| nano | fixed | 130.1 | 128.3 | 4 |
| nano | pty | 142.7 | 142.6 | 2 |

This additional run used logical CPU 3. It covers one observed segmentation per stream. A different schedule, even from the same tool, could give different results.
