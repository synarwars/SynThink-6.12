# Adreno userspace ABI / bootanimation risk

## Observed ROM and kernel state

- The user's working ROM reports `ro.hardware.egl=adreno`, `ro.hardware.vulkan=adreno`, and runs QTI display allocator / display-color HAL services.
- SynThink-6.12 currently contains the upstream `drivers/gpu/drm/msm` stack. A repository-wide path audit found no `drivers/gpu/msm/kgsl` implementation and no `QCOM_KGSL` Kconfig symbol.
- The 4.9 Chimera source contains a full downstream KGSL implementation under `drivers/gpu/msm/` (85 files including `kgsl.c`, `kgsl_ioctl.c`, Adreno A6xx, GMU, IOMMU and memory management).

## Why this matters

Qualcomm's proprietary Adreno userspace communicates with the kernel through `/dev/kgsl-3d0` ioctls and mmap; Google Project Zero documents this userspace-to-KGSL interface. Android's Qualcomm KGSL Kconfig describes KGSL as required for hardware-accelerated OpenGL, compute and Vulkan. Upstream DRM/MSM is a different kernel userspace API and is not a drop-in implementation of KGSL.

References:
- Google Project Zero, *Attacking the Qualcomm Adreno GPU*: https://projectzero.google/2020/09/attacking-qualcomm-adreno-gpu.html
- Android kernel KGSL Kconfig (Qualcomm graphics module): https://android.googlesource.com/kernel/msm-modules/graphics/+/refs/heads/android-msm-eos-5.15-android14-wear/Kconfig
- Mainline DRM/MSM Adreno driver: `drivers/gpu/drm/msm/`

## Boot consequence

The panel/DSI/WLED changes can bring up the physical display path, but they do not prove the Android vendor EGL/HWC stack can render. With the existing ArrowOS 13.1 vendor userspace, absence of KGSL is a high-risk compatibility gap for SurfaceFlinger, bootanimation and GPU-accelerated home screen. Software fallback is not assumed to work.

## Required next work

1. Confirm on the working 4.9 device whether `/dev/kgsl-3d0` exists and inspect `dmesg | grep -i kgsl`.
2. Identify the exact Adreno 630 KGSL source compatible with this vendor userspace. The 4.9 Chimera KGSL is a reference; the Qualcomm 5.15 graphics module is a newer reference, but neither is assumed to compile on 6.12 unchanged.
3. Port KGSL to 6.12, including SDM845/Adreno 630, GMU, IOMMU, power/clock, firmware and devfreq dependencies; avoid binding KGSL and DRM/MSM to the same GPU node simultaneously.
4. Validate creation of `/dev/kgsl-3d0`, vendor EGL initialization, SurfaceFlinger/HWC, bootanimation and homescreen on hardware.

Do not mark bootanimation or homescreen as achieved until these runtime checks pass.


## GPU node cross-check
- The matching 4.9 FDT exposes `/soc/qcom,kgsl-3d0@5000000`, compatible `qcom,kgsl-3d0` / `qcom,kgsl-3d`, status `ok`, chip ID `0x06030001`, register base `0x05000000`, and an explicit KGSL SMMU node at `0x05040000`. It also has `qcom,kgsl-hyp` with PAS ID 13 and firmware `a630_zap`, plus a reserved GPU region at `0x8c415000`.
- The 6.12 common DTS currently enables the upstream `gpu@5000000` node (`qcom,adreno-630.2`, `qcom,adreno`) and the GMU/ZAP shader path `qcom/sdm845/beryllium/a630_zap.mbn`, but it has no KGSL node properties or KGSL driver. The DRM/MSM Adreno driver can bind to legacy `qcom,kgsl-3d0` DT compatibles for hardware support, but that does not create the proprietary KGSL character-device UAPI.

## Live KGSL runtime baseline captured from the working ROM (2026-12-23)
- `/dev/kgsl-3d0` exists as character device major 234, minor 0.
- `/sys/class/kgsl/kgsl-3d0` is populated; platform driver `kgsl-3d` is bound to `5000000.qcom,kgsl-3d0`.
- `gpu_model` is `Adreno630v2`; available frequencies are 844, 710, 596, 520, 414, 342, 257 and 144 MHz. Current `gpuclk` at capture was 257 MHz.
- Devfreq governor is `msm-adreno-tz`; raw `gpubusy` sample is `50020 1000597` (counter units not independently confirmed).
- This confirms the working 4.9 ROM's KGSL runtime path and expected observables; it does not establish GL/Vulkan correctness or 6.12 behavior.

## Newer Qualcomm KGSL candidate reviewed
- Reviewed Qualcomm-maintained `qualcomm-linux/kgsl`, branch `gfx-kernel.le.0.0`, pinned at observed branch-head commit `9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473`.
- Its source declares an Adreno A630 target and contains A6xx/GMU plus KGSL core/ioctl/memory/sysfs pieces. It also has a `QCOM_KGSL_UPSTREAM` Kconfig option.
- This source is not yet integrated or compiled against this Linux 6.12 tree. Its Kbuild expects Qualcomm platform configuration and dependencies; A630 target presence alone does not prove SDM845/Adreno630v2 compatibility.
- Detailed isolated port order and acceptance checks: `docs/KGSL-6.12-PORT-PLAN.md`.
- Do not switch the DTS or disable DRM/MSM until a compatibility build and single-driver binding plan are validated.


## 2026-12-23 — Qualcomm KGSL compile probe update

- The pinned Qualcomm KGSL candidate completed full Linux 6.12 header preparation, full kernel build/Module.symvers generation, external KGSL module compilation, MODPOST, and final .ko link in run [51310588169](https://github.com/synarwars/SynThink-6.12/actions/runs/51310588169).
- This removes the first compile/link blocker for the candidate but does not prove the module can probe on SDM845, obtain the correct GMU/IOMMU/secure aperture, create the expected /dev/kgsl-3d0 UAPI, or work with the ROM EGL/Vulkan/HWC stack.
- Source review shows the candidate supports legacy `qcom,kgsl-3d0` and `qcom,kgsl` nodes and deliberately avoids probing a generic `qcom,adreno` node when a legacy KGSL node exists. Mainline DRM/MSM also includes `qcom,kgsl-3d0` in its GPU component match table, so a production port must explicitly prevent DRM's component master from claiming the KGSL node while retaining DPU/DSI display components. Do not simply add a duplicate GPU node and hope both stacks coexist.
- The next isolated integration experiment should use the exact captured 4.9 KGSL node/SMMU/GMU resources as reference, make KGSL the sole GPU UAPI owner, and keep the DRM KMS display pipeline active without adding the Adreno GPU as a DRM component. No production DTS/config change is approved until that build and binding plan pass.
