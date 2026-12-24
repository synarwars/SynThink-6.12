#!/usr/bin/env python3
"""Repack an Android boot header-v1 image using a signed, verified ROM vbmeta.

The supplied ROM boot image is the source of truth for ramdisk/cmdline. Before
repacking, verify vbmeta's RSA signature and its signed boot hash descriptor.
Never modify vbmeta. Output remains a candidate until tested on hardware.
"""
from __future__ import annotations
import argparse
import hashlib
import struct
import sys
import zlib
from pathlib import Path

PAGE = 4096
BOOT_PARTITION_SIZE = 64 * 1024 * 1024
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
    # AVB header order: rollback_index (Q) at 112, flags (I) at 120,
    # rollback_index_location (I) at 124. Do not confuse rollback index with flags.
    flags = struct.unpack_from(">I", blob, 120)[0]
    if not (flags & 2):
        raise ValueError("signed vbmeta flags do not set VERIFICATION_DISABLED; refusing repack")
    if algorithm != 2:
        raise ValueError(f"expected SHA256_RSA4096 algorithm type 2, got {algorithm}")
    auth_start, aux_start = 256, 256 + auth_size
    if aux_start + aux_size > len(blob) or auth_size < hash_off + hash_size or auth_size < sig_off + sig_size:
        raise ValueError("vbmeta auth/aux blocks or authentication offsets exceed file size")
    header, auth = blob[:256], blob[auth_start:aux_start]
    aux = blob[aux_start:aux_start + aux_size]
    if hashlib.sha256(header + aux).digest() != auth[hash_off:hash_off + hash_size]:
        raise ValueError("vbmeta internal SHA-256 mismatch")
    if key_off + key_size > len(aux):
        raise ValueError("vbmeta public key exceeds auxiliary block")
    key_blob = aux[key_off:key_off + key_size]
    if len(key_blob) < 8:
        raise ValueError("truncated AVB public key")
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

def verify_boot_hash_descriptor(vbmeta_path: Path, boot_image: bytes) -> dict:
    """Verify the signed AVB Hash descriptor for partition 'boot' against base image."""
    blob = vbmeta_path.read_bytes()
    auth_size, aux_size = struct.unpack_from(">QQ", blob, 12)
    desc_off, desc_size = struct.unpack_from(">QQ", blob, 96)
    aux_start = 256 + auth_size
    aux = blob[aux_start:aux_start + aux_size]
    if desc_off + desc_size > len(aux):
        raise ValueError("vbmeta descriptor range exceeds auxiliary block")
    descriptors = aux[desc_off:desc_off + desc_size]
    pos = 0
    matches = []
    while pos < len(descriptors):
        if pos + 16 > len(descriptors):
            raise ValueError("truncated AVB descriptor header")
        tag, body_size = struct.unpack_from(">QQ", descriptors, pos)
        start = pos + 16
        end = start + body_size
        if end > len(descriptors):
            raise ValueError("AVB descriptor body exceeds descriptor block")
        body = descriptors[start:end]
        if tag == 2:  # AVB hashtree/hash descriptor tag: 2 is HashDescriptor.
            if len(body) < 116:
                raise ValueError("truncated AVB hash descriptor")
            image_size = struct.unpack_from(">Q", body, 0)[0]
            hash_algorithm = body[8:40].split(b"\0", 1)[0].decode("ascii")
            name_len, salt_len, digest_len, desc_flags = struct.unpack_from(">IIII", body, 40)
            var_end = 116 + name_len + salt_len + digest_len
            if var_end > len(body):
                raise ValueError("AVB hash descriptor variable fields exceed descriptor")
            cursor = 116
            name = body[cursor:cursor + name_len]
            cursor += name_len
            salt = body[cursor:cursor + salt_len]
            cursor += salt_len
            digest = body[cursor:cursor + digest_len]
            if name == b"boot":
                matches.append((image_size, hash_algorithm, salt, digest, desc_flags))
        pos = end
    if len(matches) != 1:
        raise ValueError(f"expected exactly one signed boot hash descriptor, found {len(matches)}")
    image_size, hash_algorithm, salt, expected, desc_flags = matches[0]
    if hash_algorithm not in hashlib.algorithms_available:
        raise ValueError(f"unsupported AVB boot hash algorithm: {hash_algorithm}")
    if image_size > len(boot_image):
        raise ValueError(f"vbmeta boot descriptor size {image_size} exceeds supplied boot image {len(boot_image)}")
    actual = hashlib.new(hash_algorithm, salt + boot_image[:image_size]).digest()
    if actual != expected:
        raise ValueError("supplied ArrowOS boot.img does not match the signed vbmeta boot hash descriptor")
    return {
        "image_size": image_size,
        "hash_algorithm": hash_algorithm,
        "digest": expected.hex(),
        "descriptor_flags": desc_flags,
    }

