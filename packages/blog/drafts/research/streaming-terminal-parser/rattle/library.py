"""Prepare the seven Rattle library crates for unproved builds without Bazel.

Run inside the same isolated environment as the compiler. This follows
bazel/rules.bzl's interface, bodies and optimized library object steps.
No contract checks or proof verdicts run here.
"""

import argparse
import subprocess
from pathlib import Path

# Direct dependencies in library/*/BUILD.bazel order, including implicit core.
DEPS = {
    "core": (),
    "os": ("core",),
    "access": ("core", "os"),
    "heap": ("core", "access", "os"),
    "global": ("core",),
    "alloc": ("core", "global"),
    "std": ("core", "access", "alloc", "global", "heap", "os"),
}


def below(name):
    """The object step reads bodies for every dependency in postorder."""
    ordered = {}

    def visit(dep):
        if dep not in ordered:
            for child in DEPS[dep]:
                visit(child)
            ordered[dep] = None

    for dep in DEPS[name]:
        visit(dep)
    return list(ordered)


def build(compiler, source, out):
    out.mkdir(parents=True, exist_ok=True)

    def file(name, extension):
        return out / f"{name}.{extension}"

    def run(step, name, extension, *inputs):
        print(step, name, flush=True)
        subprocess.run(
            [
                compiler,
                step,
                "--crate-name",
                name,
                "--library-crates",
                name,
                "--threads",
                "2",
                "--output",
                file(name, extension),
                *inputs,
            ],
            check=True,
        )

    for step, suffix, option, extra in [
        ("interface", "rti", "--codegen-output", "rtc"),
        ("bodies", "rtb", "--export-output", "rtg"),
    ]:
        for name, deps in DEPS.items():
            inputs = []
            for dep in deps:
                inputs.extend(["--interface", file(dep, "rti")])
            for dep in deps:
                inputs.extend(["--codegen-interface", file(dep, "rtc")])
            root = source / "library" / name / "src" / "lib.rt"
            run(step, name, suffix, *inputs, option, file(name, extra), root)

    for name in DEPS:
        bodies = [file(dep, "rtb") for dep in below(name)]
        run("object", name, "rto", file(name, "rtb"), *bodies, "-O3")
        # Bazel also uses the library's O3 object in dev builds.
        link = file(name, "rts")
        if link.is_symlink():
            link.unlink()
        link.symlink_to(file(name, "rto").name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", default="/rattle")
    parser.add_argument("--source", type=Path, default=Path("/src"))
    parser.add_argument("--out", type=Path, default=Path("lib"))
    args = parser.parse_args()
    build(args.compiler, args.source, args.out)
