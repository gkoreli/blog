# Measurements

Logical CPU 8 on the shared x86_64 VM.

Fifteen configurations passed the same test suite, covering 3,408,570 event comparisons with repeated inputs and chunkings. Each full event comparison checks kind and end offset. Every timed run also checked its digest. See the [method](README.md) and [raw tables](results/).

## Inputs

| Trace | Bytes | ESC | Events | Mean text run, bytes |
|---|---|---|---|---|
| gcc | 50096 | 0 | 2940 | 49.1 |
| gcc-color | 82856 | 8400 | 14840 | 10.7 |
| git-plain | 65598 | 0 | 3171 | 60.1 |
| git-diff | 76890 | 2862 | 6483 | 42.1 |
| nano | 47187 | 6030 | 10386 | 4.3 |
| grep-plain | 106277 | 0 | 2871 | 109.1 |
| grep-color | 146641 | 9604 | 17308 | 18.0 |

## Warm throughput by chunk size

Decimal MB/s, median of nine timed batches. Column headers give feed sizes in bytes. The offset variants move a counter update out of the byte loop. The scan variants also skip text runs.

### gcc

| Build | 1 | 64 | 4096 | 4096 middle 50% |
|---|---|---|---|---|
| node | 112 | 325 | 304 | 301–313 |
| rust | 546 | 825 | 848 | 838–871 |
| go | 260 | 906 | 1038 | 923–1049 |
| scriptc | 165 | 274 | 264 | 257–265 |
| bun-aot | 154 | 381 | 402 | 391–403 |
| bun-jit | 433 | 707 | 868 | 659–888 |
| bun-offset | 143 | 373 | 396 | 390–417 |
| jit-offset | 471 | 801 | 849 | 755–881 |
| bun-scan | 111 | 856 | 988 | 930–1008 |
| jit-scan | 140 | 1120 | 1321 | 940–1372 |

### git-diff

| Build | 1 | 64 | 4096 | 4096 middle 50% |
|---|---|---|---|---|
| node | 105 | 303 | 286 | 269–331 |
| rust | 490 | 676 | 730 | 706–774 |
| go | 256 | 737 | 854 | 820–892 |
| scriptc | 168 | 264 | 253 | 246–256 |
| bun-aot | 157 | 356 | 379 | 325–397 |
| bun-jit | 153 | 516 | 551 | 423–610 |
| bun-offset | 139 | 320 | 366 | 304–395 |
| jit-offset | 132 | 574 | 644 | 603–676 |
| bun-scan | 108 | 659 | 727 | 719–761 |
| jit-scan | 131 | 866 | 912 | 823–939 |

### nano

| Build | 1 | 64 | 4096 | 4096 middle 50% |
|---|---|---|---|---|
| node | 98 | 275 | 272 | 228–306 |
| rust | 429 | 600 | 633 | 581–646 |
| go | 237 | 574 | 603 | 592–618 |
| scriptc | 148 | 259 | 255 | 218–270 |
| bun-aot | 145 | 325 | 334 | 312–342 |
| bun-jit | 148 | 481 | 510 | 435–526 |
| bun-offset | 131 | 291 | 333 | 327–338 |
| jit-offset | 130 | 411 | 513 | 478–529 |
| bun-scan | 120 | 319 | 363 | 340–366 |
| jit-scan | 124 | 480 | 449 | 352–547 |

## Launch to exit and builds

101 fresh processes per target. One Git replay each, with the OS file cache warm. P99 uses the second slowest sample. Peak RSS is the median of per-process peaks. Artifact sizes exclude shared libraries. Node reads TS source directly. The last two columns show median milliseconds for three fresh builds and seven edited builds.

| Build | p50 ms | p99 ms | CPU ms | RSS MiB | Bytes | Fresh ms | Edit ms |
|---|---|---|---|---|---|---|---|
| rust | 1.04 | 5.11 | 0.93 | 1.06 | 358776 | 220 | 219 |
| go | 1.20 | 6.01 | 1.01 | 1.84 | 1613984 | 3909 | 114 |
| scriptc | 1.13 | 2.89 | 1.04 | 1.00 | 227456 | 259 | 270 |
| bun-jit | 8.65 | 27.92 | 8.16 | 21.62 | 88788432 | 265 | 232 |
| bun-aot | 4.31 | 20.50 | 4.22 | 15.46 | 24156240 | 183 | 187 |
| node | 115.84 | 346.28 | 111.72 | 79.59 | — | — | — |

## Work per Bun process

Median wall time in milliseconds over 15 fresh processes for each cell. Each process reads the colored Git diff once and replays it from memory the indicated number of times, resetting at EOF. The last two columns count the paired rounds where AOT finished first.

| Passes | JIT | AOT | JIT scan | AOT scan | AOT wins | AOT scan wins |
|---|---|---|---|---|---|---|
| 1 | 9.44 | 4.72 | 9.55 | 4.34 | 15 | 15 |
| 4 | 11.57 | 5.35 | 16.07 | 4.38 | 15 | 15 |
| 16 | 18.01 | 8.42 | 17.97 | 5.70 | 15 | 15 |
| 64 | 25.35 | 18.60 | 23.99 | 11.59 | 15 | 15 |
| 256 | 51.86 | 62.26 | 45.73 | 32.92 | 1 | 15 |
| 1024 | 157.34 | 223.46 | 109.92 | 117.36 | 0 | 2 |

