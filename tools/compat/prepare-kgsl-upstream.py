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
old_devfreq_include = "-I$(KERNEL_SRC)/drivers/devfreq"
new_devfreq_include = "-I$(srctree)/drivers/devfreq"
if text.count(old_devfreq_include) != 1:
    raise SystemExit("Unexpected KGSL devfreq include path; refusing blind Kbuild patch")
text = text.replace(old_devfreq_include, new_devfreq_include, 1)
kbuild.write_text(text)

# Keep the pinned KGSL governor APIs explicitly prototyped. These routines
# are cross-translation-unit entry points or callback helpers; do not make
# them static merely to silence -Wmissing-prototypes.
def add_prototypes(relative, anchor, prototypes, label):
    source = root / relative
    text = source.read_text()
    block = "\n".join(prototypes) + "\n"
    if all(proto in text for proto in prototypes):
        return
    if any(proto.split("(")[0] in text for proto in prototypes):
        raise SystemExit(f"Partial or changed {label} prototype block; refusing blind patch")
    if anchor not in text:
        raise SystemExit(f"Cannot locate {label} insertion point")
    text = text.replace(anchor, anchor + block, 1)
    source.write_text(text)

add_prototypes(
    "governor_msm_adreno_tz.c",
    '#include "governor.h"\n',
    [
        "u64 suspend_time_ms(void);",
        "void compute_work_load(struct devfreq_dev_status *stats,",
        "\t\tstruct devfreq_msm_adreno_tz_data *priv, struct devfreq *devfreq);",
        "int msm_adreno_tz_init(void);",
        "void msm_adreno_tz_exit(void);",
    ],
    "msm-adreno-tz governor",
)
add_prototypes(
    "governor_gpubw_mon.c",
    '#include "governor.h"\n',
    [
        "int devfreq_gpubw_init(void);",
        "void devfreq_gpubw_exit(void);",
    ],
    "GPU bandwidth governor",
)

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

# Remove only the labels proven unused by the Linux 6.12 compiler.
# Preserve cleanup statements and all live goto targets.
import re

iommu = root / "kgsl_iommu.c"
body = iommu.read_text()
common_start = body.index("static int kgsl_iommu_setup_context_common(")
standard_start = body.index("static int kgsl_iommu_setup_context_standard(", common_start)
common = body[common_start:standard_start]
common, removed_node_label = re.subn(r"(?m)^err_node_put:\n", "", common, count=1)
common, removed_common_err = re.subn(r"(?m)^err:\n", "", common, count=1)
if removed_node_label != 1 or removed_common_err != 1:
    raise SystemExit("KGSL common-context unused labels changed; inspect error path before patching")

standard_end = body.index("\nint kgsl_iommu_probe_standard(", standard_start)
standard = body[standard_start:standard_end]
standard, removed_standard_err = re.subn(r"(?m)^err:\n", "", standard, count=1)
if removed_standard_err != 1:
    raise SystemExit("KGSL standard-context unused err label changed; inspect before patching")

body = body[:common_start] + common + standard + body[standard_end:]
iommu.write_text(body)

# This helper is private to kgsl_pwrctrl.c in the pinned source. Give it
# internal linkage instead of deleting its declaration and leaving a
# missing-prototype warning on a globally visible definition.
pwrctrl_c = root / "kgsl_pwrctrl.c"
body = pwrctrl_c.read_text()
old_definition = "\nint kgsl_regulator_disable_wait("
new_definition = "\nstatic int kgsl_regulator_disable_wait("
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

# Remove only the genuinely unused locals from a6xx_rgmu_clock_set().
# Keep the RGMU device pointer in a6xx_rgmu_enable_clks(): that function
# dereferences its clocks, platform device and bulk clock array.
rgmu_c = root / "adreno_a6xx_rgmu.c"
body = rgmu_c.read_text()

def patch_function(source, signature, next_signature, old_block, new_block, label):
    start = source.index(signature)
    end = source.index(next_signature, start)
    function = source[start:end]
    if function.count(old_block) != 1:
        raise SystemExit(f"Unexpected {label} body; refusing blind KGSL cleanup")
    function = function.replace(old_block, new_block, 1)
    return source[:start] + function + source[end:]

body = patch_function(
    body,
    "static int a6xx_rgmu_clock_set(",
    "static int a6xx_gpu_boot(",
    """\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);
\tstruct a6xx_rgmu_device *rgmu = to_a6xx_rgmu(adreno_dev);
\tstruct kgsl_pwrctrl *pwr = &device->pwrctrl;
\tstruct kgsl_pwrlevel *level = &pwr->pwrlevels[pwrlevel];
\tint ret;
""",
    """\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);
\tstruct kgsl_pwrctrl *pwr = &device->pwrctrl;
\tstruct kgsl_pwrlevel *level = &pwr->pwrlevels[pwrlevel];
""",
    "a6xx_rgmu_clock_set",
)

enable_start = body.index("static int a6xx_rgmu_enable_clks(")
enable_end = body.index("\n}", enable_start)
enable_clks = body[enable_start:enable_end]
if "struct a6xx_rgmu_device *rgmu = to_a6xx_rgmu(adreno_dev);" not in enable_clks:
    raise SystemExit("a6xx_rgmu_enable_clks lost its required RGMU device pointer")
if "rgmu->rgmu_clk" not in enable_clks or "rgmu->clks" not in enable_clks:
    raise SystemExit("a6xx_rgmu_enable_clks no longer has required clock references")
rgmu_c.write_text(body)

print("PASS: KGSL module mode, DRM Adreno registration, governor selection, and KGSL warning cleanup verified.")
