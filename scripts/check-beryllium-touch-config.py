#!/usr/bin/env python3
"""Fail-closed guard against selecting unrelated upstream touchscreen drivers."""
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]
FRAGMENTS = [
    ROOT / "arch/arm64/configs/synthink_beryllium.fragment",
    ROOT / "arch/arm64/configs/synthink_beryllium_services.fragment",
]
WRONG = "CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y"
UPSTREAM_NVT = ROOT / "drivers/input/touchscreen/novatek-nvt-ts.c"
lines = []
for path in FRAGMENTS:
    text = path.read_text()
    if WRONG in text.splitlines():
        raise SystemExit(f"ERROR: {path.relative_to(ROOT)} enables unrelated NT11205 driver")
if not UPSTREAM_NVT.is_file():
    raise SystemExit("ERROR: expected upstream Novatek source missing; re-check driver identity")
source_head = UPSTREAM_NVT.read_text()[:500]
if "NT11205" not in source_head:
    raise SystemExit("ERROR: upstream Novatek driver identity changed; review this guard")
lines += [
    "Beryllium touchscreen configuration guard",
    "PASS: unrelated upstream NT11205 Novatek driver is not selected.",
    "BLOCKED: vendor Novatek NT36xxx driver is not yet ported into this tree.",
    "BLOCKED: vendor FocalTech FT8719 driver is not yet ported into this tree.",
    "PENDING: port and compile both vendor drivers, then validate I2C probe/IRQ/reset/rails on hardware.",
    "NOTE: this guard prevents a false-positive config; it does not provide touchscreen support.",
]
report = "\\n".join(lines) + "\\n"
print(report, end="")
parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path)
args = parser.parse_args()
if args.output:
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report)
