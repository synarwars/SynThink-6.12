#!/usr/bin/env python3
"""Audit boot-critical beryllium kernel config without guessing ROM-specific modules."""
import argparse
from pathlib import Path

REQUIRED = {
    "CONFIG_ARCH_QCOM": "y",
    "CONFIG_DRM": "y",
    "CONFIG_DRM_MSM": "y",
    "CONFIG_DRM_MSM_DPU": "y",
    "CONFIG_DRM_MSM_DSI": "y",
    "CONFIG_DRM_MSM_DSI_10NM_PHY": "y",
    "CONFIG_DRM_FBDEV_EMULATION": "y",
    "CONFIG_DRM_PANEL_NOVATEK_NT36672A": "y",
    "CONFIG_DRM_PANEL_EBBG_FT8719": "y",
    "CONFIG_BACKLIGHT_CLASS_DEVICE": "y",
    "CONFIG_BACKLIGHT_QCOM_WLED": "y",
    "CONFIG_OF_RESERVED_MEM": "y",
    "CONFIG_DMA_COHERENT_POOL": "y",
    "CONFIG_BLK_DEV_INITRD": "y",
    "CONFIG_BLK_DEV_DM": "y",
    "CONFIG_DM_CRYPT": "y",
    "CONFIG_DM_VERITY": "y",
    "CONFIG_DM_VERITY_FEC": "y",
    "CONFIG_DM_SNAPSHOT": "y",
    "CONFIG_DM_BOW": "y",
    "CONFIG_DEVTMPFS": "y",
    "CONFIG_DEVTMPFS_MOUNT": "y",
    "CONFIG_EXT4_FS": "y",
    "CONFIG_F2FS_FS": "y",
    "CONFIG_ANDROID_BINDER_IPC": "y",
    "CONFIG_ANDROID_BINDERFS": "y",
    "CONFIG_AUDIT": "y",
    "CONFIG_SECURITY": "y",
    "CONFIG_SECURITY_NETWORK": "y",
    "CONFIG_SECURITY_SELINUX": "y",
    "CONFIG_NET": "y",
    "CONFIG_INET": "y",
    "CONFIG_SCSI_UFSHCD": "y",
    "CONFIG_SCSI_UFSHCD_PLATFORM": "y",
    "CONFIG_SCSI_UFS_QCOM": "y",
    "CONFIG_FS_ENCRYPTION": "y",
    "CONFIG_FS_ENCRYPTION_INLINE_CRYPT": "y",
    "CONFIG_BLK_INLINE_ENCRYPTION": "y",
    "CONFIG_CRYPTO_AES": "y",
    "CONFIG_CRYPTO_XTS": "y",
    "CONFIG_QCOM_TSENS": "y",
    "CONFIG_QCOM_LMH": "y",
    "CONFIG_PSTORE": "y",
    "CONFIG_PSTORE_RAM": "y",
    "CONFIG_USB_DWC3_QCOM": "y",
    "CONFIG_USB_DWC3_GADGET": "y",
    "CONFIG_USB_CONFIGFS": "y",
    "CONFIG_PHY_QCOM_QMP_USB": "y",
    "CONFIG_PHY_QCOM_QUSB2": "y",
    "CONFIG_CHARGER_QCOM_SMB2": "y",
    "CONFIG_TOUCHSCREEN_NT36XXX": "y",
    "CONFIG_TOUCHSCREEN_FTS": "y",
    "CONFIG_TOUCHSCREEN_FTS_FT8719": "y",
    "CONFIG_FW_LOADER": "y",
}
ROM_DEPENDENT = {
    "CONFIG_CFG80211": "Wi-Fi stack",
    "CONFIG_MAC80211": "Wi-Fi stack (if used by ROM)",
    "CONFIG_BT": "Bluetooth stack",
    "CONFIG_QCOM_IPA": "Qualcomm IPA networking",
    "CONFIG_USB_DWC3_QCOM": "USB controller wrapper",
    "CONFIG_USB_CONFIGFS": "USB gadget/configfs",
    "CONFIG_SND_SOC": "audio framework",
    "CONFIG_MEDIA_SUPPORT": "camera/video framework",
}

def read_config(path):
    values = {}
    for line in Path(path).read_text().splitlines():
        if line.startswith("CONFIG_") and "=" in line:
            key, value = line.split("=", 1)
            values[key] = value
        elif line.startswith("# CONFIG_") and line.endswith(" is not set"):
            values[line[2:-11]] = "n"
    return values

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    cfg = read_config(args.config)
    failures = []
    lines = ["SynThink-6.12 beryllium boot-critical configuration audit",
             "Scope: resolved .config after olddefconfig; not a hardware boot certification.", ""]
    lines.append("[REQUIRED]")
    for key, expected in REQUIRED.items():
        actual = cfg.get(key, "n")
        state = "PASS" if actual == expected else "FAIL"
        lines.append(f"{state:4} {key} expected={expected} actual={actual}")
        if state == "FAIL":
            failures.append(key)
    lines.append("")
    lines.append("[ROM-DEPENDENT / REVIEW]")
    for key, label in ROM_DEPENDENT.items():
        actual = cfg.get(key, "n")
        lines.append(f"INFO {key}={actual} — {label}; compare with target ROM modules and device tree.")
    lines += ["", "[LIMITATIONS]",
              "This audit cannot verify boot image header/ramdisk/cmdline, firmware presence,",
              "runtime driver probe, Android init/service startup, bootanimation or homescreen.",
              "Do not flash based on this report alone."]
    lines += ["", "RESULT: " + ("FAIL" if failures else "PASS (static config only)")]
    report = "\n".join(lines) + "\n"
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(report)
    print(report, end="")
    if failures:
        raise SystemExit("Missing boot-critical config: " + ", ".join(failures))

if __name__ == "__main__":
    main()
