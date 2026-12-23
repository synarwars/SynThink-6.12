#!/usr/bin/env python3
"""Build a bootloader-style gzip-kernel + one appended beryllium FDT payload."""
from __future__ import annotations
import argparse
import hashlib
import struct
import sys
import zlib
from pathlib import Path

FDT_MAGIC = 0xD00DFEED

def parse_fdt(blob: bytes):
    if len(blob) < 40:
        raise ValueError("DTB is shorter than the FDT header")
    (magic, total, off_struct, off_strings, _rsv, _ver, _last, _cpu,
     size_strings, size_struct) = struct.unpack_from(">10I", blob)
    if magic != FDT_MAGIC or total != len(blob):
        raise ValueError("DTB magic or totalsize mismatch")
    if off_struct + size_struct > total or off_strings + size_strings > total:
        raise ValueError("DTB offsets exceed totalsize")
    strings = blob[off_strings:off_strings + size_strings]
    def prop_name(offset):
        if offset >= len(strings):
            raise ValueError("DTB property-name offset out of range")
        end = strings.find(b"\0", offset)
        if end < 0:
            raise ValueError("unterminated DTB property name")
        return strings[offset:end].decode("ascii")
    nodes, stack = {}, []
    pos, end = off_struct, off_struct + size_struct
    while pos + 4 <= end:
        token = struct.unpack_from(">I", blob, pos)[0]
        pos += 4
        if token == 1:  # FDT_BEGIN_NODE
            nul = blob.find(b"\0", pos, end)
            if nul < 0:
                raise ValueError("unterminated DTB node name")
            stack.append(blob[pos:nul].decode("ascii"))
            pos = (nul + 4) & ~3
            nodes["/" + "/".join(x for x in stack if x)] = {}
        elif token == 2:  # FDT_END_NODE
            if not stack:
                raise ValueError("unexpected FDT_END_NODE")
            stack.pop()
        elif token == 3:  # FDT_PROP
            if pos + 8 > end or not stack:
                raise ValueError("malformed DTB property")
            length, nameoff = struct.unpack_from(">II", blob, pos)
            pos += 8
            value = blob[pos:pos + length]
            if len(value) != length:
                raise ValueError("truncated DTB property")
            pos = (pos + length + 3) & ~3
            nodes["/" + "/".join(x for x in stack if x)][prop_name(nameoff)] = value
        elif token == 4:  # FDT_NOP
            continue
        elif token == 9:  # FDT_END
            break
        else:
            raise ValueError(f"unknown FDT token {token}")
    return nodes

def u32_cells(value: bytes, name: str):
    if len(value) % 4:
        raise ValueError(f"{name} is not a whole number of cells")
    return struct.unpack(">" + "I" * (len(value) // 4), value)

def string_list(value: bytes):
    return tuple(x.decode("ascii") for x in value.rstrip(b"\0").split(b"\0") if x)

def validate_dtb(dtb: bytes, variant: str):
    nodes = parse_fdt(dtb)
    root = nodes.get("/")
    if root is None:
        raise ValueError("missing FDT root")
    if u32_cells(root.get("qcom,board-id", b""), "qcom,board-id") != (69, 0):
        raise ValueError("board ID must be <69 0>")
    if u32_cells(root.get("qcom,msm-id", b""), "qcom,msm-id") != (321, 0x20001):
        raise ValueError("MSM ID must be <321 0x20001>")
    root_compat = string_list(root.get("compatible", b""))
    expected = {
        "tianma": ("xiaomi,beryllium", "novatek,nt36672a"),
        "ebbg": ("xiaomi,beryllium-ebbg", "ebbg,ft8719"),
    }[variant]
    if expected[0] not in root_compat:
        raise ValueError(f"root compatible missing {expected[0]}")
    if not any(expected[1] in string_list(p.get("compatible", b""))
               for p in nodes.values()):
        raise ValueError(f"panel compatible missing {expected[1]}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kernel-gz", required=True, type=Path)
    ap.add_argument("--raw-image", required=True, type=Path)
    ap.add_argument("--dtb", required=True, type=Path)
    ap.add_argument("--variant", required=True, choices=("tianma", "ebbg"))
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    gz, raw_expected, dtb = a.kernel_gz.read_bytes(), a.raw_image.read_bytes(), a.dtb.read_bytes()
    dec = zlib.decompressobj(31)
    raw = dec.decompress(gz) + dec.flush()
    if not dec.eof or dec.unused_data:
        raise SystemExit("Image.gz must be one complete gzip stream with no appended data")
    if raw != raw_expected:
        raise SystemExit("Image.gz does not decompress byte-for-byte to Image")
    validate_dtb(dtb, a.variant)
    payload = gz + dtb
    check = zlib.decompressobj(31)
    decoded = check.decompress(payload) + check.flush()
    if decoded != raw or check.unused_data != dtb:
        raise SystemExit("appended-FDT boundary verification failed")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_bytes(payload)
    print(f"PASS: {a.variant} Image.gz-dtb; kernel={len(gz)} DTB={len(dtb)} total={len(payload)}")
    print(f"SHA256: {hashlib.sha256(payload).hexdigest()}")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, struct.error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
