"""Draw the measured Rust/Go ordering for two colored Git streams."""

import csv
import json
from pathlib import Path
from statistics import median

base = Path("results")


def rates(stem, trace):
    n = json.loads((base / f"{stem}.json").read_text())["inputs"][trace]["bytes"]
    with (base / f"{stem}.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["trace"] == trace]

    def rate(name):
        values = [
            n * int(r["reps"]) * 1000 / int(r["parse_ns"]) for r in rows if r["engine"] == name
        ]
        assert len(values) == 9
        return round(median(values))

    return {k: (rate(k), rate(k + "-fast")) for k in ["rust", "go"]}


panels = [
    ("Colored diff", rates("matched", "git-diff")),
    ("Colored search", rates("holdout", "grep-color")),
]
parts = [
    """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 534" width="960" height="534" role="img" aria-labelledby="title desc">
<title id="title">Rust and Go trade places after a change to the text loop</title>
<desc id="desc">Go leads on both original loops. Rust leads on both scans. Median megabytes per second for Git diff and Git grep on one virtual CPU.</desc>
<rect width="960" height="534" fill="#faf9f6"/>
<style>text{font-family:Inter,Arial,sans-serif;font-variant-numeric:tabular-nums;fill:#122432}.title{font-size:29px;font-weight:700}.bold{font-size:22px;font-weight:700}.label{font-size:18px;fill:#435263}.number{font-size:21px;font-weight:700}</style>
<text x="32" y="48" class="title">The faster parser changed with the loop</text>
<text x="32" y="81" class="label">Median MB/s  ·  4 KiB feeds  ·  9 rounds  ·  higher is faster</text>
<path d="M480 112 V461" stroke="#d7dadd"/>"""
]

for j, (title, values) in enumerate(panels):
    x = 32 + 477 * j
    left, right = x + 99, x + 323
    parts.append(f'<text x="{x}" y="139" class="bold">{title}</text>')
    for value in (600, 900, 1200):
        y = 397 - (value - 600) * 0.332
        parts.append(f'<path d="M{left} {y} H{right}" stroke="#d8dddf" stroke-dasharray="4 4"/>')
    for name, color in [("go", "#006a80"), ("rust", "#b1421f")]:
        a, b = values[name]
        y1, y2 = [397 - (v - 600) * 0.332 for v in (a, b)]
        parts.append(f'<path d="M{left} {y1} L{right} {y2}" stroke="{color}" stroke-width="4"/>')
        for cx, cy in [(left, y1), (right, y2)]:
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{color}" />')
        for cx, cy, anchor, label in [
            (left - 14, y1, "end", f"{name.title()} {a:,}"),
            (right + 14, y2, "start", f"{b:,}"),
        ]:
            parts.append(
                f'<text x="{cx}" y="{cy + 7}" text-anchor="{anchor}" class="number" style="fill:{color}">{label}</text>'
            )
    for cx, label in [(left, "Original"), (right, "Text scan")]:
        parts.append(f'<text x="{cx}" y="445" text-anchor="middle" class="label">{label}</text>')
parts.append("""<path d="M32 476 H928" stroke="#d7dadd"/>
<text x="32" y="510" class="label">Git output on Linux x86-64  ·  Code and data at gkoreli/blog</text>
</svg>""")
print("\n".join(parts))
