"""Build the logic used by the Rattle 3237c1496 theorem and verdict commands."""

import re
import resource
import subprocess as sp
import time
from pathlib import Path

src = Path("/src")
work = Path("checked")
platform = "RattleLinuxHost"


def logic():
    entries = {}
    package = (src / "bazel/BUILD.bazel").read_text()
    for key in ("compiler_logic", "stated_logic", "logic", "linux_logic"):
        section = package.split('name = "' + key + '",', 1)[1].split("\n)", 1)[0]
        for label, name in re.findall(r'"//([^"]+)": "([^"]+)"', section):
            label = {
                "antt:std": "antt/lib",
                "antt:native": "antt/lib/native",
                "antt:text": "antt/lib/native-text",
                "antt:reals": "antt/lib/reals",
            }.get(label, label.replace("antt:", "antt/port/"))
            folder = (
                src / label / "src"
                if label != "logic/linux/table"
                else work.absolute() / "table/src"
            )
            entries[name] = folder
    assert len(entries) > 35 and platform in entries
    return entries


def options(linux=False):
    args = ["--logic-hashes", work / ("linux.hashes" if linux else "base.hashes")]
    for name, folder in logic().items():
        if linux or name != platform:
            args.extend(["--logic", f"{name}={folder}"])
    return args


def run(args):
    name = args[1] + " " + str(args[args.index("--output") + 1])
    print(name, flush=True)
    t = time.monotonic()
    p = sp.run(args, check=False)
    print(
        name,
        "status",
        p.returncode,
        "seconds",
        round(time.monotonic() - t, 3),
        "max child KiB so far",
        resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        flush=True,
    )
    p.check_returncode()


def build():
    work.mkdir(exist_ok=True)
    sp.run(
        ["bash", "-ec", "source bootstrap/steps.sh; write_call_table /work/checked/table/src"],
        cwd=src,
        check=True,
    )
    buf = ""
    for name, folder in logic().items():
        if name == platform:
            (work / "base.hashes").write_text(buf)
        files = sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*.antt"))
        assert files, folder
        buf += sp.check_output(
            ["bash", src / "bazel/hash_library.sh", name, folder, *files], text=True
        )
    (work / "linux.hashes").write_text(buf)
    print("Built hashes for", len(logic()), "logic libraries", flush=True)
    run(
        [
            "/rattle",
            "logic",
            "--crate-name",
            "checked_logic",
            "--threads",
            "3",
            "--output",
            work / "logic",
            *options(),
        ]
    )


if __name__ == "__main__":
    build()
