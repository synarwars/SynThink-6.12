#!/usr/bin/env python3
"""Compare public SynThink-5.4 boot release images with the supplied live-ROM boot base."""
from __future__ import annotations
import argparse
import hashlib
import json
import shutil
import struct
from pathlib import Path

EXPECTED_RAMDISK_SHA256 = "6aaefd6b80c6abb98fd1e99647dd889d73cc91314e5f7bc26c92a1539620e5ec"
EXPECTED_CMDLINE = (
    "console=ttyMSM0,115200n8 earlycon=msm_geni_serial,0xA84000 "
    "androidboot.hardware=qcom androidboot.console=ttyMSM0 "
    "msm_rtb.filter=0x237 ehci-hcd.park=3 lpm_levels.sleep_disabled=1 "
    "service_locator.enable=1 swiotlb=2048 androidboot.configfs=true "
    "loop.max_part=7 androidboot.usbcontroller=a600000.dwc3 "
    "androidboot.boot_devices=soc/1d84000.ufshc "
    "androidboot.init_fatal_reboot_target=recovery buildvariant=user"
)

def inspect(path: Path):
    data = path.read_bytes()
    if len(data) < 4096 or data[:8] != b"ANDROID!":
        return {"file": path.name, "valid": False, "reason": "not an Android boot image"}
    kernel_size, kernel_addr, ramdisk_size, ramdisk_addr = struct.unpack_from("<4I", data, 8)
    second_size = struct.unpack_from("<I", data, 24)[0]
    page_size, header_version = struct.unpack_from("<2I", data, 36)
    recovery_dtbo_size = struct.unpack_from("<I", data, 1632)[0]
    header_size = struct.unpack_from("<I", data, 1644)[0] if len(data) >= 1648 else 0
    if page_size < 512 or page_size & (page_size - 1):
        return {"file": path.name, "valid": False, "reason": f"invalid page size {page_size}"}
    kernel_off = page_size
    ramdisk_off = kernel_off + ((kernel_size + page_size - 1) // page_size) * page_size
    ramdisk_end = ramdisk_off + ramdisk_size
    if ramdisk_end > len(data):
        return {"file": path.name, "valid": False, "reason": "ramdisk exceeds file"}
    ramdisk = data[ramdisk_off:ramdisk_end]
    cmdline = data[64:576].split(b"\0", 1)[0] + data[608:1632].split(b"\0", 1)[0]
    cmdline_text = cmdline.decode("ascii", errors="replace").strip()
    ramdisk_sha = hashlib.sha256(ramdisk).hexdigest()
    result = {
        "file": path.name,
        "valid": True,
        "size": len(data),
        "header_version": header_version,
        "page_size": page_size,
        "kernel_size": kernel_size,
        "kernel_addr": hex(kernel_addr),
        "ramdisk_size": ramdisk_size,
        "ramdisk_addr": hex(ramdisk_addr),
        "second_size": second_size,
        "recovery_dtbo_size": recovery_dtbo_size,
        "header_size": header_size,
        "ramdisk_sha256": ramdisk_sha,
        "cmdline": cmdline_text,
    }
    result["matches_live_rom_base"] = (
        len(data) == 64 * 1024 * 1024 and
        header_version == 1 and page_size == 4096 and header_size == 1648 and
        kernel_size > 0 and ramdisk_size > 0 and second_size == 0 and
        recovery_dtbo_size == 0 and
        kernel_addr == 0x8000 and ramdisk_addr == 0x01000000 and
        ramdisk_sha == EXPECTED_RAMDISK_SHA256 and
        cmdline_text == EXPECTED_CMDLINE
    )
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    names = ("boot-4.9-gua.img", "boot-working.img", "boot.img")
    results = []
    for name in names:
        path = a.images / name
        if not path.is_file():
            results.append({"file": name, "valid": False, "reason": "asset missing"})
        else:
            results.append(inspect(path))
    matches = [x for x in results if x.get("matches_live_rom_base")]
    report = {
        "reference": "SynThink-5.4 release source-5.4.302",
        "expected_live_ramdisk_sha256": EXPECTED_RAMDISK_SHA256,
        "expected_live_cmdline": EXPECTED_CMDLINE,
        "assets": results,
        "matching_bases": [x["file"] for x in matches],
    }
    (a.output / "BOOT-BASE-AUDIT.json").write_text(json.dumps(report, indent=2) + "\n")
    lines = [
        "SynThink-5.4 release boot-base compatibility audit",
        f"Expected live ramdisk SHA256: {EXPECTED_RAMDISK_SHA256}",
        "Expected exact cmdline: " + EXPECTED_CMDLINE,
    ]
    for item in results:
        lines.append(
            f"{item['file']}: valid={item.get('valid')} "
            f"header_v={item.get('header_version')} page={item.get('page_size')} "
            f"header_size={item.get('header_size')} image_size={item.get('size')} "
            f"second={item.get('second_size')} recovery_dtbo={item.get('recovery_dtbo_size')} "
            f"ramdisk_match={item.get('ramdisk_sha256') == EXPECTED_RAMDISK_SHA256} "
            f"cmdline_match={item.get('cmdline') == EXPECTED_CMDLINE} "
            f"base_match={item.get('matches_live_rom_base', False)} "
            f"reason={item.get('reason', '')}"
        )
    if matches:
        preferred = next((x for x in matches if x["file"] == "boot-working.img"), matches[0])
        shutil.copyfile(a.images / preferred["file"], a.output / "matching-base.img")
        lines.append(f"MATCHING_BASE={preferred['file']}")
    else:
        lines.append("NO_MATCH: do not substitute these release images for the captured live-ROM boot.img")
    (a.output / "BOOT-BASE-AUDIT.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
