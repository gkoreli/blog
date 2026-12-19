"""Ask which OSC mistake Rattle detects as we vary only the contracts and proof goals."""

import json
import re
import shutil
import subprocess as sp
import sys
from pathlib import Path

root = Path("implicit")
root.mkdir()
rows = []
for broken, contract, caller in [
    (True, "none", "esc"),
    (True, "feed-only", "esc"),
    (True, "pair", "esc"),
    (False, "pair", "esc"),
    (True, "pair", "ab"),
    (False, "pair", "ab"),
]:
    key = ("forgot" if broken else "preserved") + "-" + contract + "-" + caller
    app = root / key
    shutil.copytree("osc", app)
    src = app / "src/main.rt"
    code = src.read_text()
    if broken:
        code = code.replace("feed(state == 1, b)", "feed(false, b)")
    # No case says what main should return. It just calls pair on the two fixed bytes.
    code = code.replace("    ensures { result ≡ 2 }\n", "")
    if caller == "ab":
        code = code.replace("pair(27, 92)", "pair(65, 66)")
        assert "pair(27, 92)" not in code
    proof = app / "proofs/Lib.antt"
    terms = proof.read_text().split("pub main-returns")[0].replace(", main-returns-goal", "")
    if contract != "pair":
        code = code.replace("    ensures { result ≡ specs.pair a b }\n", "")
        terms = terms.split("pub pair-returns")[0].replace(", pair-returns-goal", "")
    if contract == "none":
        code = code.replace("    ensures { result ≡ specs.step after_esc b }\n", "")
        shutil.rmtree(app / "proofs")
        shutil.rmtree(app / "specs")
    else:
        proof.write_text(terms)
    assert "result ≡ 2" not in code
    src.write_text(code)
    out = app / "out"
    v = sp.run(
        [sys.executable, "probe.py", app, out, "--bare", "--link"],
        capture_output=True,
        text=True,
        check=False,
        timeout=90,
    )
    log = v.stdout + v.stderr
    print(key, log[:1800], flush=True)
    counterexample = None
    if broken and contract == "pair":
        assert (
            v.returncode
            and "pair-returns" in log
            and "goal does not follow" in log
            and not (out / "app").exists()
        )

        def value(term, log=log):
            return int(
                re.search(re.escape(chr(96) + term + chr(96)) + r" = `([0-9]+)`", log).group(1)
            )

        counterexample = [
            value(k)
            for k in (
                "known.args.a",
                "known.args.b",
                "pair known.args.a known.args.b",
                "known.if-state-ge2.value",
            )
        ]
        assert counterexample == [27, 92, 2, 0]
        rc = None
    else:
        assert v.returncode == 0
        rc = sp.run([out / "app"], timeout=5, check=False).returncode
        assert rc == (0 if broken or caller == "ab" else 2)
    rows.append(
        {
            "caller": caller,
            "counterexample": counterexample,
            "state": "forgot" if broken else "preserved",
            "contract": contract,
            "theorem": "rejected" if v.returncode else "accepted",
            "verdict_exit": rc,
        }
    )
Path("runs/implicit.json").write_text(json.dumps(rows, indent=2) + "\n")
