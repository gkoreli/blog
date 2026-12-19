"""Compare observed PTY read boundaries with 4 KiB feeds in the same replay driver."""

import csv
import json
import math
import os
import random
import struct
import subprocess
import sys
from pathlib import Path

import bench
from build import compile_program
from check import events

# Use the unmodified state machines. Replace just the driver in each language.
# The first CHUNK bytes hold little-endian u16 lengths. Payload follows.
# These generated drivers are private to the benchmark, for prechecked files.
DRIVERS = {
    "ts": (
        "  if (chunk < 0) {",
        "  parser.finish(out);",
        """  let pos = chunk;
  for (let i = 0; i < chunk; i += 2) {
    const n = data[i]! + 256 * data[i+1]!;
    parser.feed(data, pos, pos + n, out);
    pos += n;
  }
""",
    ),
    "go": (
        "\tif chunk < 0 {",
        "\tparser.finish(&out)",
        """\tpos := chunk
\tfor i := 0; i < chunk; i += 2 {
\t\tn := int(input[i]) + 256*int(input[i+1])
\t\tparser.feed(input[pos:pos+n], &out)
\t\tpos += n
\t}
""",
    ),
    "rs": (
        "    if chunk < 0 {",
        "    parser.finish(&mut sink);",
        """    let mut pos = chunk as usize;
    for pair in data[..pos].chunks_exact(2) {
        let n = pair[0] as usize + 256 * pair[1] as usize;
        parser.feed(&data[pos..pos+n], &mut sink);
        pos += n;
    }
""",
    ),
}
WORK = Path("build/reads")
SIZES = json.loads(Path("read-sizes.json").read_text())


def prepare():
    WORK.mkdir(exist_ok=True)
    commands = {}
    for suffix, name in [("", "parser"), ("-fast", "build/scan")]:
        for ext, (start, end, replacement) in DRIVERS.items():
            src = Path(name + "." + ext).read_text()
            assert src.count(start) == src.count(end) == 1
            path = WORK / f"driver{suffix}.{ext}"
            path.write_text(src[: src.index(start)] + replacement + src[src.index(end) :])
        for target in bench.BASE:
            ext = {"go": "go", "rust": "rs"}.get(target, "ts")
            src = WORK / f"driver{suffix}.{ext}"
            dest = WORK / (target + suffix)
            if target == "node":
                commands[dest.name] = ["node", str(src)]
            else:
                compile_program(target, src, dest)
                commands[dest.name] = [str(dest)]
    bench.COMMANDS = commands


def pack():
    headers = {}
    for k, path in list(bench.TRACES.items()):
        data = path.read_bytes()
        expected = [f"{kind} {end}".encode() for kind, end in events(data)]
        for mode in ("pty", "fixed"):
            sizes = (
                SIZES[k]
                if mode == "pty"
                else [min(4096, len(data) - i) for i in range(0, len(data), 4096)]
            )
            assert sum(sizes) == len(data) and all(0 < n <= 65535 for n in sizes)
            header = struct.pack(f"<{len(sizes)}H", *sizes)
            trace = k + "-" + mode
            packed = WORK / trace
            packed.write_bytes(header + data)
            for engine, cmd in bench.COMMANDS.items():
                got = subprocess.check_output(
                    [*cmd, packed, str(len(header)), "0", "0"]
                ).splitlines()
                if got != expected:
                    raise ValueError((engine, trace))
            bench.TRACES[trace] = packed
            bench.KEYS[trace] = bench.KEYS[k]
            headers[trace] = len(header)
    return headers


def run():
    cpu = int(os.getenv("BENCH_CPU", max(os.sched_getaffinity(0))))
    assert cpu == json.loads((bench.OUT / "environment.json").read_text())["pinned_cpu"]
    prepare()
    headers = pack()
    os.sched_setaffinity(0, {cpu})
    rng = random.Random(16321)
    with (bench.OUT / "reads.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([s if s != "chunk" else "header_bytes" for s in bench.HEADER])
        for r in range(1, 10):
            jobs = [(k, engine) for k in SIZES for engine in bench.COMMANDS]
            rng.shuffle(jobs)
            for k, engine in jobs:
                n = sum(SIZES[k])
                modes = ["pty", "fixed"]
                if (r + list(bench.COMMANDS).index(engine)) % 2:
                    modes.reverse()
                for mode in modes:
                    trace = k + "-" + mode
                    sample = bench.trial(
                        engine,
                        trace,
                        headers[trace],
                        math.ceil(24 * bench.MiB / n),
                        math.ceil(8 * bench.MiB / n),
                    )
                    w.writerow([r, *sample])
            f.flush()
            print("reads", r, file=sys.stderr, flush=True)


if __name__ == "__main__":
    run()
