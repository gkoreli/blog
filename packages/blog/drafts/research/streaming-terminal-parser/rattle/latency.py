"""Time paired resident Rattle requests on one logical CPU. Run with python3 latency.py CPU."""

import argparse
import csv
import os
import random
import subprocess as sp
import tempfile
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path

from prepare import command

INITIAL = 2166136261
CASES = ("unchanged", "rewrite", "seed", "loop")
ROUNDS = 16


@contextmanager
def resident(folder, threads, code, empty):
    from edits import check, request

    folder.mkdir()
    source, exe = folder / "live.rs", folder / "live"
    source.write_text(code)
    args = command(source, exe, "--incremental")
    args[args.index("--threads") + 1] = str(threads)
    with sp.Popen(args, stdin=sp.PIPE, stdout=sp.PIPE) as process:
        try:
            request(process)
            check(exe, INITIAL, empty, full=True)
            yield source, exe, process
        finally:
            process.stdin.close()
            process.wait(timeout=15)
    if process.returncode != 0:
        raise RuntimeError(f"Compiler exited with {process.returncode}")


def schedule(rng):
    # Mirror the first compiler within each two-round block. Each action sees both
    # source variants and both compiler orders. Shuffle actions again for the next block.
    for _ in range(ROUNDS // 2):
        actions = list(CASES)
        rng.shuffle(actions)
        first = [1, 1, 2, 2]
        rng.shuffle(first)
        for reverse in (False, True):
            yield [(case, 3 - n if reverse else n) for case, n in zip(actions, first, strict=True)]


def measure(cpu, folder, rows):
    from edits import check, request

    empty = folder / "empty"
    empty.write_bytes(b"")
    variants = [Path(name).read_text() for name in ("parser.rs", "scan.rs")]
    assert variants[0] != variants[1]
    assert all(source.count(str(INITIAL)) == 1 for source in variants)
    rng = random.Random(74291 + cpu)
    order = [1, 2]
    rng.shuffle(order)
    for block in (1, 2):
        with ExitStack() as stack:
            servers = {}
            for n in order:
                directory = folder / f"block{block}-threads{n}"
                servers[n] = stack.enter_context(resident(directory, n, variants[0], empty))
            seed, scan = INITIAL, 0
            for r, actions in enumerate(schedule(rng), 1):
                for action, first in actions:
                    if action == "loop":
                        scan ^= 1
                    if action in ("seed", "loop"):
                        seed += 1
                    code = variants[scan].replace(str(INITIAL), str(seed))
                    for n in (first, 3 - first):
                        source, exe, process = servers[n]
                        if action != "unchanged":
                            source.write_text(code)
                        start = time.perf_counter_ns()
                        process.stdin.write(b"\n")
                        process.stdin.flush()
                        request(process)
                        elapsed = time.perf_counter_ns() - start
                        check(exe, seed, empty, full=True)
                        rows.writerow([cpu, block, r, action, first, n, scan, seed, elapsed])
        order.reverse()


def run(cpu):
    if not __debug__:
        raise RuntimeError("Enable Python assertions for validation")
    os.sched_setaffinity(0, {cpu})
    assert os.sched_getaffinity(0) == {cpu}
    out = Path("runs") / f"cpu{cpu}"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=".") as tmp, (out / "latency.csv").open("w") as file:
        rows = csv.writer(file, lineterminator="\n")
        rows.writerow(
            ["cpu", "block", "round", "case", "first", "threads", "scan", "seed", "elapsed_ns"]
        )
        measure(cpu, Path(tmp), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cpu", type=int, choices=(3, 8))
    run(parser.parse_args().cpu)
