use std::{env, fs, hint::black_box, time::Instant};

const TEXT: u32 = 1;
const CONTROL: u32 = 2;
const ESCAPE: u32 = 3;
const CSI: u32 = 4;
const OSC: u32 = 5;
const STRING: u32 = 6;
const INCOMPLETE: u32 = 7;
const ESC: u8 = 27;

struct Sink<const TRACE: bool> {
    count: usize,
    digest: u32,
}

impl<const TRACE: bool> Sink<TRACE> {
    fn new() -> Self {
        Self { count: 0, digest: 2166136261 }
    }

    #[inline(always)]
    fn emit(&mut self, kind: u32, end: usize) {
        if TRACE {
            println!("{kind} {end}");
        }
        self.count += 1;
        self.digest = (self.digest ^ end as u32).wrapping_mul(16777619) ^ kind;
    }
}

#[derive(Clone, Copy, Default, PartialEq)]
enum State {
    #[default]
    Ground,
    Escape,
    Csi,
    Osc,
    String,
}

#[derive(Default)]
struct Parser {
    state: State,
    offset: usize,
    start: usize,
    after_esc: bool,
}

impl Parser {
    #[inline(always)]
    fn feed<const TRACE: bool>(&mut self, bytes: &[u8], sink: &mut Sink<TRACE>) {
        use State::*;
        for (index, &byte) in bytes.iter().enumerate() {
            let pos = self.offset + index;
            let kind = match self.state {
                Ground => {
                    if byte >= 32 && byte != 127 {
                        continue;
                    }
                    if pos > self.start {
                        sink.emit(TEXT, pos);
                    }
                    if byte == ESC {
                        self.start = pos;
                        self.state = Escape;
                        continue;
                    }
                    CONTROL
                }
                Escape | Csi if byte == ESC => {
                    sink.emit(INCOMPLETE, pos);
                    self.start = pos;
                    self.state = Escape;
                    continue;
                }
                _ if byte == 24 || byte == 26 => INCOMPLETE,
                Escape => {
                    self.after_esc = false;
                    match byte {
                        b'[' => self.state = Csi,
                        b']' => self.state = Osc,
                        b'P' | b'X' | b'^' | b'_' => self.state = String,
                        _ => self.state = Ground,
                    }
                    if self.state != Ground {
                        continue;
                    }
                    ESCAPE
                }
                Csi => {
                    if !(64..=126).contains(&byte) {
                        continue;
                    }
                    CSI
                }
                Osc | String => {
                    let st = self.after_esc && byte == b'\\';
                    if !st && !(self.state == Osc && byte == 7) {
                        self.after_esc = byte == ESC;
                        continue;
                    }
                    if self.state == Osc { OSC } else { STRING }
                }
            };
            sink.emit(kind, pos + 1);
            self.start = pos + 1;
            self.state = Ground;
        }
        self.offset += bytes.len();
    }

    #[inline(always)]
    fn finish<const TRACE: bool>(self, sink: &mut Sink<TRACE>) {
        if self.start < self.offset {
            let kind = if self.state == State::Ground { TEXT } else { INCOMPLETE };
            sink.emit(kind, self.offset);
        }
    }
}

fn pass<const TRACE: bool>(data: &[u8], chunk: isize) -> Sink<TRACE> {
    let mut parser = Parser::default();
    let mut sink = Sink::new();
    if chunk < 0 {
        let (left, right) = data.split_at(chunk.unsigned_abs() - 1);
        parser.feed(left, &mut sink);
        parser.feed(right, &mut sink);
    } else {
        for bytes in data.chunks(chunk as usize) {
            parser.feed(bytes, &mut sink);
        }
    }
    parser.finish(&mut sink);
    sink
}

fn main() {
    let args: Vec<_> = env::args().collect();
    let data = fs::read(&args[1]).expect("read input");
    let chunk: isize = args[2].parse().expect("CHUNK");
    let reps: usize = args[3].parse().expect("REPS");
    let warm: usize = args[4].parse().expect("WARM");
    assert_ne!(chunk, 0);
    if reps == 0 {
        pass::<true>(&data, chunk);
        return;
    }
    for _ in 0..warm {
        black_box(pass::<false>(black_box(&data), chunk));
    }
    let mut last = Sink::new();
    let mut sum = 0_u32;
    let start = Instant::now();
    for _ in 0..reps {
        last = pass::<false>(black_box(&data), chunk);
        sum = sum.wrapping_add(last.digest);
    }
    let nanos = start.elapsed().as_nanos();
    println!("{nanos} {} {} {sum}", last.count, last.digest);
}
