# A proof that survives the wrong edit

[The tokenizer profile](../SPEC.md) treats DEL (127) as a control. For the bytes
`41 7f 42`, a text scan must stop at offset 1. [text.rs](text.rs) checks the
whole slice against a scan that pauses after the first byte.

| Edit | Verus result | Whole / split offset |
| --- | --- | --- |
| Keep the DEL check | 3 verified, 0 errors | 1 / 1 |
| Remove DEL from the loop only | 2 verified, 1 error | Build rejected |
| Remove DEL from the loop and the contract | 3 verified, 0 errors | 3 / 3 |

The second build failed on the loop invariant. The third returned the wrong
offset under the original profile. Its two scans still agree and both satisfy
the edited contract. Keep the expected offsets under separate review when
an agent changes the scanner.

## Scope

Verus checked a standalone Rust text scanner. For any valid range it must
return the first control offset or the end of the range and stay within
bounds. The comparison covers every byte slice and every single split,
including either chunk being empty. The three-byte input above gives a
concrete observation after compilation. Verus reports verification units,
so the number 3 has no connection to the number of input bytes.

The [separate timed build](INTEGRATION.md) calls this exact scanner after
the first text byte in a run. The baseline uses its own loop. Verus checked
the scanner source only. The caller, other states and binaries remain
outside this proof.

## Reproduce

Use the [Linux x86-64 Verus release](https://github.com/verus-lang/verus/releases/tag/release/0.2026.12.13.c2ee748)
with Rust 1.100.1 and the included Z3 4.16.0. From this folder run
`bash check.sh` with `verus` on PATH. The [script](check.sh) builds all three
variants in a temporary folder and checks both the expected rejection and
the two outputs. A successful run prints one intentional verifier error.

The local run used the release's `rust_verify` driver directly because the
machine had a standalone Rust installation. The archive
`verus-0.2026.12.13.c2ee748-x86-linux.zip` matched the release SHA-256
`89abcab3d7c28414c3f6b8a438e67a5d1f45d4432e67a6f565130be60d76e865`.
To use that route, set `VERUS` to the absolute path of an executable wrapper
like this one, with `VERUS_ROOT` set to the extracted directory containing
`rust_verify`.

```bash
#!/usr/bin/env bash
set -eu
sysroot=$(rustc --print sysroot)
export LD_LIBRARY_PATH="$sysroot/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export VERUS_Z3_PATH="$VERUS_ROOT/z3"
exec "$VERUS_ROOT/rust_verify" --sysroot "$sysroot" "$@"
```
