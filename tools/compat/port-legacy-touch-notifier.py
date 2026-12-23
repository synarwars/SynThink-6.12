#!/usr/bin/env python3
"""Adapt legacy beryllium touchscreen blank notifications for Linux 6.12 fbdev."""
from __future__ import annotations
import argparse
from pathlib import Path

def replace_exact(text: str, old: str, new: str, expected: int, label: str) -> str:
    count = text.count(old)
    if count != expected:
        raise SystemExit(f"{label}: expected {expected} occurrence(s), found {count}")
    return text.replace(old, new)

def patch_nvt(path: Path) -> None:
    text = path.read_text()
    text = replace_exact(text, "#include <drm/drm_notifier.h>\n", "#include <linux/fb.h>\n", 1, "NVT notifier include")
    text = replace_exact(text, "#include <drm/drm_panel.h>\n", "", 1, "NVT panel include")
    for old, new, count in (
        ("DRM_EARLY_EVENT_BLANK", "FB_EARLY_EVENT_BLANK", 1),
        ("DRM_EVENT_BLANK", "FB_EVENT_BLANK", 1),
        ("DRM_BLANK_POWERDOWN", "FB_BLANK_POWERDOWN", 1),
        ("DRM_BLANK_UNBLANK", "FB_BLANK_UNBLANK", 2),
        ("drm_register_client", "fb_register_client", 1),
        ("drm_unregister_client", "fb_unregister_client", 2),
        ("\t\t\t\tdrm_panel_reset_skip_enable(true);\n", "", 1),
        ("\t\t\t\tdrm_panel_reset_skip_enable(false);\n", "", 1),
    ):
        text = replace_exact(text, old, new, count, f"NVT {old}")
    if "drm_" in text and "drm_notifier" in text:
        raise SystemExit("NVT notifier patch left an obsolete DRM notifier reference")
    path.write_text(text)

def patch_fts(path: Path) -> None:
    text = path.read_text()
    text = replace_exact(text, "#include <drm/drm_notifier.h>\n", "#include <linux/fb.h>\n", 1, "FTS notifier include")
    for old, new, count in (
        ("struct drm_notify_data *evdata", "struct fb_event *evdata", 1),
        ("DRM_EVENT_BLANK", "FB_EVENT_BLANK", 1),
        ("DRM_BLANK_UNBLANK", "FB_BLANK_UNBLANK", 1),
        ("DRM_BLANK_POWERDOWN", "FB_BLANK_POWERDOWN", 1),
        ("drm_register_client", "fb_register_client", 1),
        ("drm_unregister_client", "fb_unregister_client", 1),
    ):
        text = replace_exact(text, old, new, count, f"FTS {old}")
    path.write_text(text)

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
    print(f"PASS: {args.driver} legacy display-blank notifier adapted to Linux 6.12 fbdev API: {source}")

if __name__ == "__main__":
    main()
