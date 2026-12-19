"""Build a fresh x86-64 verdict and check all 256 bytes, with a DEL negative control."""

import hashlib
import json
import re
import shutil
import subprocess as sp
import sys
from pathlib import Path

out = Path("runs")
out.mkdir(exist_ok=True)
root = Path("byte-test")
root.mkdir()
bad = root / "omit-del"
shutil.copytree("allbytes", bad)
code = bad / "src/main.rt"
assert code.read_text().count(" || b == 127") == 1
code.write_text(code.read_text().replace(" || b == 127", ""))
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
        bad / "unchecked",
        "--crate-name",
        "app",
        f"app={code}",
    ],
    check=True,
)
assert sp.run([bad / "unchecked"], timeout=5, check=False).returncode == 1


def probe(source, folder):
    p = sp.run(
        [sys.executable, "probe.py", source, folder, "--bare", "--link"],
        capture_output=True,
        check=False,
        text=True,
        timeout=180,
    )
    return p.returncode, p.stdout + p.stderr


rc, log = probe(bad, root / "rejected")
if not (
    rc
    and "goal does not follow" in log
    and "control-returns" in log
    and not (root / "rejected/app").exists()
):
    raise AssertionError(log[:1400])
print(log[:460])
summary = []
for i in range(3):
    d = root / f"fresh-{i}"
    rc, log = probe("allbytes", d)
    if rc:
        raise AssertionError(log[:1400])
    print(log, flush=True)
    binary = d / "app"
    assert binary.is_file() and sp.run([binary], timeout=5, check=False).returncode == 0
    assert not any(p.stat().st_size for p in d.glob("*.axioms"))
    asm = (
        sp.check_output(["objdump", "-d", binary], text=True)
        .split("<app::main>:", 1)[1]
        .split("<_start>:", 1)[0]
        .rsplit("\n", 1)[0]
    )
    assert re.search(r"call\s+\w+ <app::control>", asm) and "cmp" in asm and "$0xff" in asm
    (out / "byte-loop.txt").write_text(asm.strip() + "\n")
    summary.append(
        {
            "exit": 0,
            "bytes": binary.stat().st_size,
            "sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "seconds": {
                step: float(sec)
                for step, sec in re.findall(
                    r"(bodies|theorem|verdict) \S+ status 0 seconds ([\d.]+)", log
                )
            },
        }
    )
assert len({s["sha256"] for s in summary}) == 1
(out / "byte-check.json").write_text(
    json.dumps(
        {"runs": summary, "omitted_del": {"unchecked_exit": 1, "rejected": "control-returns"}},
        indent=2,
    )
    + "\n"
)
