#!/usr/bin/env python3
"""Prepare the pinned Qualcomm KGSL source for an in-tree Linux 6.12 build."""
from pathlib import Path

root = Path("drivers/gpu/msm")
kbuild = root / "Kbuild"
kconfig = root / "Kconfig"
required = (kbuild, kconfig, root / "adreno.h", root / "adreno_a6xx.c",
            root / "adreno_a6xx_gmu.c", root / "kgsl_iommu.c")
missing = [str(p) for p in required if not p.is_file()]
if missing:
    raise SystemExit("KGSL submodule is incomplete: " + ", ".join(missing))

text = kbuild.read_text()
start_marker = "# If we're not GVM and not in an Android tree, select KGSL config"
end_marker = "include $(KGSL_PATH)/config/gki_k2c.conf"
if start_marker not in text or end_marker not in text:
    raise SystemExit("Unrecognized pinned KGSL Kbuild; refusing to patch blindly")
start = text.index(start_marker)
end = text.index(end_marker, start)
text = (text[:start] +
        "# SynThink builds KGSL in-tree; preserve CONFIG_QCOM_KGSL=y from Kconfig.\n\n" +
        text[end:])
if "CONFIG_QCOM_KGSL = m" in text:
    raise SystemExit("KGSL Kbuild still forces external-module mode")
if "obj-$(CONFIG_QCOM_KGSL) += msm_kgsl.o" not in text:
    raise SystemExit("KGSL aggregate target is missing")
kbuild.write_text(text)

# Linux 6.12 added a trace-ID map argument to coresight_ops_source.enable.
# Keep the KGSL implementation body unchanged and adapt only its API wrapper.
coresight = root / "adreno_coresight.c"
body = coresight.read_text()
old = """#if (KERNEL_VERSION(6, 4, 0) >= LINUX_VERSION_CODE)
static int adreno_coresight_enable(struct coresight_device *csdev,
\t\t\t\tstruct perf_event *event, u32 mode)
{
\treturn _adreno_coresight_enable(csdev, event, mode);
}
#else
static int adreno_coresight_enable(struct coresight_device *csdev,
\t\t\t\tstruct perf_event *event, enum cs_mode mode)
{
\treturn _adreno_coresight_enable(csdev, event, mode);
}
#endif"""
new = """#if (KERNEL_VERSION(6, 12, 0) <= LINUX_VERSION_CODE)
static int adreno_coresight_enable(struct coresight_device *csdev,
\t\t\t\tstruct perf_event *event, enum cs_mode mode,
\t\t\t\tstruct coresight_trace_id_map *id_map)
{
\treturn _adreno_coresight_enable(csdev, event, mode);
}
#elif (KERNEL_VERSION(6, 4, 0) >= LINUX_VERSION_CODE)
static int adreno_coresight_enable(struct coresight_device *csdev,
\t\t\t\tstruct perf_event *event, u32 mode)
{
\treturn _adreno_coresight_enable(csdev, event, mode);
}
#else
static int adreno_coresight_enable(struct coresight_device *csdev,
\t\t\t\tstruct perf_event *event, enum cs_mode mode)
{
\treturn _adreno_coresight_enable(csdev, event, mode);
}
#endif"""
if old in body:
    body = body.replace(old, new, 1)
elif new not in body:
    raise SystemExit("Unrecognized KGSL CoreSight enable wrapper; refusing blind API patch")
if body.count("struct coresight_trace_id_map *id_map") != 1:
    raise SystemExit("Linux 6.12 CoreSight trace-ID map adapter missing or duplicated")
coresight.write_text(body)

adreno = (root / "adreno.h").read_text()
if "ADRENO_TARGET(a630" not in adreno:
    raise SystemExit("Pinned KGSL source does not contain the Adreno 630 target")

# Enforce one Adreno implementation, not merely one DT match. The DRM MSM
# composite must retain DPU/DSI display objects while excluding its duplicate
# Adreno GPU backend; otherwise vmlinux fails with duplicate A6xx symbols.
drm_makefile = Path("drivers/gpu/drm/msm/Makefile")
drm_make = drm_makefile.read_text()
old_link = "msm-y += $(adreno-y) $(msm-display-y)"
new_link = "# Adreno is owned by Qualcomm KGSL on this Android target. Keep MSM DRM's\n# DPU/DSI display path, but do not link the duplicate DRM Adreno GPU backend.\nmsm-y += $(msm-display-y)"
if old_link in drm_make:
    drm_make = drm_make.replace(old_link, new_link, 1)
elif new_link not in drm_make:
    raise SystemExit("DRM MSM composite does not match the expected Adreno/display link layout")
if "msm-y += $(adreno-y)" in drm_make:
    raise SystemExit("DRM Adreno objects are still linked alongside KGSL")
drm_makefile.write_text(drm_make)

for source, marker in (
    (Path("drivers/gpu/drm/msm/msm_drv.c"), "static const struct of_device_id msm_gpu_match[]"),
    (Path("drivers/gpu/drm/msm/adreno/adreno_device.c"), "static const struct of_device_id dt_match[]"),
):
    body = source.read_text()
    start = body.index(marker)
    end = body.index("};", start)
    if '"qcom,adreno"' in body[start:end]:
        raise SystemExit(f"DRM still matches the KGSL-owned Adreno node: {source}")
print("PASS: KGSL is the only Adreno backend; DRM MSM retains display-only objects.")
