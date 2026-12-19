"""Audit the evidence files without invoking the compiler or executing programs."""

import csv
import json
from pathlib import Path

from mutations import CASES

runs = Path("runs")
hashes = set()
for name in ("byte-check", "byte-repeat"):
    data = json.loads((runs / (name + ".json")).read_text())
    assert data["omitted_del"] == {"unchecked_exit": 1, "rejected": "control-returns"}
    assert len(data["runs"]) == 3
    for row in data["runs"]:
        assert row["exit"] == 0 and row["bytes"] == 63376
        assert set(row["seconds"]) == {"bodies", "theorem", "verdict"}
        assert all(t > 0 for t in row["seconds"].values())
        hashes.add(row["sha256"])
assert hashes == {"f398ce3fb220f05465211f61e342424e1bd6484fe6c44a235fd8d5c1d492e33e"}
asm = (runs / "byte-loop.txt").read_text()
assert all(x in asm for x in ("call", "<app::control>:", "$0xff", "$0x7f", "$0x20"))
with (runs / "mutations.csv").open() as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == len(CASES)
linked = []
for (case, goal, offset), row in zip(CASES, rows, strict=True):
    assert row["case"] == case and int(row["unchecked_exit"]) == offset
    assert row["theorem"] == (goal or "accepted") and int(row["theorem_ns"]) > 0
    if row["verdict_exit"]:
        assert not goal and int(row["verdict_exit"]) == offset and int(row["verdict_ns"]) > 0
        linked.append(case)
    else:
        assert not row["verdict_ns"]
print("Six matching classifier builds, one negative control per batch, seven scanner cases.")
print("Scanner verdicts", linked)
assert linked == ["explicit", "method", "all-follow", "split"]
with (runs / "initial.csv").open() as stream:
    first = list(csv.DictReader(stream))
for row, prior in zip(rows, first, strict=True):
    assert all(row[k] == prior[k] for k in ("case", "theorem", "unchecked_exit", "verdict_exit"))
    assert (len(row["verdict_sha256"]) == 64) == bool(row["verdict_exit"])
osc = json.loads((runs / "osc.json").read_text())
assert osc["checked_exit"] == 2 and osc["dropped_esc"] == {
    "unchecked_exit": 0,
    "rejected": "pair-returns",
}
assert len(osc["sha256"]) == 64
print("Both scanner passes agree. The OSC pair distinguished completion from a missing ESC.")
implicit = json.loads((runs / "implicit.json").read_text())
assert [(r["state"], r["contract"], r["caller"], r["verdict_exit"]) for r in implicit] == [
    ("forgot", "none", "esc", 0),
    ("forgot", "feed-only", "esc", 0),
    ("forgot", "pair", "esc", None),
    ("preserved", "pair", "esc", 2),
    ("forgot", "pair", "ab", None),
    ("preserved", "pair", "ab", 0),
]
for row in implicit:
    if row["verdict_exit"] is None:
        assert row["counterexample"] == [27, 92, 2, 0] and row["theorem"] == "rejected"
    else:
        assert row["counterexample"] is None and row["theorem"] == "accepted"
print("The failing byte pair was the same for both callers.")
