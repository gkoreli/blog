# Measurements

Logical CPU 3 on the shared x86_64 VM.

Fifteen configurations passed the same test suite, covering 3,408,570 event comparisons with repeated inputs and chunkings. Each full event comparison checks kind and end offset. Every timed run also checked its digest. See the [method](../README.md) and [raw tables](results/).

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
| node | 118 | 326 | 317 | 307–321 |
| rust | 553 | 810 | 820 | 805–860 |
| go | 274 | 921 | 1009 | 978–1045 |
| scriptc | 177 | 268 | 267 | 247–270 |
| bun-aot | 154 | 372 | 404 | 382–409 |
| bun-jit | 436 | 667 | 855 | 830–867 |
| bun-offset | 142 | 380 | 402 | 371–416 |
| jit-offset | 463 | 704 | 854 | 829–885 |
| bun-scan | 112 | 866 | 972 | 911–1007 |
| jit-scan | 147 | 1023 | 1297 | 1257–1331 |

### git-diff

| Build | 1 | 64 | 4096 | 4096 middle 50% |
|---|---|---|---|---|
| node | 114 | 302 | 322 | 315–334 |
| rust | 522 | 703 | 760 | 730–775 |
| go | 264 | 816 | 869 | 846–889 |
| scriptc | 169 | 255 | 258 | 252–265 |
| bun-aot | 154 | 358 | 378 | 342–392 |
| bun-jit | 154 | 549 | 611 | 576–623 |
| bun-offset | 139 | 355 | 383 | 377–387 |
| jit-offset | 138 | 628 | 624 | 612–654 |
| bun-scan | 115 | 672 | 751 | 711–763 |
| jit-scan | 135 | 872 | 930 | 900–938 |

### nano

| Build | 1 | 64 | 4096 | 4096 middle 50% |
|---|---|---|---|---|
| node | 101 | 285 | 290 | 275–296 |
| rust | 429 | 614 | 601 | 582–624 |
| go | 231 | 588 | 596 | 539–600 |
| scriptc | 151 | 262 | 258 | 256–275 |
| bun-aot | 142 | 327 | 331 | 314–332 |
| bun-jit | 149 | 490 | 500 | 490–529 |
| bun-offset | 136 | 329 | 326 | 309–337 |
| jit-offset | 127 | 489 | 485 | 473–514 |
| bun-scan | 112 | 348 | 350 | 332–361 |
| jit-scan | 132 | 499 | 524 | 522–527 |

## Launch to exit and builds

101 fresh processes per target. One Git replay each, with the OS file cache warm. P99 uses the second slowest sample. Peak RSS is the median of per-process peaks. Artifact sizes exclude shared libraries. Node reads TS source directly. The last two columns show median milliseconds for three fresh builds and seven edited builds.

| Build | p50 ms | p99 ms | CPU ms | RSS MiB | Bytes | Fresh ms | Edit ms |
|---|---|---|---|---|---|---|---|
| rust | 1.04 | 2.60 | 0.95 | 1.00 | 358776 | 226 | 224 |
| go | 1.24 | 4.38 | 1.05 | 1.84 | 1613984 | 3597 | 95 |
| scriptc | 1.21 | 1.98 | 1.11 | 0.88 | 227456 | 306 | 247 |
| bun-jit | 10.56 | 25.38 | 9.77 | 18.51 | 88788432 | 491 | 239 |
| bun-aot | 4.39 | 8.53 | 4.25 | 15.33 | 24156240 | 184 | 175 |
| node | 118.73 | 177.22 | 115.10 | 79.67 | — | — | — |

## Work per Bun process

Median wall time in milliseconds over 15 fresh processes for each cell. Each process reads the colored Git diff once and replays it from memory the indicated number of times, resetting at EOF. The last two columns count the paired rounds where AOT finished first.

| Passes | JIT | AOT | JIT scan | AOT scan | AOT wins | AOT scan wins |
|---|---|---|---|---|---|---|
| 1 | 10.73 | 4.66 | 9.08 | 4.26 | 15 | 15 |
| 4 | 11.96 | 5.52 | 13.69 | 5.03 | 15 | 15 |
| 16 | 19.88 | 7.73 | 17.48 | 6.05 | 15 | 14 |
| 64 | 27.53 | 17.75 | 24.69 | 11.57 | 15 | 15 |
| 256 | 54.67 | 58.76 | 45.94 | 32.37 | 3 | 14 |
| 1024 | 157.91 | 216.14 | 122.20 | 113.66 | 0 | 6 |

## Paired text scan experiment

Separate trials at 4096 bytes. Every pair runs the original and the scan version in the same group. Rate and time per replay use separate medians of nine batches. Ratio is the median of within-pair throughput ratios. Wins count pairs above 1.00 before rounding.

