#!/usr/bin/env python3
"""Repack the captured beryllium Android boot header v1 with a new kernel payload.

Preserves the exact ROM ramdisk, cmdline, load addresses and header layout.
Requires a vbmeta image whose signed flags disable boot verification; never edits vbmeta.
"""
from __future__ import annotations
import argparse
import hashlib
import struct
import sys
import zlib
from pathlib import Path

PAGE = 4096
EXPECTED_RAMDISK_SHA256 = "6aaefd6b80c6abb98fd1e99647dd889d73cc91314e5f7bc26c92a1539620e5ec"
EXPECTED_CMDLINE = (
    "console=ttyMSM0,115200n8 earlycon=msm_geni_serial,0xA84000 "
    "androidboot.hardware=qcom androidboot.console=ttyMSM0 msm_rtb.filter=0x237 "
    "ehci-hcd.park=3 lpm_levels.sleep_disabled=1 service_locator.enable=1 "
    "swiotlb=2048 androidboot.configfs=true loop.max_part=7 "
    "androidboot.usbcontroller=a600000.dwc3 androidboot.boot_devices=soc/1d84000.ufshc "
    "androidboot.init_fatal_reboot_target=recovery buildvariant=user"
)

def align(value: int, size: int) -> int:
    return (value + size - 1) // size * size

