#!/usr/bin/env python3
"""Fail-closed checks for the experimental beryllium kernel artifacts."""
from pathlib import Path
import gzip
import hashlib
import sys

root = Path(".")
out = root / "out"
boot = out / "arch/arm64/boot"
config = out / ".config"
raw = boot / "Image"
compressed = boot / "Image.gz"
fragments = [
    root / "arch/arm64/configs/synthink_beryllium.fragment",
    root / "arch/arm64/configs/synthink_beryllium_services.fragment",
]

for path in (config, raw, compressed):
    if not path.is_file() or path.stat().st_size == 0:
        raise SystemExit(f"Required build output missing or empty: {path}")

resolved = set(config.read_text().splitlines())
missing = []
for fragment in fragments:
    for line in fragment.read_text().splitlines():
        line = line.strip()
        if line.startswith("CONFIG_") and line not in resolved:
            missing.append(f"{fragment}: {line}")
if missing:
    raise SystemExit("Resolved config does not satisfy requested settings:\n" + "\n".join(missing))

try:
    with gzip.open(compressed, "rb") as stream:
        decompressed = stream.read()
except (OSError, EOFError) as exc:
    raise SystemExit(f"Image.gz is not a valid gzip stream: {exc}")
if decompressed != raw.read_bytes():
    raise SystemExit("Image.gz does not decompress byte-for-byte to Image")

dtbs = sorted(boot.glob("dts/qcom/*beryllium*.dtb"))
if not dtbs:
    raise SystemExit("No beryllium DTBs were produced")
names = [p.name.lower() for p in dtbs]
for panel in ("ebbg", "tianma"):
    if not any(panel in name for name in names):
        raise SystemExit(f"Missing expected {panel.upper()} panel DTB; found: {names}")

artifacts = [raw, compressed, config, *dtbs]
manifest = out / "BUILD-MANIFEST.txt"
with manifest.open("w") as stream:
    stream.write("EXPERIMENTAL ONLY — NOT A FLASHABLE OR DEVICE-VALIDATED BOOT IMAGE\n")
    stream.write("Target: Xiaomi POCO F1 (beryllium)\n")
    stream.write("Checks: resolved config, Image.gz integrity, EBBG/Tianma DTB presence\n")
    for path in artifacts:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        stream.write(f"{digest}  {path}\n")
        print(f"{path}: {path.stat().st_size} bytes sha256={digest}")
print("PASS: config, raw/compressed kernel consistency, and both panel DTBs")
