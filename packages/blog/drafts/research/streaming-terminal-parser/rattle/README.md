# Can Rattle prove where a terminal should stop reading text?

December 19, 2026 · [Article draft](../article.md) · [Timing tables](RESULTS.md) · [Raw evidence](runs/)

A terminal reads the bytes `41 7f 42`. It should treat the A as text and stop at DEL, one byte in. I got Rattle to accept a proof for a program that returned **3**. It took three edits to get there. I wanted to see which edits a code reviewer could safely leave to an agent.

Rattle is a Rust-like language from Anthropic. AnTT is the language it uses for specifications and proofs. A contract states what an implementation owes the caller. The compiler turns that contract into claims about its intermediate code. For a complete build without foreign code, the final step checks a link between those claims and the executable under a model of x86-64 Linux. [The project](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56) is an unmaintained research preview.

## The bug and the rule

I wrote a [scanner](prefix/src/main.rt) in Rattle. The [specification](prefix/specs/Lib.antt) counts bytes recursively until it reaches an ASCII control. The implementation counts in a loop. The [invariants](prefix/proofs/Invariants.antt) relate the count so far and the unread suffix to the original slice. The goal covers arbitrary byte slices.

For the first five cases, a caller supplies A, DEL, B. For the last two, it hands the scanner A and then DEL, B. The exit status encodes an offset. A return of 1 is the expected answer.

| Change | Theorem step | Unchecked offset | Checked offset |
|---|---|---:|---:|
| Explicit comparisons | Accepted | 1 | 1 |
| Use `is_ascii_control()` | Accepted | 1 | 1 |
| Omit DEL in the loop | Rejected the loop invariant | 3 | — |
| Omit DEL in the spec too | Rejected the caller's expected answer | 3 | — |
| Change the caller's expectation to 3 as well | Accepted | 3 | 3 |
| Resume at the end of the first chunk | Accepted | 1 | 1 |
| Forget the first chunk's length | Rejected the combined offset | 0 | — |

[Seven edits and checks](mutations.py) · [Recorded outcomes](runs/mutations.csv)

The [two-chunk version](split/src/main.rt) makes a stronger promise. For any two slices, the offset must equal the first control position in their concatenation, or the combined length if there is none. The [proof](split/proofs/Lib.antt) uses induction. If the first slice contains a control, appending more bytes cannot move that boundary. Otherwise add the length of the first slice to the boundary in the second. The implementation never allocates a joined buffer.

All four accepted cases also passed Rattle's final `verdict` step at `-O3 --no-fallback`. I ran the resulting x86-64 binaries. Each returned the same offset as its unchecked counterpart, including **3** for the changed rule. The application theorems cover arbitrary slices. Each executable has a fixed input in `main`. The verdict connects that program to its own contract. It makes no claim about the separate parser I timed.

The [first application pass](runs/initial.csv) and [repeat with binary hashes](runs/mutations.csv) used fresh program directories and shared the locally checked library inputs. The theorem column in nanoseconds includes the bodies step and Python driver startup. Verdict timing also includes its driver. Neither includes running the program.

I first tried to prove the whole core library. The process reported memory pressure and died from SIGKILL after 275 seconds. I asked Rattle to check a [smaller set of library functions](selected.py) and their dependencies on one thread. That took 315 seconds. The first scanner used an iterator. Its own theorem passed, but the final check refused to link because the library proof lacked several iterator definitions. I changed the scanner to consume one byte at a time with `split_at(1)` and proved termination by showing that the remaining slice shrinks. The final check then passed.

I'd review changes to the DEL example and its expected answer separately from the optimization. If a patch changes what qualifies as text, the change in behavior should be explicit. A reviewer can check those three bytes by hand.

## Did the compiler keep the loop?

The [byte classifier](allbytes/src/main.rt) needs no standard library. Its contract says a byte is a control exactly when it falls below 32 or equals 127. A second function checks the complementary rule from the parser over all 256 values. [AnTT](allbytes/proofs/Lib.antt) discharges the claims about the return values, the addition and termination. I asked the compiler to keep the classifier as a separate call. The [x86-64 disassembly](runs/byte-loop.txt) shows that call inside a loop and the two comparisons with 0x20 and 0x7f.

I ran the theorem and verdict steps in three fresh program directories, rebuilt the underlying logic from scratch and did it three more times. All six executables matched byte for byte and exited 0. Dropping DEL from the classifier broke its proof. Compiled without checks, the broken program exited 1.

