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

adreno = (root / "adreno.h").read_text()
if "ADRENO_TARGET(a630" not in adreno:
    raise SystemExit("Pinned KGSL source does not contain the Adreno 630 target")

# Enforce a single GPU owner: the DRM Adreno component must not match the
# standard qcom,adreno node that KGSL claims on SDM845.
for source, marker in (
    (Path("drivers/gpu/drm/msm/msm_drv.c"), "static const struct of_device_id msm_gpu_match[]"),
    (Path("drivers/gpu/drm/msm/adreno/adreno_device.c"), "static const struct of_device_id dt_match[]"),
):
    body = source.read_text()
    start = body.index(marker)
    end = body.index("};", start)
    if '"qcom,adreno"' in body[start:end]:
        raise SystemExit(f"DRM still matches the KGSL-owned Adreno node: {source}")
print("PASS: Qualcomm KGSL pinned source verified; in-tree mode prepared; DRM/ KGSL GPU ownership is exclusive.")
