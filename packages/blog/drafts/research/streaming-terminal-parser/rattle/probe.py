"""Prove one program and optionally link it with local library theorems."""

import argparse
from pathlib import Path

from library import DEPS
from theorems import antt, contracts, interfaces, prove, run, work


def check(path, output, full=False, link=False, only_link=False, bare=False):
    deps = ["core", "std"] if full else ["core"]
    libs = list(DEPS) if full else ["core"]
    if bare:
        deps = libs = []
    out = Path(output)
    out.mkdir(exist_ok=True, parents=True)
    root = Path(path)
    entry = root / "src/main.rt"
    if not only_link:
        flags = interfaces(deps)
        run(
            [
                "/rattle",
                "bodies",
                "--threads",
                "2",
                "--crate-name",
                "app",
                "--output",
                out / "app.rtb",
                *flags,
                entry,
            ]
        )
        prove(
            "theorem",
            "app",
            out / "app.theorem",
            flags
            + contracts(libs)
            + antt(root, "proofs", "--antt")
            + antt(root, "specs", "--spec")
            + ["--untracked", entry],
        )
    if link or only_link:
        hints = [a for n in libs for a in ("--bodies", "lib/" + n + ".rtb")]
        prove(
            "verdict",
            "app",
            out / "app",
            [
                "-O3",
                "--no-fallback",
                *hints,
                "--bodies",
                out / "app.rtb",
                *[work / (n + ".theorem") for n in libs],
                out / "app.theorem",
            ],
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("path")
    p.add_argument("output")
    p.add_argument("--bare", action="store_true")
    p.add_argument("--full", action="store_true")
    p.add_argument("--link", action="store_true")
    p.add_argument("--only-link", action="store_true")
    check(**vars(p.parse_args()))
