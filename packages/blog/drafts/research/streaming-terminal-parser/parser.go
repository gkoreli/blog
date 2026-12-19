package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"time"
)

type kind uint8

const (
	ground kind = iota
	text
	control
	escape
	csi
	osc
	controlString
	incomplete
)

type eventSink struct {
	trace  *bufio.Writer
	count  int
	digest uint32
}

func (s *eventSink) emit(k kind, end int) {
	s.count++
	s.digest = (s.digest^uint32(end))*16777619 ^ uint32(k)
	if s.trace != nil {
		s.writeEvent(k, end)
	}
}

func (s *eventSink) writeEvent(k kind, end int) {
	fmt.Fprintln(s.trace, k, end)
}

type tokenizer struct {
	offset int
	state  kind
	sawESC bool
}

func (p *tokenizer) feed(chunk []byte, out *eventSink) {
	state, sawESC := p.state, p.sawESC
	for i, b := range chunk {
		pos := p.offset + i
		if state == ground || state == text {
			if b >= 32 && b != 127 {
				state = text
				continue
			}
			if state == text {
				out.emit(text, pos)
			}
			if b == 27 {
				state = escape
			} else {
				out.emit(control, pos+1)
				state = ground
			}
			continue
		}

		if b == 24 || b == 26 {
			out.emit(incomplete, pos+1)
			state, sawESC = ground, false
			continue
		}
		switch state {
		case escape, csi:
			if b == 27 {
				// The new ESC belongs to the next token.
				out.emit(incomplete, pos)
				state = escape
			} else if state == csi {
				if b >= 64 && b <= 126 {
					out.emit(csi, pos+1)
					state = ground
				}
			} else {
				switch b {
				case '[':
					state = csi
				case ']':
					state = osc
				case 'P', 'X', '^', '_':
					state = controlString
				default:
					out.emit(escape, pos+1)
					state = ground
				}
			}
		case osc, controlString:
			if (state == osc && b == 7) || (sawESC && b == '\\') {
				out.emit(state, pos+1)
				state = ground
			}
			sawESC = b == 27
		}
	}
	p.offset += len(chunk)
	p.state, p.sawESC = state, sawESC
}

func (p *tokenizer) finish(out *eventSink) {
	if p.state == text {
		out.emit(text, p.offset)
	} else if p.state != ground {
		out.emit(incomplete, p.offset)
	}
	p.state, p.sawESC = ground, false
}

func pass(input []byte, chunk int, trace *bufio.Writer) eventSink {
	var parser tokenizer
	out := eventSink{trace: trace, digest: 2166136261}
	if chunk < 0 {
		split := -(chunk + 1)
		parser.feed(input[:split], &out)
		parser.feed(input[split:], &out)
	} else {
		for len(input) > 0 {
			n := min(len(input), chunk)
			parser.feed(input[:n], &out)
			input = input[n:]
		}
	}
	parser.finish(&out)
	return out
}

func usage() {
	fmt.Fprintln(os.Stderr, "usage: parser FILE CHUNK REPS WARM")
	os.Exit(2)
}

func main() {
	if len(os.Args) != 5 {
		usage()
	}
	chunk, e1 := strconv.Atoi(os.Args[2])
	reps, e2 := strconv.Atoi(os.Args[3])
	warm, e3 := strconv.Atoi(os.Args[4])
	if e1 != nil || e2 != nil || e3 != nil || chunk == 0 || reps < 0 || warm < 0 {
		usage()
	}
	input, err := os.ReadFile(os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	if chunk < -len(input)-1 {
		usage()
	}
	if reps == 0 {
		trace := bufio.NewWriter(os.Stdout)
		pass(input, chunk, trace)
		if err := trace.Flush(); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	for range warm {
		pass(input, chunk, nil)
	}
	var last eventSink
	var sum uint32
	start := time.Now()
	for range reps {
		last = pass(input, chunk, nil)
		sum += last.digest
	}
	elapsed := time.Since(start)
	fmt.Println(elapsed.Nanoseconds(), last.count, last.digest, sum)
}
