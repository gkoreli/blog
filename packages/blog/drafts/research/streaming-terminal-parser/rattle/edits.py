"""Measure changed binaries from Rattle and rustc with installed libraries."""

import csv
import os
import random
import subprocess as sp
import sys
import tempfile
import time
from pathlib import Path

from check import events
from prepare import command


def check(out, seed, empty, full):
    if full:
        trace = Path("traces/git-diff.bin")
        count = 0
        h = seed
        for kind, end in events(trace.read_bytes()):
            h = ((h ^ end) * 16777619 ^ kind) & 0xFFFFFFFF
            count += 1
        _, n, digest, total = map(
            int, sp.check_output([out, trace, "4096", "1", "0"], timeout=10).split()
        )
        assert (n, digest, total) == (count, h, h)

    fields = sp.check_output([out, empty, "4096", "1", "0"], timeout=10).split()
    _, n, digest, total = map(int, fields)
    assert n == 0 and digest == total == seed


def request(p):
    reply = p.stdout.readline()
    assert reply == b"ok\n", "incremental server failed"


def measure(cpu, folder, writer, rounds, full):
    empty = folder / "empty"
    empty.write_bytes(b"")
    base = Path("parser.rs").read_text()
    scan = Path("scan.rs").read_text() if full else base
    initial = 2166136261
    assert base.count(str(initial)) == 1
    live = folder / "live.rs"
    live.write_text(base)
    exe = folder / "live"
    rng = random.Random(49261 + cpu)
    builds = {}
    for mode, options in [("dev", []), ("O3", ["-O3", "--no-fallback"])]:
        src = folder / "edit.rs"
        out = folder / ("rattle-" + mode)
        builds["rattle-" + mode] = (src, out, command(src, out, *options))
    for mode, flags in [
        ("debug", []),
        ("cached", ["-Cincremental=" + str(folder / "cache")]),
        ("O3", ["-O"]),
    ]:
        src = folder / "edit.rs"
        out = folder / ("rust-" + mode)
        builds["rust-" + mode] = (
            src,
            out,
            ["/rust/bin/rustc", "--edition=2024", "-Clinker=gcc", *flags, src, "-o", out],
        )
    builds["rattle-resident"] = (live, exe, None)
    start = time.perf_counter_ns()
    p = sp.Popen(command(live, exe, "--incremental"), stdin=sp.PIPE, stdout=sp.PIPE)
    try:
        request(p)
        elapsed = time.perf_counter_ns() - start
        check(exe, initial, empty, full)
        writer.writerow(["rattle-resident", 0, initial, elapsed, exe.stat().st_size])
        for r in range(rounds + 1):
            seed = initial + r
            code = (scan if r % 2 else base).replace(str(initial), str(seed))
            modes = list(builds)
            rng.shuffle(modes)
            for mode in modes:
                if not r and mode == "rattle-resident":
                    continue
                src, out, args = builds[mode]
                src.write_text(code)
                start = time.perf_counter_ns()
                if args is None:
                    p.stdin.write(b"\n")
                    p.stdin.flush()
                    request(p)
                else:
                    sp.run(args, check=True)
                elapsed = time.perf_counter_ns() - start
                check(out, seed, empty, full)
                writer.writerow([mode, r, seed, elapsed, out.stat().st_size])
    finally:
        p.stdin.close()
        p.wait(timeout=15)
    assert p.returncode == 0


def run(cpu, rounds, full):
    os.sched_setaffinity(0, {cpu})
    out = Path("runs") / f"cpu{cpu}"
    out.mkdir(parents=True, exist_ok=True)
    with (
        (out / ("loops.csv" if full else "edits.csv")).open("w") as f,
        tempfile.TemporaryDirectory(dir=".") as d,
    ):
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["mode", "round", "seed", "elapsed_ns", "bytes"])
        measure(cpu, Path(d), writer, rounds, full)


if __name__ == "__main__":
    run(int(sys.argv[1]), 21, "--loops" in sys.argv)
