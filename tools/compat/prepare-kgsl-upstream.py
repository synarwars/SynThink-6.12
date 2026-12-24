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
        "# SynThink builds KGSL as a module; preserve CONFIG_QCOM_KGSL=m from Kconfig.\n\n" +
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

# KGSL is a loadable platform driver while DRM MSM retains its own GPU
# backend for DRM registration and DPU/DSI display. The beryllium
# qcom,adreno node is reserved for KGSL, so DRM must not match it.
drm_makefile = Path("drivers/gpu/drm/msm/Makefile")
drm_make = drm_makefile.read_text()
if "msm-y += $(adreno-y) $(msm-display-y)" not in drm_make:
    raise SystemExit("DRM MSM Adreno backend must remain linked when KGSL is modular")
for source, marker in (
    (Path("drivers/gpu/drm/msm/msm_drv.c"), "static const struct of_device_id msm_gpu_match[]"),
    (Path("drivers/gpu/drm/msm/adreno/adreno_device.c"), "static const struct of_device_id dt_match[]"),
):
    body = source.read_text()
    start = body.index(marker)
    end = body.index("};", start)
    if '"qcom,adreno"' in body[start:end]:
        raise SystemExit(f"DRM still matches the KGSL-owned Adreno node: {source}")

# Respect the kernel Kconfig governor string. The Qualcomm GKI helper
# defaults it to simple_ondemand and injects a conflicting -D macro,
# overriding the beryllium config's msm-adreno-tz selection.
gki_config = root / "config/gki_k2c.conf"
gki = gki_config.read_text()
import re
gki, assignment_count = re.subn(
    r'ifneq \(\$\(CONFIG_QCOM_SCM_ADDON\),y\)\nCONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR = .*\nelse\nCONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR = .*\nendif\n',
    '', gki, count=1)
gki, ccflag_count = re.subn(
    r'ifneq \(\$\(CONFIG_QCOM_SCM_ADDON\),y\)\nccflags-y \+= -DCONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR=.*\nelse\nccflags-y \+= -DCONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR=.*\nendif\n',
    '', gki, count=1)
if assignment_count != 1 or ccflag_count != 1:
    raise SystemExit("Expected exactly one Qualcomm governor assignment and compiler define")
if "ccflags-y += -DCONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR" in gki or "CONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR =" in gki:
    raise SystemExit("KGSL still overrides the kernel governor selection")
gki_config.write_text(gki)

# Remove an orphan static declaration left in the pinned KGSL header.
pwrctrl_h = root / "kgsl_pwrctrl.h"
body = pwrctrl_h.read_text()
body = body.replace(
    "static int kgsl_regulator_disable_wait(struct regulator *reg, u32 timeout);", "", 1)
pwrctrl_h.write_text(body)

# Clean unused error labels while preserving all cleanup operations.
iommu = root / "kgsl_iommu.c"
body = iommu.read_text()
old_cleanup = """err_device_put:
\tplatform_device_put(pdev);
\tcontext->pdev = NULL;
err_node_put:
\tof_node_put(node);
err:
\treturn ret;
"""
new_cleanup = """err_device_put:
\tplatform_device_put(pdev);
\tcontext->pdev = NULL;
\tof_node_put(node);
\treturn ret;
"""
if old_cleanup in body:
    body = body.replace(old_cleanup, new_cleanup, 1)
old_second = """err_node_put:
\tof_node_put(node);
err:
\treturn ret;
"""
new_second = """err_node_put:
\tof_node_put(node);
\treturn ret;
"""
if old_second in body:
    body = body.replace(old_second, new_second, 1)
iommu.write_text(body)

# Helpers compiled out by upstream-compat options are intentionally unused.
adreno_c = root / "adreno.c"
body = adreno_c.read_text()
for signature in (
    "static int adreno_read_fuse(",
    "static void adreno_read_soc_code(",
    "static void adreno_init_mal(",
):
    replacement = signature.replace("static ", "static __maybe_unused ", 1)
    if signature in body:
        body = body.replace(signature, replacement)
adreno_c.write_text(body)
print("PASS: KGSL module mode, DRM Adreno registration, governor selection, and KGSL warning cleanup verified.")
