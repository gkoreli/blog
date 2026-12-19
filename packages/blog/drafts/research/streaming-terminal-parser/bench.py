"""Run serial, randomized replays and one-shot jobs on a single Linux vCPU."""

import csv
import hashlib
import itertools
import json
import math
import os
import platform
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

from check import events, signature

HEADER = [
    "round",
    "engine",
    "trace",
    "chunk",
    "reps",
    "warm",
    "parse_ns",
    "process_ns",
    "cpu_us",
    "peak_kib",
    "digest",
]
MiB = 1 << 20
OUT = Path("results")
COMMANDS = json.loads(Path("build/commands.json").read_text())
TRACES = {p.stem: p for p in sorted(Path("traces").glob("*.bin"))}
assert set(TRACES) == {"nano", "gcc", "git-diff"}
KEYS = {k: signature(p.read_bytes()) for k, p in TRACES.items()}
BASE = ["rust", "go", "scriptc", "bun-jit", "bun-aot", "node"]
CHUNKS = (1, 64, 4096)
WARM_ROUNDS = 9
LAUNCH_ROUNDS = 101
SEED = 20261219


def info(cpu):
    def version(*command):
        return subprocess.check_output(command, text=True, stderr=subprocess.STDOUT).splitlines()[0]

    def detail(path):
        data = path.read_bytes()
        return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

    def field(name):
        return next(
            line.split(":", 1)[1].strip()
            for line in Path("/proc/cpuinfo").read_text().splitlines()
            if line.startswith(name)
        )

    return {
        "cpu": field("model name"),
        "kernel": platform.release(),
        "arch": platform.machine(),
        "logical_cpus": os.cpu_count(),
        "pinned_cpu": cpu,
        "versions": {
            "rust": version("rustc", "-V"),
            "go": version("go", "version"),
            "node": version("node", "-v"),
            "bun": version("bun", "--revision"),
            "scriptc": version("scriptc", "--version"),
            "cc": version("gcc", "--version"),
            "git": version("git", "--version"),
            "nano": version("nano", "--version"),
            "python": platform.python_version(),
        },
        "commands": COMMANDS,
        "inputs": {
            k: dict(
                **detail(p),
                events_by_kind=Counter(t for t, _ in events(p.read_bytes())),
                digest=KEYS[k][1],
            )
            for k, p in TRACES.items()
        },
        "sources": {
            str(p): detail(p)
            for p in map(
                Path,
                [
                    "parser.ts",
                    "build/scan.ts",
                    "build/offset.ts",
                    "parser.go",
                    "parser.rs",
                    "meter.c",
                ],
            )
        },
        "executables": {k: detail(Path(cmd[0])) for k, cmd in COMMANDS.items() if cmd[0] != "node"},
    }


def trial(name, trace, chunk, reps, warm):
    path = TRACES[trace]
    args = ["build/meter", *COMMANDS[name], path, str(chunk), str(reps), str(warm)]
    proc = subprocess.run(args, capture_output=True, text=True, check=True, timeout=30)
    elapsed, count, digest, total = map(int, proc.stdout.split())
    if (count, digest) != KEYS[trace] or total != (digest * reps) & 0xFFFFFFFF or elapsed <= 0:
        raise ValueError((args, proc.stdout))
    label, wall, cpu, rss = proc.stderr.strip().splitlines()[-1].split()
    if label != "METER" or int(wall) < elapsed or int(rss) <= 0:
        raise ValueError((args, proc.stderr))
    return [name, trace, chunk, reps, warm, elapsed, wall, cpu, rss, digest]


def run():
    report = json.loads((OUT / "checks.json").read_text())
    assert list(COMMANDS) == report["parsers"]
    cpu = int(os.getenv("BENCH_CPU", max(os.sched_getaffinity(0))))
    (OUT / "environment.json").write_text(json.dumps(info(cpu), indent=2) + "\n")
    os.sched_setaffinity(0, {cpu})
    rng = random.Random(SEED)
    # Queue each scenario once per round and vary the order of engines within it.
    for mode, rounds in [("warm", WARM_ROUNDS), ("launch", LAUNCH_ROUNDS)]:
        with (OUT / f"{mode}.csv").open("w") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(HEADER)
            for r in range(1, rounds + 1):
                scenarios = (
                    list(itertools.product(TRACES, CHUNKS))
                    if mode == "warm"
                    else [("git-diff", 4096)]
                )
                rng.shuffle(scenarios)
                for trace, chunk in scenarios:
                    names = list(COMMANDS) if mode == "warm" else BASE.copy()
                    rng.shuffle(names)
                    n = TRACES[trace].stat().st_size
                    warm, reps = (
                        (math.ceil(8 * MiB / n), math.ceil(24 * MiB / n))
                        if mode == "warm"
                        else (0, 1)
                    )
                    for name in names:
                        w.writerow([r, *trial(name, trace, chunk, reps, warm)])
                f.flush()
                if mode == "warm" or r % 20 == 0:
                    print(mode, r, file=sys.stderr, flush=True)


if __name__ == "__main__":
    run()
