"""Linux x86-64 build and repeatable small source-edit measurements."""

import json
import random
import subprocess as sp
import sys
import time
from pathlib import Path

from offset import per_feed, scan

BUILD = Path("build")
BUILD.mkdir(exist_ok=True)
TS = Path("parser.ts")
MODE = {
    "rust": "rs",
    "go": "go",
    "scriptc": "ts",
    "bun-aot": "ts",
    "bun-jit": "ts",
    "bun-offset": "ts",
    "jit-offset": "ts",
    "bun-scan": "ts",
    "jit-scan": "ts",
}


def compile_program(name, source, output):
    if name == "rust":
        command = ["rustc", "-O", "--edition=2024", "-Cstrip=symbols", source, "-o", output]
    elif name == "go":
        command = ["go", "build", "-trimpath", "-ldflags=-s -w", "-o", output, source]
    elif name == "scriptc":
        args = [
            "scriptc",
            "build",
            source,
            "--optimization",
            "speed",
            "--print=native-link-info",
            "-o",
            str(output) + ".o",
        ]
        info = json.loads(sp.check_output(args))["link"]
        if info["driver_flags"][:2] != ["-target", "x86_64-unknown-linux-gnu"]:
            raise RuntimeError("This scriptc GCC link recipe needs x86-64 GNU/Linux")
        command = [
            "gcc",
            *info["driver_flags"][2:],
            *info["input_order"],
            *["-l" + lib for lib in info["system_libraries"]],
            "-o",
            output,
        ]
    else:
        jit = ["--no-aot"] if name.startswith("jit-") or name == "bun-jit" else []
        command = ["bun", "compile", *jit, "--trim", source, "--outfile", output]
    proc = sp.run(command, check=False, capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(proc.stdout + proc.stderr)


def main():
    sp.run(["gcc", "-Wall", "-Wextra", "-O2", "meter.c", "-o", "build/meter"], check=True)
    offset = per_feed(TS.read_text())
    (BUILD / "offset.ts").write_text(offset)
    (BUILD / "scan.ts").write_text(scan(offset))
    commands = {"node": ["node", "parser.ts"]}
    for name, suffix in MODE.items():
        variant = name.split("-")[-1]
        source = (
            BUILD / f"{variant}.ts" if variant in ("offset", "scan") else Path(f"parser.{suffix}")
        )
        print("building", name, file=sys.stderr)
        compile_program(name, source, BUILD / name)
        commands[name] = [str(BUILD / name)]
    (BUILD / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")


def edits():
    # Warm dependencies. Change the digest seed each round to force new code.
    variants = ["rust", "go", "scriptc", "bun-jit", "bun-aot"]
    rng = random.Random(2112)
    for name in variants:
        src = BUILD / f"edit.{MODE[name]}"
        src.write_text(Path(f"parser.{MODE[name]}").read_text())
        compile_program(name, src, BUILD / f"edit-{name}")
    print("round,engine,ns")
    for i in range(1, 8):
        rng.shuffle(variants)
        for name in variants:
            src = BUILD / f"edit.{MODE[name]}"
            code = Path(f"parser.{MODE[name]}").read_text()
            assert code.count("2166136261") == 1
            seed = 2166136261 + i
            src.write_text(code.replace("2166136261", str(seed)))
            out = BUILD / f"edit-{name}"
            start = time.perf_counter_ns()
            compile_program(name, src, out)
            elapsed = time.perf_counter_ns() - start
            (BUILD / "empty").write_bytes(b"")
            fields = sp.check_output([out, BUILD / "empty", "1", "1", "0"]).split()
            if list(map(int, fields[1:])) != [0, seed, seed]:
                raise RuntimeError("stale executable")
            print(f"{i},{name},{elapsed}", flush=True)


if __name__ == "__main__":
    if "--edits" in sys.argv:
        edits()
    else:
        main()
