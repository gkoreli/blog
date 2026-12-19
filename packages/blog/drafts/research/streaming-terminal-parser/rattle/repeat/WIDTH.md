# Can a wider scan help?

[Method and limits](../README.md#how-much-speed-was-left)

Each throughput cell gives median decimal MB/s across 12 warmed processes. The two ratios use the median of within-round ratios. Observed feeds replay the saved PTY read lengths without delays. Numeric feed sizes are bytes. The request table gives medians across 32 requests per setting. All programs here used the compiler with proofs off.

## Logical CPU 8

[Replays](runs/cpu8/wide.csv) · [Inputs and checks](runs/cpu8/wide.json) · [Build requests](runs/cpu8/latency.csv)

| Trace | Feed | Scalar | 8 B word | 16 B SIMD | 32 B SIMD | 16 / scalar | 32 / scalar |
|---|---|---|---|---|---|---|---|
| gcc | 4096 | 1,444 | 4,432 | 6,969 | 7,613 | 4.75× | 5.17× |
| gcc-color | 4096 | 874 | 1,109 | 1,313 | 1,346 | 1.48× | 1.54× |
| gcc | observed | 1,505 | 4,180 | 6,067 | 4,658 | 4.06× | 3.10× |
| git-diff | 1 | 412 | 416 | 412 | 433 | 1.00× | 1.04× |
| git-diff | 64 | 1,063 | 1,844 | 2,106 | 1,759 | 1.99× | 1.66× |
| git-diff | 4096 | 1,214 | 2,234 | 2,926 | 3,192 | 2.45× | 2.59× |
| git-diff | observed | 1,287 | 2,284 | 2,936 | 2,886 | 2.24× | 2.21× |
| git-plain | 4096 | 1,415 | 4,555 | 7,997 | 8,717 | 5.65× | 6.06× |
| grep-color | 4096 | 925 | 1,399 | 1,658 | 1,836 | 1.74× | 1.95× |
| grep-plain | 4096 | 1,393 | 4,430 | 10,892 | 12,305 | 7.80× | 8.80× |
| nano | 4096 | 730 | 806 | 904 | 929 | 1.25× | 1.28× |
| nano | observed | 801 | 743 | 804 | 772 | 1.02× | 0.95× |

| Request | 1 thread, ms | 2 threads, ms |
|---|---|---|
| unchanged | 0.103 | 0.117 |
| rewrite | 0.111 | 0.133 |
| seed | 2.431 | 2.457 |
| loop | 5.876 | 6.200 |

## Logical CPU 3

[Replays](runs/cpu3/wide.csv) · [Inputs and checks](runs/cpu3/wide.json) · [Build requests](runs/cpu3/latency.csv)

| Trace | Feed | Scalar | 8 B word | 16 B SIMD | 32 B SIMD | 16 / scalar | 32 / scalar |
|---|---|---|---|---|---|---|---|
| gcc | 4096 | 1,293 | 4,134 | 6,565 | 7,056 | 4.99× | 5.01× |
| gcc-color | 4096 | 840 | 1,062 | 1,285 | 1,357 | 1.52× | 1.58× |
| gcc | observed | 1,409 | 3,784 | 5,508 | 4,583 | 3.87× | 3.20× |
| git-diff | 1 | 413 | 418 | 401 | 422 | 0.98× | 0.98× |
| git-diff | 64 | 1,073 | 1,977 | 2,171 | 1,745 | 2.03× | 1.72× |
| git-diff | 4096 | 1,173 | 2,206 | 2,846 | 2,774 | 2.45× | 2.50× |
| git-diff | observed | 1,216 | 2,225 | 2,926 | 2,700 | 2.37× | 2.27× |
| git-plain | 4096 | 1,432 | 4,407 | 7,821 | 8,626 | 5.36× | 6.03× |
| grep-color | 4096 | 867 | 1,435 | 1,599 | 1,736 | 1.81× | 1.97× |
| grep-plain | 4096 | 1,369 | 4,503 | 10,225 | 12,518 | 7.71× | 9.10× |
| nano | 4096 | 717 | 827 | 839 | 865 | 1.20× | 1.19× |
| nano | observed | 792 | 704 | 759 | 753 | 1.07× | 1.00× |

| Request | 1 thread, ms | 2 threads, ms |
|---|---|---|
| unchanged | 0.116 | 0.134 |
| rewrite | 0.132 | 0.133 |
| seed | 2.478 | 2.506 |
| loop | 6.098 | 6.550 |

Both runs used the same four binaries and the same input bytes on a single shared VM.
