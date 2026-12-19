"""Compare the Rust fast loop to a build calling the checked Verus scanner."""

import csv
import json
import math
import os
import random
import subprocess
from pathlib import Path

import bench
from check import compare, events, signature


def main():
    subprocess.run(["python3", "verus/build.py"], check=True)
    checked = {"verus-scan": ["build/verus-parser"]}
    report = compare(checked)
    (bench.OUT / "verus-checks.json").write_text(json.dumps(report, indent=2) + "\n")
    bench.COMMANDS = {"rust-fast": ["build/rust-scan"], **checked}
    for k in ("git-plain", "gcc-color"):
        p = Path("build/pairs") / (k + ".bin")
        data = p.read_bytes()
        expected = [f"{kind} {end}".encode() for kind, end in events(data)]
        for chunk in ["1", "4096"]:
            got = subprocess.check_output(["build/verus-parser", p, chunk, "0", "0"]).splitlines()
            if got != expected:
                raise AssertionError((k, chunk))
        bench.TRACES[k] = p
        bench.KEYS[k] = signature(data)
    cpu = int(os.getenv("BENCH_CPU", max(os.sched_getaffinity(0))))
    info = bench.info(cpu)
    recorded = json.loads((bench.OUT / "matched.json").read_text())["inputs"]
    for name, details in info["inputs"].items():
        for key in ("bytes", "sha256", "digest"):
            assert details[key] == recorded[name][key]
    (bench.OUT / "verified.json").write_text(json.dumps(info, indent=2) + "\n")
    os.sched_setaffinity(0, {cpu})
    rng = random.Random(20261221)
    with (bench.OUT / "verified.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(bench.HEADER)
        for r in range(1, 10):
            order = list(bench.TRACES)
            rng.shuffle(order)
            for k in order:
                n = bench.TRACES[k].stat().st_size
                pair = list(bench.COMMANDS)
                if r % 2:
                    pair.reverse()
                for name in pair:
                    w.writerow(
                        [
                            r,
                            *bench.trial(
                                name,
                                k,
                                4096,
                                math.ceil(24 * bench.MiB / n),
                                math.ceil(8 * bench.MiB / n),
                            ),
                        ]
                    )
            f.flush()


if __name__ == "__main__":
    main()
