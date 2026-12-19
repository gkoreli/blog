"""Capture matched PTY controls for the Git and GCC traces in capture.py."""

import re
import tempfile
from pathlib import Path

from capture import OUT as TRACES
from capture import bindings, capture, warnings

OUT = Path(__file__).resolve().parent / "build" / "pairs"
# Git emits SGR. GCC also emits erase-to-end-of-line (CSI K).
CSI = re.compile(rb"\x1b\[(?:[0-9;]*m|K)")


def check_pair(name, colored, plain):
    stripped, count = CSI.subn(b"", colored)
    if not count or b"\x1b" in plain or stripped != plain:
        raise ValueError(f"{name}: expected identical bytes after removing SGR and CSI K")


def generate():
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        for version in ("before", "after"):
            (folder / version).mkdir()
            (folder / version / "commands.ts").write_text(bindings(version == "after"))
        (folder / "warnings.c").write_text(warnings())
        git_plain = capture(
            folder,
            [
                "git",
                "--no-pager",
                "diff",
                "--no-index",
                "--color=never",
                "--no-ext-diff",
                "--abbrev=7",
                "--",
                "before",
                "after",
            ],
            expected=1,
        )
        gcc_color = capture(
            folder,
            [
                "gcc",
                "-std=c11",
                "-Wall",
                "-Wextra",
                "-fsyntax-only",
                "-fdiagnostics-color=always",
                "-fdiagnostics-urls=never",
                "-fmessage-length=0",
                "warnings.c",
            ],
        )
    check_pair("Git", (TRACES / "git-diff.bin").read_bytes(), git_plain)
    check_pair("GCC", gcc_color, (TRACES / "gcc.bin").read_bytes())
    return {"git-plain.bin": git_plain, "gcc-color.bin": gcc_color}


if __name__ == "__main__":
    first, second = generate(), generate()
    if first != second:
        raise ValueError("Control captures changed between runs, no files written")
    OUT.mkdir(exist_ok=True, parents=True)
    for filename, data in first.items():
        (OUT / filename).write_bytes(data)
        count = data.count(b"\x1b")
        erase = data.count(b"\x1b[K")
        print(
            f"{filename:14} {len(data):6} bytes {count - erase:5} SGR {erase:5} CSI K "
            f"{1024 * count / len(data):6.2f} ESC/KiB"
        )
