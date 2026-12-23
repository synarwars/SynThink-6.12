#!/usr/bin/env python3
"""Apply narrow Linux 6.12 API updates to temporary Chimera touch-driver copies."""
from __future__ import annotations
import argparse
import re
from pathlib import Path

def once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one match, found {count}")
    return text.replace(old, new, 1)

GPIO_COMPAT = r"""
/* Legacy DT GPIO flag API compatibility: these drivers do not consume flags. */
static inline int beryllium_of_get_named_gpio_flags(const struct device_node *np,
                                                     const char *name, int index,
                                                     u32 *flags)
{
	if (flags)
		*flags = 0;
	return of_get_named_gpio(np, name, index);
}
#define of_get_named_gpio_flags beryllium_of_get_named_gpio_flags
"""

def add_include(text: str, include: str) -> str:
    if include in text:
        return text
    anchor = "#include <linux/of_gpio.h>\n"
    if anchor in text:
        return text.replace(anchor, anchor + include + "\n", 1)
    anchor = "#include <linux/module.h>\n"
    if anchor in text:
        return text.replace(anchor, anchor + include + "\n", 1)
    anchor = '#include "focaltech_core.h"\n'
    if anchor in text:
        return text.replace(anchor, anchor + include + "\n", 1)
    raise SystemExit(f"cannot insert {include}: include anchor missing")

def add_gpio_compat(text: str) -> str:
    if "beryllium_of_get_named_gpio_flags" in text:
        return text
    anchor = "#include <linux/of_gpio.h>\n"
    if anchor not in text:
        raise SystemExit("GPIO compatibility shim requires linux/of_gpio.h")
    return text.replace(anchor, anchor + GPIO_COMPAT + "\n", 1)

def patch_proc_ops(text: str, label: str, old: str, new: str) -> str:
    return once(text, old, new, label)

def convert_named_proc_fops(path: Path, names: tuple[str, ...]) -> None:
    text = path.read_text()
    for name in names:
        pattern = re.compile(
            r"static const struct file_operations " + re.escape(name) + r" = \{(.*?)\n\};",
            re.S,
        )
        matches = list(pattern.finditer(text))
        if len(matches) != 1:
            raise SystemExit(f"{path.name}:{name}: expected one file_operations table, found {len(matches)}")
        match = matches[0]
        body = match.group(1).replace(".owner = THIS_MODULE,\n", "")
        for old_field, new_field in ((".open", ".proc_open"), (".read", ".proc_read"),
                                     (".write", ".proc_write"), (".llseek", ".proc_lseek"),
                                     (".release", ".proc_release")):
            body = re.sub(r"(?m)(^\s*)" + re.escape(old_field) + r"(?=\s*=)", r"\1" + new_field, body)
        replacement = "static const struct proc_ops " + name + " = {" + body + "\n};"
        text = text[:match.start()] + replacement + text[match.end():]
    path.write_text(text)

def patch_remove_signature(text: str, start: str, end: str, new_start: str, label: str) -> str:
    begin = text.find(start)
    finish = text.find(end, begin + len(start))
    if begin < 0 or finish < 0:
        raise SystemExit(f"{label}: function block not found")
    block = text[begin:finish]
    block = once(block, start, new_start, f"{label} signature")
    block = once(block, "\treturn 0;\n", "", f"{label} return")
    return text[:begin] + block + text[finish:]

def patch_nvt(path: Path) -> None:
    text = path.read_text()
    text = once(text, "struct fb_event *evdata = data;", "struct drm_notify_data *evdata = data;", "NVT notifier payload")
    text = add_include(text, "#include <linux/pinctrl/consumer.h>")
    text = add_gpio_compat(text)
    text = patch_proc_ops(text, "NVT proc_ops",
        "static const struct file_operations nvt_flash_fops = {\n\t.owner = THIS_MODULE,\n\t.open = nvt_flash_open,\n\t.release = nvt_flash_close,\n\t.read = nvt_flash_read,\n};",
        "static const struct proc_ops nvt_flash_fops = {\n\t.proc_open = nvt_flash_open,\n\t.proc_release = nvt_flash_close,\n\t.proc_read = nvt_flash_read,\n};")
    text = once(text,
        "static int32_t nvt_ts_probe(struct i2c_client *client, const struct i2c_device_id *id)",
        "static int32_t nvt_ts_probe(struct i2c_client *client)", "NVT I2C probe signature")
    text = patch_remove_signature(text, "static int32_t nvt_ts_remove(struct i2c_client *client)",
                                  "static int32_t nvt_ts_suspend(struct device *dev)",
                                  "static void nvt_ts_remove(struct i2c_client *client)",
                                  "NVT I2C remove signature")
    text = once(text, 'class_create(THIS_MODULE, "touch")', 'class_create("touch")', "NVT class_create API")
    if "drm_panel_reset_skip_enable" not in text or "struct drm_notify_data *evdata" not in text:
        raise SystemExit("NVT DRM panel notifier / gesture reset integration missing after API port")

    ext_proc = path.parent / "nt36xxx_ext_proc.c"
    ext_text = ext_proc.read_text()
    pattern = re.compile(r"static const struct file_operations (\w+) = \{(.*?)\n\};", re.S)
    matches = list(pattern.finditer(ext_text))
    if len(matches) != 6:
        raise SystemExit(f"NVT ext proc_ops: expected six proc file_operations tables, found {len(matches)}")
    def to_proc_ops(match):
        body = match.group(2)
        body = body.replace(".owner = THIS_MODULE,\n", "")
        for old_field, new_field in ((".open =", ".proc_open ="), (".read =", ".proc_read ="),
                                     (".write =", ".proc_write ="), (".llseek =", ".proc_lseek ="),
                                     (".release =", ".proc_release =")):
            body = body.replace(old_field, new_field)
        return "static const struct proc_ops " + match.group(1) + " = {" + body + "\n};"
    ext_text = pattern.sub(to_proc_ops, ext_text)
    if "struct file_operations" in ext_text:
        raise SystemExit("NVT ext proc_ops conversion left legacy file_operations")
    ext_proc.write_text(ext_text)
    convert_named_proc_fops(path.parent / "nt36xxx_mp_ctrlram.c",
                            ("nvt_selftest_fops", "nvt_selftest_ops"))
    path.write_text(text)
    path.rename(path.with_name("nt36xxx_main.c"))
    (path.parent / "Makefile").write_text(
        "obj-m += nt36xxx.o\n"
        "nt36xxx-y := nt36xxx_main.o nt36xxx_fw_update.o nt36xxx_ext_proc.o nt36xxx_mp_ctrlram.o\n"
    )
