# SynThink 6.12 — beryllium port status

## Completed
- Imported upstream Linux 6.12.123 (snapshot; see Makefile).
- ARM64 upstream defconfig Image build with LLVM 18 and ccache CI: run 51183580924 succeeded. This is not a beryllium boot test.
- Device baseline recorded in [DEVICE-BASELINE.md](https://github.com/synarwars/SynThink-6.12/blob/main/docs/KNOWN-GOOD-4.9.md).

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
- Beryllium DTB CI run 51190255159 completed successfully; compilation only, not a hardware test.
- BakaSU source/version and integration remain pending; no root implementation added.
- Boot image, vendor ABI, init, display and hardware validation remain pending. No homescreen boot confirmed.

## 2026-12-23 — config audit follow-up

### Completed
- Checked config audit run 51190441798: failed because CONFIG_DRM_MSM=y was not retained by Kconfig. This is a configuration failure, not a hardware boot result.
- Added COMMON_CLK, PM and IOMMU_SUPPORT to the preliminary fragment as DRM_MSM prerequisites (commit 0d7e985).
- Added resolved display prerequisite logging to the audit workflow (commit 58ac3cc).

### Pending
- Confirm the new audit result; the prerequisite change is not yet validated. If DRM_MSM remains disabled, inspect the resolved Kconfig dependencies.
- Audit SDM845 display, panel, storage and vendor compatibility; a generic upstream DTB is not a complete device port.
- BakaSU source, integration and manager verification remain pending.
- No boot image has been validated or approved for flashing. POCO logo -> bootanimation -> homescreen remains untested on hardware.

## 2026-12-23 — follow-up audit

### Completed
- Confirmed run 51190441798 failed: CONFIG_DRM_MSM=y was not retained.
- Inspected drivers/gpu/drm/msm/Kconfig; additional tristate dependencies include QCOM_AOSS_QMP, QCOM_OCMEM, QCOM_LLCC and QCOM_COMMAND_DB.
- Added explicit unset requests for these four symbols in the preliminary fragment to isolate the built-in DRM configuration (commit 465408d). These are diagnostic choices, NOT a validated device configuration.

### Pending
- Check the new CI audit triggered by the fragment change. If it fails, inspect resolved dependencies again.
- Restore or configure required Qualcomm services appropriately for the real device; disabling them may prevent boot or hardware operation.
- BakaSU integration remains pending; no root or hardware boot verification.
- No bootanimation or homescreen test has been performed; do not flash this preliminary configuration.

## 2026-12-23 — diagnostic audit result

### Completed
- Config audit run 51191174269 succeeded for the diagnostic fragment at 465408d.
- This validates requested Kconfig values only, not a compiled device kernel or hardware boot.
- Identified public BakaSU repository: https://github.com/Baka-SU/BakaSU ; version and compatibility with this port remain unverified.

### In progress / pending
- Restore and validate required Qualcomm services; the successful audit used explicit unset requests for four services and is not a production configuration.
- Device-specific build and vendor compatibility, display and storage validation remain incomplete.
- BakaSU integration and verification remain pending.
- Boot image packaging and actual hardware test remain pending. No evidence yet of bootanimation or homescreen; do not flash the diagnostic configuration.

## 2026-12-23 — boot validation review

### Completed
- Added [BOOT-VALIDATION.md](BOOT-VALIDATION.md) with explicit boot acceptance gates and evidence tracking.
- Reviewed upstream beryllium common DTS: board IDs and reserved memory (including continuous splash) are present. Matching the running device remains unverified.

### Pending
- Compare the working ROM boot image and DTB/DTBO with the port; preserve first-stage mount behavior.
- Complete device configuration and hardware compatibility validation.
- BakaSU integration and verification remain pending.
- Hardware boot through POCO logo, bootanimation and interactive homescreen remains untested.

## 2026-12-23 — service-enabled experiment

### Completed
- Added arch/arm64/configs/synthink_beryllium_services.fragment as a separate experimental overlay, requesting the four Qualcomm services built in rather than disabled.
- Extended the config audit workflow to resolve and check the overlay separately and retain its .config artifact. Commit 85d8b05.

### Pending
- Check the new CI run and resolved dependencies; the overlay has not yet been validated.
- The overlay is not a complete device configuration or a flashable kernel. Vendor ABI, device drivers, boot image and hardware validation remain open.
- BakaSU integration and verification remain pending.
- POCO logo -> bootanimation -> interactive homescreen has not been tested or confirmed.

## 2026-12-23 — build experiment

### Completed
- Service-enabled Kconfig audit run 51192886085 completed successfully. This is a config audit, not a boot test.
- Added .github/workflows/beryllium-build-experiment.yml (commit ca4a8e4) to build an experimental Image and DTBs and retain the resolved config as artifacts. No flashable ZIP or boot image is generated.

### Pending
- Check the experimental build result; compilation and device boot are not yet verified.
- Match the working ROM boot image, vendor drivers, DTB/DTBO and first-stage init before preparing a flashable image.
- BakaSU integration and verification remain pending; no BakaSU changes made in this step.
- Hardware evidence of POCO logo -> bootanimation -> interactive homescreen is still required.

## 2026-12-23 — experimental build follow-up

### Completed
- Experimental Image/DTB build [51193308687](https://github.com/synarwars/SynThink-6.12/actions/runs/51193308687) completed successfully with the service-enabled configuration. This is a compilation result only.
- Updated the build workflow to fail if no beryllium DTBs are produced and to include a SHA-256 manifest for Image, resolved config and DTBs. The updated workflow requires a new CI run.

### Pending
- Check the new workflow result and inspect the produced manifest and DTBs.
- Compare the actual working ROM boot image, DTBO, vendor drivers and init configuration with this port. Working boot image and hardware boot logs are still needed.
- BakaSU remains pending; no integration or manager verification has been completed.
- POCO logo -> bootanimation -> interactive homescreen remains unverified. Do not flash experimental artifacts as a validated boot image.

## 2026-12-23 — known-good boot reference
### Completed
- Inspected user-supplied 4.9 boot image locally; see [KNOWN-GOOD-4.9.md](KNOWN-GOOD-4.9.md). Image is not published.
- Confirmed reference ramdisk first-stage mounts use physical system, cust (/system_ext) and vendor partitions.
- Build runs 51199703318 and 51199723567 completed successfully; the latter includes the manifest workflow. Compilation is not a boot test.
- Identified a DT comparison gap: the reference has ramoops at 0xb0000000 (4 MiB); the upstream beryllium common DTS lacks a matching node. Do not copy the address without checking the full memory map.

### Pending
- Compare the actual booted DT/DTBO and vendor interfaces with 6.12, including reserved memory and display.
- Establish a compatible boot image and test on hardware through POCO logo, bootanimation and interactive homescreen. No successful 6.12 boot is confirmed.
- BakaSU integration and manager verification remain pending.
- No flashable image is approved yet.


## 2026-12-23 — continuation checkpoint (SynThink-6.12)

### Verified from GitHub
- Current main HEAD: 0387e13700b303096bc376c9fbcc33bd6a947d9f.
- Latest beryllium experimental Image + EBBG/Tianma DTB build: run 51199723567 succeeded at source commit 092237dfae8adfa22fb34e57c4410a49072cb1f2. Later commits through current HEAD update inspection/progress records; kernel build inputs are unchanged.
- Image SHA-256: c3c07c595c8969168ace73101d586576a67077014619674095beaa296b24e8a1.
- EBBG DTB SHA-256: cb1d936f525e46e5639a87efe9e0d67885347c1d25918608be1d636e7ccf3588.
- Tianma DTB SHA-256: 4cb86f2687824529280a98c14cc34fd00c5082fc5c33a99768be5bdcbcc02d7c.
- Build manifest and resolved config are in artifact 17609425859. This is a kernel Image/DTB compile, not a boot image and not a device boot test.
- Generic ARM64 defconfig CI run 51183580924 passed, but is only an upstream baseline and not the beryllium configuration.

### BakaSU tracking
- Official BakaSU guide confirms non-GKI Manual Hook integration and lists Manual Hook support through Linux 6.18. Tracepoint Syscall Redirect is not the right mode for this non-GKI target.
- Source pin inspected: Baka-SU/BakaSU commit ed005f8dd0eef218ec2b8b7f06a22004797a9c09.
- Integration is not complete: no BakaSU source, KSU config, manual hooks, Manager installation, or on-device root verification has yet been added/performed. Keep BakaSU as a separate integration/build gate after the clean device baseline is established; then compile and test it independently.

### Next required work
1. Compare known-good 4.9 boot image/ramdisk/DTB/DTBO and live device tree against the 6.12 beryllium EBBG/Tianma output, especially display handoff, reserved memory, storage and physical system/vendor/cust mounts.
2. Complete a real device config with Qualcomm services enabled and validate required driver/vendor interfaces; diagnostic config is not production.
3. Produce a correctly packed boot image matching the ROM header/ramdisk/DTB arrangement only after comparison.
4. Test on POCO F1 and record serial/pstore/logcat evidence for each stage: POCO logo -> bootanimation -> interactive homescreen. No hardware pass is currently recorded.
5. Integrate pinned BakaSU using Manual Hook in a separate test build; validate CONFIG_KSU and Manager/root after baseline boot.

No experimental artifact is approved for flashing. Do not claim bootanimation or homescreen success until hardware evidence is recorded.


## 2026-12-23 — CI cache and BakaSU release pin

### Completed
- CI optimization commit `8a716745` completed successfully in [run 51209714353](https://github.com/synarwars/SynThink-6.12/actions/runs/51209714353); artifact 17611743439 uploaded.
- The workflow now restores/saves ccache and cancels stale branch builds when a newer commit arrives. First run had 24/4628 compiler cache hits (0.52%), so a later run is still needed to measure warm-cache acceleration.
- Confirmed official BakaSU tag `v1.0.0` resolves to `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`. This is the user-selected pin. Previous candidate pin is superseded.
- Verified BakaSU v1.0.0 manual-hook checker requirements and located the kernel 6.12 reboot syscall at `SYSCALL_DEFINE4(reboot, ...)` in `kernel/reboot.c`.

### Still pending
- BakaSU is not yet integrated. Exact v1.0.0 hook API mapping and all call sites must be patched and compiled; Manager/root test is not done.
- Current fragments remain preliminary and are not a full production device config.
- No boot image or flash ZIP is approved. Need exact ROM DTB/DTBO, vendor compatibility and ramdisk/first-stage comparison.
- No hardware test is recorded. POCO logo -> bootanimation -> interactive homescreen remains unverified.


## 2026-12-23 — latest implementation checkpoint

- Main-branch CI [51295839127](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127) passed kernel build and BakaSU source preflight at commit `2b805789ce7f69506fe290cdad326a917edcbbce`.
- Consolidated Novatek driver and BakaSU v1.0.0 source compile are verified; runtime touch/root are not.
- Image/Image.gz and both panel DTBs passed the artifact validator. Artifact [17647626258](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127/artifacts/17647626258) is NOT FOR FLASHING.
- Open: ROM-matched boot image assembly, live SE14/touch validation, DRM/KGSL single-owner architecture, vendor firmware/userspace matrix, camera mapping, USB OTG, charging and thermal/performance measurements.
- Physical boot acceptance is still not demonstrated: POCO logo -> bootanimation -> interactive homescreen. No README changes.


## 2026-12-23 — touchscreen config correction

- Removed the unrelated upstream NT11205 Novatek driver from the beryllium config. Its source identifies an Acer Iconia One 7 controller and cannot stand in for POCO F1's vendor NT36xxx.
- Added a CI guard/report at `scripts/check-beryllium-touch-config.py`; it blocks accidental re-enablement and keeps the missing NT36xxx/FT8719 ports visible as blockers.
- Touchscreen remains unsupported in this build until the correct vendor drivers are ported, compiled and runtime-tested. No claim of working touch is made.
