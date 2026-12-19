"""Build the two .rs files with Rattle's Rust dialect and no proof."""

import subprocess

from library import DEPS


def command(src, out, *options):
    return [
        "/rattle",
        "build",
        "--unproved",
        "--threads",
        "2",
        "--library-crates",
        ",".join(DEPS),
        "--crate-name",
        "app",
        "--output",
        out,
        *options,
        *[f"{c}=lib/{c}.rti" for c in DEPS],
        f"app={src},core,std",
    ]


if __name__ == "__main__":
    for source, binary in [("parser.rs", "rattle"), ("scan.rs", "rattle-scan")]:
        subprocess.run(command(source, "bin/" + binary, "-O3", "--no-fallback"), check=True)
