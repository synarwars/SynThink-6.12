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
