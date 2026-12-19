"""Fresh project directories with warm installed SDKs and isolated per-user caches."""

import os
import random
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from build import MODE, compile_program
from check import signature


def run():
    print("round,engine,ns", flush=True)
    names = ["rust", "go", "scriptc", "bun-jit", "bun-aot"]
    rng = random.Random(191226)
    fixture = Path("traces/git-diff.bin").resolve()
    base = Path.cwd()
    for r in range(1, 4):
        rng.shuffle(names)
        for name in names:
            src = Path("parser." + MODE[name])
            with tempfile.TemporaryDirectory(dir=base / "build") as tmp:
                shutil.copy(src, tmp)
                os.chdir(tmp)
                os.environ.update(
                    HOME=tmp, XDG_CACHE_HOME=tmp + "/cache", GOCACHE=tmp + "/go-cache"
                )
                start = time.perf_counter_ns()
                compile_program(name, src, Path("tokenize"))
                ns = time.perf_counter_ns() - start
                fields = subprocess.check_output(["./tokenize", fixture, "4096", "1", "0"]).split()
                assert tuple(map(int, fields[1:3])) == signature(fixture.read_bytes())
                os.chdir(base)
                print(f"{r},{name},{ns}", flush=True)


if __name__ == "__main__":
    run()
