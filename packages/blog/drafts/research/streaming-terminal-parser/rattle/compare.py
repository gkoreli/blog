"""Compare rustc and Rattle in adjacent pairs on a single Linux logical CPU."""

import argparse
import csv
import hashlib
import json
import math
import os
import random
import subprocess
import sys
from pathlib import Path

import check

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
COMMANDS = {k: ["bin/" + k] for k in ("rust", "rust-scan", "rattle", "rattle-scan")}
BASE = ("git-diff", "gcc", "nano")
EXTRA = ("grep-color", "grep-plain", "git-plain", "gcc-color")
TRACES = {k: Path("traces" if k in BASE else "extra") / (k + ".bin") for k in BASE + EXTRA}
MIB = 1 << 20
ROUNDS = 9


def describe(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def verify():
    if {p.stem for p in Path("traces").glob("*.bin")} != set(BASE):
        raise ValueError("Expected exactly three input traces in traces/")
    report = check.compare(COMMANDS)
    inputs = {}
    for name, path in TRACES.items():
        data = path.read_bytes()
        count, digest = check.signature(data)
        inputs[name] = dict(describe(data), events=count, digest=digest)
        if name in EXTRA:
            expected = [f"{kind} {end}".encode() for kind, end in check.events(data)]
            for engine, cmd in COMMANDS.items():
                for chunk in (1, 4096):
                    args = [*cmd, path, str(chunk), "0", "0"]
                    if subprocess.check_output(args, timeout=60).splitlines() != expected:
                        raise AssertionError((engine, name, chunk))
    report["inputs"] = inputs
    report["extra_per_parser"] = {
        "event_dumps": 2 * len(EXTRA),
        "events_compared": 2 * sum(inputs[k]["events"] for k in EXTRA),
    }
    report["executables"] = {k: describe(Path(cmd[0]).read_bytes()) for k, cmd in COMMANDS.items()}
    return report


def trial(engine, trace, chunk, info):
    reps = math.ceil(24 * MIB / info["bytes"])
    warm = math.ceil(8 * MIB / info["bytes"])
    args = ["bin/meter", *COMMANDS[engine], TRACES[trace], str(chunk), str(reps), str(warm)]
    proc = subprocess.run(args, capture_output=True, text=True, check=True, timeout=60)
    elapsed, count, digest, total = map(int, proc.stdout.split())
    if count != info["events"] or digest != info["digest"] or total != (digest * reps) & 0xFFFFFFFF:
        raise ValueError((args, proc.stdout))
    label, wall, cpu_us, rss = proc.stderr.strip().splitlines()[-1].split()
    if label != "METER" or not 0 < elapsed <= int(wall) or min(int(cpu_us), int(rss)) <= 0:
        raise ValueError((args, proc.stderr))
    return [engine, trace, chunk, reps, warm, elapsed, wall, cpu_us, rss, digest]


def run(cpu):
    os.sched_setaffinity(0, {cpu})
    if os.sched_getaffinity(0) != {cpu}:
        raise RuntimeError("Could not pin the process")
    report = verify()
    seed = 20261219 + cpu
    report.update(pinned_cpu=cpu, rounds=ROUNDS, seed=seed)
    out = Path("runs") / f"cpu{cpu}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "checks.json").write_text(json.dumps(report, indent=2) + "\n")

    # Keep compilers adjacent for each loop. Alternate who goes first per scenario.
    rng = random.Random(seed)
    cases = [(k, 4096) for k in TRACES] + [("git-diff", 1), ("git-diff", 64)]
    pairs = [(trace, size, suffix) for trace, size in cases for suffix in ("", "-scan")]
    first = {pair: rng.randrange(2) for pair in pairs}
    with (out / "warm.csv").open("w", newline="") as stream:
        rows = csv.writer(stream, lineterminator="\n")
        rows.writerow(HEADER)
        for r in range(1, ROUNDS + 1):
            rng.shuffle(pairs)
            for pair in pairs:
                trace, size, suffix = pair
                engines = ["rust" + suffix, "rattle" + suffix]
                if (first[pair] + r) % 2:
                    engines.reverse()
                for engine in engines:
                    rows.writerow([r, *trial(engine, trace, size, report["inputs"][trace])])
            stream.flush()
            print(f"cpu{cpu} round {r}/{ROUNDS}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cpu", type=int, help="Linux logical CPU number")
    run(parser.parse_args().cpu)
