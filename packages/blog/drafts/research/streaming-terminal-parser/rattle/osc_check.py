"""Drop the pending ESC between one-byte reads inside OSC and require a proof failure."""

import hashlib
import json
import shutil
import subprocess as sp
import sys
from pathlib import Path

out = Path("runs")
out.mkdir(exist_ok=True)
root = Path("osc-test")
root.mkdir()
bad = root / "forget"
shutil.copytree("osc", bad)
path = bad / "src/main.rt"
src = path.read_text()
assert src.count("feed(state == 1, b)") == 1
path.write_text(src.replace("feed(state == 1, b)", "feed(false, b)"))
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
        f"app={path}",
    ],
    check=True,
)
result = sp.run([bad / "unchecked"], check=False, timeout=5)
assert result.returncode == 0
p = sp.run(
    [sys.executable, "probe.py", bad, root / "rejected", "--bare", "--link"],
    capture_output=True,
    text=True,
    timeout=90,
    check=False,
)
log = p.stdout + p.stderr
if not (
    p.returncode
    and "pair-returns" in log
    and "goal does not follow" in log
    and not (root / "rejected/app").exists()
):
    raise AssertionError(log[:1900])
print(log[:700])
sp.run([sys.executable, "probe.py", "osc", root / "accepted", "--bare", "--link"], check=True)
binary = root / "accepted/app"
rc = sp.run([binary], check=False, timeout=5).returncode
assert rc == 2
info = {
    "checked_exit": rc,
    "bytes": binary.stat().st_size,
    "sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
    "dropped_esc": {"unchecked_exit": result.returncode, "rejected": "pair-returns"},
}
(out / "osc.json").write_text(json.dumps(info, indent=2) + "\n")
