"""Build the Rust parser with Verus checking its inner text scan."""

import os
import subprocess as sp
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
proof, demo = (root / "verus/text.rs").read_text().split("\nfn main() {")
original = """                        while index < bytes.len() {
                            let next = bytes[index];
                            if next < 32 || next == 127 {
                                break;
                            }
                            index += 1;
                        }"""
use_scan = "                        index = scan(bytes, index, bytes.len());"

build = root / "build"
build.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=build) as tmp:
    source = Path(tmp) / "combined.rs"
    sp.run(
        ["patch", "--batch", "-s", "-o", source, "parser.rs", "scan-rust.patch"],
        cwd=root,
        check=True,
    )
    code = source.read_text()
    if code.count(original) != 1:
        raise RuntimeError("Expected one inner text loop in the Rust fast path")
    source.write_text(proof + "\n" + code.replace(original, use_scan))
    out = Path(tmp) / "parser"
    sp.run(
        [
            os.environ.get("VERUS", "verus"),
            "--compile",
            "--edition=2024",
            "-O",
            "-Cstrip=symbols",
            source,
            "-o",
            out,
        ],
        check=True,
    )
    out.replace(build / "verus-parser")
