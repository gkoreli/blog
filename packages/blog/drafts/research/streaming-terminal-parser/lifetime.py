"""For each fresh process, vary work before exit. No untimed warm-up loop."""

import csv
import json
import os
import random
import sys
from pathlib import Path

import bench


def run():
    cpu = int(os.getenv("BENCH_CPU", max(os.sched_getaffinity(0))))
    assert cpu == json.loads((bench.OUT / "environment.json").read_text())["pinned_cpu"]
    os.sched_setaffinity(0, {cpu})
    rng = random.Random(7773)
    # Reuse the in-memory file, reset the parser at EOF. Includes launch and exit.
    with Path("results/lifetime.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(bench.HEADER)
        for r in range(1, 16):
            order = [(n, opt) for n in (1, 4, 16, 64, 256, 1024) for opt in (False, True)]
            rng.shuffle(order)
            for n, opt in order:
                pair = ["jit-scan", "bun-scan"] if opt else ["bun-jit", "bun-aot"]
                if r % 2:
                    pair.reverse()
                for name in pair:
                    w.writerow([r, *bench.trial(name, "git-diff", 4096, n, 0)])
            f.flush()
            print("lifetime", r, file=sys.stderr, flush=True)


if __name__ == "__main__":
    run()
