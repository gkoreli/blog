"""Re-run terminal workloads with four different text scanners and one shared schedule reader."""

import csv
import json
import os
import random
import struct
import subprocess as sp
import sys
from pathlib import Path

import check
import compare
from widen import VARIANTS

ROUNDS = 12


def check_events(data, path, chunk):
    expected = [f"{k} {p}".encode() for k, p in check.events(data)]
    for args in compare.COMMANDS.values():
        got = sp.check_output([*args, path, str(chunk), "0", "0"], timeout=30).splitlines()
        if got != expected:
            raise ValueError((args, path, chunk))
    return len(expected)


def run(cpu):
    os.sched_setaffinity(0, {cpu})
    assert os.sched_getaffinity(0) == {cpu}
    compare.COMMANDS = {v: ["bin/" + v] for v in VARIANTS}
    meta = compare.verify()
    inputs = meta["inputs"]
    cases = [(k, 4096) for k in compare.TRACES] + [("git-diff", 1), ("git-diff", 64)]
    # Single case per block. CAN resets the parser before the next record.
    blocks = b"".join(
        b"A" * (1 + i) + bytes([b]) + b"B" * (32 - i) + b"\x18"
        for i in range(32)
        for b in range(256)
    )
    path = Path("lanes.bin")
    path.write_bytes(blocks)
    counts = {}
    for n in [len(blocks), 35, 32, 17, 9, 7, 1]:
        counts[n] = check_events(blocks, path, n)
    meta["lanes"] = dict(compare.describe(blocks), counts=counts)
    sizes = json.loads(Path("read-sizes.json").read_text())
    for k, lengths in sizes.items():
        data = compare.TRACES[k].read_bytes()
        assert sum(lengths) == len(data) and min(lengths) > 0
        header = struct.pack(f"<{len(lengths)}H", *lengths)
        packed = struct.pack("<I", len(header)) + header + data
        key = k + "-pty"
        p = Path(key + ".packed")
        p.write_bytes(packed)
        assert check_events(data, p, 0) == inputs[k]["events"]
        compare.TRACES[key] = p
        inputs[key] = {**inputs[k], "packed": compare.describe(packed)}
        cases.append((key, 0))
    out = Path("runs") / f"cpu{cpu}"
    out.mkdir(parents=True, exist_ok=True)
    seed = 63307 + cpu
    rng = random.Random(seed)
    meta.update(pinned_cpu=cpu, rounds=ROUNDS, seed=seed)
    (out / "wide.json").write_text(json.dumps(meta, indent=2) + "\n")
    # All four builds appear once per round per case, each in every position three times.
    orders = {}
    with (out / "wide.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(compare.HEADER)
        for r in range(ROUNDS):
            rng.shuffle(cases)
            for case in cases:
                name, chunk = case
                if r % 4 == 0:
                    orders[case] = rng.sample(VARIANTS, len(VARIANTS))
                order = orders[case]
                for v in order[r % 4 :] + order[: r % 4]:
                    w.writerow([r + 1, *compare.trial(v, name, chunk, inputs[name])])
            f.flush()
            print(cpu, r + 1, flush=True)


if __name__ == "__main__":
    run(int(sys.argv[1]))
