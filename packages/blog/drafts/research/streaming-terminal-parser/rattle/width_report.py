"""Check the raw samples and print median throughput, paired ratios and edit times."""

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from latency import CASES
from widen import VARIANTS


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def table(headers, rows):
    print("| " + " | ".join(headers) + " |")
    print("|" + "---|" * len(headers))
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def speed(d, cpu):
    info = json.loads((d / "wide.json").read_text())
    assert info["rounds"] == 12 and info["pinned_cpu"] == cpu
    assert info["per_parser"]["events_compared"] == 227238
    assert info["extra_per_parser"]["events_compared"] == 76380
    assert len(info["lanes"]["counts"]) == 7 and set(info["lanes"]["counts"].values()) == {18495}
    prev = d / "checks.json"
    if prev.exists():
        for name, v in json.loads(prev.read_text())["inputs"].items():
            assert info["inputs"][name] == v
    times = defaultdict(list)
    orders = Counter()
    raw = load(d / "wide.csv")
    assert len(raw) == 576
    for j, r in enumerate(raw):
        engine = r["engine"]
        key = (r["trace"], int(r["chunk"]))
        n = info["inputs"][key[0]]
        assert engine in VARIANTS and int(r["digest"]) == n["digest"]
        assert (key[1] == 0) == key[0].endswith("-pty")
        assert int(r["warm"]) == math.ceil(8 * 2**20 / n["bytes"])
        assert int(r["reps"]) == math.ceil(24 * 2**20 / n["bytes"])
        assert 0 < int(r["parse_ns"]) <= int(r["process_ns"])
        assert int(r["round"]) == len(times[key, engine]) + 1
        assert all(r[k] == raw[j - j % 4][k] for k in ("trace", "chunk", "round"))
        times[key, engine].append(n["bytes"] * int(r["reps"]) * 1000 / int(r["parse_ns"]))
        orders[key, engine, j % 4] += 1
    assert len(orders) == 192 and set(orders.values()) == {3}
    assert len(times) == 48 and all(len(v) == 12 for v in times.values())
    rows = []
    for key in sorted({k for k, _ in times}):
        groups = [times[key, e] for e in VARIANTS]
        ratios = [median(x / y for x, y in zip(g, groups[0], strict=True)) for g in groups[2:]]
        rows.append(
            [
                key[0].removesuffix("-pty"),
                key[1] or "observed",
                *[f"{median(v):,.0f}" for v in groups],
                *[f"{x:.2f}×" for x in ratios],
            ]
        )
    table(
        [
            "Trace",
            "Feed",
            "Scalar",
            "8 B word",
            "16 B SIMD",
            "32 B SIMD",
            "16 / scalar",
            "32 / scalar",
        ],
        rows,
    )
    return info


def latency(d, cpu):
    rows = load(d / "latency.csv")
    assert len(rows) == 256
    bycase = defaultdict(list)
    order = Counter()
    for j in range(0, len(rows), 2):
        a, b = rows[j : j + 2]
        assert a["threads"] == a["first"] and {a["threads"], b["threads"]} == {"1", "2"}
        assert all(a[k] == b[k] for k in ("cpu", "block", "round", "case", "first", "scan", "seed"))
        assert int(a["cpu"]) == cpu and a["case"] in CASES
        order[a["case"], a["first"]] += 1
        for r in (a, b):
            assert int(r["elapsed_ns"]) > 0
            bycase[r["case"], int(r["threads"])].append(int(r["elapsed_ns"]) / 1e6)
    assert len(order) == 8 and set(order.values()) == {16}
    table(
        ["Request", "1 thread, ms", "2 threads, ms"],
        [[k, *[f"{median(bycase[k, n]):.3f}" for n in [1, 2]]] for k in CASES],
    )


prefix = "../" if Path.cwd().name == "repeat" else ""
print(f"""# Can a wider scan help?

[Method and limits]({prefix}README.md#how-much-speed-was-left)

Each throughput cell gives median decimal MB/s across 12 warmed processes. The two ratios use the median of within-round ratios. Observed feeds replay the saved PTY read lengths without delays. Numeric feed sizes are bytes. The request table gives medians across 32 requests per setting. All programs here used the compiler with proofs off.
""")
metadata = []
for cpu in (8, 3):
    d = Path("runs") / f"cpu{cpu}"
    print(f"## Logical CPU {cpu}\n")
    print(
        f"[Replays]({d}/wide.csv) · [Inputs and checks]({d}/wide.json) · [Build requests]({d}/latency.csv)\n"
    )
    metadata.append(speed(d, cpu))
    latency(d, cpu)
for field in ("inputs", "executables", "lanes"):
    assert metadata[0][field] == metadata[1][field]
print("Both runs used the same four binaries and the same input bytes on a single shared VM.")
