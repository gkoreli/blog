"""Audit both Rattle runs against the earlier fixtures, then render Markdown."""

import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


cases = [
    ("git-diff", 4096),
    ("git-diff", 64),
    ("git-diff", 1),
    ("git-plain", 4096),
    ("grep-color", 4096),
    ("grep-plain", 4096),
    ("gcc", 4096),
    ("gcc-color", 4096),
    ("nano", 4096),
]
engines = ["rust", "rattle", "rust-scan", "rattle-scan"]
modes = ["rattle-resident", "rattle-dev", "rust-cached", "rust-debug", "rattle-O3", "rust-O3"]


def load(csvfile):
    with csvfile.open() as f:
        return list(csv.DictReader(f))


def audit(cpu):
    d = Path("runs") / f"cpu{cpu}"
    info = json.loads((d / "checks.json").read_text())
    assert (
        info["pinned_cpu"] == cpu and info["rounds"] == 9 and set(info["parsers"]) == set(engines)
    )
    assert info["per_parser"] == {"event_dumps": 79, "events_compared": 227238, "timed_checks": 20}
    assert info["extra_per_parser"]["event_dumps"] == 8
    assert set(info["inputs"]) == {k for k, _ in cases}
    assert info["extra_per_parser"]["events_compared"] == 2 * sum(
        v["events"] for k, v in info["inputs"].items() if k not in ("gcc", "git-diff", "nano")
    )
    speeds = defaultdict(list)
    rows = load(d / "warm.csv")
    assert len(rows) == 9 * len(cases) * 4
    for j, r in enumerate(rows):
        pair = rows[j ^ 1]
        key = r["trace"], int(r["chunk"])
        target = r["engine"]
        assert all(r[k] == pair[k] for k in ("round", "trace", "chunk"))
        assert target.split("-")[0] != pair["engine"].split("-")[0] and target.endswith(
            "-scan"
        ) == pair["engine"].endswith("-scan")
        assert key in cases and target in engines
        meta = info["inputs"][key[0]]
        n = meta["bytes"]
        assert int(r["warm"]) == math.ceil(8 * 2**20 / n) and int(r["reps"]) == math.ceil(
            24 * 2**20 / n
        )
        assert int(r["digest"]) == meta["digest"] and 0 < int(r["parse_ns"]) <= int(r["process_ns"])
        g = speeds[key, target]
        assert int(r["round"]) == len(g) + 1
        g.append(n * int(r["reps"]) * 1000 / int(r["parse_ns"]))
    assert len(speeds) == len(cases) * 4 and all(len(v) == 9 for v in speeds.values())
    return speeds, builds(d, "edits.csv"), builds(d, "loops.csv"), info


def builds(d, file):
    edits = defaultdict(list)
    sizes = defaultdict(list)
    for r in load(d / file):
        k = r["mode"]
        assert (
            k in modes
            and int(r["round"]) == len(edits[k])
            and int(r["seed"]) == 2166136261 + int(r["round"])
        )
        assert int(r["elapsed_ns"]) > 0 and int(r["bytes"]) > 0
        edits[k].append(int(r["elapsed_ns"]) / 1e6)
        sizes[k].append(int(r["bytes"]))
    assert len(edits) == 6 and all(len(g) == 22 for g in edits.values())
    return edits, sizes


print("# Rattle and rustc on the same source\n")
a, b = audit(8), audit(3)
for field in ["inputs", "executables", "per_parser", "extra_per_parser"]:
    assert a[3][field] == b[3][field]
for file in ("matched", "holdout"):
    prev = Path("../results") / (file + ".json")
    if prev.is_file():
        for k, v in json.loads(prev.read_text())["inputs"].items():
            assert a[3]["inputs"][k]["sha256"] == v["sha256"]
wins = [0, 0]
for cpu, (speeds, seed, loops, info) in [(8, a), (3, b)]:
    print(f"## Logical CPU {cpu}\n")
    print(
        f"[Raw replays](runs/cpu{cpu}/warm.csv) · [Constant edits](runs/cpu{cpu}/edits.csv) · [Loop edits](runs/cpu{cpu}/loops.csv) · [Checks and hashes](runs/cpu{cpu}/checks.json)\n"
    )
    print(
        "Median decimal MB/s across nine warmed runs. Scan ratio divides Rattle by rustc within each adjacent pair of revised loops and takes the median. Wins count those pairs where Rattle spent less time parsing.\n"
    )
    rows = []
    for key in cases:
        values = [speeds[key, name] for name in engines]
        ratios = [t / r for r, t in zip(*values[2:])]
        for idx in range(2):
            wins[idx] += sum(t > r for r, t in zip(*values[idx * 2 : idx * 2 + 2]))
        rows.append(
            [
                *key,
                *[f"{median(v):,.0f}" for v in values],
                f"{median(ratios):.2f}×",
                sum(r > 1 for r in ratios),
            ]
        )
    table(
        [
            "Trace",
            "Feed bytes",
            "rustc",
            "Rattle",
            "rustc scan",
            "Rattle scan",
            "Scan ratio",
            "Wins / 9",
        ],
        rows,
    )
    print(
        "Build times in milliseconds. Each mode has an initial build and 21 real changes. The resident compiler starts once. Every other build starts a new compiler process. Sizes are medians in bytes. Each tool used its default symbol settings here.\n"
    )
    for label, (edits, sizes) in [
        ("Digest seed only", seed),
        ("Alternate the loop and change the digest seed", loops),
    ]:
        print(f"### {label}\n")
        rows = []
        for k in modes:
            v = edits[k][1:]
            rows.append(
                [
                    k,
                    f"{edits[k][0]:.2f}",
                    f"{median(v):.2f}",
                    f"{sorted(v)[19]:.2f}",
                    sum(x < 100 for x in v),
                    f"{median(sizes[k][1:]):,.0f}",
                ]
            )
        table(["Mode", "Initial ms", "Edit p50", "Edit p95", "Under 100 ms / 21", "Bytes"], rows)
print("## Compiler checks\n")
print(
    f"Rattle spent less time parsing in {wins[0]}/162 original pairs and {wins[1]}/162 revised pairs across the two runs. These are repeated measures of nine scenarios on one VM.\n"
)
info = a[3]
print(
    f"Each executable matched {info['per_parser']['events_compared'] + info['extra_per_parser']['events_compared']:,} events over 87 full comparisons on each CPU. These include repeated inputs across different chunk sizes. Each executable also passed 20 digest tests. All timed replays checked the event count, digest and digest sum.\n"
)
print(
    "Rattle built these programs with its Rust dialect and proofs disabled. See the [experiment notes](README.md) for the separate Rattle proofs and the build flags."
)
