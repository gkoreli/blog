import { readFileSync } from "node:fs";

// The same file runs on Node, Bun JIT, Bun AOT and scriptc.
class Sink {
  count = 0;
  digest = 2166136261;
  dump = false;

  emit(kind: number, end: number): void {
    this.count++;
    this.digest = (Math.imul(this.digest ^ end, 16777619) ^ kind) >>> 0;
    if (this.dump) console.log(kind, end);
  }
}

const GROUND = 0, ESC = 3, CSI = 4, OSC = 5, STR = 6;
const TEXT = 1, CONTROL = 2, INCOMPLETE = 7;

class Parser {
  state = GROUND;
  afterEsc = false;
  text = false;
  offset = 0;

  feed(bytes: Uint8Array, start: number, end: number, out: Sink): void {
    for (let i = start; i < end; i++) {
      const b = bytes[i]!;
      this.offset++;
      if (this.state === GROUND) {
        if (b >= 32 && b !== 127) {
          this.text = true;
          continue;
        }
        if (this.text) {
          out.emit(TEXT, this.offset - 1);
          this.text = false;
        }
        if (b === 27) this.state = ESC;
        else out.emit(CONTROL, this.offset);
      } else if (b === 24 || b === 26) {
        out.emit(INCOMPLETE, this.offset);
        this.state = GROUND;
        this.afterEsc = false;
      } else if (this.state === OSC || this.state === STR) {
        if ((this.state === OSC && b === 7) || (this.afterEsc && b === 92)) {
          out.emit(this.state, this.offset);
          this.state = GROUND;
        }
        this.afterEsc = b === 27;
      } else if (b === 27) {
        out.emit(INCOMPLETE, this.offset - 1);
        this.state = ESC;
      } else if (this.state === CSI) {
        if (b >= 64 && b <= 126) {
          out.emit(CSI, this.offset);
          this.state = GROUND;
        }
      } else if (b === 91) this.state = CSI;
      else if (b === 93) this.state = OSC;
      else if (b === 80 || b === 88 || b === 94 || b === 95) this.state = STR;
      else {
        out.emit(ESC, this.offset);
        this.state = GROUND;
      }
    }
  }

  finish(out: Sink): void {
    if (this.text) out.emit(TEXT, this.offset);
    if (this.state !== GROUND) out.emit(INCOMPLETE, this.offset);
  }
}

function replay(data: Uint8Array, chunk: number, dump: boolean): Sink {
  const parser = new Parser();
  const out = new Sink();
  out.dump = dump;
  if (chunk < 0) {
    const cut = -chunk - 1;
    parser.feed(data, 0, cut, out);
    parser.feed(data, cut, data.length, out);
  } else {
    for (let i = 0; i < data.length; i += chunk)
      parser.feed(data, i, Math.min(i + chunk, data.length), out);
  }
  parser.finish(out);
  return out;
}

function main(): void {
  const data: Uint8Array = readFileSync(process.argv[2]!);
  const chunk = Number(process.argv[3]);
  const reps = Number(process.argv[4]);
  const warm = Number(process.argv[5]);
  if (!Number.isInteger(chunk) || chunk === 0 || !Number.isInteger(reps) ||
      reps < 0 || !Number.isInteger(warm) || warm < 0 || -chunk > data.length + 1)
    throw new Error("Expected FILE CHUNK REPS WARM");
  if (reps === 0) {
    replay(data, chunk, true);
    return;
  }
  let out = new Sink();
  for (let i = 0; i < warm; i++) out = replay(data, chunk, false);
  let sum = 0;
  const start = performance.now();
  for (let i = 0; i < reps; i++) {
    out = replay(data, chunk, false);
    sum = (sum + out.digest) >>> 0;
  }
  const ns = Math.round((performance.now() - start) * 1e6);
  console.log(ns, out.count, out.digest, sum);
}

main();
