"""Out-of-sample search on the blog's public, pinned TypeScript tree."""

import csv
import hashlib
import json
import math
import os
import random
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import bench
from capture import capture
from check import events, signature
from pairs import check_pair

REV = "92740a2baf70e834fc6d0b9aed4c88f2686a1cba"
REPO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[5]


def get_inputs():
    # Read a pinned Git tree into a temp index. No checkout or user files.
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        git = ["git", "--no-pager", "--git-dir=" + str(root / ".git")]
        sp.run(["git", "init", "-q", "--bare", root / ".git"], check=True)
        objects = sp.check_output(
            ["git", "-C", REPO, "rev-parse", "--path-format=absolute", "--git-path", "objects"],
            text=True,
        ).strip()
        (root / ".git/objects/info/alternates").write_text(objects + "\n")
        sp.run([*git, "read-tree", REV], check=True)

        def grep(color):
            args = [
                *git,
                "grep",
                "--cached",
                "--no-ext-grep",
                "-n",
                "--color=" + color,
                "-E",
                "(import |export |async )",
                "--",
                "packages/blog/src/*.ts",
            ]
            data = capture(root, args)
            assert data == capture(root, args)
            return data

        plain, color = grep("never"), grep("always")
        check_pair("grep", color, plain)
        return {"grep-plain": plain, "grep-color": color}


def run():
    bench.COMMANDS = json.loads(Path("build/matched.json").read_text())
    bench.COMMANDS["verus-scan"] = ["build/verus-parser"]
    bench.TRACES.clear()
    meta = {"blog_commit": REV, "inputs": {}, "commands": bench.COMMANDS}
    for name, data in get_inputs().items():
        path = Path("build") / (name + ".bin")
        path.write_bytes(data)
        bench.TRACES[name] = path
        bench.KEYS[name] = signature(data)
        expected = [f"{kind} {end}".encode() for kind, end in events(data)]
        lengths, start = [], 0
        for kind, end in events(data):
            if kind == 1:
                lengths.append(end - start)
            start = end
        meta["inputs"][name] = {
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "lines": data.count(10),
            "esc": data.count(27),
            "events": len(expected),
            "text_runs": len(lengths),
            "text_bytes": sum(lengths),
            "digest": bench.KEYS[name][1],
        }
        for cmd in bench.COMMANDS.values():
            for chunk in [1, 4096]:
                fields = sp.check_output([*cmd, path, str(chunk), "0", "0"]).splitlines()
                if fields != expected:
                    raise AssertionError((name, cmd, chunk))
    cpu = int(os.getenv("BENCH_CPU", max(os.sched_getaffinity(0))))
    meta["pinned_cpu"] = cpu
    (bench.OUT / "holdout.json").write_text(json.dumps(meta, indent=2) + "\n")
    os.sched_setaffinity(0, {cpu})
    rng = random.Random(20261222)
    with (bench.OUT / "holdout.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(bench.HEADER)
        for r in range(1, 10):
            order = [(k, name) for k in bench.TRACES for name in bench.BASE]
            rng.shuffle(order)
            for k, name in order:
                n = meta["inputs"][k]["bytes"]
                pair = [name, name + "-fast"]
                if name == "rust":
                    pair.append("verus-scan")
                rng.shuffle(pair)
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
            print("holdout", r, file=sys.stderr, flush=True)


if __name__ == "__main__":
    run()
