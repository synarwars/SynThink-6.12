#!/usr/bin/env python3
"""Adapt the legacy NVT notifier payload type to the Linux 6.12 DRM panel bridge."""
from __future__ import annotations
import argparse
from pathlib import Path

def patch_nvt(path: Path) -> None:
    text = path.read_text()
    old = "struct fb_event *evdata = data;"
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"NVT notifier payload: expected one fb_event cast, found {count}")
    text = text.replace(old, "struct drm_notify_data *evdata = data;")
    if "#include <drm/drm_notifier.h>" not in text:
        raise SystemExit("NVT source is missing the DRM panel notifier header")
    if "drm_panel_reset_skip_enable" not in text:
        raise SystemExit("NVT source lost gesture-aware panel reset coordination")
    path.write_text(text)

def patch_fts(path: Path) -> None:
    text = path.read_text()
    if "#include <drm/drm_notifier.h>" not in text:
        raise SystemExit("FocalTech source is missing the DRM panel notifier header")
    if "struct drm_notify_data *evdata" not in text:
        raise SystemExit("FocalTech notifier payload does not match the DRM panel notifier ABI")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--driver", choices=("nvt", "fts"), required=True)
    parser.add_argument("--source-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.driver == "nvt":
        source = args.source_dir / "nt36xxx.c"
        patch_nvt(source)
    else:
        source = args.source_dir / "focaltech_core.c"
        patch_fts(source)
    print(f"PASS: {args.driver} notifier uses the Linux 6.12 DRM panel notifier ABI: {source}")

if __name__ == "__main__":
    main()
