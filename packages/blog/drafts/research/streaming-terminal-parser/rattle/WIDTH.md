# Can a wider scan help?

[Method and limits](README.md#how-much-speed-was-left)

Each throughput cell gives median decimal MB/s across 12 warmed processes. The two ratios use the median of within-round ratios. Observed feeds replay the saved PTY read lengths without delays. Numeric feed sizes are bytes. The request table gives medians across 32 requests per setting. All programs here used the compiler with proofs off.

## Logical CPU 8

[Replays](runs/cpu8/wide.csv) · [Inputs and checks](runs/cpu8/wide.json) · [Build requests](runs/cpu8/latency.csv)

| Trace | Feed | Scalar | 8 B word | 16 B SIMD | 32 B SIMD | 16 / scalar | 32 / scalar |
|---|---|---|---|---|---|---|---|
| gcc | 4096 | 1,385 | 3,968 | 6,769 | 6,447 | 4.78× | 4.59× |
| gcc-color | 4096 | 737 | 835 | 1,141 | 1,134 | 1.50× | 1.56× |
| gcc | observed | 1,403 | 3,976 | 5,954 | 4,630 | 4.25× | 3.20× |
| git-diff | 1 | 377 | 365 | 404 | 391 | 1.02× | 1.03× |
| git-diff | 64 | 974 | 1,881 | 1,825 | 1,636 | 2.00× | 1.63× |
| git-diff | 4096 | 1,164 | 2,140 | 2,701 | 3,021 | 2.35× | 2.52× |
| git-diff | observed | 1,099 | 2,144 | 2,707 | 2,582 | 2.43× | 2.19× |
| git-plain | 4096 | 1,405 | 4,229 | 7,776 | 8,215 | 5.45× | 5.92× |
| grep-color | 4096 | 814 | 1,319 | 1,477 | 1,582 | 1.74× | 1.91× |
| grep-plain | 4096 | 1,373 | 4,289 | 10,352 | 12,943 | 7.54× | 9.71× |
| nano | 4096 | 639 | 752 | 826 | 841 | 1.25× | 1.35× |
| nano | observed | 710 | 689 | 774 | 737 | 1.10× | 1.05× |

| Request | 1 thread, ms | 2 threads, ms |
|---|---|---|
| unchanged | 0.150 | 0.183 |
| rewrite | 0.182 | 0.179 |
| seed | 3.088 | 3.074 |
| loop | 6.769 | 7.301 |

## Logical CPU 3

[Replays](runs/cpu3/wide.csv) · [Inputs and checks](runs/cpu3/wide.json) · [Build requests](runs/cpu3/latency.csv)

| Trace | Feed | Scalar | 8 B word | 16 B SIMD | 32 B SIMD | 16 / scalar | 32 / scalar |
|---|---|---|---|---|---|---|---|
| gcc | 4096 | 1,410 | 4,096 | 6,980 | 7,451 | 4.94× | 5.40× |
| gcc-color | 4096 | 794 | 979 | 1,152 | 1,198 | 1.46× | 1.55× |
| gcc | observed | 1,507 | 4,016 | 5,979 | 4,583 | 3.96× | 3.19× |
| git-diff | 1 | 398 | 390 | 396 | 382 | 1.01× | 1.00× |
| git-diff | 64 | 973 | 1,815 | 2,108 | 1,658 | 2.05× | 1.75× |
| git-diff | 4096 | 1,080 | 2,176 | 2,752 | 2,873 | 2.50× | 2.61× |
| git-diff | observed | 1,195 | 2,233 | 2,848 | 2,751 | 2.40× | 2.30× |
| git-plain | 4096 | 1,387 | 4,308 | 7,572 | 8,305 | 5.86× | 6.42× |
| grep-color | 4096 | 902 | 1,380 | 1,643 | 1,727 | 1.82× | 1.88× |
| grep-plain | 4096 | 1,398 | 4,438 | 10,487 | 11,752 | 7.47× | 8.68× |
| nano | 4096 | 709 | 789 | 851 | 834 | 1.22× | 1.16× |
| nano | observed | 738 | 714 | 775 | 743 | 1.05× | 0.99× |

| Request | 1 thread, ms | 2 threads, ms |
|---|---|---|
| unchanged | 0.158 | 0.176 |
| rewrite | 0.144 | 0.179 |
| seed | 2.884 | 3.106 |
| loop | 7.215 | 7.552 |

Both runs used the same four binaries and the same input bytes on a single shared VM.
