"""Compare complete parser event streams with an independent whole-file oracle."""

import json
import math
import random
import re
import subprocess
import tempfile
from pathlib import Path

# Scan for delimiters without carrying any parser state across chunks.
TEXT = re.compile(rb"[\x20-\x7e\x80-\xff]+")
CSI_END = re.compile(rb"[\x18\x1a\x1b\x40-\x7e]")
OSC_END = re.compile(rb"\x1b\\|[\x07\x18\x1a]")
STRING_END = re.compile(rb"\x1b\\|[\x18\x1a]")
CANCEL = (24, 26)


def events(data: bytes):
    """Yield (kind, exclusive end offset) as defined in SPEC.md."""
    i = 0
    while i < len(data):
        if run := TEXT.match(data, i):
            kind, i = 1, run.end()
        elif data[i] != 27:
            kind, i = 2, i + 1
        elif i + 1 == len(data) or data[i + 1] == 27:
            kind, i = 7, i + 1
        elif data[i + 1] in b"[]PX^_":
            intro = data[i + 1]
            if intro == ord("["):
                kind, pattern = 4, CSI_END
            elif intro == ord("]"):
                kind, pattern = 5, OSC_END
            else:
                kind, pattern = 6, STRING_END
            stop = pattern.search(data, i + 2)
            if not stop:
                kind, i = 7, len(data)
            elif stop[0] == b"\x1b":
                kind, i = 7, stop.start()  # A new ESC interrupted CSI.
            else:
                if stop[0][0] in CANCEL:
                    kind = 7
                i = stop.end()
        else:
            kind, i = (7 if data[i + 1] in CANCEL else 3), i + 2
        yield kind, i


def signature(data: bytes):
    count, digest = 0, 2166136261
    for kind, end in events(data):
        digest = ((digest ^ end) * 16777619 ^ kind) & 0xFFFFFFFF
        count += 1
    return count, digest


# Manually labelled spans pin both the grammar and boundary conventions.
GOLDENS = {
    "empty": [],
    "dense": [
        (1, b"xy\x80"),
        (2, b"\0"),
        (3, b"\x1b7"),
        (4, b"\x1b[1m"),
        (5, b"\x1b]a\x07"),
        (5, b"\x1b]\x1b\x1b\x5c"),
        (6, b"\x1bP\x07\x1b\x5c"),
        (7, b"\x1b[1"),
        (7, b"\x1b"),
        (7, b"\x1b_\x18"),
        (7, b"\x1b]z\x1b"),
    ],
    "cancel": [
        (2, b"\x18"),
        (2, b"\x1a"),
        (7, b"\x1b\x18"),
        (7, b"\x1b[\x1a"),
        (7, b"\x1b]q\x18"),
        (7, b"\x1bX\x1b\x1a"),
        (7, b"\x1b"),
    ],
    "ranges": [
        (1, b" ~"),
        (2, b"\x7f"),
        (1, b"\x80\x9b\xff"),
        (4, b"\x1b[?@"),
        (4, b"\x1b[\x7f\x80~"),
        (7, b"\x1b[;"),
    ],
    "strings": [
        (6, b"\x1b^\x1bq\x5c\x1b\x5c"),
        (6, b"\x1b_\x1b\x5c"),
        (6, b"\x1bX\x1b\x5c"),
        (7, b"\x1bPabc"),
    ],
    "text": [(1, "თბილისი 🚀".encode())],
}


def fixtures():
    for name, spans in GOLDENS.items():
        data = b"".join(part for _, part in spans)
        expected, end = [], 0
        for kind, part in spans:
            end += len(part)
            expected.append((kind, end))
        if list(events(data)) != expected:
            raise AssertionError(f"oracle disagrees with {name} golden")
        yield name, data

    rng = random.Random(20261219)
    fragments = [
        b"\x1b[",
        b"\x1b]",
        b"\x1bX",
        b"\x1b_",
        b"\x1bP",
        b"\x1b^",
        b"\x1b\x5c",
        b"\x07",
        b"\x18",
        b"\x1a",
        b"\x1b",
        b"\x1b\x1b",
        b"\r\n",
        b"\x7f",
        b"123;",
        b"\x1b[38;2;42;13;7m",
    ]
    mixed = b"".join(rng.choice(fragments) + rng.randbytes(rng.randrange(8)) for _ in range(8192))
    yield (
        "adversarial",
        (
            bytes(range(256))
            + b"\x1b]"
            + b"a" * 65536
            + b"\x1b\x5c"
            + mixed
            + b"\x1b["
            + b";" * 8193
        ),
    )
    for path in sorted(Path("traces").glob("*.bin")):
        yield path.name, path.read_bytes()


def compare(commands):
    if not commands:
        raise ValueError("no parsers configured")
    totals = {"event_dumps": 0, "events_compared": 0, "timed_checks": 0}
    report = {"parsers": list(commands), "fixtures": {}, "per_parser": totals}
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "case.bin"
        for name, data in fixtures():
            path.write_bytes(data)
            expected = [f"{kind} {end}".encode() for kind, end in events(data)]
            count, digest = signature(data)
            splits = len(data) + 1 if name == "dense" else 0
            chunks = [1, max(1, len(data))] if data else [1]
            if name not in GOLDENS:
                chunks.extend([2, 7, 31, 64, 4096, 8191])
            chunks.extend(-1 - i for i in range(splits))
            chunks = sorted(set(chunks))
            report["fixtures"][name] = {
                "bytes": len(data),
                "events": count,
                "digest": digest,
                "one_split_cases": splits,
                "event_dumps": len(chunks),
            }
            for parser, cmd in commands.items():
                for chunk in chunks:
                    actual = subprocess.check_output(
                        [*cmd, path, str(chunk), "0", "0"], timeout=60
                    ).splitlines()
                    if actual != expected:
                        first = next(
                            (i for i, (a, b) in enumerate(zip(actual, expected)) if a != b),
                            min(len(actual), len(expected)),
                        )
                        raise AssertionError(
                            f"{parser} {name} chunk {chunk} event {first}: "
                            f"got {actual[first : first + 1]}, expected {expected[first : first + 1]}"
                        )
                for chunk, reps, warm in [(4096, 1, 0), (7, 3, 2)]:
                    fields = subprocess.check_output(
                        [*cmd, path, str(chunk), str(reps), str(warm)], timeout=60
                    ).split()
                    desired = [count, digest, (digest * reps) & 0xFFFFFFFF]
                    if (
                        len(fields) != 4
                        or not math.isfinite(float(fields[0]))
                        or float(fields[0]) < 0
                        or list(map(int, fields[1:])) != desired
                    ):
                        raise AssertionError(
                            f"{parser} {name} timed check {chunk}: {fields} vs {desired}"
                        )
            totals["event_dumps"] += len(chunks)
            totals["events_compared"] += count * len(chunks)
            totals["timed_checks"] += 2
    return report


if __name__ == "__main__":
    print(json.dumps(compare(json.loads(Path("build/commands.json").read_text())), indent=2))