def verify_vbmeta(path: Path) -> int:
    blob = path.read_bytes()
    if len(blob) < 256 or blob[:4] != b"AVB0":
        raise ValueError("vbmeta image has no AVB0 header")
    auth_size, aux_size = struct.unpack_from(">QQ", blob, 12)
    algorithm = struct.unpack_from(">I", blob, 28)[0]
    hash_off, hash_size = struct.unpack_from(">QQ", blob, 32)
    sig_off, sig_size = struct.unpack_from(">QQ", blob, 48)
    key_off, key_size = struct.unpack_from(">QQ", blob, 64)
    flags = struct.unpack_from(">I", blob, 120)[0]
    if not (flags & 2):
        raise ValueError("vbmeta does not set VERIFICATION_DISABLED; refusing to repack")
    if algorithm != 2:
        raise ValueError(f"expected SHA256_RSA4096 algorithm type 2, got {algorithm}")
    auth_start, aux_start = 256, 256 + auth_size
    if aux_start + aux_size > len(blob):
        raise ValueError("vbmeta auth/aux blocks exceed file size")
    header, auth = blob[:256], blob[auth_start:aux_start]
    aux = blob[aux_start:aux_start + aux_size]
    if hashlib.sha256(header + aux).digest() != auth[hash_off:hash_off + hash_size]:
        raise ValueError("vbmeta internal SHA-256 mismatch")
    key_blob = aux[key_off:key_off + key_size]
    bits = struct.unpack_from(">I", key_blob, 0)[0]
    if bits != 4096 or key_size != 1032:
        raise ValueError("unexpected AVB RSA public-key blob")
    modulus = int.from_bytes(key_blob[8:8 + bits // 8], "big")
    signature = auth[sig_off:sig_off + sig_size]
    if len(signature) != 512:
        raise ValueError("unexpected AVB RSA4096 signature length")
    try:
        from cryptography.hazmat.primitives.asymmetric import rsa, padding
        from cryptography.hazmat.primitives import hashes
        pub = rsa.RSAPublicNumbers(65537, modulus).public_key()
        pub.verify(signature, header + aux, padding.PKCS1v15(), hashes.SHA256())
    except ImportError as exc:
        raise ValueError("install Python cryptography to verify vbmeta signature") from exc
    except Exception as exc:
        raise ValueError(f"vbmeta RSA signature verification failed: {exc}") from exc
    return flags

def unpack_header(image: bytes):
    if len(image) < PAGE or image[:8] != b"ANDROID!":
        raise ValueError("base is not an Android boot image")
    (ks, ka, rs, ra, ss, sa, tags, page, version) = struct.unpack_from("<9I", image, 8)
    header_size = struct.unpack_from("<I", image, 1644)[0]
    recovery_dtbo_size = struct.unpack_from("<I", image, 1632)[0]
    if version != 1 or page != PAGE or header_size != 1648:
        raise ValueError(f"expected Android boot header v1/page 4096/header_size 1648, got v{version}/page {page}/size {header_size}")
    if recovery_dtbo_size or ss:
        raise ValueError("non-empty second/recovery_dtbo components are not supported")
    ko = page
    ro = align(ko + ks, page)
    end = ro + rs
    if end > len(image):
        raise ValueError("ramdisk exceeds base boot image")
    cmdline = image[64:576].split(b"\0", 1)[0] + image[608:1632].split(b"\0", 1)[0]
    return {
        "kernel_size": ks, "kernel_addr": ka, "ramdisk_size": rs,
        "ramdisk_addr": ra, "second_size": ss, "second_addr": sa,
        "tags_addr": tags, "page_size": page, "header_version": version,
        "kernel_off": ko, "ramdisk_off": ro, "ramdisk": image[ro:end],
        "cmdline": cmdline.decode("ascii", errors="replace").strip(),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-boot", required=True, type=Path)
    ap.add_argument("--kernel-payload", required=True, type=Path,
                    help="Image.gz-dtb: one gzip kernel stream followed by one FDT")
    ap.add_argument("--vbmeta", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()

    base, payload = a.base_boot.read_bytes(), a.kernel_payload.read_bytes()
    flags = verify_vbmeta(a.vbmeta)
    info = unpack_header(base)
    if len(base) != 64 * 1024 * 1024:
        raise SystemExit(f"expected 64 MiB boot partition, got {len(base)}")
    if info["kernel_addr"] != 0x8000 or info["ramdisk_addr"] != 0x01000000:
        raise SystemExit("unexpected beryllium kernel/ramdisk load addresses")
    if hashlib.sha256(info["ramdisk"]).hexdigest() != EXPECTED_RAMDISK_SHA256:
        raise SystemExit("base ramdisk does not match captured live-ROM backup")
    if info["cmdline"] != EXPECTED_CMDLINE:
        raise SystemExit("base cmdline does not match captured live-ROM backup")

    dec = zlib.decompressobj(31)
    raw = dec.decompress(payload) + dec.flush()
    fdt = dec.unused_data
    if not dec.eof or len(fdt) < 40:
        raise SystemExit("kernel payload is not gzip followed by one FDT")
    if struct.unpack_from(">I", fdt, 0)[0] != 0xD00DFEED or struct.unpack_from(">I", fdt, 4)[0] != len(fdt):
        raise SystemExit("appended FDT magic/totalsize mismatch")

    page = info["page_size"]
    ramdisk_off = align(page + len(payload), page)
    ramdisk_end = ramdisk_off + len(info["ramdisk"])
    if ramdisk_end > len(base):
        raise SystemExit("kernel payload + preserved ramdisk exceed boot partition")

    header = bytearray(base[:page])
    struct.pack_into("<I", header, 8, len(payload))
    digest = hashlib.sha1()
    digest.update(payload); digest.update(struct.pack("<I", len(payload)))
    digest.update(info["ramdisk"]); digest.update(struct.pack("<I", len(info["ramdisk"])))
    digest.update(b""); digest.update(struct.pack("<I", 0))  # second
    digest.update(b""); digest.update(struct.pack("<I", 0))  # recovery_dtbo
    header[576:608] = digest.digest() + b"\0" * 12

    out = bytearray(len(base))
    out[:page] = header
    out[page:page + len(payload)] = payload
    out[ramdisk_off:ramdisk_end] = info["ramdisk"]
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_bytes(out)

    check = a.output.read_bytes()
    verified = unpack_header(check)
    if check[64:576] != base[64:576] or check[608:1632] != base[608:1632]:
        raise SystemExit("boot cmdline changed")
    if verified["ramdisk"] != info["ramdisk"] or verified["kernel_size"] != len(payload):
        raise SystemExit("repacked ramdisk/kernel_size verification failed")
    if check[576:596] != digest.digest() or check[page:page + len(payload)] != payload:
        raise SystemExit("repacked boot ID/kernel payload verification failed")

    print("PASS: Android boot header v1 repack; original ROM ramdisk/cmdline preserved")
    print(f"boot partition bytes: {len(check)}")
    print(f"kernel payload bytes: {len(payload)} (raw kernel {len(raw)} + FDT {len(fdt)})")
    print(f"ramdisk SHA256: {hashlib.sha256(info['ramdisk']).hexdigest()}")
    print(f"AVB signature: valid; signed vbmeta flags=0x{flags:x}; verification-disabled={bool(flags & 2)}")
    print(f"candidate SHA256: {hashlib.sha256(check).hexdigest()}")
    print("CANDIDATE ONLY — no physical POCO boot/bootanimation/homescreen test performed.")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, struct.error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
