# Beryllium Adreno 630 driver ownership audit

Date: 2026-12-23  
Target: POCO F1 / beryllium, SDM845, Adreno 630  
Branch: `main`

## Result

The pinned Qualcomm KGSL candidate now passes a full Linux 6.12 kernel build, external-module MODPOST, and final `msm_kgsl.ko` link in CI. It is **not yet safe to load or enable in the production DT** because the current tree has a concrete GPU platform-device ownership collision between upstream DRM/MSM and KGSL.

## Evidence in the current tree

### Existing GPU node

`arch/arm64/boot/dts/qcom/sdm845.dtsi` defines `gpu@5000000` with:

- compatible: `qcom,adreno-630.2`, `qcom,adreno`
- MMIO resources named `kgsl_3d0_reg_memory` and `cx_mem`
- GPU IRQ SPI 300
- `iommus = <&adreno_smmu 0>`
- OPP table, GMU phandle and `gfx-mem` interconnect
- GMU node has its own register ranges, IRQs, clocks, power domains, IOMMU and OPP table.
- The beryllium common DTS enables both `&gpu` and `&gmu`; the GPU zap-shader node points to `qcom/sdm845/beryllium/a630_zap.mbn`.

The GPU OPP table currently tops out at 710 MHz and includes 675, 596, 520, 414, 342 and 257 MHz. Do not add 800+ MHz OPPs until voltage, binning, thermal and sustained-load margins are measured.

### DRM/MSM claims the same node

- The beryllium fragment sets `CONFIG_DRM_MSM=y`.
- `drivers/gpu/drm/msm/adreno/adreno_device.c` registers the DRM Adreno platform driver and its `dt_match` table matches `qcom,adreno` and legacy `qcom,kgsl-3d0`.
- The DRM component binds to the GPU device and participates in the MSM DRM device's component assembly.

### KGSL claims the same node

- Pinned KGSL source SHA: `9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473`.
- `adreno.c` registers platform driver name `kgsl-3d`; its OF match table includes `qcom,adreno`, `qcom,kgsl-3d0` and `qcom,kgsl`.
- `adreno_device_probe()` maps `kgsl_3d0_reg_memory`, optional `cx_mem`/legacy `cx_misc`, configures power and bus, and initializes the KGSL device.
- Therefore the existing `qcom,adreno` fallback compatible can match both driver stacks. Enabling KGSL without removing or separating the DRM GPU component is not a safe integration.

## Decision

Keep the current production GPU DT binding unchanged for now. The external-module CI success is source/API compatibility evidence only. Do not add `CONFIG_QCOM_KGSL`, do not enable a KGSL module for automatic loading, and do not alter the shared GPU compatible list until the driver-ownership architecture is resolved.

The target ROM's legacy Qualcomm Android userspace may require KGSL UAPI, while the current Linux DRM/MSM stack is not a drop-in KGSL UAPI replacement. Before choosing the final arrangement, verify the ROM's actual graphics stack (KGSL ioctls/libGLES vendor libraries/HWC) and determine whether the DRM KMS master can operate with its Adreno GPU component detached. If it cannot, a deliberate KMS/GPU split or a different display architecture is required; simply enabling both drivers will not work.

## Required next gates

1. Inspect the exact KGSL A630 GPU core entry and its GMU/firmware requirements against this DT and the vendor firmware set.
2. Audit the KGSL power, bus, OPP, IOMMU, SMMU aperture and secure firmware paths against beryllium MP v2.1 runtime evidence.
3. Resolve DRM/MSM component binding without allowing two drivers to own the same platform device.
4. Add an integration-only CI configuration after the architecture is selected; require full kernel build, DTB build, module/built-in symbol checks and binding assertions.
5. Only then test module probe, `/dev/kgsl-3d0`, KGSL sysfs, GPU frequency/thermal controls, vendor EGL, Vulkan and SurfaceFlinger on hardware.

## Boot safety

GPU ownership and firmware startup can affect SurfaceFlinger and bootanimation even after the kernel reaches Android init. Do not use the current experimental artifact as a flashable boot image. Final acceptance remains POCO logo -> Android bootanimation -> interactive homescreen, with pstore/dmesg/logcat evidence and functional display/touch/GPU.

## Validation records

- Strict KGSL full build + MODPOST + `.ko` link passed: [run 51250191909](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909), artifact [17629808526](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909/artifacts/17629808526).
- Retry also passed: [run 51240508286](https://github.com/synarwars/SynThink-6.12/actions/runs/51240508286).
- Non-fatal warning: unused `kgsl_regulator_disable_wait` declaration in `kgsl_pwrctrl.h`.
