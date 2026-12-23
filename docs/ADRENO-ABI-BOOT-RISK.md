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