## Paired text scan experiment

Separate trials at 4096 bytes. Every pair runs the original and the scan version in the same group. Rate and time per replay use separate medians of nine batches. Ratio is the median of within-pair throughput ratios. Wins count pairs above 1.00 before rounding.

### gcc pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 807 | 1596 | 62.1 | 31.4 | 1.91× | 9 |
| go | 949 | 1316 | 52.8 | 38.1 | 1.37× | 9 |
| scriptc | 265 | 448 | 188.9 | 111.8 | 1.69× | 9 |
| bun-jit | 828 | 1282 | 60.5 | 39.1 | 1.54× | 9 |
| bun-aot | 388 | 957 | 129.2 | 52.3 | 2.36× | 9 |
| node | 324 | 943 | 154.4 | 53.1 | 2.93× | 9 |

### gcc-color pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 658 | 838 | 125.8 | 98.9 | 1.33× | 9 |
| go | 631 | 686 | 131.4 | 120.7 | 1.12× | 8 |
| scriptc | 262 | 333 | 316.5 | 249.2 | 1.29× | 9 |
| bun-jit | 408 | 483 | 203.3 | 171.4 | 1.21× | 8 |
| bun-aot | 357 | 420 | 232.2 | 197.2 | 1.22× | 9 |
| node | 283 | 432 | 292.6 | 192.0 | 1.59× | 9 |

### git-plain pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 807 | 1527 | 81.3 | 43.0 | 1.85× | 9 |
| go | 958 | 1272 | 68.5 | 51.6 | 1.34× | 9 |
| scriptc | 261 | 431 | 251.4 | 152.2 | 1.64× | 9 |
| bun-jit | 792 | 1286 | 82.9 | 51.0 | 1.50× | 9 |
| bun-aot | 385 | 975 | 170.5 | 67.3 | 2.49× | 9 |
| node | 317 | 958 | 207.2 | 68.5 | 3.10× | 9 |

### git-diff pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 688 | 1240 | 111.8 | 62.0 | 1.71× | 9 |
| go | 816 | 1016 | 94.2 | 75.6 | 1.17× | 9 |
| scriptc | 249 | 395 | 308.6 | 194.6 | 1.57× | 9 |
| bun-jit | 587 | 829 | 131.0 | 92.7 | 1.46× | 9 |
| bun-aot | 377 | 747 | 203.7 | 102.9 | 1.97× | 9 |
| node | 325 | 704 | 236.4 | 109.1 | 2.19× | 9 |

### nano pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 585 | 713 | 80.7 | 66.2 | 1.23× | 9 |
| go | 573 | 543 | 82.3 | 86.9 | 1.00× | 6 |
| scriptc | 257 | 287 | 183.3 | 164.2 | 1.10× | 9 |
| bun-jit | 460 | 476 | 102.5 | 99.2 | 1.00× | 5 |
| bun-aot | 323 | 344 | 146.2 | 137.3 | 1.07× | 8 |
| node | 240 | 322 | 196.3 | 146.7 | 1.41× | 7 |

## Git grep on the public blog source

New workload after the previous tests. Each Rust group here also contains the Verus build, with randomized order within groups.

### grep-plain pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 771 | 1502 | 137.8 | 70.8 | 1.93× | 9 |
| go | 954 | 1342 | 111.4 | 79.2 | 1.42× | 9 |
| scriptc | 263 | 446 | 404.7 | 238.3 | 1.64× | 9 |
| bun-jit | 848 | 1220 | 125.3 | 87.1 | 1.50× | 8 |
| bun-aot | 381 | 1042 | 278.9 | 102.0 | 2.65× | 9 |
| node | 322 | 1039 | 330.1 | 102.3 | 3.15× | 9 |

### grep-color pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 647 | 1007 | 226.6 | 145.7 | 1.51× | 9 |
| go | 721 | 793 | 203.3 | 184.8 | 1.10× | 9 |
| scriptc | 256 | 339 | 572.5 | 432.5 | 1.30× | 9 |
| bun-jit | 460 | 539 | 318.7 | 272.2 | 1.17× | 9 |
| bun-aot | 355 | 544 | 412.5 | 269.5 | 1.56× | 9 |
| node | 283 | 504 | 517.7 | 290.8 | 1.81× | 8 |

## Rust with the checked inner scan

Median MB/s across nine more pairs for the first five traces and the search groups for the last two. Verus checks only the [text scanning function](verus/INTEGRATION.md). Neither binary runs the prover during replay.

| Trace | Ordinary loop | Verus scan | Median paired ratio |
|---|---|---|---|
| gcc | 1591 | 1598 | 1.03× |
| gcc-color | 920 | 907 | 0.99× |
| git-plain | 1548 | 1576 | 1.02× |
| git-diff | 1276 | 1290 | 1.01× |
| nano | 769 | 662 | 0.90× |
| grep-plain | 1502 | 1457 | 0.98× |
| grep-color | 1007 | 1017 | 1.00× |
