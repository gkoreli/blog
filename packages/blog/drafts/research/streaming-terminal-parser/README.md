# Streaming terminal parser

Research for an unpublished [engineering article](article.md), December 19, 2026. We tested 15 parser configurations on seven input streams on one Linux x86-64 VM. Two runs of the main suite and two follow-ups with observed read sizes yielded 6,576 timed processes and 100 timed builds.

| Experiment | Data | Timed processes | Timed builds |
|---|---|---:|---:|
| [First run, logical CPU 8](RESULTS.md) | [Samples](results/) | 2,640 | 50 |
| [Repeat, logical CPU 3](repeat/RESULTS.md) | [Samples](repeat/results/) | 2,640 | 50 |
| [Observed read sizes, logical CPU 8](READS.md) | [Samples](results/reads.csv) | 648 | — |
| [Read size repeat, logical CPU 3](repeat/READS.md) | [Samples](repeat/results/reads.csv) | 648 | — |

## Rattle follow-up

I later ran [Rattle and rustc on the same source](rattle/README.md). Changing the loop reversed which compiler won on the colored diff. The [paired replays and builds](rattle/RESULTS.md) have their own protocol and totals. The proof experiments use separate Rattle programs. The main tables above still describe the first study.

## What changed the result

* In paired runs on the colored Git diff, Go led Rust by median throughput for the original loop. Rust led after both implementations learned to skip runs of text. The ordering also changed on [a search of the blog source](RESULTS.md#git-grep-on-the-public-blog-source).
* A 76,890-byte job favored Bun AOT in both [the first run](RESULTS.md#work-per-bun-process) and [the repeat](repeat/RESULTS.md#work-per-bun-process). On the original loop the JIT won every 1,024-pass job. With the offset change and text scan, the 1,024-pass medians changed order between runs. The data give no stable cutoff for that version.
* A [checked Rust scanner](verus/INTEGRATION.md) passed a universal one-split proof. Changing both the scanner and its specification let a wrong answer through. The [fixed expectations](check.py) cover DEL separately.

## Inspect or repeat

From this directory, audit the stored rows and regenerate the reports with Python 3.12. The scripts check the original parser and meter hashes, coverage of the timing matrix, digests and sample counts. Generated variants require the toolchains to rebuild. Run Python with assertions enabled.

```sh
python3 report.py | diff -u RESULTS.md -
python3 report.py --repeat | diff -u repeat/RESULTS.md -
python3 read_report.py | diff -u READS.md -
python3 read_report.py --repeat | diff -u repeat/READS.md -
python3 figure.py | diff -u loop.svg -
```

For a quick parser example use Node 24. The byte sequence ends with an incomplete control sequence. Feed it one byte at a time and then as one chunk. Both commands must print the same kind and end-offset pairs.

```sh
mkdir -p build
printf 'a\033[31mb\033[' > build/example
node parser.ts build/example 1 0 0
node parser.ts build/example 32 0 0
```

The [profile](SPEC.md) defines seven event kinds and the CLI protocol. The [workload notes](CAPTURES.md) explain the pseudo-terminals. The [source trail](SOURCES.md) covers terminal conventions, compiler behavior, Rattle and Blood.

To repeat the original suite, start in this folder in a full clone containing [the pinned blog revision](https://github.com/gkoreli/blog/commit/92740a2baf70e834fc6d0b9aed4c88f2686a1cba). Run the suite in a temporary copy so your results stay separate. The helper prints the directory and leaves it intact.

```sh
bash reproduce.sh
```

Requirements on PATH for this run were Python 3.12.16, GCC 14.2, Git 2.56.1, GNU nano 8.4, patch, Node 24.14.1, Bun 1.5.0, scriptc 0.6.0, Go 1.27.5 and rustc 1.100.1. Use Linux x86-64 with xterm-256color terminfo, PTYs and CPU affinity. Use a standalone compiler or an explicit rustup toolchain when changing HOME for clean builds. [Verus setup](verus/README.md#reproduce) gives the release and wrapper. A full run intentionally invokes a failing proof as a negative control. For a lighter trial, run the capture, build and check commands in [the helper](reproduce.sh). The harness uses the standard Python library. It assumes preinstalled tools and never fetches an SDK.

## Measurement boundaries

[Host record](results/environment.json) · [Controlled pairs](results/matched.json) · [Search workload](results/holdout.json) · [Checked build](results/verified.json)

The VM exposed nine logical CPUs on an AMD EPYC 9V74. Each suite ran serially on one logical CPU, including helper threads. Set `BENCH_CPU` to another allowed CPU. Builds ran without this pin. The host was shared. No frequency or isolation controls. All samples remain in the tables, including slow rounds. The repeat regenerated the inputs and rebuilt the executables. Both runs used the same shuffle seeds. They share a host and do not give independent hardware coverage.

Each main run contains these measurements.

| File | Experiment | Observations |
|---|---|---:|
| [warm.csv](results/warm.csv) | Ten configurations × three traces × three feed sizes × nine rounds | 810 |
| [launch.csv](results/launch.csv) | Six targets × 101 fresh processes, one colored diff each | 606 |
| [matched.csv](results/matched.csv) | Six targets × two loops × five traces × nine rounds | 540 |
| [verified.csv](results/verified.csv) | Ordinary Rust scan and Verus scan × five traces × nine rounds | 90 |
| [holdout.csv](results/holdout.csv) | Thirteen configurations × two real source searches × nine rounds | 234 |
| [lifetime.csv](results/lifetime.csv) | Two Bun modes × two loops × six workloads × 15 fresh processes | 360 |
| [clean.csv](results/clean.csv) and [edits.csv](results/edits.csv) | Five targets × three fresh builds and seven source edits | 50 |

[bench.py](bench.py) shuffles the order with a fixed seed. Each throughput process loads its file once, warms up on at least 8 MiB and times at least 24 MiB in whole-file passes. Each pass starts fresh, feeds the specified chunks and finishes at EOF. The timer includes looping, parser setup, event counting and a rolling digest. Replaying small resident files favors caching. A warm-up budget cannot guarantee that every JIT has finished optimizing. The [one-shot](results/launch.csv) and [lifetime](lifetime.py) tests skip warm-up and include the full process. The filesystem cache remains warm.

`parse_ns` covers just the timed replay loop. Decimal MB/s equals bytes per file × measured passes × 1,000 / parse_ns. [meter.c](meter.c) starts the `process_ns` clock before fork and stops after wait. `cpu_us` and `peak_kib` use wait4 for the whole child, including startup, file input, warm-up and output. Peak RSS includes shared pages. The small parent avoids inheriting the Python driver's high-water mark. Interpret sub-megabyte differences cautiously. The reported p99 is launch-to-exit, not a per-chunk latency percentile.

[matched.py](matched.py) alternates execution order within each pair. [holdout.py](holdout.py) randomizes the order within each target, including a third Rust build. The report divides throughputs within each round and takes the median of those ratios. This can differ from dividing the two displayed medians.

The [read-boundary trial](READS.md) adds six targets × two parser loops × three traces × two schedules × nine rounds on each CPU. It keeps one set of observed lengths and feeds a second fixed 4 KiB schedule through the same driver. The helper performs that trial after the main suite. It requires the reference traces. Check the [capture hashes](CAPTURES.md#reference-sha-256-digests) if your tool versions differ.

During the repeat, an edit to the running shell helper interrupted report generation after all main timing rows had been written. The report and later read-boundary trial ran separately from the same working directory. Both sets of rows passed the report checks.

## What ran

[TypeScript](parser.ts) runs unchanged on Node, Bun JIT, Bun AOT and scriptc. Bun packages both modes with `--trim` and uses `--no-aot` for JIT. Node starts from TypeScript source, so its launch time includes type stripping. scriptc uses its speed profile, LLVM object output and the host GCC linker driver with the libraries scriptc requests. [Rust](parser.rs) uses `-O -Cstrip=symbols`. [Go](parser.go) uses `-trimpath` and strips symbols and debug information. Compare shipped sizes with those flags in mind.

All ports consume the same events. The Rust compiler can specialize away trace printing, while the others have conditional output. [offset.py](offset.py) derives the TypeScript scan from an intermediate build that moves the offset update outside the inner loop. Its offset-only control appears in the first three tables. The [Go](scan-go.patch) and [Rust](scan-rust.patch) patches switch to indexed loops and skip the rest of each text run. Generated source hashes live in the host records. The language ports share a contract, with different loop implementations.

[Fresh builds](clean.py) use separate project and cache directories with installed SDKs. An empty Go cache includes compiling standard packages. rustc uses its installed standard library. [Edited builds](build.py) change the digest seed seven times with dependencies warm and verify the resulting program on an empty file. These include linking and packaging. The Go build cache can reuse dependencies. No Rust incremental flag or compiler daemon. These figures describe these commands, not guaranteed IDE latencies.

## Correctness and limits

The independent [oracle](check.py) scans whole inputs with regular expressions. Hand-labelled events check its interpretation. Each configuration passed 79 full event dumps including all 36 cuts of a 35-byte case, fixed chunks, seeded malformed input and a long string. Each also passed 20 digest tests. [First ten](results/checks.json) · [Four more](results/extra-checks.json) · [Rust with Verus](results/verus-checks.json). The additional color and search streams also passed exact comparisons at one byte and 4 KiB before timing. A digest alone could miss collisions.

These measurements cover token framing and a small consumer. They exclude rendering, real read cadence, decoding, network delay and application logic. The data cannot establish language-wide speed rankings, a proof of the full parser, cycles per byte, idle RAM or the cost of getting an AI agent to complete a change. No controlled agent task or production telemetry ran here.

## Research status

The experiment and first draft are ready for review. No article release or distribution. A second host and a replay that preserves actual arrival times would help judge how far the crossover travels. Keep the grammar fixed for that comparison. The [earlier Bun AOT work](../bun-aot/04-review-and-acceptance.md) covers a different application and hardware.