def validate_fdt_bundle(bundle: bytes) -> int:
    """Validate a contiguous list of FDTs appended after the gzip kernel."""
    pos = 0
    count = 0
    while pos < len(bundle):
        if pos + 40 > len(bundle):
            raise ValueError("truncated FDT in appended DTB bundle")
        (magic, total, off_struct, off_strings, _rsv, _ver, _last, _cpu,
         size_strings, size_struct) = struct.unpack_from(">10I", bundle, pos)
        if magic != 0xD00DFEED or total < 40 or pos + total > len(bundle):
            raise ValueError("invalid FDT magic/totalsize in appended DTB bundle")
        if off_struct + size_struct > total or off_strings + size_strings > total:
            raise ValueError("FDT block offsets exceed totalsize")
        pos += total
        count += 1
    if count == 0 or pos != len(bundle):
        raise ValueError("empty or malformed appended FDT bundle")
    return count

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
    ap.add_argument("--base-boot", required=True, type=Path,
                    help="boot.img from the exact target ROM package")
    ap.add_argument("--kernel-payload", required=True, type=Path,
                    help="Image.gz-dtb: one gzip kernel stream followed by one FDT")
    ap.add_argument("--vbmeta", required=True, type=Path,
                    help="vbmeta.img paired with --base-boot from the same ROM")
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()

    base, payload = a.base_boot.read_bytes(), a.kernel_payload.read_bytes()
    flags = verify_vbmeta(a.vbmeta)
    descriptor = verify_boot_hash_descriptor(a.vbmeta, base)
    info = unpack_header(base)
    if len(base) > BOOT_PARTITION_SIZE or len(base) < info["ramdisk_off"] + info["ramdisk_size"]:
        raise SystemExit(f"base boot image size {len(base)} is outside the 64 MiB partition bounds")
    if info["kernel_addr"] != 0x8000 or info["ramdisk_addr"] != 0x01000000:
        raise SystemExit("unexpected beryllium kernel/ramdisk load addresses")
    if info["cmdline"] != EXPECTED_CMDLINE:
        raise SystemExit("base cmdline does not match the beryllium ArrowOS ROM baseline")

    dec = zlib.decompressobj(31)
    raw = dec.decompress(payload) + dec.flush()
    fdt = dec.unused_data
    if not dec.eof or len(fdt) < 40:
        raise SystemExit("kernel payload is not gzip followed by an FDT bundle")
    fdt_count = validate_fdt_bundle(fdt)

    page = info["page_size"]
    ramdisk_off = align(page + len(payload), page)
    ramdisk_end = ramdisk_off + len(info["ramdisk"])
    if ramdisk_end > BOOT_PARTITION_SIZE:
        raise SystemExit("kernel payload + preserved ramdisk exceed 64 MiB boot partition")

    header = bytearray(base[:page])
    struct.pack_into("<I", header, 8, len(payload))
    digest = hashlib.sha1()
    digest.update(payload); digest.update(struct.pack("<I", len(payload)))
    digest.update(info["ramdisk"]); digest.update(struct.pack("<I", len(info["ramdisk"])))
    digest.update(b""); digest.update(struct.pack("<I", 0))
    digest.update(b""); digest.update(struct.pack("<I", 0))
    header[576:608] = digest.digest() + b"\0" * 12

    out = bytearray(BOOT_PARTITION_SIZE)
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

    print("PASS: Android boot header v1 repack; exact ROM ramdisk/cmdline preserved")\n    print(f"Appended DTB bundle: PASS ({fdt_count} FDTs)")
    print(f"boot partition bytes: {len(check)}")
    print(f"kernel payload bytes: {len(payload)} (raw kernel {len(raw)} + FDT {len(fdt)})")
    print(f"ROM boot descriptor: PASS ({descriptor['hash_algorithm']}, {descriptor['image_size']} bytes)")
    print(f"ramdisk SHA256: {hashlib.sha256(info['ramdisk']).hexdigest()}")
    print(f"AVB signature: valid; signed vbmeta flags=0x{flags:x}; verification-disabled={bool(flags & 2)}")
    print("Candidate kernel changes the original boot digest; flags must be interpreted by the target bootloader.")
    print(f"candidate SHA256: {hashlib.sha256(check).hexdigest()}")
    print("CANDIDATE ONLY — no physical POCO boot/bootanimation/homescreen test performed.")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, struct.error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
