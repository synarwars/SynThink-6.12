#!/usr/bin/env python3
"""Expand one compiled beryllium panel DTB to the ArrowOS board/MSM ID matrix."""
from __future__ import annotations
import argparse
import struct
import sys
from pathlib import Path

MATRIX = (
    (0x3c, 0x20000, "p0-v2"),
    (0x3c, 0x20001, "p0-v21"),
    (0x3d, 0x20001, "p1-v21"),
    (0x3e, 0x20001, "p2-v21"),
    (0x45, 0x20001, "mp-v21"),
)
FDT_MAGIC = 0xD00DFEED

def locate_root_properties(blob: bytes):
    if len(blob) < 40:
        raise ValueError("short FDT")
    magic, total, off_struct, off_strings, _, _, _, _, size_strings, size_struct = struct.unpack_from(">10I", blob, 0)
    if magic != FDT_MAGIC or total != len(blob):
        raise ValueError("invalid FDT magic/totalsize")
    if off_struct + size_struct > total or off_strings + size_strings > total:
        raise ValueError("FDT block out of bounds")
    strings = blob[off_strings:off_strings + size_strings]
    end = off_struct + size_struct
    pos = off_struct
    depth = 0
    props = {}
    while pos + 4 <= end:
        token = struct.unpack_from(">I", blob, pos)[0]
        pos += 4
        if token == 1:
            nul = blob.find(b"\\0", pos, end)
            if nul < 0:
                raise ValueError("unterminated FDT node")
            pos = (nul + 4) & ~3
            depth += 1
        elif token == 2:
            depth -= 1
            if depth < 0:
                raise ValueError("FDT node underflow")
        elif token == 3:
            if pos + 8 > end:
                raise ValueError("truncated FDT property")
            length, nameoff = struct.unpack_from(">II", blob, pos)
            pos += 8
            if nameoff >= len(strings):
                raise ValueError("bad property name offset")
            nul = strings.find(b"\\0", nameoff)
            if nul < 0:
                raise ValueError("unterminated property name")
            name = strings[nameoff:nul].decode("ascii")
            data_off = pos
            if pos + length > end:
                raise ValueError("truncated property value")
            if depth == 1:
                props[name] = (data_off, blob[pos:pos + length])
            pos = (pos + length + 3) & ~3
        elif token == 4:
            continue
        elif token == 9:
            break
        else:
            raise ValueError(f"unknown FDT token {token}")
    return props

def expand(dtb: bytes, variant: str, outdir: Path):
    props = locate_root_properties(dtb)
    for key in ("qcom,board-id", "qcom,msm-id"):
        if key not in props or len(props[key][1]) != 8:
            raise ValueError(f"root {key} missing or not two cells")
    if struct.unpack(">II", props["qcom,board-id"][1]) != (0x45, 0):
        raise ValueError("base DTB board-id is not <0x45 0>")
    if struct.unpack(">II", props["qcom,msm-id"][1]) != (0x141, 0x20001):
        raise ValueError("base DTB msm-id is not <0x141 0x20001>")
    outdir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for board, msm, revision in MATRIX:
        out = bytearray(dtb)
        board_offset, _ = props["qcom,board-id"]
        msm_offset, _ = props["qcom,msm-id"]
        struct.pack_into(">II", out, board_offset, board, 0)
        struct.pack_into(">II", out, msm_offset, 0x141, msm)
        check = locate_root_properties(bytes(out))
        if struct.unpack(">II", check["qcom,board-id"][1]) != (board, 0):
            raise ValueError("board patch failed")
        if struct.unpack(">II", check["qcom,msm-id"][1]) != (0x141, msm):
            raise ValueError("MSM patch failed")
        name = f"sdm845-xiaomi-beryllium-{variant}-board-{board:02x}-msm-{msm:05x}-{revision}.dtb"
        path = outdir / name
        path.write_bytes(out)
        outputs.append(path)
    return outputs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dtb", required=True, type=Path)
    ap.add_argument("--variant", required=True, choices=("tianma", "ebbg"))
    ap.add_argument("--output-dir", required=True, type=Path)
    args = ap.parse_args()
    for path in expand(args.dtb.read_bytes(), args.variant, args.output_dir):
        print(f"PASS {path.name} ({path.stat().st_size} bytes)")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, struct.error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
