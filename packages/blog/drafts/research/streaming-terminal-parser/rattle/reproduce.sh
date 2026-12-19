#!/usr/bin/env bash
# Run this from a full blog clone. Never fetch or install a compiler here.
set -euo pipefail
cd "$(dirname "$0")"
mode=${1:-runtime}
case "$mode" in
    runtime|bytes|scanners|verdict|smoke|width) ;;
    *) echo "Choose runtime, bytes, scanners, verdict, width or smoke." >&2; exit 2 ;;
esac
src=$(realpath "${RATTLE_SRC:?Set RATTLE_SRC to Anthropic repository root}")
exe=$(realpath "${RATTLE_BIN:?Set RATTLE_BIN to the Rattle executable}")
rust=$(rustc --print sysroot)
repo=$(git rev-parse --show-toplevel)
test "$(git -C "$src" rev-parse HEAD)" = 3237c1496bb7566637d2bacf51c67d8c984d4e56
git -C "$src" diff --exit-code HEAD -- rattle antt x86-model >/dev/null
echo "f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0  $exe" | sha256sum -c -
run=$(mktemp -d)
echo "Working directory $run"
cp -R ./*.py allbytes prefix split osc "$run/"
cp ../{check,capture,pairs,holdout,bench}.py ../read-sizes.json ../parser.rs ../scan-rust.patch ../meter.c "$run/"
cd "$run"
mkdir -p bin extra build runs

# The upstream checkout is read-only. Only the temporary run directory is writable on the host.
box() {
    unshare -Urn bwrap --die-with-parent --new-session --unshare-pid --unshare-ipc \
        --unshare-uts --clearenv --setenv PATH /usr/bin --setenv HOME /tmp --setenv LC_ALL C \
        --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
        --ro-bind /usr/bin/mawk /etc/alternatives/awk --proc /proc --dev /dev --tmpfs /tmp \
        --ro-bind "$src/rattle" /src --ro-bind "$src/antt" /antt --ro-bind "$src/x86-model" /x86-model \
        --ro-bind "$exe" /rattle --ro-bind "$rust" /rust --bind "$run" /work --chdir /work \
        -- /usr/bin/python3 "$@"
}

if [[ $mode == runtime || $mode == width || $mode == smoke ]]; then
    python3 capture.py
    python3 pairs.py
    cp build/pairs/*.bin extra/
    echo '{}' >build/commands.json
    python3 - "$repo" <<'PY'
from pathlib import Path
import holdout
for key, data in holdout.get_inputs().items():
    Path("extra", key+".bin").write_bytes(data)
PY
    patch --batch -s -o scan.rs parser.rs scan-rust.patch
    gcc -O2 meter.c -o bin/meter
    rustc -O --edition=2024 -Cstrip=symbols parser.rs -o bin/rust
    cp scan.rs build/scan.rs
    rustc -O --edition=2024 -Cstrip=symbols build/scan.rs -o bin/rust-scan
    box library.py
    if [[ $mode == width ]]; then
        box widen.py
        for cpu in 8 3; do box latency.py "$cpu"; done
        for cpu in 8 3; do box replay_wide.py "$cpu"; done
        box width_report.py >WIDTH.md
        echo "Results in $run/WIDTH.md"
        exit 0
    fi
    box prepare.py
    if [[ $mode == smoke ]]; then
        box -c "import compare; print(compare.verify())"
        exit 0
    fi
    for cpu in 8 3; do
        box compare.py "$cpu"
        box edits.py "$cpu"
    done
    for cpu in 8 3; do box edits.py "$cpu" --loops; done
    box report.py >RESULTS.md
else
    if [[ $mode != bytes ]]; then box library.py; fi
    box checklogic.py
    if [[ $mode != scanners ]]; then box -c 'import theorems; theorems.linux_logic()'; fi
    if [[ $mode == bytes ]]; then
        box bytecheck.py
        box osc_check.py
        box implicit.py
    else
        box -c 'import theorems; theorems.library("core","contracts")'
        if [[ $mode == scanners ]]; then
            box mutations.py --theorem-only
        else
            box selected.py
            box mutations.py
        fi
    fi
fi
echo "Evidence in $run/runs"
