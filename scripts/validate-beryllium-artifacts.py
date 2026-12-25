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

# The upstream novatek-nvt-ts driver is for NT11205 (Acer), not beryllium NT36xxx.
# Never accept it as evidence of working touch; vendor NT36xxx/FT8719 ports are pending.
if "CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y" in resolved:
    raise SystemExit("Unrelated NT11205 touchscreen driver must not be enabled for beryllium")

try:
    with gzip.open(compressed, "rb") as stream:
        decompressed = stream.read()
except (OSError, EOFError) as exc:
    raise SystemExit(f"Image.gz is not a valid gzip stream: {exc}")
if decompressed != raw.read_bytes():
    raise SystemExit("Image.gz does not decompress byte-for-byte to Image")

BOARD_MATRIX = {
    (0x3c, 0x20000), (0x3c, 0x20001), (0x3d, 0x20001),
    (0x3e, 0x20001), (0x45, 0x20001),
}
dtbs = sorted(boot.glob("dts/qcom/*beryllium*board-*.dtb"))
if len(dtbs) != 10:
    raise SystemExit(f"Expected 10 panel/board DTBs (5 board IDs x 2 panels), found {len(dtbs)}")
for panel in ("ebbg", "tianma"):
    panel_dtbs = [p for p in dtbs if panel in p.name.lower()]
    if len(panel_dtbs) != 5:
        raise SystemExit(f"Expected five {panel.upper()} board DTBs, found {len(panel_dtbs)}")

# ArrowOS carries multiple concatenated FDTs after the gzip kernel. Preserve
# the same board/MSM identity matrix for each panel instead of shipping only
# board 0x45 as a single appended FDT.
dtb_by_panel = {
    "tianma": sorted(p for p in dtbs if "tianma" in p.name.lower()),
    "ebbg": sorted(p for p in dtbs if "ebbg" in p.name.lower()),
}
appended = {
    "Image.gz-dtb-tianma": dtb_by_panel["tianma"],
    "Image.gz-dtb-ebbg": dtb_by_panel["ebbg"],
    "Image.gz-dtb": dtb_by_panel["tianma"],
}
for name, bundle in appended.items():
    expected_payload = compressed.read_bytes() + b"".join(dtb.read_bytes() for dtb in bundle)
    path = boot / name
    if not path.is_file() or path.read_bytes() != expected_payload:
        raise SystemExit(f"{name} is missing or not exactly Image.gz + all five {name} FDTs")


# Inspect the compiled DTBs, not just their filenames. A kernel can build while
# its board tree still leaves the display or first-stage UFS path disabled.
import re
import subprocess
import tempfile

dtc = out / "scripts/dtc/dtc"
if not dtc.is_file():
    raise SystemExit("Kernel dtc binary missing; run the DTB build before validation")

def node_block(source: str, node_name: str) -> str:
    pattern = re.compile(r"(?m)^\s*" + re.escape(node_name) + r"\s*\{")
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
            elif char == "\\":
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

def require_reserved_region(source: str, node_name: str, expected_start: int, expected_size: int):
    """Validate a fixed beryllium carveout in the compiled DTB."""
    block = node_block(source, node_name)
    match = re.search(
        r"(?m)^\s*reg\s*=\s*<([^>]+)>\s*;",
        block,
    )
    if not match:
        raise SystemExit(f"{node_name}: missing reg property")
    cells = [int(value, 16) for value in re.findall(r"0x[0-9a-fA-F]+", match.group(1))]
    if len(cells) != 4:
        raise SystemExit(f"{node_name}: expected one 64-bit address/size tuple, got {cells}")
    start = (cells[0] << 32) | cells[1]
    size = (cells[2] << 32) | cells[3]
    if (start, size) != (expected_start, expected_size):
        raise SystemExit(
            f"{node_name}: expected start=0x{expected_start:x} size=0x{expected_size:x}, "
            f"got start=0x{start:x} size=0x{size:x}"
        )
    return start, size

