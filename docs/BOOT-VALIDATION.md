# Beryllium boot validation

Target: POCO F1, existing AOSP ROM. Success means POCO logo -> bootanimation -> interactive homescreen. No hardware success has been observed for this port.

## Evidence and gates

- [x] Upstream ARM64 baseline compilation recorded in PORT-STATUS.md.
- [x] EBBG and Tianma DTB compilation recorded in PORT-STATUS.md.
- [x] Experimental build workflow now builds Image and Image.gz and validates gzip integrity, resolved fragment settings, and both panel DTB outputs.
- [x] Preliminary Kconfig audit passes with diagnostic Qualcomm services disabled; this is NOT a bootable device configuration.
- [ ] Establish complete device configuration with required Qualcomm services and vendor compatibility.
- [ ] Verify actual boot image header, ramdisk, command line, DTB and DTBO against the working ROM.
- [ ] Verify first-stage mounts for physical system, vendor and cust; do not assume a super partition.
- [ ] Build device Image and matching DTBs with the final configuration.
- [ ] Confirm bootloader handoff and kernel initialization on hardware.
- [ ] Confirm init reaches bootanimation.
- [ ] Confirm interactive homescreen and stable display/touch.
- [ ] Integrate and verify BakaSU separately after baseline boot is established.
- [ ] Validate remaining hardware and repeat boot tests.

## Failure evidence

Record the exact build commit, artifact identity, device/ROM version, last visible boot stage and available boot logs for each attempt. A static POCO logo alone does not identify the failing stage. A successful compile or config audit is not evidence of a successful boot.

## Device tree review

The upstream common beryllium DTS contains board identification and reserved-memory definitions, including a bootloader splash region. Their presence in a compiled DTB does not establish a match to the installed firmware or ROM. Compare against the working device tree before changing these values.

## Status

No flashable image is approved. See PORT-STATUS.md for current progress. Keep these records in docs, not README.


## 2026-12-23 — continuation update

- Experimental build run 51209714353 succeeded and uploaded artifact 17611743439. This is still Image/Image.gz/DTB compilation, not a boot image or a hardware boot.
- CI uses ccache and branch concurrency; the first run reported 24 hits / 4628 compiler calls, so warm-cache speedup is not yet measured.
- BakaSU is pinned to the user-selected v1.0.0 tag target `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`. It is not yet integrated or tested.
- The required success gates remain unchanged: actual POCO F1 bootloader handoff, bootanimation, interactive homescreen, then stable operation. No current artifact is approved for flashing.


## Capturing evidence from a boot attempt
- Use `bash scripts/collect-beryllium-boot-evidence.sh [output-directory]` from a host with Android platform-tools and an authorized adb connection. It is read-only: it does not flash or reboot.
- The collector saves getprop, boot-stage properties, cmdline, uptime, all logcat buffers, dmesg (if permitted), and pstore contents.
- For a device stuck before Android starts adb, boot to recovery and collect `/sys/fs/pstore` from recovery instead; if recovery cannot expose it, use a serial console or a recovery-provided kernel log. Record the exact ROM build, boot image backup, DTB/DTBO, kernel artifact SHA256, and last visible stage.
- Acceptance is not merely `sys.boot_completed=1`: confirm bootanimation was shown, SurfaceFlinger/display is stable, touch works, and launcher reaches an interactive homescreen. Repeat cold boots and inspect pstore/logcat for panics, watchdog resets, and driver probe failures.
- This collector is a diagnostic aid only. No POCO F1 hardware boot has been performed by CI or by this repository automation.


## DTB selection for the supplied MP v2.1 ROM
- The working boot image contains five appended FDT candidates. The matching MP v2.1 candidate is index 4 with `qcom,board-id=<69 0>` and `qcom,msm-id=<321 0x20001>`; this matches the 6.12 beryllium common DTS.
- The EBBG and Tianma 6.12 DTS targets both inherit the same common board/MSM IDs. Do not append both as if they were uniquely selectable by board ID. For this user's captured working ROM, the active DSI graph points to Tianma NT36672A, so the first test boot image must carry only the Tianma DTB. Keep EBBG as a separate hardware-variant artifact until a verified unique selection mechanism or per-panel package is established.
- The live `ro.boot.dtb_idx` value `-1347440721` is `0xafafafaf` unsigned and is not treated as a valid index. Do not infer selection from it.


## Legacy ramdisk and first-stage storage requirements
- The supplied v1 boot image contains a gzip-compressed cpio ramdisk (3,030,432 bytes after decompression, 19 entries). No `/lib/modules` or kernel module tree is present in this ramdisk; do not rely on 6.12 modules being loadable from it.
- Its `fstab.qcom` mounts `system`, `cust` as `system_ext`, and `vendor` as ext4 with `first_stage_mount`. The boot command line identifies UFS as `androidboot.boot_devices=soc/1d84000.ufshc`.
- Therefore the first-stage boot path needs built-in UFS host + Qualcomm UFS hooks + QMP PHY, ext4/F2FS as required, and all drivers needed before vendor services. The current config fragment now forces the UFS Qualcomm driver and QMP PHY built-in; the build must verify those settings survive Kconfig.
- The touchscreen bus `/soc/i2c@a98000` is `qcom,geni-i2c`; the fragment now forces QCOM GENI SE and I2C GENI built-in. The actual vendor touch drivers are still missing and must be ported before claiming input works.

## 2026-12-23 — ramoops reservation parity fix

The current 6.12 common DTS previously declared a 4 MiB ramoops range at `0xb0000000`, while the user's working Linux 4.9 MP v2.1 FDT evidence records a 16 KiB range (`0x4000`). The prior 6.12 buffer allocations (256 KiB record + 256 KiB console + 256 KiB ftrace + 2 MiB pmsg) exceed that known-good reservation by a wide margin.

Updated the 6.12 node to the 16 KiB reservation, with 4 KiB record, console and pmsg buffers and no ftrace buffer. This aligns the crash-log reservation with the captured bootloader/ROM FDT rather than claiming or consuming unverified memory. The DTS change is commit `9f7283121fb358eb323a03ab920a0e3d211a582b`; the resulting DTB compile/validation is pending CI.


## 2026-12-23 — ramoops size interpretation correction
- The captured live MP v2.1 FDT reserves 0x400000 (4 MiB) at 0xb0000000. The earlier 16 KiB interpretation was a byte-order decoding error and is superseded.
- The common DTS was restored to a 4 MiB ramoops range with 256 KiB record, 256 KiB console, 256 KiB ftrace and 2 MiB pmsg buffers. The aggregate buffers remain within the reserved range.
- Rebuild and inspect the generated Tianma DTB after this correction. The correction is not evidence that other reserved-memory regions or the display/GPU handoff are fully compatible.