def patch_fts(path: Path) -> None:
    text = path.read_text()
    if "#include <drm/drm_notifier.h>" not in text or "struct drm_notify_data *evdata" not in text:
        raise SystemExit("FocalTech source is missing the DRM panel notifier ABI")
    text = add_include(text, "#include <linux/pinctrl/consumer.h>")
    text = add_include(text, "#include <linux/of_gpio.h>")
    text = add_gpio_compat(text)
    text = patch_proc_ops(text, "FTS lockdown proc_ops",
        "static const struct file_operations fts_lockdown_info_ops = {\n\t.read = fts_lockdown_info_read,\n};",
        "static const struct proc_ops fts_lockdown_info_ops = {\n\t.proc_read = fts_lockdown_info_read,\n};")
    text = patch_proc_ops(text, "FTS firmware proc_ops",
        "static const struct file_operations fts_fw_version_ops = {\n\t.read = fts_fw_version_read,\n};",
        "static const struct proc_ops fts_fw_version_ops = {\n\t.proc_read = fts_fw_version_read,\n};")
    convert_named_proc_fops(path.parent / "focaltech_ex_fun.c", ("fts_proc_fops",))
    text = once(text,
        "static int fts_ts_probe(struct i2c_client *client, const struct i2c_device_id *id)",
        "static int fts_ts_probe(struct i2c_client *client)", "FTS I2C probe signature")
    # This legacy DSI helper is only for an optional Visionox-specific gate.
    # Neither beryllium panel uses that gate; remove it instead of inventing
    # a fake provider symbol.
    text, n = re.subn(r"(?m)^extern const char \\*dsi_get_display_name\\(void\\);\\s*\\n", "", text)
    if n != 1:
        raise SystemExit(f"FTS legacy DSI helper declaration: expected one match, found {n}")
    text, n = re.subn(r"(?m)^\\s*const char \\*display_name;\\s*\\n", "", text)
    if n != 1:
        raise SystemExit(f"FTS legacy DSI helper local: expected one match, found {n}")
    text, n = re.subn(r"(?ms)^\\tif \\(pdata->check_display_name\\) \\{.*?^\\t\\}\\n", "", text)
    if n != 1:
        raise SystemExit(f"FTS obsolete Visionox-only DSI gate: expected one match, found {n}")
    text = patch_remove_signature(text, "static int fts_ts_remove(struct i2c_client *client)",
                                  "static int fts_ts_suspend(struct device *dev)",
                                  "static void fts_ts_remove(struct i2c_client *client)",
                                  "FTS I2C remove signature")
    path.write_text(text)

    flash = path.parent / "focaltech_flash.c"
    flash_text = flash.read_text()
    flash_text = once(flash_text, "\tmm_segment_t old_fs;\n", "", "FTS set_fs declaration")
    flash_text = once(flash_text,
        "\told_fs = get_fs();\n\tset_fs(KERNEL_DS);\n\tpos = 0;\n\tret = vfs_read(filp, *file_buf, file_len, &pos);",
        "\tpos = 0;\n\tret = kernel_read(filp, *file_buf, file_len, &pos);",
        "FTS kernel_read migration")
    flash_text = once(flash_text, "\tset_fs(old_fs);\n", "", "FTS set_fs removal")
    flash_text = once(flash_text,
        "\tif (ret < 0)\n\t\tFTS_ERROR(\"read file fail\");",
        "\tif (ret < 0)\n\t\tFTS_ERROR(\"read file fail\");\n\telse if (ret != file_len)\n\t\tret = -EIO;",
        "FTS short-read check")
    flash.write_text(flash_text)
    path.rename(path.with_name("focaltech_core_main.c"))
    (path.parent / "Makefile").write_text(
        "obj-m += focaltech_ts.o\n"
        "focaltech_ts-y := focaltech_core_main.o focaltech_ex_fun.o focaltech_ex_mode.o focaltech_flash.o focaltech_gesture.o focaltech_esdcheck.o focaltech_i2c.o focaltech_point_report_check.o\n"
        "focaltech_ts-y += focaltech_flash/focaltech_upgrade_ft8719.o focaltech_flash/focaltech_upgrade_ft5452.o\n"
    )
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
    print(f"PASS: {args.driver} Linux 6.12 notifier, GPIO, pinctrl, procfs and I2C API updates: {source}")

if __name__ == "__main__":
    main()
