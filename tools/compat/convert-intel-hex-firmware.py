#!/usr/bin/env python3
"""Validate Intel HEX checksums and emit contiguous Novatek firmware binaries."""
import argparse
from pathlib import Path

def convert(src: Path, dst: Path) -> None:
    memory = {}
    upper = 0
    eof = False
    for line_no, raw in enumerate(src.read_text().splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if not line.startswith(":"):
            raise SystemExit(f"{src}:{line_no}: invalid Intel HEX record")
        rec = bytes.fromhex(line[1:])
        if len(rec) < 5 or len(rec) != rec[0] + 5 or sum(rec) & 255:
            raise SystemExit(f"{src}:{line_no}: length/checksum failure")
        count, addr, kind = rec[0], int.from_bytes(rec[1:3], "big"), rec[3]
        data = rec[4:4+count]
        if kind == 0:
            for off, value in enumerate(data):
                key = upper + addr + off
                if key in memory and memory[key] != value:
                    raise SystemExit(f"{src}:{line_no}: conflicting byte at {key:#x}")
                memory[key] = value
        elif kind == 1:
            eof = True
            break
        elif kind == 2:
            if count != 2:
                raise SystemExit(f"{src}:{line_no}: malformed extended segment address")
            upper = int.from_bytes(data, "big") << 4
        elif kind == 4:
            if count != 2:
                raise SystemExit(f"{src}:{line_no}: malformed extended linear address")
            upper = int.from_bytes(data, "big") << 16
        elif kind in (3, 5):
            if count != 4:
                raise SystemExit(f"{src}:{line_no}: malformed start-address record")
        else:
            raise SystemExit(f"{src}:{line_no}: unsupported record type {kind}")
    if not eof or not memory:
        raise SystemExit(f"{src}: missing EOF or data")
    lo, hi = min(memory), max(memory)
    if len(memory) != hi - lo + 1:
        raise SystemExit(f"{src}: non-contiguous firmware address map")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(bytes(memory[i] for i in range(lo, hi + 1)))
    print(f"{src.name}: {len(memory)} bytes -> {dst}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    a = p.parse_args()
    for name in ("novatek_nt36672_e10_hw01.fw", "novatek_nt36672_e10_hw02.fw"):
        convert(a.input_dir / (name + ".ihex"), a.output_dir / name)
if __name__ == "__main__":
    main()