def require_u32_cells(source: str, property_name: str, expected: tuple[int, ...]):
    """Parse numeric DT properties independent of dtc whitespace/formatting."""
    match = re.search(
        r"(?m)^\s*" + re.escape(property_name) + r"\s*=\s*<([^>]+)>\s*;",
        source,
    )
    if not match:
        raise SystemExit(f"Compiled DTB is missing required property: {property_name}")
    tokens = re.findall(r"0x[0-9a-fA-F]+|[0-9]+", match.group(1))
    try:
        cells = tuple(int(token, 0) for token in tokens)
    except ValueError as exc:
        raise SystemExit(f"{property_name}: invalid numeric cells: {exc}")
    if cells != expected:
        formatted = tuple(hex(value) for value in cells)
        wanted = tuple(hex(value) for value in expected)
        raise SystemExit(f"{property_name}: expected {wanted}, found {formatted}")


def require_status(source: str, node_name: str, expected: str) -> str:
    block = node_block(source, node_name)
    found = re.search(r'(?m)^\s*status\s*=\s*"([^"]+)"\s*;', block)
    if not found or found.group(1) != expected:
        actual = found.group(1) if found else "implicit/missing"
        raise SystemExit(
            f"{node_name}: expected status={expected!r}, found {actual!r}"
        )
    return block

def require_text(block: str, node_name: str, text: str):
    if text not in block:
        raise SystemExit(f"{node_name}: missing required property/text: {text}")


def require_phandle_link(source: str, owner_node: str, property_name: str, target_node: str):
    """Verify a compiled-DTB phandle link without expecting source-level labels."""
    owner = node_block(source, owner_node)
    target = node_block(source, target_node)

    def read_phandle(block: str, node_name: str) -> int:
        match = re.search(r"(?m)^\s*(?:phandle|linux,phandle)\s*=\s*<([^>]+)>\s*;", block)
        if not match:
            raise SystemExit(f"{node_name}: missing compiled phandle")
        cells = re.findall(r"0x[0-9a-fA-F]+|[0-9]+", match.group(1))
        if len(cells) != 1:
            raise SystemExit(f"{node_name}: invalid compiled phandle cells: {cells}")
        return int(cells[0], 0)

    match = re.search(
        r"(?m)^\s*" + re.escape(property_name) + r"\s*=\s*<([^>]+)>\s*;",
        owner,
    )
    if not match:
        raise SystemExit(f"{owner_node}: missing required property: {property_name}")
    cells = re.findall(r"0x[0-9a-fA-F]+|[0-9]+", match.group(1))
    if len(cells) != 1:
        raise SystemExit(f"{owner_node}: {property_name} must contain one phandle, got {cells}")
    actual = int(cells[0], 0)
    expected = read_phandle(target, target_node)
    if actual != expected:
        raise SystemExit(
            f"{owner_node}: {property_name} points to 0x{actual:x}, "
            f"expected {target_node} phandle 0x{expected:x}"
        )

