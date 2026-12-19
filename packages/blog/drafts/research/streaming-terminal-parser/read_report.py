"""Audit the observed-size experiment without a compiler or a new PTY capture."""

import csv
import json
import math
from collections import defaultdict
from itertools import accumulate
from pathlib import Path
from statistics import median

from report import ENGINES, ENV, INPUTS, REPEAT, ROOT, TRACES, table

sizes = json.loads(Path("read-sizes.json").read_text())
assert set(sizes) == set(TRACES)
speeds = defaultdict(list)
with (ROOT / "reads.csv").open() as f:
    for row in csv.DictReader(f):
        k, mode = row["trace"].rsplit("-", 1)
        n = INPUTS[k]["bytes"]
        lengths = sizes[k]
        assert min(lengths) > 0 and sum(lengths) == n and max(lengths) < 65536
        assert int(row["header_bytes"]) == 2 * (
            len(lengths) if mode == "pty" else math.ceil(n / 4096)
        )
        assert int(row["digest"]) == INPUTS[k]["digest"]
        assert int(row["warm"]) == math.ceil(8 * 2**20 / n)
        assert int(row["reps"]) == math.ceil(24 * 2**20 / n)
        assert int(row["process_ns"]) >= int(row["parse_ns"]) > 0
        vals = speeds[k, row["engine"], mode]
        assert len(vals) + 1 == int(row["round"])
        vals.append(n * int(row["reps"]) * 1000 / int(row["parse_ns"]))
assert len(speeds) == 72 and all(len(v) == 9 for v in speeds.values())
assert list(accumulate(sizes["git-diff"]))[292] == 74596

prefix = "../" if REPEAT else ""
print("# Observed read boundaries\n")
print(
    "One additional capture per program. Each stream matched its original bytes. "
    f"This experiment preserves the [read lengths]({prefix}read-sizes.json) in order and omits time between reads. "
    "The PTY reader requested up to 65,536 bytes at a time. Kernel scheduling and reader behavior can change the cuts.\n"
)
table(
    ["Trace", "Reads", "Min bytes", "Median bytes", "Max bytes", "Reads under 64 bytes"],
    [
        (k, len(v), min(v), f"{median(v):g}", max(v), sum(i < 64 for i in v))
        for k, v in sizes.items()
    ],
)
print(
    "Git read 293 ended at byte offset 74,596, immediately after ESC. The next read began with `[m`. "
    f"The [capture check]({prefix}reads.py) locates the split inside a style reset in the original trace.\n"
)
print(
    f"The [driver]({prefix}schedule.py) uses the same parsers and replaces the feed loop. It reads a two-byte length "
    "per feed from a prefix and submits the next span, including on the fixed-size control. The numerator "
    "counts payload bytes only. Both schedules passed full event comparisons on each build. "
    "Each pair alternates which schedule goes first between rounds. [Raw rows](results/reads.csv) include "
    f"nine rounds per condition, with the same warm-up and replay budget as the [main suite]({prefix}README.md).\n"
)
print(
    "Throughput in decimal MB/s. Ratios compare observed to fixed throughput within each round. "
    "Cells show medians. An observed ratio of 0.90 means ten percent less throughput. "
    "Results include the cost of decoding one length per feed. Compare columns inside this test. "
    "The main suite uses a simpler driver.\n"
)
for k in TRACES:
    print(f"## {k}\n")
    rows = []
    for engine in ENGINES:
        row = [engine]
        for version in (engine, engine + "-fast"):
            a, b = (speeds[k, version, mode] for mode in ("fixed", "pty"))
            ratio = median(y / x for x, y in zip(a, b))
            row.extend([round(median(a)), round(median(b)), f"{ratio:.2f}×"])
        rows.append(row)
    table(
        ["Build", "Base 4 KiB", "Base observed", "Ratio", "Scan 4 KiB", "Scan observed", "Ratio"],
        rows,
    )
print("## Bun with the revised loop\n")
print(
    "Median microseconds per replay. AOT and JIT ran at different points in each round. "
    "The last column counts rounds where AOT finished the replay faster.\n"
)
jobs = []
for k in TRACES:
    for mode in ("fixed", "pty"):
        jit, aot = (speeds[k, "bun-" + engine + "-fast", mode] for engine in ["jit", "aot"])
        times = [
            f"{median(INPUTS[k]['bytes'] / speed for speed in group):.1f}" for group in (jit, aot)
        ]
        jobs.append([k, mode, *times, sum(a > j for a, j in zip(aot, jit))])
table(["Trace", "Schedule", "JIT µs", "AOT µs", "AOT wins / 9"], jobs)
print(
    f"This additional run used logical CPU {ENV['pinned_cpu']}. It covers one observed segmentation per stream. "
    "A different schedule, even from the same tool, could give different results."
)
