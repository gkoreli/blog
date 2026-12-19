"""Repeat the same text-run optimization on all six targets, with paired color controls."""

import csv
import hashlib
import json
import math
import os
import random
import subprocess
import sys
from pathlib import Path

import bench
from build import compile_program
from check import compare, events, signature
from pairs import OUT as PAIRS
from pairs import check_pair


def prepare():
    for lang, ext in [("go", "go"), ("rust", "rs")]:
        subprocess.run(
            [
                "patch",
                "--batch",
                "-s",
                "-o",
                f"build/scan.{ext}",
                f"parser.{ext}",
                f"scan-{lang}.patch",
            ],
            check=True,
        )
    for lang, ext in [("go", "go"), ("rust", "rs"), ("scriptc", "ts")]:
        compile_program(lang, Path("build/scan." + ext), Path("build/" + lang + "-scan"))
    scan = {
        "rust": ["build/rust-scan"],
        "go": ["build/go-scan"],
        "scriptc": ["build/scriptc-scan"],
        "bun-aot": ["build/bun-scan"],
        "bun-jit": ["build/jit-scan"],
        "node": ["node", "build/scan.ts"],
    }
    commands = {k: bench.COMMANDS[k] for k in bench.BASE}
    commands.update({k + "-fast": v for k, v in scan.items()})
    Path("build/matched.json").write_text(json.dumps(commands, indent=2) + "\n")
    extra = {k + "-fast": scan[k] for k in ("rust", "go", "node", "scriptc")}
    report = compare(extra)
    (bench.OUT / "extra-checks.json").write_text(json.dumps(report, indent=2) + "\n")


def run():
    bench.COMMANDS = json.loads(Path("build/matched.json").read_text())
    files = {"git-plain": PAIRS / "git-plain.bin", "gcc-color": PAIRS / "gcc-color.bin"}
    check_pair("Git", bench.TRACES["git-diff"].read_bytes(), files["git-plain"].read_bytes())
    check_pair("GCC", files["gcc-color"].read_bytes(), bench.TRACES["gcc"].read_bytes())
    bench.TRACES.update(files)
    report = {}
    for k, path in bench.TRACES.items():
        data = path.read_bytes()
        bench.KEYS[k] = signature(data)
        ends = list(events(data))
        lengths = [end - (ends[i - 1][1] if i else 0) for i, (t, end) in enumerate(ends) if t == 1]
        report[k] = {
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "events": len(ends),
            "text_runs": len(lengths),
            "text_bytes": sum(lengths),
            "esc": data.count(27),
            "digest": bench.KEYS[k][1],
        }
        if k in files:
            expected = [f"{kind} {end}".encode() for kind, end in ends]
            for name, cmd in bench.COMMANDS.items():
                for chunk in ["1", "4096"]:
                    got = subprocess.check_output([*cmd, path, chunk, "0", "0"]).splitlines()
                    if got != expected:
                        raise AssertionError((name, k, chunk))
    info = bench.info(int(os.getenv("BENCH_CPU", max(os.sched_getaffinity(0)))))
    info["inputs"] = report
    for ext in ["go", "rs"]:
        p = Path("build/scan." + ext)
        info["sources"][str(p)] = {
            "bytes": p.stat().st_size,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        }
    (bench.OUT / "matched.json").write_text(json.dumps(info, indent=2) + "\n")
    os.sched_setaffinity(0, {info["pinned_cpu"]})
    rng = random.Random(20261220)
    with (bench.OUT / "matched.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(bench.HEADER)
        for r in range(1, 10):
            order = [(k, name) for k in bench.TRACES for name in bench.BASE]
            rng.shuffle(order)
            for k, name in order:
                n = report[k]["bytes"]
                # Adjacent pairs. Change which version runs first between rounds.
                pair = [name, name + "-fast"]
                if (r + bench.BASE.index(name)) % 2:
                    pair.reverse()
                for engine in pair:
                    w.writerow(
                        [
                            r,
                            *bench.trial(
                                engine,
                                k,
                                4096,
                                math.ceil(24 * bench.MiB / n),
                                math.ceil(8 * bench.MiB / n),
                            ),
                        ]
                    )
            f.flush()
            print("matched", r, file=sys.stderr, flush=True)


if __name__ == "__main__":
    prepare()
    run()
