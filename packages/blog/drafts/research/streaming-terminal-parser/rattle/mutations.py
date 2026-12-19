"""Check independent regression expectations against deliberate edits to Rattle code and specs."""

import csv
import hashlib
import shutil
import subprocess as sp
import sys
import time
from pathlib import Path

# Errors must reach the named proof goal. A parse error or resource limit does not count.
CASES = [
    ("explicit", None, 1),
    ("method", None, 1),
    ("miss-del", "tail-preserved", 3),
    ("spec-follows", "returns", 3),
    ("all-follow", None, 3),
    ("split", None, 1),
    ("forget-offset", "returns", 0),
]


def fixture(folder, case):
    root = Path("split" if case in ("split", "forget-offset") else "prefix")
    for sub in ("proofs", "specs", "src"):
        shutil.copytree(root / sub, folder / sub)
    main = folder / "src/main.rt"
    spec = folder / "specs/Lib.antt"

    def replace(file, old, new):
        source = file.read_text()
        assert source.count(old) == 1
        file.write_text(source.replace(old, new))

    if case == "method":
        replace(main, "b < 32 || b == 127", "b.is_ascii_control()")
    if case in ("miss-del", "spec-follows", "all-follow"):
        replace(main, " || b == 127", "")
    if case in ("spec-follows", "all-follow"):
        replace(
            spec,
            "from Rattle.core.specs.Text.Char use is_ascii_control",
            "from native.Bool use ltb",
        )
        replace(spec, "is_ascii_control b", "ltb b 32")
    if case == "all-follow":
        replace(main, "result ≡ 1", "result ≡ 3")
    if case == "forget-offset":
        replace(main, "n + scan(b)", "scan(b)")


def execute(path, expect):
    v = sp.run([path], timeout=5, check=False)
    assert v.returncode == expect, (path, v.returncode, expect)
    return v.returncode


def check(folder, case, goal, expected, link):
    outputs = folder / "out"
    fixture(folder, case)
    exe = folder / "unchecked"
    sp.run(
        [
            "/rattle",
            "build",
            "--unproved",
            "-O3",
            "--no-fallback",
            "--threads",
            "2",
            "--output",
            exe,
            "--crate-name",
            "app",
            "--library-crates",
            "core",
            "core=lib/core.rti",
            f"app={folder}/src/main.rt,core",
        ],
        check=True,
    )
    actual = execute(exe, expected)
    t = time.monotonic_ns()
    p = sp.run(
        [sys.executable, "probe.py", folder, outputs],
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    theorem_ns = time.monotonic_ns() - t
    error = p.stdout + p.stderr
    checked = verdict_ns = sha = ""
    if goal:
        func = "scan" if case == "miss-del" else ("main" if case == "spec-follows" else "across")
        if not (
            p.returncode
            and f"error: `{func}` has goals" in error
            and f"goal {goal}," in error
            and not (outputs / "app.theorem").exists()
        ):
            raise AssertionError(error[:2000])
    else:
        if p.returncode or not (outputs / "app.theorem").is_file():
            raise AssertionError(error[:2000])
        if link:
            t = time.monotonic_ns()
            sp.run([sys.executable, "probe.py", folder, outputs, "--only-link"], check=True)
            verdict_ns = time.monotonic_ns() - t
            checked = execute(outputs / "app", expected)
            assert not any(p.stat().st_size for p in outputs.glob("*.axioms"))
            sha = hashlib.sha256((outputs / "app").read_bytes()).hexdigest()
    return [case, actual, goal or "accepted", theorem_ns, verdict_ns, checked, sha]


def run(link):
    root = Path("cases")
    root.mkdir()
    Path("runs").mkdir(exist_ok=True)
    with Path("runs/mutations.csv").open("w") as file:
        rows = csv.writer(file, lineterminator="\n")
        rows.writerow(
            [
                "case",
                "unchecked_exit",
                "theorem",
                "theorem_ns",
                "verdict_ns",
                "verdict_exit",
                "verdict_sha256",
            ]
        )
        for case, goal, expected in CASES:
            row = check(root / case, case, goal, expected, link)
            print(row, flush=True)
            rows.writerow(row)
            file.flush()


if __name__ == "__main__":
    run("--theorem-only" not in sys.argv)
