"""Use the pinned compiler's CLI to check upstream libraries, without prechecked caches."""

import re
import shutil
import sys

from checklogic import options, run, src, work
from library import DEPS, below


def files(root, kind):
    for d in ("specs", "proofs", "lemmas"):
        for file in sorted((root / d).rglob("*.antt")):
            path = file.relative_to(root / d).as_posix()
            impl = path == "Impls.antt" or path.startswith("Impls/")
            if kind == "proofs" and d == "proofs":
                yield path, file
            if kind == "specs" and (d != "proofs" or impl):
                yield {"lemmas": "Lemmas/", "proofs": "../proofs/", "specs": ""}[d] + path, file


def antt(root, kind, flag):
    return [a for k, v in files(root, kind) for a in (flag, f"{k}={v}")]


def interfaces(names):
    return [
        a
        for f, ext in [("--interface", "rti"), ("--codegen-interface", "rtc")]
        for n in names
        for a in (f, f"lib/{n}.{ext}")
    ]


def prove(step, name, output, args, libs=(), threads=2):
    linux = step == "verdict"
    base = ["/rattle", step, "--crate-name", name, "--threads", str(threads), "--output", output]
    if libs:
        base += ["--library-crates", ",".join(libs)]
    base += options(linux) + ["--checked-logic", work / ("linux" if linux else "logic")]
    run([*base, *args])


def contracts(names):
    return [a for n in names for a in ("--contracts", work / (n + ".contracts"))]


def library(name, step, only=()):
    root = src / "library" / name
    rules = (root / "BUILD.bazel").read_text()
    depth = re.search("needs_type_depth = ([0-9]+)", rules)
    args = ["--max-type-depth", depth.group(1)] if depth else []
    args += interfaces(DEPS[name]) + contracts(below(name))
    libs = [name]
    if step == "contracts":
        args += antt(root, "specs", "--antt")
        libs = below(name) + [name]
    else:
        args += contracts([name]) + ["--sliced"] + antt(root, "proofs", "--antt")
        for prefix in only:
            args.extend(["--only", prefix])
        for module in re.findall('"([a-z0-9-]+-unproved)"', rules):
            args.extend(["--unproved-module", module])
    prove(
        step,
        name,
        work / (name + "." + step),
        args + ["--untracked", root / "src/lib.rt"],
        libs,
        threads=1 if only else 2,
    )


def linux_logic():
    shutil.copytree(work / "logic", work / "linux")
    run(
        [
            "/rattle",
            "logic",
            "--crate-name",
            "checked_linux_logic",
            "--threads",
            "2",
            "--output",
            work / "linux",
            *options(True),
        ]
    )


if __name__ == "__main__":
    for n in sys.argv[1:] or DEPS:
        library(n, "contracts")
        library(n, "theorem")