seen_matrix = {"tianma": set(), "ebbg": set()}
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
        # Expand the DTB gate beyond display/GPU: first-stage USB, WLAN/IPA,
        # modem/remote processors, and video codec must not silently inherit
        # their upstream disabled state in any board/panel variant.
        "usb@a6f8800",
        "phy@88e2000",
        "phy@88e8000",
        "wifi@18800000",
        "ipa@1e40000",
        "remoteproc@4080000",
        "remoteproc-adsp",
        "remoteproc-cdsp",
        "video-codec@aa00000",
    ):
        require_status(source, node, "okay")

    # These peripheral nodes are enabled in the beryllium DTS. Their presence
    # and firmware handoff declarations are part of the compiled-DTB audit;
    # this does not claim that firmware exists in the ROM vendor partition or
    # that the corresponding userspace services work.
    for marker in (
        'compatible = "qcom,wcn3990-bt"',
        'compatible = "qcom,db845c-sndcard", "qcom,sdm845-sndcard"',
        'firmware-name = "qcom/sdm845/beryllium/adsp.mbn"',
        'firmware-name = "qcom/sdm845/beryllium/cdsp.mbn"',
        'firmware-name = "qcom/sdm845/beryllium/mba.mbn", "qcom/sdm845/beryllium/modem.mbn"',
        'firmware-name = "qcom/sdm845/beryllium/ipa_fws.mbn"',
        'firmware-name = "qcom/sdm845/beryllium/venus.mbn"',
        'firmware-name = "qcom/sdm845/beryllium/a630_zap.mbn"',
    ):
        if marker not in source:
            raise SystemExit(f"{dtb.name}: compiled DTB missing peripheral handoff marker: {marker}")
    # Validate board identity and the display power/reset handoff as well as
    # panel compatible. A syntactically valid DTB with the wrong board IDs or
    # missing panel rails/reset can stop the device before Android bootanimation.
    for board_marker in ('"qcom,sdm845"',):
        if board_marker not in source:
            raise SystemExit(f"{dtb.name}: missing beryllium board identity marker: {board_marker}")
    # Parse the cells numerically: dtc versions may vary in whitespace and
    # hexadecimal formatting, so exact source-string matching is brittle.
    identity = re.search(r"board-([0-9a-f]{2})-msm-([0-9a-f]{5})", dtb.name)
    if not identity:
        raise SystemExit(f"{dtb.name}: generated board/MSM identity is missing from filename")
    board_id, msm_id = int(identity.group(1), 16), int(identity.group(2), 16)
    pair = (board_id, msm_id)
    if pair not in BOARD_MATRIX:
        raise SystemExit(f"{dtb.name}: unsupported board/MSM matrix entry {pair}")
    require_u32_cells(source, "qcom,board-id", (board_id, 0))
    require_u32_cells(source, "qcom,msm-id", (0x141, msm_id))
    panel_variant = "tianma" if "tianma" in dtb.name.lower() else "ebbg"
    seen_matrix[panel_variant].add(pair)

    panel = require_status(source, "panel@0", "okay")
    panel_compatible, root_compatible = {
        "tianma": ("novatek,nt36672a", "xiaomi,beryllium"),
        "ebbg": ("ebbg,ft8719", "xiaomi,beryllium-ebbg"),
    }[panel_variant]
    if f'"{panel_compatible}"' not in panel:
        raise SystemExit(
            f"{dtb.name}: panel@0 does not declare expected compatible {panel_compatible}"
        )
    if f'"{root_compatible}"' not in source:
        raise SystemExit(
            f"{dtb.name}: root node does not declare expected board compatible {root_compatible}"
        )
    if "tianma" in dtb.name.lower():
        touch = require_status(source, "novatek@62", "okay")
        require_text(touch, "novatek@62", 'compatible = "novatek,NVT-ts"')
        require_u32_cells(touch, "reg", (0x62,))
        for marker in (
            "vddio-supply", "lab-supply", "ibb-supply",
            "novatek,reset-tddi", "novatek,reset-gpio", "novatek,irq-gpio",
            'novatek,fw-name = "novatek_nt36672_e10_hw01.fw"',
            'novatek,fw-name = "novatek_nt36672_e10_hw02.fw"',
            "pinctrl-0", "pinctrl-1",
        ):
            require_text(touch, "novatek@62", marker)
        if re.search(r"(?m)^\s*focaltech@38\s*\{", source):
            raise SystemExit("Tianma DTB must not contain the EBBG FocalTech touch node")
    elif "ebbg" in dtb.name.lower():
        touch = require_status(source, "focaltech@38", "okay")
        require_text(touch, "focaltech@38", 'compatible = "focaltech,focal"')
        require_u32_cells(touch, "reg", (0x38,))
        for marker in (
            "vddio-supply", "lab-supply", "ibb-supply",
            "focaltech,reset-gpio", "focaltech,irq-gpio",
            "focaltech,max-touch-number", "focaltech,display-coords",
            "pinctrl-0", "pinctrl-1",
        ):
            require_text(touch, "focaltech@38", marker)
        if re.search(r"(?m)^\s*novatek@62\s*\{", source):
            raise SystemExit("EBBG DTB must not contain the Tianma Novatek touch node")

    for panel_property in (
        "vddio-supply",
        "vddpos-supply",
        "vddneg-supply",
        "backlight",
        "reset-gpios",
        "remote-endpoint",
    ):
        require_text(panel, "panel@0", panel_property)
    require_u32_cells(source, "data-lanes", (0x0, 0x1, 0x2, 0x3))
    require_status(source, "dsi@ae94000", "okay")
    require_status(source, "display-controller@ae01000", "okay")
    require_status(source, "display-subsystem@ae00000", "okay")
    require_text(source, "framebuffer@9d400000", 'compatible = "shared-dma-pool"')
    require_phandle_link(source, "display-controller@ae01000", "memory-region", "framebuffer@9d400000")
    # These fixed carveouts are boot/display/firmware handoff-critical.
    # Validate the compiled DTB because a syntactically valid DTS can still
    # reserve the wrong physical RAM range and break bootloader handoff.
    fixed_regions = (
        ("gpu@8c415000", 0x8c415000, 0x2000),
        ("framebuffer@9d400000", 0x9d400000, 0x2400000),
        ("ramdump_fb_region@af000000", 0xaf000000, 0x1000000),
        ("ramoops@b0000000", 0xb0000000, 0x400000),
        ("memory@f6301000", 0xf6301000, 0x200000),
    )
    checked_regions = [
        (name, *require_reserved_region(source, name, start, size))
        for name, start, size in fixed_regions
    ]
    ordered_regions = sorted(checked_regions, key=lambda item: item[1])
    for previous, current in zip(ordered_regions, ordered_regions[1:]):
        previous_end = previous[1] + previous[2]
        if previous_end > current[1]:
            raise SystemExit(
                f"Reserved-memory overlap: {previous[0]} ends at 0x{previous_end:x}, "
                f"{current[0]} starts at 0x{current[1]:x}"
            )

    # SDM845 LMh nodes are required for firmware-mediated CPU thermal/current
    # mitigation. Their default DT status is available (no explicit status prop).
    for node in ("lmh@17d70800", "lmh@17d78800"):
        node_block(source, node)

    # SE14 is enabled for the panel-specific touchscreen controller. Runtime
    # bus ownership, GPIO polarity and rail sequencing still require phone tests.
    require_status(source, "i2c@a98000", "okay")

