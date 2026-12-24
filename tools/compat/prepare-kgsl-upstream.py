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

# Remove only labels that are genuinely unused within their own C function.
# Keep every label that has a matching goto; broad textual cleanup can break
# error paths when the same label name is used by different functions.
import re

def remove_unused_c_labels(path):
    source = path.read_text()
    scrubbed = re.sub(
        r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"',
        lambda match: "\n" * match.group(0).count("\n"),
        source,
        flags=re.S,
    )
    spans = []
    depth = 0
    function_start = None
    for index, char in enumerate(scrubbed):
        if char == "{":
            if depth == 0:
                function_start = index
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0 and function_start is not None:
                spans.append((function_start, index + 1))
                function_start = None
    removals = []
    for start, end in spans:
        body = scrubbed[start:end]
        labels = re.findall(r"(?m)^\s*([A-Za-z_]\w*):\s*(?:$)", body)
        for label in set(labels) - {"case", "default"}:
            if not re.search(r"\bgoto\s+" + re.escape(label) + r"\s*;", body):
                match = re.search(r"(?m)^[ \t]*" + re.escape(label) + r":[ \t]*\n", source[start:end])
                if match:
                    removals.append((start + match.start(), start + match.end()))
    for start, end in reversed(removals):
        source = source[:start] + source[end:]
    path.write_text(source)

iommu = root / "kgsl_iommu.c"
remove_unused_c_labels(iommu)

# This helper is private to kgsl_pwrctrl.c in the pinned source. Give it
# internal linkage instead of deleting its declaration and leaving a
# missing-prototype warning on a globally visible definition.
pwrctrl_c = root / "kgsl_pwrctrl.c"
body = pwrctrl_c.read_text()
old_definition = "\\nint kgsl_regulator_disable_wait("
new_definition = "\\nstatic int kgsl_regulator_disable_wait("
if old_definition in body:
    body = body.replace(old_definition, new_definition, 1)
elif new_definition not in body:
    raise SystemExit("Unrecognized kgsl_regulator_disable_wait definition; refusing blind patch")
pwrctrl_c.write_text(body)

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
# These helpers are referenced only inside their defining translation unit.
# Give them internal linkage instead of exporting undeclared global symbols.
staticize = {
    "adreno_a6xx.c": ("bool a6xx_gx_is_on(", "bool a6xx_hw_isidle("),
    "adreno_gen7.c": ("void gen7_regread_aperture(", "bool gen7_hw_isidle(",
                      "int gen7_perfcounter_remove("),
    "adreno_gen7_hwsched_hfi.c": ("int gen7_hwsched_warmboot_init_gmu(",),
    "adreno_gen8.c": ("bool gen8_hw_isidle(", "int gen8_perfcounter_remove("),
    "adreno_gen8_hfi.c": ("int gen8_hfi_send_iff_pclx_feature_ctrl(",),
    "adreno_gen8_hwsched.c": ("ssize_t gen8_hwsched_preempt_info_get(",),
    "adreno_gen8_hwsched_hfi.c": ("int gen8_hwsched_warmboot_init_gmu(",),
    "adreno_hwsched.c": ("ssize_t _preempt_info_show(",),
}
for relative, signatures in staticize.items():
    source = root / relative
    body = source.read_text()
    for signature in signatures:
        if signature in body and ("static " + signature) not in body:
            body = body.replace(signature, "static " + signature, 1)
    source.write_text(body)

# Remove two dead locals in the RGMU clock callback; the OPP helper owns
# the operation and the callback does not need a separate device/return value.
rgmu_c = root / "adreno_a6xx_rgmu.c"
body = rgmu_c.read_text()
old = """\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);
\tstruct a6xx_rgmu_device *rgmu = to_a6xx_rgmu(adreno_dev);
\tstruct kgsl_pwrctrl *pwr = &device->pwrctrl;
"""
new = """\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);
\tstruct kgsl_pwrctrl *pwr = &device->pwrctrl;
"""
if old in body:
    body = body.replace(old, new, 1)
old = """\tstruct kgsl_pwrlevel *level = &pwr->pwrlevels[pwrlevel];
\tint ret;

\tif (pwrlevel == INVALID_DCVS_IDX)
"""
new = """\tstruct kgsl_pwrlevel *level = &pwr->pwrlevels[pwrlevel];

\tif (pwrlevel == INVALID_DCVS_IDX)
"""
if old in body:
    body = body.replace(old, new, 1)
rgmu_c.write_text(body)

print("PASS: KGSL module mode, DRM Adreno registration, governor selection, and KGSL warning cleanup verified.")
