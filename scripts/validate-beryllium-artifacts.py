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


# Inspect the compiled DTBs, not just their filenames. A kernel can build while
# its board tree still leaves the display or first-stage UFS path disabled.
import re
import subprocess
import tempfile

dtc = root / "scripts/dtc/dtc"
if not dtc.is_file() or not dtc.stat().st_mode:
    raise SystemExit("Kernel dtc binary missing; run the DTB build before validation")

def node_block(source: str, node_name: str) -> str:
    pattern = re.compile(
        r"(?m)^\\s*" + re.escape(node_name) + r"\\s*\\{"
    )
    match = pattern.search(source)
    if not match:
        raise SystemExit(f"Compiled DTB is missing required node: {node_name}")
    start = source.find("{", match.start())
    depth = 0
    quoted = False
    escaped = False
    for pos in range(start, len(source)):
        char = source[pos]
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\\\":
                escaped = True
            elif char == '"':
                quoted = False
            continue
        if char == '"':
            quoted = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return source[start:pos + 1]
    raise SystemExit(f"Unbalanced DTS node while validating: {node_name}")

def require_status(source: str, node_name: str, expected: str) -> str:
    block = node_block(source, node_name)
    found = re.search(r'(?m)^\\s*status\\s*=\\s*"([^"]+)"\\s*;', block)
    if not found or found.group(1) != expected:
        actual = found.group(1) if found else "implicit/missing"
        raise SystemExit(
            f"{node_name}: expected status={expected!r}, found {actual!r}"
        )
    return block

expected_panels = {
    "sdm845-xiaomi-beryllium-tianma.dtb": "novatek,nt36672a",
    "sdm845-xiaomi-beryllium-ebbg.dtb": "ebbg,ft8719",
}
for dtb in dtbs:
    with tempfile.NamedTemporaryFile(suffix=".dts") as decoded:
        result = subprocess.run(
            [str(dtc), "-I", "dtb", "-O", "dts", "-o", decoded.name, str(dtb)],
            text=True, capture_output=True
        )
        if result.returncode:
            raise SystemExit(
                f"Cannot decode {dtb.name}: {result.stderr.strip()}"
            )
        source = Path(decoded.name).read_text()
    for node in (
        "ufshc@1d84000",
        "phy@1d87000",
        "display-subsystem@ae00000",
        "dsi@ae94000",
        "gpu@5000000",
        "gmu@506a000",
    ):
        require_status(source, node, "okay")
    panel = require_status(source, "panel@0", "okay")
    expected = expected_panels.get(dtb.name)
    if expected and f'"{expected}"' not in panel:
        raise SystemExit(
            f"{dtb.name}: panel@0 does not declare expected compatible {expected}"
        )
    # SE14 is shared with SPI/UART; keep it disabled until the live pinmux,
    # controller rails, IRQ and reset polarity are verified on the phone.
    require_status(source, "i2c@a98000", "disabled")

# Boot-critical built-ins must survive Kconfig resolution, not merely appear
# in the requested fragments.
required_boot_config = (
    "CONFIG_SCSI_UFSHCD=y",
    "CONFIG_SCSI_UFSHCD_PLATFORM=y",
    "CONFIG_SCSI_UFS_QCOM=y",
    "CONFIG_PHY_QCOM_QMP=y",
    "CONFIG_I2C_QCOM_GENI=y",
    "CONFIG_DRM_MSM=y",
    "CONFIG_DRM_MSM_DPU=y",
    "CONFIG_DRM_MSM_DSI=y",
    "CONFIG_DRM_PANEL_NOVATEK_NT36672A=y",
    "CONFIG_DRM_PANEL_EBBG_FT8719=y",
)
missing_boot = [item for item in required_boot_config if item not in resolved]
if missing_boot:
    raise SystemExit(
        "Boot-critical built-in config missing after Kconfig resolution:\\n"
        + "\\n".join(missing_boot)
    )
if any(line.startswith("CONFIG_QCOM_KGSL=") for line in resolved):
    raise SystemExit(
        "KGSL is enabled in the production experiment config while DRM/MSM owns the GPU node"
    )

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