[Driver](bytecheck.py) · [First three](runs/byte-check.json) · [Fresh logic rebuild](runs/byte-repeat.json)

The first three builds took about 1.8–1.9 seconds apiece for the application steps combined, after the logic was ready. This is a small check on a shared VM. Other proof work ran concurrently. Those seconds and the millisecond edit times below answer different questions.

## Can a control string survive a split?

Inside an OSC string, the two bytes ESC and backslash can end the string. Suppose one read ends with ESC and the next starts with the backslash. Forgetting the first byte leaves the parser waiting for more input.

I wrote a [two-byte state machine](osc/src/main.rt). The [contract](osc/specs/Lib.antt) describes the outcome for any two bytes starting inside OSC with no pending escape. It covers BEL, cancellation and a terminator split between the calls. It stops on the first completed or cancelled sequence. This says nothing about how a parser enters OSC or emits events afterward.

The [checked executable](runs/osc.json) returned 2, the code for a finished string, on that split. I [cleared the state between calls](osc_check.py). The unchecked program returned 0, meaning it wanted more bytes. Rattle rejected the proof for `pair` before the final build.

## How did the prover find the bug?

I changed the only call in `main` to `pair(65, 66)`, the letters A and B. I removed the assertion about its answer. The prover still singled out **27 followed by 92**, ESC followed by a backslash. It expected state 2 and the code produced 0. Running the program on A and B would never reveal this.

I had supplied the rule. Rattle supplied a failing input. To separate those contributions, I [varied which contracts I gave it](implicit.py) and reran the theorem and verdict steps. In all six cases I left the return value of `main` unspecified.

| State between calls | Behavior specified | Only call in main | Outcome |
|---|---|---|---|
| Forgotten | None | ESC and backslash | Accepted, exited 0 |
| Forgotten | One byte | ESC and backslash | Accepted, exited 0 |
| Forgotten | One byte and the pair | ESC and backslash | Rejected, found 27 and 92 |
| Preserved | One byte and the pair | ESC and backslash | Accepted, exited 2 |
| Forgotten | One byte and the pair | A and B | Rejected, found 27 and 92 |
| Preserved | One byte and the pair | A and B | Accepted, exited 0 |

[Recorded results](runs/implicit.json). Each counterexample lists the first byte, second byte, required state and actual state. The driver checks those values after reading the diagnostic.

A caller can supply either `true` or `false` for the previous ESC flag. The function that consumes a single byte can do its job perfectly even when the caller passes the wrong flag. So I gave the function that consumes **two** bytes its own obligation.

```rust
pub fn pair(a: u8, b: u8) -> u8
    ensures { result ≡ specs.pair a b }
```

The [rule](osc/specs/Lib.antt) asks directly whether the first byte was ESC. The [implementation](osc/src/main.rt) reconstructs that information from the state returned by the first call. Passing `false` unconditionally makes those descriptions disagree. The [proof](osc/proofs/Lib.antt) asks `grind_qf` to prove they agree for every pair of bytes. This tactic searches for proofs using equality and arithmetic. Here it produced a concrete counterexample. In general a failed proof can also mean the tactic needs help.

