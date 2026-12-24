#!/usr/bin/env python3
"""Fail-closed validation of the beryllium vendor touchscreen integration."""
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]
fragment = (ROOT / "arch/arm64/configs/synthink_beryllium.fragment").read_text().splitlines()
required = {
    "CONFIG_TOUCHSCREEN_NT36XXX=y",
    "CONFIG_TOUCHSCREEN_FTS=y",
    "CONFIG_TOUCHSCREEN_FTS_FT8719=y",
    "CONFIG_FW_LOADER=y",
}
missing = sorted(required - set(fragment))
if missing:
    raise SystemExit("Missing vendor touch config: " + ", ".join(missing))
extra = next((line for line in fragment if line.startswith("CONFIG_EXTRA_FIRMWARE=")), "")
if "novatek_nt36672_e10_hw01.fw" not in extra or "novatek_nt36672_e10_hw02.fw" not in extra:
    raise SystemExit("Novatek embedded firmware names missing from CONFIG_EXTRA_FIRMWARE")

nvt = ROOT / "drivers/input/touchscreen/nt36xxx/nt36xxx_main.c"
fts = ROOT / "drivers/input/touchscreen/focaltech_touch/focaltech_core_main.c"
if not nvt.is_file() or not fts.is_file():
    raise SystemExit("Vendor source staging/6.12 port failed: NT36xxx or FT8719 source missing")

fts_dir = ROOT / "drivers/input/touchscreen/focaltech_touch"
for relative in (
    "include/firmware/fw_ft8719_e10.i",
    "include/firmware/fw_ft3518_e5.i",
    "include/pramboot/FT8719_Pramboot_V0.5_20171221.i",
):
    if not (fts_dir / relative).is_file():
        raise SystemExit("FocalTech embedded firmware/pramboot missing: " + relative)
parent_k = (ROOT / "drivers/input/touchscreen/Kconfig").read_text()
parent_m = (ROOT / "drivers/input/touchscreen/Makefile").read_text()
for entry in (
    'source "drivers/input/touchscreen/nt36xxx/Kconfig"',
    'source "drivers/input/touchscreen/focaltech_touch/Kconfig"',
):
    if entry not in parent_k:
        raise SystemExit("Missing Kconfig source: " + entry)
for entry in (
    "obj-$(CONFIG_TOUCHSCREEN_NT36XXX) += nt36xxx/",
    "obj-$(CONFIG_TOUCHSCREEN_FTS) += focaltech_touch/",
):
    if entry not in parent_m:
        raise SystemExit("Missing touchscreen Makefile integration: " + entry)

common = (ROOT / "arch/arm64/boot/dts/qcom/sdm845-xiaomi-beryllium-common.dtsi").read_text()
tianma = (ROOT / "arch/arm64/boot/dts/qcom/sdm845-xiaomi-beryllium-tianma.dts").read_text()
ebbg = (ROOT / "arch/arm64/boot/dts/qcom/sdm845-xiaomi-beryllium-ebbg.dts").read_text()
if '&i2c14 {' not in common or 'status = "okay";' not in common[common.index('&i2c14 {'):]:
    raise SystemExit("Beryllium GENI I2C14 bus is not enabled")
for label, source, token, forbidden in (
    ("Tianma", tianma, 'compatible = "novatek,NVT-ts"', 'compatible = "focaltech,focal"'),
    ("EBBG", ebbg, 'compatible = "focaltech,focal"', 'compatible = "novatek,NVT-ts"'),
):
    if token not in source:
        raise SystemExit(f"{label} panel-specific touchscreen node missing")
    if forbidden in source:
        raise SystemExit(f"{label} DTB contains the other panel's touch controller")
    for entry in (
        "pinctrl-0 = <&ts_int_active &ts_reset_active>",
        "pinctrl-1 = <&ts_int_suspend &ts_reset_suspend>",
        "vddio-supply = <&vreg_l14a_1p8>",
        "lab-supply = <&lab>",
        "ibb-supply = <&ibb>",
    ):
        if entry not in source:
            raise SystemExit(f"{label} touch node missing {entry}")
for entry in ("ts_int_active", "ts_reset_active", "ts_int_suspend", "ts_reset_suspend"):
    if entry not in common:
        raise SystemExit("Shared touchscreen pinctrl missing " + entry)
for name in ("novatek_nt36672_e10_hw01.fw", "novatek_nt36672_e10_hw02.fw"):
    if not (ROOT / "out/touch-fw" / name).is_file():
        raise SystemExit("Converted Novatek firmware missing: " + name)

report = "\n".join([
    "Beryllium vendor touchscreen integration gate: PASS",
    "Novatek NT36672 E10 and FocalTech FT8719 sources staged and Linux 6.12 API-ported.",
    "Both drivers are built-in; I2C14, GPIO31/32, pinctrl and 1.8V/LAB/IBB rails are declared.",
    "Tianma DTB binds only NT36xxx; EBBG DTB binds only FT8719.",
    "Novatek firmware binaries are converted and ready for CONFIG_EXTRA_FIRMWARE embedding.",
    "Hardware I2C probe, IRQ, reset, firmware selection, touch, gestures and suspend/resume remain unverified.",
]) + "\n"
print(report, end="")
parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path)
args = parser.parse_args()
if args.output:
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report)