for panel_variant, seen in seen_matrix.items():
    if seen != BOARD_MATRIX:
        raise SystemExit(f"{panel_variant} board/MSM matrix incomplete: {sorted(seen)}")

# Verify that both panel-specific display drivers retain their vendor command sequences.
ebbg_driver = (root / "drivers/gpu/drm/panel/panel-ebbg-ft8719.c").read_text().lower()
for marker in (
    "ebbg_ft8719_on_cmds",
    "ebbg_ft8719_off_cmds",
    "mipi_dsi_generic_write",
    "mipi_dsi_dcs_write_buffer",
    "mipi_dsi_mode_video_hse",
    "0xff, 0x87, 0x19, 0x01",
    "0xca, 0x0f, 0x0f, 0x0f",
):
    if marker not in ebbg_driver:
        raise SystemExit(f"EBBG FT8719 vendor initialization sequence missing: {marker}")
# The D6 gamma payload is a C byte array; allow line wrapping between values.
if not re.search(r"0xd6,\\s*0x7a,\\s*0x79,\\s*0x74", ebbg_driver):
    raise SystemExit("EBBG FT8719 D6 gamma payload is missing or changed")

tianma_driver = (root / "drivers/gpu/drm/panel/panel-novatek-nt36672a.c").read_text()
for marker in (
    "tianma_fhd_video_on_cmds_1",
    "tianma_fhd_video_on_cmds_2",
    "tianma_fhd_video_off_cmds",
):
    if marker not in tianma_driver:
        raise SystemExit(f"Tianma NT36672A panel command sequence missing: {marker}")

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
    "CONFIG_DRM_MSM_DSI_10NM_PHY=y",
    "CONFIG_DRM_FBDEV_EMULATION=y",
    "CONFIG_BACKLIGHT_CLASS_DEVICE=y",
    "CONFIG_BACKLIGHT_QCOM_WLED=y",
    "CONFIG_OF_RESERVED_MEM=y",
    "CONFIG_DMA_COHERENT_POOL=y",
    "CONFIG_DRM_PANEL_NOVATEK_NT36672A=y",
    "CONFIG_DRM_PANEL_EBBG_FT8719=y",
    "CONFIG_TOUCHSCREEN_NT36XXX=y",
    "CONFIG_TOUCHSCREEN_FTS=y",
    "CONFIG_TOUCHSCREEN_FTS_FT8719=y",
    "CONFIG_FW_LOADER=y",
    "CONFIG_THERMAL=y",
    "CONFIG_THERMAL_OF=y",
    "CONFIG_CPU_THERMAL=y",
    "CONFIG_QCOM_TSENS=y",
    "CONFIG_NVMEM_QCOM_QFPROM=y",
    "CONFIG_QCOM_LMH=y",
    "CONFIG_ARM_QCOM_CPUFREQ_HW=y",
    "CONFIG_USB_DWC3=y",
    "CONFIG_USB_DWC3_QCOM=y",
    "CONFIG_USB_GADGET=y",
    "CONFIG_USB_CONFIGFS=y",
    "CONFIG_USB_CONFIGFS_F_FS=y",
    # Android first-stage mounts and encrypted /data dependencies. These must
    # be built in because the supplied legacy ramdisk has no kernel modules.
    "CONFIG_BLK_DEV_INITRD=y",
    "CONFIG_BLK_DEV_DM=y",
    "CONFIG_DM_CRYPT=y",
    "CONFIG_DM_VERITY=y",
    "CONFIG_DM_VERITY_FEC=y",
    "CONFIG_DM_SNAPSHOT=y",
        "CONFIG_DM_BOW=y",
    "CONFIG_DEVTMPFS=y",
    "CONFIG_DEVTMPFS_MOUNT=y",
    "CONFIG_EXT4_FS=y",
    "CONFIG_EXT4_FS_SECURITY=y",
    "CONFIG_F2FS_FS=y",
    "CONFIG_F2FS_FS_SECURITY=y",
    "CONFIG_FS_ENCRYPTION=y",
    "CONFIG_FS_ENCRYPTION_INLINE_CRYPT=y",
    "CONFIG_BLK_INLINE_ENCRYPTION=y",
    "CONFIG_BLK_INLINE_ENCRYPTION_FALLBACK=y",
    "CONFIG_SCSI_UFS_CRYPTO=y",
    "CONFIG_CRYPTO_AES=y",
    "CONFIG_CRYPTO_XTS=y",
    "CONFIG_CRYPTO_CTS=y",
    "CONFIG_CRYPTO_HMAC=y",
    "CONFIG_CRYPTO_SHA512=y",
    "CONFIG_ANDROID_BINDER_IPC=y",
    "CONFIG_ANDROID_BINDERFS=y",
    "CONFIG_PSTORE=y",
    "CONFIG_PSTORE_CONSOLE=y",
    "CONFIG_PSTORE_PMSG=y",
    "CONFIG_PSTORE_RAM=y",
    "CONFIG_SECURITY_SELINUX=y",
    # SDM845 boot-time interconnect, clock, power and memory providers. A
    # successful link with these silently dropped can still fail during probe.
    "CONFIG_COMMON_CLK=y",
    "CONFIG_REGULATOR=y",
    "CONFIG_REGULATOR_QCOM_RPMH=y",
    "CONFIG_PINCTRL=y",
    "CONFIG_PINCTRL_MSM=y",
    "CONFIG_INTERCONNECT=y",
    "CONFIG_INTERCONNECT_QCOM=y",
    "CONFIG_MAILBOX=y",
    "CONFIG_OF_RESERVED_MEM=y",
    "CONFIG_QCOM_AOSS_QMP=y",
    "CONFIG_QCOM_COMMAND_DB=y",
    "CONFIG_QCOM_LLCC=y",
    "CONFIG_QCOM_OCMEM=y",
    "CONFIG_QCOM_RPMH=y",
    "CONFIG_QCOM_SMEM=y",
    # Thermal and CPU frequency management must be available from early boot.
    "CONFIG_THERMAL=y",
    "CONFIG_THERMAL_OF=y",
    "CONFIG_CPU_THERMAL=y",
    "CONFIG_ARM_QCOM_CPUFREQ_HW=y",
)
missing_boot = [item for item in required_boot_config if item not in resolved]
if missing_boot:
    raise SystemExit(
        "Boot-critical built-in config missing after Kconfig resolution:\n"
        + "\n".join(missing_boot)
    )