### gcc pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 829 | 1571 | 60.4 | 31.9 | 1.90× | 9 |
| go | 986 | 1364 | 50.8 | 36.7 | 1.34× | 9 |
| scriptc | 252 | 434 | 198.9 | 115.4 | 1.61× | 9 |
| bun-jit | 851 | 1225 | 58.9 | 40.9 | 1.48× | 7 |
| bun-aot | 384 | 944 | 130.5 | 53.1 | 2.38× | 9 |
| node | 330 | 965 | 151.7 | 51.9 | 2.93× | 9 |

### gcc-color pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 680 | 896 | 121.9 | 92.5 | 1.33× | 9 |
| go | 686 | 698 | 120.7 | 118.7 | 1.02× | 7 |
| scriptc | 261 | 336 | 317.8 | 246.3 | 1.28× | 8 |
| bun-jit | 408 | 503 | 202.9 | 164.6 | 1.23× | 8 |
| bun-aot | 348 | 443 | 238.3 | 187.2 | 1.28× | 9 |
| node | 294 | 437 | 281.9 | 189.4 | 1.47× | 8 |

### git-plain pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 792 | 1506 | 82.9 | 43.6 | 1.97× | 9 |
| go | 1000 | 1318 | 65.6 | 49.8 | 1.35× | 8 |
| scriptc | 267 | 445 | 245.9 | 147.3 | 1.68× | 9 |
| bun-jit | 831 | 1315 | 78.9 | 49.9 | 1.58× | 9 |
| bun-aot | 400 | 1014 | 163.9 | 64.7 | 2.53× | 9 |
| node | 309 | 981 | 212.3 | 66.9 | 3.10× | 9 |

### git-diff pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 751 | 1235 | 102.3 | 62.3 | 1.64× | 9 |
| go | 883 | 1042 | 87.1 | 73.8 | 1.22× | 9 |
| scriptc | 259 | 406 | 296.4 | 189.4 | 1.53× | 9 |
| bun-jit | 587 | 769 | 130.9 | 100.0 | 1.49× | 9 |
| bun-aot | 380 | 730 | 202.6 | 105.3 | 1.93× | 9 |
| node | 312 | 719 | 246.6 | 106.9 | 2.30× | 9 |

### nano pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 557 | 723 | 84.7 | 65.3 | 1.25× | 8 |
| go | 573 | 578 | 82.4 | 81.7 | 0.99× | 3 |
| scriptc | 261 | 279 | 181.0 | 169.3 | 1.07× | 7 |
| bun-jit | 464 | 488 | 101.6 | 96.6 | 1.03× | 7 |
| bun-aot | 326 | 348 | 144.8 | 135.6 | 1.08× | 7 |
| node | 280 | 333 | 168.4 | 141.9 | 1.18× | 8 |

## Git grep on the public blog source

New workload after the previous tests. Each Rust group here also contains the Verus build, with randomized order within groups.

### grep-plain pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 798 | 1519 | 133.2 | 69.9 | 1.90× | 9 |
| go | 1007 | 1371 | 105.6 | 77.5 | 1.36× | 9 |
| scriptc | 265 | 444 | 400.8 | 239.1 | 1.65× | 9 |
| bun-jit | 865 | 1294 | 122.9 | 82.1 | 1.53× | 9 |
| bun-aot | 404 | 1070 | 263.0 | 99.3 | 2.65× | 9 |
| node | 333 | 1043 | 319.3 | 101.9 | 3.06× | 9 |

### grep-color pairs

| Target | Base MB/s | Scan MB/s | Base µs | Scan µs | Ratio | Wins / 9 |
|---|---|---|---|---|---|---|
| rust | 680 | 984 | 215.8 | 149.0 | 1.47× | 9 |
| go | 759 | 801 | 193.3 | 183.1 | 1.11× | 9 |
| scriptc | 260 | 337 | 564.5 | 434.5 | 1.30× | 8 |
| bun-jit | 451 | 527 | 325.3 | 278.1 | 1.16× | 9 |
| bun-aot | 363 | 544 | 404.4 | 269.7 | 1.50× | 9 |
| node | 297 | 525 | 494.5 | 279.3 | 1.74× | 8 |

## Rust with the checked inner scan

Median MB/s across nine more pairs for the first five traces and the search groups for the last two. Verus checks only the [text scanning function](../verus/INTEGRATION.md). Neither binary runs the prover during replay.

| Trace | Ordinary loop | Verus scan | Median paired ratio |
|---|---|---|---|
| gcc | 1570 | 1965 | 1.26× |
| gcc-color | 823 | 939 | 1.07× |
| git-plain | 1597 | 1873 | 1.20× |
| git-diff | 1255 | 1475 | 1.16× |
| nano | 770 | 667 | 0.89× |
| grep-plain | 1519 | 1782 | 1.18× |
| grep-color | 984 | 1022 | 1.02× |
