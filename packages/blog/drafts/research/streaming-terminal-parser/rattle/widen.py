"""Inject the block scans just before the existing scalar tail. No change to the sink."""

import subprocess as sp
from pathlib import Path

from prepare import command

WORD = """                        while bytes.len() - index >= 8 {
                            let block = u64::from_le_bytes(bytes[index..index+8].try_into().unwrap());
                            let low = block & 0x7f7f7f7f7f7f7f7f;
                            let small = !(low + 0x6060606060606060);
                            let del = low + 0x0101010101010101;
                            let mask = (small | del) & !block & 0x8080808080808080;
                            if mask != 0 {
                                index += (mask.trailing_zeros() / 8) as usize;
                                continue 'feed;
                            }
                            index += 8;
                        }
"""
SIMD = """                        while bytes.len() - index >= WIDTH {
                            let block = u8xWIDTH::from_slice(&bytes[index..]);
                            let controls = block.simd_lt(u8xWIDTH::splat(32))
                                | block.simd_eq(u8xWIDTH::splat(127));
                            let bits = controls.to_bitmask() as u32;
                            if bits != 0 {
                                index += bits.trailing_zeros() as usize;
                                continue 'feed;
                            }
                            index += WIDTH;
                        }
"""
# The same read-schedule protocol as the parent experiment. Pass CHUNK=0 for its
# packed stream, with a four-byte header length followed by little-endian u16s.
PACKED = """    if chunk == 0 {
        let mut pos = 4 + u32::from_le_bytes(data[..4].try_into().unwrap()) as usize;
        for pair in data[4..pos].chunks_exact(2) {
            let n = pair[0] as usize + 256 * pair[1] as usize;
            parser.feed(&data[pos..pos+n], &mut sink);
            pos += n;
        }
    } else if chunk < 0 {"""
VARIANTS = ("scalar", "word8", "simd16", "simd32")


def source(variant):
    text = Path("scan.rs").read_text()
    text = text.replace("    if chunk < 0 {", PACKED).replace("    assert_ne!(chunk, 0);\n", "")
    if variant == "scalar":
        return text
    if variant == "word8":
        word = WORD
    else:
        width = variant.removeprefix("simd")
        word = SIMD.replace("WIDTH", width)
        text = "use std::simd::{cmp::{SimdPartialEq, SimdPartialOrd}, u8x" + width + "};\n" + text
    tail = "                        while index < bytes.len() {"
    assert text.count(tail) == 1
    return text.replace(
        "        while index < bytes.len() {", "        'feed: while index < bytes.len() {", 1
    ).replace(tail, word + tail)


if __name__ == "__main__":
    for variant in VARIANTS:
        file = Path(variant + ".rs")
        file.write_text(source(variant))
        sp.run(command(str(file), "bin/" + variant, "-O3", "--no-fallback"), check=True)