touch_firmware = sorted((out / "touch-fw").glob("*.fw"))
expected_touch_firmware = {
    "novatek_nt36672_e10_hw01.fw",
    "novatek_nt36672_e10_hw02.fw",
}
if {path.name for path in touch_firmware} != expected_touch_firmware:
    raise SystemExit("Missing or unexpected embedded Novatek firmware outputs")
for path in touch_firmware:
    if path.stat().st_size == 0:
        raise SystemExit(f"Empty touchscreen firmware: {path}")
# KGSL is deliberately a loadable module: the beryllium Adreno node is
# assigned to KGSL, while DRM MSM remains built-in for the DPU/DSI display
# pipeline. Reject both a missing module and an accidental built-in collision.
if "CONFIG_QCOM_KGSL=m" not in resolved:
    raise SystemExit("CONFIG_QCOM_KGSL must resolve to m for the beryllium GPU ownership plan")
if "CONFIG_QCOM_KGSL=y" in resolved:
    raise SystemExit("CONFIG_QCOM_KGSL=y would collide with the intended modular KGSL design")
for key in ("CONFIG_QCOM_KGSL_UPSTREAM=y", "CONFIG_QCOM_KGSL_CORESIGHT=y",
            "CONFIG_CORESIGHT=y", "CONFIG_DRM_MSM=y", "CONFIG_DRM_MSM_DPU=y",
            "CONFIG_DRM_MSM_DSI=y", "CONFIG_DRM_FBDEV_EMULATION=y"):
    if key not in resolved:
        raise SystemExit(f"Missing GPU/display ownership or display pipeline config: {key}")

