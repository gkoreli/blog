"""Record one PTY read schedule. Read boundaries can vary between runs."""

import json
from itertools import accumulate
from pathlib import Path

from capture import OUT, generate
from check import events


def check_schedule():
    stored = json.loads(Path(__file__).with_name("read-sizes.json").read_text())
    git = (OUT / "git-diff.bin").read_bytes()
    end = list(accumulate(stored["git-diff"]))[292]
    assert end == 74596 and git[end - 1 : end + 2] == b"\x1b[m"
    assert (4, end + 2) in events(git)
    for k, chunks in stored.items():
        assert min(chunks) > 0 and sum(chunks) == (OUT / (k + ".bin")).stat().st_size


def main():
    check_schedule()
    sizes = {}
    captures = generate(read_sizes=sizes)
    for filename, data in captures.items():
        chunks = sizes[Path(filename).stem]
        if data != (OUT / filename).read_bytes():
            raise ValueError(f"{filename} differs from the original trace")
        if not chunks or min(chunks) <= 0 or sum(chunks) != len(data):
            raise ValueError(f"Invalid read schedule for {filename}")
    # A new sample must never overwrite the schedule used for the article.
    Path("build").mkdir(exist_ok=True)
    Path("build/new-read-sizes.json").write_text(json.dumps(sizes) + "\n")


if __name__ == "__main__":
    main()
