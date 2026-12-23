#!/usr/bin/env python3
"""Validate and convert the beryllium Novatek NT36xxx Intel HEX firmware."""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path

EXPECTED_SIZE = 118784
VERSION_OFFSET = 0x1A000
VERSION_BAR_OFFSET = 0x1A001

def convert(source: Path) -> bytes:
    memory: dict[int, int] = {}
    address_base = 0
    eof_seen = False

    for line_number, raw_line in enumerate(source.read_text(encoding="ascii").splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if eof_seen:
            raise ValueError(f"{source}:{line_number}: data found after EOF")
        if not line.startswith(":"):
            raise ValueError(f"{source}:{line_number}: missing Intel HEX record marker")
        try:
            record = bytes.fromhex(line[1:])
        except ValueError as exc:
            raise ValueError(f"{source}:{line_number}: invalid hex record: {exc}") from exc
        if len(record) < 5:
            raise ValueError(f"{source}:{line_number}: truncated record")
        count = record[0]
        if len(record) != count + 5:
            raise ValueError(f"{source}:{line_number}: byte count mismatch")
        if sum(record) & 0xFF:
            raise ValueError(f"{source}:{line_number}: Intel HEX checksum mismatch")

        address = (record[1] << 8) | record[2]
        record_type = record[3]
        data = record[4:4 + count]

        if record_type == 0x00:
            absolute = address_base + address
            for offset, value in enumerate(data):
                location = absolute + offset
                if location in memory:
                    raise ValueError(f"{source}:{line_number}: overlapping data at 0x{location:x}")
                memory[location] = value
        elif record_type == 0x01:
            if count != 0 or address != 0:
                raise ValueError(f"{source}:{line_number}: malformed EOF record")
            eof_seen = True
        elif record_type == 0x02:
            if count != 2 or address != 0:
                raise ValueError(f"{source}:{line_number}: malformed extended-segment record")
            address_base = int.from_bytes(data, "big") << 4
        elif record_type == 0x04:
            if count != 2 or address != 0:
                raise ValueError(f"{source}:{line_number}: malformed extended-linear record")
            address_base = int.from_bytes(data, "big") << 16
        else:
            raise ValueError(f"{source}:{line_number}: unsupported record type 0x{record_type:02x}")

    if not eof_seen:
        raise ValueError(f"{source}: missing EOF record")
    if not memory:
        raise ValueError(f"{source}: no firmware data records")
    highest = max(memory)
    if min(memory) != 0 or highest + 1 != EXPECTED_SIZE or len(memory) != EXPECTED_SIZE:
        raise ValueError(
            f"{source}: expected contiguous 0x0..0x{EXPECTED_SIZE - 1:x} "
            f"({EXPECTED_SIZE} bytes), found min=0x{min(memory):x}, "
            f"max=0x{highest:x}, populated={len(memory)}"
        )
    image = bytes(memory[index] for index in range(EXPECTED_SIZE))
    if image[VERSION_OFFSET] + image[VERSION_BAR_OFFSET] != 0xFF:
        raise ValueError(
            f"{source}: firmware version complement invalid: "
            f"0x{image[VERSION_OFFSET]:02x}+0x{image[VERSION_BAR_OFFSET]:02x}"
        )
    return image

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    image = convert(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(image)
    print(
        f"PASS {args.input.name}: size={len(image)} "
        f"version=0x{image[VERSION_OFFSET]:02x} "
        f"sha256={hashlib.sha256(image).hexdigest()} -> {args.output}"
    )

if __name__ == "__main__":
    main()
