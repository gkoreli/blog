// The tokenizer's ground state treats DEL like the other single-byte controls.
use vstd::prelude::*;

verus! {

spec fn control(b: u8) -> bool {
    b < 32 || b == 127
}

// The half-open range [start, end) contains only text. At end, either a
// control byte follows, or this chunk ran out.
spec fn boundary(input: &[u8], start: usize, stop: usize, end: usize) -> bool {
    &&& start <= end <= stop <= input.len()
    &&& forall|k: int| #![auto] start <= k < end ==> !control(input[k])
    &&& end < stop ==> control(input[end as int])
}

fn scan(input: &[u8], start: usize, stop: usize) -> (end: usize)
    requires start <= stop <= input.len(),
    ensures boundary(input, start, stop, end),
{
    let mut i = start;
    while i < stop
        invariant
            start <= i <= stop <= input.len(),
            forall|k: int| #![auto] start <= k < i ==> !control(input[k]),
        decreases stop - i,
    {
        let b = input[i];
        if b < 32 || b == 127 {
            return i;
        }
        i += 1;
    }
    i
}

// Compare a single scan with a scan that may resume after one arbitrary cut.
pub fn compare(input: &[u8], cut: usize) -> (ends: (usize, usize))
    requires cut <= input.len(),
    ensures ends.0 == ends.1,
{
    let n = input.len();
    let whole = scan(input, 0, n);
    let prefix = scan(input, 0, cut);
    let split = if prefix == cut { scan(input, cut, n) } else { prefix };
    assert(boundary(input, 0, n, split));
    if split < whole {
        assert(!control(input[split as int]));
    }
    if whole < split {
        assert(!control(input[whole as int]));
    }
    (whole, split)
}
}

fn main() {
    let input = [b'A', 127, b'B'];
    let (whole, split) = compare(&input, 1);
    println!("whole={whole}, split={split}");
}
