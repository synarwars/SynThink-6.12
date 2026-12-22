# SynThink 6.12 — beryllium port status

## Completed
- Imported upstream Linux 6.12.123 (snapshot; see Makefile).
- ARM64 upstream defconfig Image build with LLVM 18 and ccache CI: run 51183580924 succeeded. This is not a beryllium boot test.
- Device baseline recorded in [DEVICE-BASELINE.md](https://github.com/synarwars/SynThink-6.18/blob/main/docs/DEVICE-BASELINE.md).

## In progress / not verified
- Audit SDM845 and beryllium device trees, EBBG and Tianma panels, NVT/FTS touch and DTBO.
- Establish Android vendor ABI, drivers, firmware and first-stage init compatibility with the running ROM.
- Determine boot image header, ramdisk, cmdline, DTB placement, AVB and recovery requirements from the actual working boot image.
- Build a device-specific config and validate boot through init, bootanimation and homescreen on hardware.
- BakaSU: identify exact upstream source and supported hooks; integrate only after base compatibility is established, then verify manager and root on device.
- Validate storage, display, touch, GPU, audio, camera, charging, thermal and suspend.

## Constraints
- Physical system, vendor and cust (/system_ext) partitions; no super/dynamic partitions for the observed ROM.
- Preserve existing ROM first-stage init and fstab until verified.
- No flashable boot image is approved yet. A successful compile does not establish bootability.
- Keep progress here in docs, not README.

## 2026-12-23 — preliminary configuration
- Added arch/arm64/configs/synthink_beryllium.fragment and CI config audit. This is a starting fragment, not a complete device defconfig; CI must confirm Kconfig dependencies.
- Upstream Makefile lists both beryllium EBBG and Tianma DTBs. DTB compilation is not proof of panel or boot compatibility.
- Beryllium DTB CI run 51190255159 was in progress at last check.
- BakaSU source/version and integration remain pending; no root implementation added.
- Boot image, vendor ABI, init, display and hardware validation remain pending. No homescreen boot confirmed.
