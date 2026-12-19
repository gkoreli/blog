# Proof scope in the parser experiment

The [build helper](build.py) applies the [Rust fast path](../scan-rust.patch)
to [the baseline](../parser.rs), then replaces its inner text loop with
`index = scan(bytes, index, bytes.len());`. It includes the actual Verus block
from [text.rs](text.rs) and omits the three-byte demonstration entry point.
Verus checks that source before compiling the combined program with Rust 2024,
`-O` and `-Cstrip=symbols`.

The caller still classifies the first text byte and advances once. The proof
starts at the next byte. Provided the caller supplies a valid range, the scan
returns the first control offset or the end of the chunk. Verus also checks
that a single split preserves that boundary. The timed parser never calls
the two-scan comparison function.

All code outside the Verus block, including the precondition at the call site,
the escape states, cross-chunk state, EOF, event sink and timing driver, stays
outside this proof. The proof does not extend through rustc to machine code.
A comparison against the unchecked Rust fast path measures two compiled
programs. The change from an inner loop to a function can itself affect
optimization. Neither program runs a proof checker during replay.

## Reproduce

Install the [same Verus release](README.md#reproduce). From the experiment
root after generating the three traces, use `verus` on PATH or set `VERUS`
to the absolute path of the local wrapper described in that guide.

```sh
python3 verus/build.py
python3 -c "from check import compare; print(compare({'verus-parser': ['build/verus-parser']}))"
```

The build returned 3 verified and 0 errors on the first run. The independent
oracle matched 227,238 events across 79 event dumps plus 20 digest checks.
A separate check compared the event count, digest and digest sum with the baseline Rust
binary for all three traces at chunk sizes 1 and 4096 and at a single split
after byte 1. All nine signatures matched.
