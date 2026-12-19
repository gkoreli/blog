"""Derive two TS variants, moving the offset update and then skipping plain text runs."""


def per_feed(text):
    assert text.count("this.offset++;") == 1 and text.count("this.offset") == 10, text.count(
        "this.offset"
    )
    before, feed = text.split("    for (let i = start;")
    body, finish = feed.split("  }\n\n  finish(")
    body = body.replace("this.offset++;", "const pos = base + i + 1;").replace("this.offset", "pos")
    return (
        before
        + "    const base = this.offset - start;\n    for (let i = start;"
        + body
        + "    this.offset += end - start;\n  }\n\n  finish("
        + finish
    )


def scan(text):
    """Fast path for plain spans. Retain all control handling from the original."""
    before = """        if (b >= 32 && b !== 127) {
          this.text = true;
          continue;
        }"""
    after = """        if (b >= 32 && b !== 127) {
          this.text = true;
          while (i + 1 < end) {
            const next = bytes[i + 1]!;
            if (next < 32 || next === 127) break;
            i++;
          }
          continue;
        }"""
    assert text.count(before) == 1
    return text.replace(before, after)
