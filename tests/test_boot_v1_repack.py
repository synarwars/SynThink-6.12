#!/usr/bin/env python3
"""Synthetic regression test for the Android boot-header-v1 repacker.

This test mocks vbmeta cryptographic and descriptor verification; it validates
container/repack invariants, not AVB cryptography or a real ROM image.
"""
import gzip
import contextlib
import io
import hashlib
import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "tools/bootchain/repack-boot-v1.py"
SPEC = importlib.util.spec_from_file_location("repack_boot_v1", SCRIPT)
REPACK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPACK)

class BootV1RepackTest(unittest.TestCase):
    def test_rejects_non_android_base(self):
        with self.assertRaisesRegex(ValueError, "not an Android boot image"):
            REPACK.unpack_header(b"not-a-boot-image")

    def test_rejects_non_avb_vbmeta(self):
        with tempfile.TemporaryDirectory() as td:
            invalid = Path(td) / "vbmeta.img"
            invalid.write_bytes(b"not-vbmeta")
            with self.assertRaisesRegex(ValueError, "no AVB0 header"):
                REPACK.verify_vbmeta(invalid)

    def test_preserves_rom_header_ramdisk_and_cmdline(self):
        ramdisk = b"synthetic-rom-ramdisk:" + bytes(range(256)) * 32
        cmdline = REPACK.EXPECTED_CMDLINE.encode("ascii")
        base = bytearray(64 * 1024 * 1024)
        base[:8] = b"ANDROID!"
        struct.pack_into(
            "<9I", base, 8,
            1, 0x8000, len(ramdisk), 0x01000000,
            0, 0, 0, REPACK.PAGE, 1
        )
        base[64:64 + len(cmdline)] = cmdline
        struct.pack_into("<I", base, 1632, 0)
        struct.pack_into("<I", base, 1644, 1648)
        base[4096:4097] = b"K"
        ramdisk_off = 8192
        base[ramdisk_off:ramdisk_off + len(ramdisk)] = ramdisk

        fdt = struct.pack(">10I", 0xD00DFEED, 40, 40, 40, 0, 0, 0, 0, 0, 0)
        payload = gzip.compress(b"synthetic-kernel-image") + fdt
        self.assertEqual(REPACK.validate_fdt_bundle(fdt), 1)
        self.assertEqual(REPACK.validate_fdt_bundle(fdt + fdt), 2)

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "base.img").write_bytes(base)
            (root / "payload").write_bytes(payload)
            (root / "vbmeta.img").write_bytes(b"synthetic-vbmeta")
            output = root / "candidate.img"
            argv = [
                "repack-boot-v1.py", "--base-boot", str(root / "base.img"),
                "--kernel-payload", str(root / "payload"),
                "--vbmeta", str(root / "vbmeta.img"), "--output", str(output)
            ]
            with patch.object(REPACK, "verify_vbmeta", return_value=2), \
                 patch.object(REPACK, "verify_boot_hash_descriptor", return_value={"hash_algorithm":"sha256","image_size":1234,"digest":"00"}), \
                 patch("sys.argv", argv), contextlib.redirect_stdout(io.StringIO()):
                REPACK.main()

            candidate = output.read_bytes()
            parsed = REPACK.unpack_header(candidate)
            original = REPACK.unpack_header(bytes(base))
            self.assertEqual(len(candidate), 64 * 1024 * 1024)
            self.assertEqual(parsed["ramdisk"], ramdisk)
            self.assertEqual(parsed["cmdline"], original["cmdline"])
            self.assertEqual(parsed["kernel_size"], len(payload))
            self.assertEqual(candidate[:8], base[:8])
            self.assertEqual(candidate[12:576], base[12:576])
            self.assertEqual(candidate[608:4096], base[608:4096])
            self.assertEqual(candidate[4096:4096 + len(payload)], payload)
        print("PASS: synthetic header-v1 repack invariants; AVB verification was mocked")

if __name__ == "__main__":
    unittest.main()