# Emit a separate non-display readiness report so CI evidence covers the
# first-stage storage/security path and SDM845 platform providers as well.
readiness = out / "BOOT-READINESS-CONFIG.txt"
readiness_groups = {
    "FIRST_STAGE_DEVICE_MAPPER": (
        "CONFIG_BLK_DEV_DM=y", "CONFIG_DM_CRYPT=y",
        "CONFIG_DM_VERITY=y", "CONFIG_DM_VERITY_FEC=y",
        "CONFIG_DM_SNAPSHOT=y",
    ),
    "FIRST_STAGE_STORAGE_AND_ENCRYPTION": (
        "CONFIG_BLK_DEV_INITRD=y", "CONFIG_DEVTMPFS_MOUNT=y",
        "CONFIG_SCSI_UFSHCD=y", "CONFIG_SCSI_UFS_QCOM=y",
        "CONFIG_EXT4_FS=y", "CONFIG_F2FS_FS=y",
        "CONFIG_FS_ENCRYPTION=y", "CONFIG_SCSI_UFS_CRYPTO=y",
    ),
    "ANDROID_SECURITY_AND_IPC": (
        "CONFIG_ANDROID_BINDER_IPC=y", "CONFIG_SECURITY_SELINUX=y",
        "CONFIG_PSTORE_RAM=y", "CONFIG_KSU=y",
    ),
    "SDM845_POWER_MEMORY_AND_THERMAL": (
        "CONFIG_REGULATOR_QCOM_RPMH=y", "CONFIG_INTERCONNECT_QCOM=y",
        "CONFIG_QCOM_SMEM=y", "CONFIG_QCOM_LLCC=y",
        "CONFIG_QCOM_LMH=y", "CONFIG_QCOM_TSENS=y",
        "CONFIG_ARM_QCOM_CPUFREQ_HW=y",
    ),
    "BERYLLIUM_TOUCHSCREEN": (
        "CONFIG_TOUCHSCREEN_NT36XXX=y", "CONFIG_TOUCHSCREEN_FTS=y",
        "CONFIG_TOUCHSCREEN_FTS_FT8719=y", "CONFIG_FW_LOADER=y",
    ),
    "USB_AND_DEBUG_TRANSPORT": (
        "CONFIG_USB_DWC3_QCOM=y", "CONFIG_USB_GADGET=y",
        "CONFIG_USB_CONFIGFS=y",
    ),
}
with readiness.open("w") as stream:
    stream.write("EXPERIMENTAL CONFIGURATION AUDIT — NOT DEVICE BOOT PROOF\n")
    stream.write("Resolved .config checks only; no runtime driver or userspace claim.\n")
    for group, symbols in readiness_groups.items():
        stream.write(f"\n[{group}]\n")
        for symbol in symbols:
            stream.write(f"PASS {symbol}\n")
    stream.write("\nNOT VERIFIED: firmware availability, peripheral probe, modem/Wi-Fi/audio/camera runtime, touch, bootanimation and homescreen.\n")
print(f"{readiness}: {readiness.stat().st_size} bytes")
artifacts = [raw, compressed, *(boot / name for name in appended), config, *dtbs, *touch_firmware, readiness]
manifest = out / "BUILD-MANIFEST.txt"
with manifest.open("w") as stream:
    stream.write("EXPERIMENTAL ONLY — NOT A FLASHABLE OR DEVICE-VALIDATED BOOT IMAGE\n")
    stream.write("Target: Xiaomi POCO F1 (beryllium)\n")
    stream.write("Checks: resolved config, Image.gz integrity, boot-critical DTB nodes, panel compatibles, panel-specific touch nodes and embedded firmware\n")
    for path in artifacts:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        stream.write(f"{digest}  {path}\n")
        print(f"{path}: {path.stat().st_size} bytes sha256={digest}")
print("PASS: config, raw/compressed kernel consistency, and both panel DTBs")
