"""Audit the recorded samples and print Markdown. Runs without the benchmark toolchains."""

import contextlib
import csv
import hashlib
import io
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

REPEAT = sys.argv[1:] == ["--repeat"]
ROOT = Path("repeat/results" if REPEAT else "results")
ENGINES = ["rust", "go", "scriptc", "bun-jit", "bun-aot", "node"]
TRACES = ["gcc", "git-diff", "nano"]
ALL = ["gcc", "gcc-color", "git-plain", "git-diff", "nano"]
ENV = json.loads((ROOT / "environment.json").read_text())
INPUTS = json.loads((ROOT / "matched.json").read_text())["inputs"]

HOLD = ["grep-plain", "grep-color"]
INPUTS.update(json.loads((ROOT / "holdout.json").read_text())["inputs"])


def dataset(file, names, traces, chunks, rounds):
    groups = defaultdict(list)
    with (ROOT / file).open() as f:
        for data in csv.DictReader(f):
            row = {k: v if k in ("trace", "engine") else int(v) for k, v in data.items()}
            key = row["engine"], row["trace"], row["chunk"]
            inp = INPUTS[row["trace"]]
            n = inp["bytes"]
            assert row["digest"] == inp["digest"] and row["process_ns"] >= row["parse_ns"] > 0
            assert row["peak_kib"] > 0 and row["cpu_us"] > 0
            expected = (
                (1, 0)
                if file == "launch.csv"
                else (math.ceil(24 * 2**20 / n), math.ceil(8 * 2**20 / n))
            )
            assert (row["reps"], row["warm"]) == expected
            row["speed"] = n * row["reps"] * 1000 / row["parse_ns"]
            row["us"] = row["parse_ns"] / row["reps"] / 1000
            groups[key].append(row)
    assert set(groups) == {(a, b, c) for a in names for b in traces for c in chunks}
    for group in groups.values():
        assert [r["round"] for r in group] == list(range(1, rounds + 1))
    return groups


def build_times(filename, count):
    rows = defaultdict(list)
    with (ROOT / filename).open() as f:
        for r in csv.DictReader(f):
            assert int(r["round"]) == len(rows[r["engine"]]) + 1
            rows[r["engine"]].append(int(r["ns"]) / 1e6)
    assert set(rows) == set(ENGINES[:-1]) and all(len(v) == count for v in rows.values())
    return rows


def table(header, rows):
    print("| " + " | ".join(header) + " |")
    print("|" + "---|" * len(header))
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def series(rows, metric="speed"):
    return [r[metric] for r in rows]


def p(rows, fraction):
    return sorted(rows)[math.ceil(fraction * len(rows)) - 1]


def lifetime():
    groups = defaultdict(list)
    with (ROOT / "lifetime.csv").open() as f:
        for r in csv.DictReader(f):
            assert r["trace"] == "git-diff" and r["chunk"] == "4096" and r["warm"] == "0"
            assert int(r["digest"]) == INPUTS["git-diff"]["digest"]
            assert int(r["process_ns"]) >= int(r["parse_ns"]) > 0
            values = groups[int(r["reps"]), r["engine"]]
            assert int(r["round"]) == len(values) + 1
            values.append(int(r["process_ns"]) / 1e6)
    print("## Work per Bun process\n")
    print(
        "Median wall time in milliseconds over 15 fresh processes for each cell. Each process reads the "
        "colored Git diff once and replays it from memory the indicated number of times, resetting at EOF. "
        "The last two columns count the paired rounds where AOT finished first.\n"
    )
    names = ["bun-jit", "bun-aot", "jit-scan", "bun-scan"]
    rows = []
    for n in (1, 4, 16, 64, 256, 1024):
        data = [groups[n, k] for k in names]
        assert all(len(v) == 15 for v in data)
        wins = [sum(x < y for x, y in zip(data[i + 1], data[i])) for i in (0, 2)]
        rows.append((n, *(f"{median(v):.2f}" for v in data), *wins))
    assert len(groups) == 24
    table(["Passes", "JIT", "AOT", "JIT scan", "AOT scan", "AOT wins", "AOT scan wins"], rows)


