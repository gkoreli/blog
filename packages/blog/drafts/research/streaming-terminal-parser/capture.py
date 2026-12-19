"""Generate three real PTY byte streams from public synthetic fixtures on Linux."""

import errno
import os
import pty
import select
import signal
import tempfile
import termios
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent / "traces"


def bindings(updated):
    rows = ["export const commands = {"]
    for i in range(600):
        label = "Preview" if updated and i % 4 != 0 else "Open"
        rows.append(f'  action_{i:04}: {{ label: "{label} file {i:04}", enabled: true }},')
    return "\n".join([*rows, "} as const;", ""])


def warnings():
    return "".join(
        f"int contains_{i:03}(int index, unsigned count) {{\n"
        f"    int limit = {i};\n"
        "    return index < count;\n"
        "}\n"
        for i in range(140)
    )


def capture(folder, argv, *, keys=(), expected=0, read_sizes=None):
    """Drain the PTY between actions, keeping only bytes written by the slave."""
    env = {
        "HOME": str(folder),
        "TMPDIR": str(folder),
        "LC_ALL": "C",
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "TERM": "xterm-256color",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_ATTR_NOSYSTEM": "1",
        "GIT_CEILING_DIRECTORIES": str(folder.parent),
    }
    pid, fd = pty.fork()
    if pid == 0:
        try:
            os.chdir(folder)
            termios.tcsetwinsize(1, (28, 100))
            os.execvpe(argv[0], argv, env)
        except OSError:
            os._exit(127)
    output = bytearray()
    deadline = time.monotonic() + 20
    try:
        # Allow each redraw to finish before sending another key. The final
        # read waits for the child to close the PTY, even if the output pauses.
        for step, key in enumerate((b"", *keys)):
            if key:
                os.write(fd, key)
            start = len(output)
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError(argv)
                redrawn = step < len(keys) and len(output) > start
                timeout = min(0.05, remaining) if redrawn else remaining
                if not select.select([fd], [], [], timeout)[0]:
                    if redrawn:
                        break
                    raise TimeoutError(argv)
                try:
                    chunk = os.read(fd, 65536)
                except OSError as exc:
                    if exc.errno != errno.EIO:
                        raise
                    chunk = b""  # Linux PTYs signal slave close with EIO.
                if not chunk:
                    if step != len(keys):
                        raise RuntimeError(f"{argv[0]} exited early at step {step}")
                    break
                if read_sizes is not None:
                    read_sizes.append(len(chunk))
                output.extend(chunk)
    except BaseException:
        os.kill(pid, signal.SIGKILL)
        raise
    finally:
        os.close(fd)
        _, status = os.waitpid(pid, 0)
    if os.waitstatus_to_exitcode(status) != expected:
        raise RuntimeError(f"Unexpected exit status for {argv}")
    if any(token in output for token in (os.fsencode(folder), b"/tmp/", b"/home/", b"/workspace/")):
        raise ValueError("Unexpected local path in output")
    if not 20 * 1024 <= len(output) <= 200 * 1024:
        raise ValueError(f"Unexpected capture size {len(output)} for {argv}")
    return bytes(output)


def generate(*, read_sizes=None):
    def sizes(name):
        if read_sizes is None:
            return None
        read_sizes[name] = []
        return read_sizes[name]

    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        for version in ("before", "after"):
            (folder / version).mkdir()
            (folder / version / "commands.ts").write_text(bindings(version == "after"))
        (folder / "warnings.c").write_text(warnings())
        diff = capture(
            folder,
            [
                "git",
                "--no-pager",
                "diff",
                "--no-index",
                "--color=always",
                "--no-ext-diff",
                "--abbrev=7",
                "--",
                "before",
                "after",
            ],
            expected=1,
            read_sizes=sizes("git-diff"),
        )
        gcc = capture(
            folder,
            [
                "gcc",
                "-std=c11",
                "-Wall",
                "-Wextra",
                "-fsyntax-only",
                "-fdiagnostics-color=never",
                "-fdiagnostics-urls=never",
                "-fmessage-length=0",
                "warnings.c",
            ],
            read_sizes=sizes("gcc"),
        )
        # Page down, search for an unseen command, page back up, exit.
        keys = [b"\x16"] * 16 + [b"\x17", b"action_0520", b"\r"] + [b"\x19"] * 15 + [b"\x18"]
        nano = capture(
            folder / "after",
            [
                "nano",
                "--ignorercfiles",
                "--view",
                "--linenumbers",
                "commands.ts",
            ],
            keys=keys,
            read_sizes=sizes("nano"),
        )
        if diff.count(b"\x1b[32m+") < 450 or diff.count(b"\x1b[31m-") < 450:
            raise ValueError("Missing colored edits")
        if gcc.count(b"warning:") != 280 or b"\x1b" in gcc:
            raise ValueError("Expected 280 uncolored warnings")
        if b"Search:" not in nano or b"not found" in nano or b"\x1b[?1049l" not in nano:
            raise ValueError("Unexpected nano interaction")
        return {"git-diff.bin": diff, "nano.bin": nano, "gcc.bin": gcc}


if __name__ == "__main__":
    first, second = generate(), generate()
    for name, data in first.items():
        if data != second[name]:
            raise ValueError(f"{name} changed between runs, no files written")
    OUT.mkdir(exist_ok=True)
    for name, data in first.items():
        (OUT / name).write_bytes(data)
        esc = data.count(b"\x1b")
        print(
            f"{name:14} {len(data):6} bytes {esc:5} ESC bytes {1024 * esc / len(data):6.2f} ESC/KiB"
        )
