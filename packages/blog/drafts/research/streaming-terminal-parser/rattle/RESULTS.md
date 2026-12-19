# Rattle and rustc on the same source

## Logical CPU 8

[Raw replays](runs/cpu8/warm.csv) · [Constant edits](runs/cpu8/edits.csv) · [Loop edits](runs/cpu8/loops.csv) · [Checks and hashes](runs/cpu8/checks.json)

Median decimal MB/s across nine warmed runs. Scan ratio divides Rattle by rustc within each adjacent pair of revised loops and takes the median. Wins count those pairs where Rattle spent less time parsing.

| Trace | Feed bytes | rustc | Rattle | rustc scan | Rattle scan | Scan ratio | Wins / 9 |
|---|---|---|---|---|---|---|---|
| git-diff | 4096 | 750 | 674 | 1,257 | 1,529 | 1.26× | 9 |
| git-diff | 64 | 719 | 640 | 1,231 | 1,505 | 1.24× | 9 |
| git-diff | 1 | 484 | 467 | 459 | 536 | 1.16× | 9 |
| git-plain | 4096 | 811 | 659 | 1,550 | 1,928 | 1.25× | 9 |
| grep-color | 4096 | 688 | 621 | 983 | 1,199 | 1.19× | 7 |
| grep-plain | 4096 | 820 | 649 | 1,497 | 1,880 | 1.23× | 9 |
| gcc | 4096 | 825 | 659 | 1,504 | 1,897 | 1.21× | 9 |
| gcc-color | 4096 | 615 | 665 | 930 | 1,092 | 1.22× | 9 |
| nano | 4096 | 619 | 719 | 749 | 937 | 1.24× | 9 |

Build times in milliseconds. Each mode has an initial build and 21 real changes. The resident compiler starts once. Every other build starts a new compiler process. Sizes are medians in bytes. Each tool used its default symbol settings here.

### Digest seed only

| Mode | Initial ms | Edit p50 | Edit p95 | Under 100 ms / 21 | Bytes |
|---|---|---|---|---|---|
| rattle-resident | 403.39 | 3.10 | 5.66 | 21 | 16,628,536 |
| rattle-dev | 18.28 | 18.23 | 21.74 | 21 | 231,336 |
| rust-cached | 171.19 | 112.05 | 134.99 | 0 | 4,511,704 |
| rust-debug | 134.38 | 129.43 | 213.68 | 0 | 4,509,784 |
| rattle-O3 | 450.41 | 455.56 | 791.90 | 0 | 224,760 |
| rust-O3 | 260.64 | 253.98 | 379.51 | 0 | 4,474,952 |

### Alternate the loop and change the digest seed

| Mode | Initial ms | Edit p50 | Edit p95 | Under 100 ms / 21 | Bytes |
|---|---|---|---|---|---|
| rattle-resident | 479.17 | 7.75 | 12.67 | 21 | 16,628,536 |
| rattle-dev | 20.25 | 19.28 | 319.03 | 18 | 231,336 |
| rust-cached | 175.08 | 132.31 | 168.68 | 0 | 4,514,904 |
| rust-debug | 125.49 | 132.85 | 700.74 | 0 | 4,512,992 |
| rattle-O3 | 464.23 | 456.23 | 1158.20 | 0 | 224,760 |
| rust-O3 | 570.13 | 266.58 | 975.18 | 0 | 4,474,952 |

## Logical CPU 3

[Raw replays](runs/cpu3/warm.csv) · [Constant edits](runs/cpu3/edits.csv) · [Loop edits](runs/cpu3/loops.csv) · [Checks and hashes](runs/cpu3/checks.json)

Median decimal MB/s across nine warmed runs. Scan ratio divides Rattle by rustc within each adjacent pair of revised loops and takes the median. Wins count those pairs where Rattle spent less time parsing.

| Trace | Feed bytes | rustc | Rattle | rustc scan | Rattle scan | Scan ratio | Wins / 9 |
|---|---|---|---|---|---|---|---|
| git-diff | 4096 | 743 | 670 | 1,281 | 1,528 | 1.23× | 9 |
| git-diff | 64 | 721 | 632 | 1,203 | 1,493 | 1.26× | 9 |
| git-diff | 1 | 515 | 472 | 430 | 523 | 1.14× | 8 |
| git-plain | 4096 | 833 | 667 | 1,568 | 1,889 | 1.21× | 9 |
| grep-color | 4096 | 683 | 643 | 1,010 | 1,220 | 1.18× | 8 |
| grep-plain | 4096 | 821 | 639 | 1,544 | 1,879 | 1.20× | 8 |
| gcc | 4096 | 835 | 638 | 1,604 | 1,896 | 1.17× | 9 |
| gcc-color | 4096 | 683 | 687 | 934 | 1,128 | 1.19× | 9 |
| nano | 4096 | 598 | 712 | 752 | 954 | 1.24× | 9 |

Build times in milliseconds. Each mode has an initial build and 21 real changes. The resident compiler starts once. Every other build starts a new compiler process. Sizes are medians in bytes. Each tool used its default symbol settings here.

### Digest seed only

| Mode | Initial ms | Edit p50 | Edit p95 | Under 100 ms / 21 | Bytes |
|---|---|---|---|---|---|
| rattle-resident | 362.64 | 2.81 | 3.15 | 21 | 16,628,536 |
| rattle-dev | 19.15 | 18.72 | 21.41 | 21 | 231,336 |
| rust-cached | 211.01 | 108.62 | 141.90 | 0 | 4,511,704 |
| rust-debug | 148.74 | 126.32 | 146.05 | 0 | 4,509,784 |
| rattle-O3 | 688.60 | 453.21 | 534.36 | 0 | 224,760 |
| rust-O3 | 292.69 | 258.21 | 317.77 | 0 | 4,474,952 |

### Alternate the loop and change the digest seed

| Mode | Initial ms | Edit p50 | Edit p95 | Under 100 ms / 21 | Bytes |
|---|---|---|---|---|---|
| rattle-resident | 137.82 | 7.22 | 13.54 | 21 | 16,628,536 |
| rattle-dev | 17.68 | 19.38 | 23.65 | 21 | 231,336 |
| rust-cached | 162.90 | 133.96 | 317.72 | 0 | 4,514,904 |
| rust-debug | 125.98 | 130.13 | 336.96 | 0 | 4,512,992 |
| rattle-O3 | 424.72 | 453.45 | 613.96 | 0 | 224,760 |
| rust-O3 | 250.11 | 258.31 | 466.43 | 0 | 4,474,952 |

## Compiler checks

Rattle spent less time parsing in 34/162 original pairs and 157/162 revised pairs across the two runs. These are repeated measures of nine scenarios on one VM.

Each executable matched 303,618 events over 87 full comparisons on each CPU. These include repeated inputs across different chunk sizes. Each executable also passed 20 digest tests. All timed replays checked the event count, digest and digest sum.

Rattle built these programs with its Rust dialect and proofs disabled. See the [experiment notes](README.md) for the separate Rattle proofs and the build flags.
