# Sources and scope

Checked December 19, 2026.

## What the benchmark measures

[XTerm Control Sequences, patch 413](https://invisible-island.net/xterm/ctlseqs/ctlseqs.html) documents the 7-bit and 8-bit control forms and string terminators. [Our tokenizer](SPEC.md) recognizes only 7-bit introductions. For example, it treats a standalone `0x9b` in ordinary text as data. It tracks byte spans across chunks, applies its own recovery rules and never paints a screen.

[Bun 1.5](https://bun.com/blog/bun-v1.5) documents `bun compile` and its `--no-aot` control. [Bun’s compiler design](https://bun.com/bun-aot-how) explains how the experimental AOT executable keeps JavaScriptCore’s garbage collector and interpreter while omitting the JIT. [Vercel Labs’ scriptc](https://github.com/vercel-labs/scriptc) provides a second native path for TypeScript with narrower API support.

The [Rust code generation options](https://doc.rust-lang.org/rustc/codegen-options/index.html) and [Go build reference](https://pkg.go.dev/cmd/go) explain the flags in [build.py](build.py). [Verus](https://verus-lang.github.io/verus/guide/) checks Rust code against specifications and leaves Rust and LLVM outside the proof. The [separate proof](verus/README.md) covers one text scan. The [Verus build](verus/INTEGRATION.md) uses this function. Other timed builds have separate loops.

## Rattle and Blood

[Anthropic’s Rattle preview](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56) targets sub-100 ms incremental builds and 10× faster debug builds than Rust. The [threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md) explains the trusted front end. For verified programs without foreign code, the backend proof connects the intermediate representation to executable bytes under a model of x86-64 Linux.

[Official releases](https://github.com/anthropics/rattle/releases) listed no binary. Anthropic’s [bootstrap instructions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source) call for 32 GiB of RAM and report four to six hours on 12 cores. Our host had 9 vCPUs, 9.73 GiB of RAM and 20 GiB of disk. The first study stopped there. I later compared two community compiler builds byte for byte and rebuilt the libraries from source. The [follow-up](rattle/README.md) records the compiler hash, its provenance and the limits of each proof. The [new timings](rattle/RESULTS.md) compare Rattle directly with rustc.

[Blood](https://blood-lang.org/) offered five native CLI tools. [Anomaly’s repository](https://github.com/anomalyco/blood/tree/5a34411bb54248d821159028fedd37de91f726ec) still described the compiler and standard library as forthcoming. The [release list](https://github.com/anomalyco/blood/releases) was empty. None of the five tools can compile this tokenizer.
