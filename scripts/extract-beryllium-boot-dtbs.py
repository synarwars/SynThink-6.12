#!/usr/bin/env python3
"""Extract embedded FDT blobs from an Android boot v1 image's gzip kernel payload.

The boot image is read-only input. No flashing or device access is performed.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import struct
import sys
import zlib

ANDROID_MAGIC = b"ANDROID!"
FDT_MAGIC = b"\xd0\x0d\xfe\xed"


def read_fdt_root_strings(blob: bytes) -> tuple[str, list[str]]:
    if len(blob) < 40 or blob[:4] != FDT_MAGIC:
        raise ValueError("invalid FDT header")
    _magic, total, off_struct, off_strings, _off_rsv, version, _last, _boot, sz_strings, sz_struct = struct.unpack_from(
        ">10I", blob, 0
    )
    if total > len(blob) or version < 16:
        raise ValueError("unsupported or truncated FDT")
    if off_struct + sz_struct > total or off_strings + sz_strings > total:
        raise ValueError("FDT block outside totalsize")
    structure = blob[off_struct : off_struct + sz_struct]
    strings = blob[off_strings : off_strings + sz_strings]
    pos = 0
    depth = -1
    model = ""
    compatible: list[str] = []
    while pos + 4 <= len(structure):
        token = struct.unpack_from(">I", structure, pos)[0]
        pos += 4
        if token == 1:  # FDT_BEGIN_NODE
            end = structure.find(b"\0", pos)
            if end < 0:
                raise ValueError("unterminated FDT node name")
            depth += 1
            pos = (end + 4) & ~3
        elif token == 2:  # FDT_END_NODE
            depth -= 1
        elif token == 3:  # FDT_PROP
            if pos + 8 > len(structure):
                raise ValueError("truncated FDT property")
            length, nameoff = struct.unpack_from(">II", structure, pos)
            pos += 8
            if nameoff >= len(strings) or pos + length > len(structure):
                raise ValueError("invalid FDT property bounds")
            name_end = strings.find(b"\0", nameoff)
            if name_end < 0:
                raise ValueError("unterminated FDT property name")
            name = strings[nameoff:name_end].decode("ascii", "replace")
            value = structure[pos : pos + length]
            pos = (pos + length + 3) & ~3
            if depth == 0 and name in ("model", "compatible"):
                values = [v.decode("ascii", "replace") for v in value.split(b"\0") if v]
                if name == "model" and values:
                    model = values[0]
                elif name == "compatible":
                    compatible = values
        elif token == 4:  # FDT_NOP
            continue
        elif token == 9:  # FDT_END
            break
        else:
            raise ValueError(f"unknown FDT token {token}")
    return model, compatible


def find_fdt_blobs(data: bytes) -> list[tuple[int, bytes]]:
    found: list[tuple[int, bytes]] = []
    cursor = 0
    while True:
        offset = data.find(FDT_MAGIC, cursor)
        if offset < 0:
            break
        cursor = offset + 4
        if offset + 8 > len(data):
            continue
        total = struct.unpack_from(">I", data, offset + 4)[0]
        if total < 40 or offset + total > len(data):
            continue
        blob = data[offset : offset + total]
        try:
            read_fdt_root_strings(blob)
        except ValueError:
            continue
        found.append((offset, blob))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boot_image", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("beryllium-boot-dtbs"))
    args = parser.parse_args()

    image = args.boot_image.read_bytes()
    if len(image) < 48 or image[:8] != ANDROID_MAGIC:
        raise SystemExit("Input is not an Android boot image")
    kernel_size = struct.unpack_from("<I", image, 8)[0]
    page_size = struct.unpack_from("<I", image, 36)[0]
    header_version = struct.unpack_from("<I", image, 40)[0]
    if header_version != 1 or page_size < 2048 or page_size & (page_size - 1):
        raise SystemExit(f"Expected Android boot header v1; got version={header_version}, page={page_size}")
    kernel_start = page_size
    kernel_end = kernel_start + kernel_size
    if kernel_end > len(image):
        raise SystemExit("Kernel payload extends beyond boot image")
    kernel_payload = image[kernel_start:kernel_end]
    inflater = zlib.decompressobj(31)
    try:
        inflater.decompress(kernel_payload)
        inflater.flush()
    except zlib.error as exc:
        raise SystemExit(f"Kernel payload is not a valid gzip stream: {exc}")
    trailing = inflater.unused_data
    if not trailing:
        raise SystemExit("No bytes follow the first gzip member; no appended FDT area found")

    candidates = find_fdt_blobs(trailing)
    if not candidates:
        raise SystemExit("No valid embedded FDT blobs found after the gzip kernel stream")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for index, (offset, blob) in enumerate(candidates):
        model, compatible = read_fdt_root_strings(blob)
        digest = hashlib.sha256(blob).hexdigest()
        path = args.output_dir / f"embedded-{index:02d}.dtb"
        path.write_bytes(blob)
        compat = ", ".join(compatible)
        line = f"{index}\t0x{offset:x}\t{len(blob)}\t{digest}\t{model}\t{compat}\t{path}"
        manifest.append(line)
        print(line)
    (args.output_dir / "MANIFEST.tsv").write_text(
        "index\toffset_in_gzip_trailing_data\tsize\tsha256\tmodel\tcompatible\tfile\n"
        + "\n".join(manifest)
        + "\n",
        encoding="utf-8",
    )
    print(f"Extracted {len(candidates)} FDT blobs to {args.output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