def summary():
    for key, item in ENV["sources"].items():
        if not key.startswith("build/"):
            assert hashlib.sha256(Path(key).read_bytes()).hexdigest() == item["sha256"]
    total = 0
    for log in ["checks", "extra-checks", "verus-checks"]:
        x = json.loads((ROOT / (log + ".json")).read_text())
        assert x["per_parser"]["event_dumps"] == 79 and x["per_parser"]["timed_checks"] == 20
        total += len(x["parsers"]) * x["per_parser"]["events_compared"]
        for k in TRACES:
            assert x["fixtures"][k + ".bin"]["digest"] == INPUTS[k]["digest"]
    warm = dataset("warm.csv", ENV["commands"], TRACES, (1, 64, 4096), 9)
    launch = dataset("launch.csv", ENGINES, ["git-diff"], (4096,), 101)
    matched = dataset("matched.csv", ENGINES + [e + "-fast" for e in ENGINES], ALL, (4096,), 9)
    verified = dataset("verified.csv", ["rust-fast", "verus-scan"], ALL, (4096,), 9)
    search = dataset(
        "holdout.csv", ENGINES + [e + "-fast" for e in ENGINES] + ["verus-scan"], HOLD, (4096,), 9
    )
    edits = build_times("edits.csv", 7)
    cold = build_times("clean.csv", 3)
    print("# Measurements\n")
    print(f"Logical CPU {ENV['pinned_cpu']} on the shared {ENV['arch']} VM.\n")
    print(
        "Fifteen configurations passed the same test suite, covering "
        f"{total:,} event comparisons with repeated inputs and chunkings. "
        "Each full event comparison checks kind and end offset. Every timed run also checked its digest. "
        "See the [method](README.md) and [raw tables](results/).\n"
    )
    print("## Inputs\n")
    table(
        ["Trace", "Bytes", "ESC", "Events", "Mean text run, bytes"],
        [
            (k, x["bytes"], x["esc"], x["events"], f"{x['text_bytes'] / x['text_runs']:.1f}")
            for k in ALL + HOLD
            for x in [INPUTS[k]]
        ],
    )
    print("## Warm throughput by chunk size\n")
    print(
        "Decimal MB/s, median of nine timed batches. Column headers give feed sizes in bytes. "
        "The offset variants move a counter update out of the byte loop. The scan variants also skip text runs.\n"
    )
    for k in TRACES:
        print(f"### {k}\n")
        table(
            ["Build", "1", "64", "4096", "4096 middle 50%"],
            [
                (
                    name,
                    *(round(median(series(warm[name, k, c]))) for c in [1, 64, 4096]),
                    f"{p(v, 0.25):.0f}–{p(v, 0.75):.0f}",
                )
                for name in ENV["commands"]
                for v in [series(warm[name, k, 4096])]
            ],
        )
    print("## Launch to exit and builds\n")
    print(
        "101 fresh processes per target. One Git replay each, with the OS file cache warm. "
        "P99 uses the second slowest sample. Peak RSS is the median of per-process peaks. "
        "Artifact sizes exclude shared libraries. Node reads TS source directly. "
        "The last two columns show median milliseconds for three fresh builds and seven edited builds.\n"
    )
    rows = []
    for name in ENGINES:
        group = launch[name, "git-diff", 4096]
        wall = [n / 1e6 for n in series(group, "process_ns")]
        exe = ENV["executables"].get(name)
        rows.append(
            (
                name,
                f"{median(wall):.2f}",
                f"{p(wall, 0.99):.2f}",
                f"{median(series(group, 'cpu_us')) / 1000:.2f}",
                f"{median(series(group, 'peak_kib')) / 1024:.2f}",
                exe["bytes"] if exe else "—",
                round(median(cold[name])) if exe else "—",
                round(median(edits[name])) if exe else "—",
            )
        )
    table(["Build", "p50 ms", "p99 ms", "CPU ms", "RSS MiB", "Bytes", "Fresh ms", "Edit ms"], rows)
    lifetime()
    print("## Paired text scan experiment\n")
    print(
        "Separate trials at 4096 bytes. Every pair runs the original and the scan version in the same group. "
        "Rate and time per replay use separate medians of nine batches. Ratio is the median of "
        "within-pair throughput ratios. Wins count pairs above 1.00 before rounding.\n"
    )
    for k in ALL + HOLD:
        if k == "grep-plain":
            print("## Git grep on the public blog source\n")
            print(
                "New workload after the previous tests. Each Rust group here also contains the Verus build, "
                "with randomized order within groups.\n"
            )
        selected = search if k in HOLD else matched
        print(f"### {k} pairs\n")
        rows = []
        for name in ENGINES:
            a, b = (selected[tag, k, 4096] for tag in [name, name + "-fast"])
            ratios = [fast["speed"] / base["speed"] for base, fast in zip(a, b)]
            rows.append(
                (
                    name,
                    round(median(series(a))),
                    round(median(series(b))),
                    f"{median(series(a, 'us')):.1f}",
                    f"{median(series(b, 'us')):.1f}",
                    f"{median(ratios):.2f}×",
                    sum(n > 1 for n in ratios),
                )
            )
        table(["Target", "Base MB/s", "Scan MB/s", "Base µs", "Scan µs", "Ratio", "Wins / 9"], rows)
    print("## Rust with the checked inner scan\n")
    print(
        "Median MB/s across nine more pairs for the first five traces and the search groups for the last two. Verus checks only the [text scanning function](verus/INTEGRATION.md). "
        "Neither binary runs the prover during replay.\n"
    )
    table(
        ["Trace", "Ordinary loop", "Verus scan", "Median paired ratio"],
        [
            (k, round(median(a)), round(median(b)), f"{median(y / x for x, y in zip(a, b)):.2f}×")
            for k in ALL + HOLD
            for chosen in [search if k in HOLD else verified]
            for a, b in [
                (series(chosen["rust-fast", k, 4096]), series(chosen["verus-scan", k, 4096]))
            ]
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] and not REPEAT:
        raise SystemExit("usage: python3 report.py [--repeat]")
    with contextlib.redirect_stdout(buffer := io.StringIO()):
        summary()
    output = buffer.getvalue().rstrip()
    if REPEAT:
        output = output.replace("(README.md)", "(../README.md)").replace(
            "(verus/INTEGRATION.md)", "(../verus/INTEGRATION.md)"
        )
    print(output)