[Anthropic's guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md) explains the proof steps. If you've used [TLA+](https://lamport.azurewebsites.net/tla/tla.html), the familiar part is spelling out what must hold across state transitions. TLA+ lets you write and check a model of a system. Rattle attaches a contract to a function and checks the compiler's intermediate representation of its body.

## One parser, two compilers

Rattle's Rust dialect accepted [the original Rust file](../parser.rs) and the [same patch](../scan-rust.patch) that I had used for rustc. I passed both .rs files straight to the compiler. The patch replaces the iterator with an index and scans through a run of ordinary text before returning to the state machine. It changes two things at once. The experiment cannot tell us which compiler optimization explains the difference.

The [colored Git diff](../CAPTURES.md) in 4 KiB chunks is the clearest result. The original loop favored rustc in all 18 pairs. The revised loop favored Rattle in all 18. Across nine scenarios Rattle went from **34 of 162** pairs to **157 of 162**. The scenarios repeatedly sample seven streams on one VM. These counts say little about other applications.

| Colored diff, median MB/s | rustc original | Rattle original | rustc scan | Rattle scan | Median paired scan ratio |
|---|---:|---:|---:|---:|---:|
| CPU 8 | 750 | 674 | 1,257 | 1,529 | 1.26× |
| CPU 3 | 743 | 670 | 1,281 | 1,528 | 1.23× |

The [driver](compare.py) checks every executable against an independent [whole-file parser](../check.py). Each passed 303,618 event comparisons across 87 inputs and chunkings per CPU. Repetitions count toward that total. Each also passed 20 digest checks. In the timed trials I checked the event count, final digest and sum of digests.

* One shared AMD EPYC 9V74 Linux VM. I reused the same four binaries and input files on logical CPUs 8 and 3 in separate runs. The binaries for rustc match the [earlier experiment](../results/matched.json). The input hashes also match [the follow-up search](../results/holdout.json).
* I ran nine rounds per scenario. Each round shuffled the pairs and alternated which compiler went first within a pair. Each process warmed up on at least 8 MiB, then timed at least 24 MiB in memory. Throughput divides decimal bytes by time in the parser and digest loop. It excludes program launch, file reads and drawing a terminal. The [tables](RESULTS.md) give medians of rates and separate medians of paired ratios.
* Rattle used `build --unproved -O3 --no-fallback` with two threads. rustc 1.100.1 used `-O --edition=2024 -Cstrip=symbols`. The compilers have different runtimes, defaults and checks. All 648 parser runs used ordinary executables without proof coverage. The Rattle proof examples above are separate programs.

## How long from an edit to a binary?

Changing one digest constant took a median **3.10 ms** on CPU 8 and **2.81 ms** on CPU 3 with Rattle already running. I then alternated between the original loop and the text scan on every edit, still changing the constant so I could detect stale binaries. Median time rose to **7.75 ms** and **7.22 ms**. All 84 resident edits finished within 100 ms. Starting that process and building the first binary took 138–479 ms.

| Loop replacement, median ms | CPU 8 | CPU 3 |
|---|---:|---:|
| Rattle, resident development compiler | 7.75 | 7.22 |
| Rattle, fresh development process | 19.28 | 19.38 |
| rustc, fresh process with incremental cache | 132.31 | 133.96 |
| rustc, fresh default build | 132.85 | 130.13 |
| Rattle, fresh optimized build | 456.23 | 453.45 |
| rustc, fresh optimized build | 266.58 | 258.31 |

For fresh development processes I measured about 6.7–6.9× by the ratio of medians on the loop changes. The optimized builds went the other way. The medians hide stalls. Three of the 21 fresh Rattle development builds on CPU 8 took over 100 ms. I kept every sample.

[Build driver](edits.py) · [Compiler arguments](prepare.py) · [Full distributions](runs/)

For each of the two edit patterns I ran six modes on both CPUs. Each mode got a first build and 21 changes. That gives 24 first builds and 504 timed edits. I shuffled mode order on each change and pinned compiler helpers to the same logical CPU. The timer starts after writing the source and stops when the compiler exits or the resident process replies. I ran each new binary outside the timer to check that the digest changed. Loop edits also had to match the expected digest on the colored diff.

The resident compiler stays alive and updates an existing executable. Its first build is much slower and it reserves a larger file. The rustc incremental mode reuses a disk cache in a fresh process. These are different workflows. I used prebuilt standard libraries throughout and compiled one small file, with no Cargo or Bazel startup. All edits here have proofs off. The optimization level and runtime checks differ by mode. The 100 ms and 10× figures in the project README are goals.

## How much speed was left?

The earlier scan advanced one byte at a time. I [changed the scanner](widen.py) to check 8 bytes in an integer or 16 or 32 bytes with SIMD. A mask marks the control bytes. The loop stops at the first marked byte, skips a clean block, and leaves the short tail to the old loop. The dispatcher and event digest stay the same.

[Throughput and request timings](WIDTH.md) · [Replay driver](replay_wide.py) · [Audit](width_report.py)

| Observed PTY reads | 16-byte speedup, CPU 8 | CPU 3 | 32-byte speedup, CPU 8 | CPU 3 |
|---|---:|---:|---:|---:|
| Git diff | 2.43× | 2.40× | 2.19× | 2.30× |
| GCC warnings | 4.25× | 3.96× | 3.20× | 3.19× |
| nano redraws | 1.10× | 1.05× | 1.05× | 0.99× |

In the first experiment the 32-byte loop led the colored diff at 4 KiB. At the [observed read sizes](../READS.md) the 16-byte loop led on each CPU. A 32-byte scan needs at least 32 bytes left in the current read. The median nano read held only 18. For this mix I'd try the 16-byte path first.

All four builds used Rattle with `-O3 --no-fallback --unproved`. The proof examples do not cover these changes. I timed 12 rounds on 12 scenarios with four builds and two logical CPUs, 1,152 processes. Within each group of four rounds, each build occupied each position once per scenario. The earlier warmup, byte counts and digest checks still apply. I added a check that places every byte value at each of 32 positions in a text run, repeated across seven chunk sizes. Each build matched 18,495 events per pass. Observed reads include a schedule reader and exclude the time between reads. The new driver and shared host make the scalar control from this run the right baseline.

I also [timed 512 requests](latency.py) to resident compiler processes. Each pair tried the same change with one and two compiler threads pinned to the same logical CPU. The driver reversed startup order in the second block and checked the output on a colored diff and empty input after each request. With no file change the medians ranged from 0.15 to 0.18 ms. Replacing the loop took 6.77–7.55 ms. One thread had a slightly lower median for the loop change in these runs. We didn't test multiple cores or establish a minimum compilation time.

I [repeated the whole procedure from a clean directory](repeat/WIDTH.md). All four binary hashes and all input hashes matched. On the observed Git reads the 16-byte path gave 2.24× and 2.37× the scalar throughput. On GCC the gains were 4.06× and 3.87×. On nano they shrank to 1.02× and 1.07×. The fastest width at 4 KiB differed between runs on one CPU. I'd base a choice on the read sizes an application actually sees. Across these two experiments I collected 2,304 warmed samples and 1,024 compiler requests.

## What I had to trust

The [source bootstrap](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source) calls for 32 GiB of RAM. This machine had 9.73 GiB. I extracted the compiler from two unofficial packages, [CS21B043](https://github.com/CS21B043/rattle-bench/releases/tag/rattle-3237c1496) and [Decryptu](https://github.com/Decryptu/rattle-prebuilt/releases/tag/build-3237c1496). Both files matched byte for byte. The SHA-256 of the compiler was `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`. This comparison cannot authenticate either publisher or establish that the binary corresponds to the source.

I used a network-isolated Linux namespace with a read-only source tree and a temporary writable workspace. I rebuilt the libraries and proof inputs from the pinned Anthropic sources, with no third-party proof caches. The scripts call the compiler steps directly. This adds our driver to the assumptions in [Anthropic's threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md). They include the installed compiler, the front end, the AnTT checker, its caches and the machine model. The project documents known limitations. I would use it for experiments only.

## Reproduce

To audit the committed timing rows, run this from the directory containing this file. Use Python 3.12 or newer with assertions enabled.

```sh
python3 report.py | diff -u RESULTS.md -
python3 audit_proofs.py
python3 width_report.py | diff -u WIDTH.md -
(cd repeat && python3 ../width_report.py | diff -u WIDTH.md -)
```

The [reproduction script](reproduce.sh) expects a full clone of this blog including [the search fixture](https://github.com/gkoreli/blog/commit/92740a2baf70e834fc6d0b9aed4c88f2686a1cba). Set `RATTLE_SRC` to a clean checkout of the [upstream revision](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56) and `RATTLE_BIN` to a compiler you trust with the recorded hash. The script downloads nothing. Use an isolated x86-64 Linux machine with AVX2, user namespaces, util-linux, bubblewrap, GNU binutils, mawk, Python 3.13 at /usr/bin/python3, a standalone rustc sysroot and the [capture tools](../README.md#inspect-or-repeat). Set TMPDIR to a filesystem with several GiB free. The timing matrix assumes logical CPUs 8 and 3. Every command prints a new temporary directory and leaves it available for inspection.

```sh
bash reproduce.sh bytes       # Classifier and OSC verdicts plus deliberate errors
bash reproduce.sh width       # Wider scans and resident compiler requests
bash reproduce.sh smoke       # Seven streams, four builds and correctness checks
bash reproduce.sh runtime     # Paired replays and build latency
bash reproduce.sh scanners    # Seven application theorem checks against core contracts
bash reproduce.sh verdict     # Also check the subset of core used by the scanners
```

The remaining question is whether the full parser emits identical events for every partition of the same stream. A useful next test would extend the OSC proof to arbitrary-length payloads and compare event boundaries and the saved state after each read.
