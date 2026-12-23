# Beryllium boot validation

Target: POCO F1, existing AOSP ROM. Success means POCO logo -> bootanimation -> interactive homescreen. No hardware success has been observed for this port.

## Evidence and gates

- [x] Upstream ARM64 baseline compilation recorded in PORT-STATUS.md.
- [x] EBBG and Tianma DTB compilation recorded in PORT-STATUS.md.
- [x] Experimental build workflow now builds Image and Image.gz and validates gzip integrity, resolved fragment settings, and both panel DTB outputs.
- [x] Preliminary Kconfig audit passes with diagnostic Qualcomm services disabled; this is NOT a bootable device configuration.
- [ ] Establish complete device configuration with required Qualcomm services and vendor compatibility.
- [x] Inspect the supplied working-ROM boot header v1, ramdisk, command line, appended DTB table and DTBO image; see the 2026-12-23 evidence section below. (This is inspection only, not a 6.12 repack.)
- [x] Verify first-stage mounts for physical system, vendor and cust from the supplied `fstab.qcom`; all three are physical ext4 partitions, not a presumed super partition.
- [x] Build `Image.gz-dtb` in the observed gzip-plus-appended-FDT format, with separate Tianma and EBBG panel variants and the matching board/MSM ID; CI artifact 17654406287.
- [ ] Confirm bootloader handoff and kernel initialization on hardware.
- [ ] Confirm init reaches bootanimation.
- [ ] Confirm interactive homescreen and stable display/touch.
- [ ] Runtime-verify BakaSU Manager detection, `su`, SELinux enforcing and reboot after baseline boot; source preflight and compile are not runtime proof.
- [ ] Validate remaining hardware and repeat boot tests.

## Failure evidence

Record the exact build commit, artifact identity, device/ROM version, last visible boot stage and available boot logs for each attempt. A static POCO logo alone does not identify the failing stage. A successful compile or config audit is not evidence of a successful boot.

## Device tree review

The upstream common beryllium DTS contains board identification and reserved-memory definitions, including a bootloader splash region. Their presence in a compiled DTB does not establish a match to the installed firmware or ROM. Compare against the working device tree before changing these values.

## Status

A structurally validated 64 MiB boot-header-v1 candidate was locally repacked from the exact supplied ROM boot image; it is not device-validated and is not approved as a finished release. See the 2026-12-23 repack section and `progress/STATUS.md`. Keep these records out of README.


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

## 2026-12-23 — superseded ramoops interpretation

An earlier note incorrectly interpreted the live FDT cell bytes as a 16 KiB reservation and changed the DTS to `0x4000`. That byte-order interpretation was wrong. The corrected FDT decode confirms `0x400000` (4 MiB) at `0xb0000000`. The 16 KiB note and commit `9f7283121fb358eb323a03ab920a0e3d211a582b` are superseded. The common DTS was restored to 4 MiB in commit `c179a06caed0cc69689f82672819fd0b3d7351fb`; the build and DTB checks for that correction passed in runs `51232008049` and `51232008077`.


## 2026-12-23 — ramoops size interpretation correction
- The captured live MP v2.1 FDT reserves 0x400000 (4 MiB) at 0xb0000000. The earlier 16 KiB interpretation was a byte-order decoding error and is superseded.
- The common DTS was restored to a 4 MiB ramoops range with 256 KiB record, 256 KiB console, 256 KiB ftrace and 2 MiB pmsg buffers. The aggregate buffers remain within the reserved range.
- Rebuild and inspect the generated Tianma DTB after this correction. The correction is not evidence that other reserved-memory regions or the display/GPU handoff are fully compatible.


## 2026-12-23 — CI and boot acceptance update

- Strict KGSL compatibility run [51257470915](https://github.com/synarwars/SynThink-6.12/actions/runs/51257470915) completed successfully, including full kernel `Image modules`, generated `Module.symvers`, external KGSL MODPOST and `.ko` link checks. This is not evidence of a working GPU stack or a device boot.
- The KGSL probe workflow now uses ccache with a persistent GitHub Actions cache to reduce repeated compilation. The new workflow's first run must complete and report cache statistics before any time-saving claim is made.
- Boot acceptance remains pending: no verified ROM-matched boot image and no physical evidence that the device reached bootanimation or the interactive homescreen. Do not flash experimental artifacts. Preserve recovery access and capture pstore/serial/logcat for each test.
- README remains unchanged.


## 2026-12-23 — latest compile and cache evidence

- KGSL compatibility probe [51265072249](https://github.com/synarwars/SynThink-6.12/actions/runs/51265072249) passed full kernel `Image modules`, generated `Module.symvers`, external KGSL MODPOST and final module checks. This is compile/link evidence only.
- Its ccache statistics were 119 hits / 9,914 cacheable calls (1.20%), with 9,795 misses. The kernel build stage took about 56 minutes. Treat this as a low-hit baseline; repeat-build acceleration is not yet demonstrated.
- Boot gates are unchanged and not passed: no ROM-matched boot image is approved and no hardware evidence confirms bootanimation or interactive homescreen. Keep experimental artifacts off-device until the boot chain and rollback route are validated.

 
## 2026-12-23 — compiled DTB and resolved-config gates

The experimental artifact validator now decodes each built beryllium DTB and requires enabled UFS host/PHY, MDSS, DSI, the panel, GPU and GMU nodes; checks that the Tianma and EBBG DTBs carry their expected panel compatible; and requires SE14 I2C to remain disabled until its live pinmux/IRQ/reset/rail data are verified. It also checks that UFS/QMP/GENI/DRM/DSI/panel drivers resolve built-in and rejects a KGSL config enabled alongside the current DRM/MSM device ownership. This is a static pre-boot gate only; it cannot prove panel initialization, GPU runtime, Android init, bootanimation or homescreen.

The first triggered main experimental build was cancelled by a subsequent validator correction. Re-run CI against the final validator commit before treating these checks as passed. Do not flash the artifact until a ROM-matched boot image and recovery path are verified.

 
## 2026-12-23 — validator path correction

The first full experimental build on the stricter validator revision successfully linked the kernel and generated Image/Image.gz, but validation stopped because the script looked for the in-tree dtc path. This workflow builds out-of-tree, so the generated tool is at `out/scripts/dtc/dtc`. Corrected the validator accordingly in commit `cf6c7a80a0a2d9681b241a718dcfc634c2f0e22d`. ccache reported 99.79% hits for 4,738 cacheable calls. Awaiting a new CI run to validate the compiled DTB node checks.


## 2026-12-23 — strict DTB validator passed in main CI

- Main build run [51281459624](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459624) passed at commit `cf6c7a80a0a2d9681b241a718dcfc634c2f0e22d`. The validator now finds the out-of-tree host compiler at `out/scripts/dtc/dtc` and successfully decodes/validates the compiled Tianma and EBBG DTBs.
- Image, Image.gz and both DTBs were generated and the artifact [17640721743](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459624/artifacts/17640721743) was uploaded. Image SHA256: `2d7d1f7b63d52f81802deb7886a7649746ae3fb6df2d9bcc49cb5c6102d99434`.
- This closes the static compiled-DTB validation failure only. It does not verify bootloader DTB selection, display handoff, Android init, bootanimation or homescreen.
- The artifact is not a boot.img and is not approved for flashing. The acceptance checklist below remains open until a physical boot attempt provides evidence at each stage.
- KGSL compile/link probe [51281459643](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459643) passed its external module MODPOST/link checks, but GPU ownership and runtime are still unresolved.
- BakaSU objects compile in the main build, but its preflight marker for the post-exec hook needs correction against the pinned v1.0.0 API before integration can be called fully validated.

### Hardware acceptance remains open
- [ ] Verified ROM-matched boot image, ramdisk, command line and Tianma DTB arrangement with a recovery/rollback path.
- [ ] POCO logo proceeds to Android bootanimation.
- [ ] Android reaches interactive homescreen; display and touch remain stable.
- [ ] Repeat cold boots and inspect pstore/logcat for panic, watchdog and probe failures.

## 2026-12-23 — BakaSU source hook correction

- The `ksu_handle_post_execveat` symbol in SynThink `fs/exec.c` is the correct wrapper exposed by the exact pinned BakaSU v1.0.0 source. It delegates to `ksu_handle_post_execve_common`; do not rename the kernel call to the internal common function.
- The call is placed at the shared `out_ret` label before `putname(filename)`. BakaSU source preflight/build passed in run [51281459624](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459624).
- This resolves the source-level name mismatch concern only. Runtime BakaSU and all physical boot acceptance stages remain open.

## 2026-12-23 — touchscreen port risk gate

- The existing 6.12 Novatek driver targets NT11205, not beryllium NT36672. The Chimera NT36xxx source is an older vendor driver using legacy GPIO/regulator/notifier APIs; do not copy it unchanged.
- First port is scoped to I2C, power/reset, IRQ, multitouch and suspend/resume. Firmware updater, proc diagnostics and MP test interfaces are deferred.
- SE14 remains disabled until live ROM FDT confirms pinmux, regulator names, IRQ trigger and reset polarity. Touchscreen port audit: `progress/NT36XXX-PORT-AUDIT.md`.
- This is a touch stability prerequisite, not a reason to enable unverified hardware nodes before boot-chain validation.

## 2026-12-23 — fixed reserved-memory DTB checks

- The artifact validator now checks exact compiled-DTB ranges for GPU firmware carveout, bootloader continuous-splash framebuffer, ramdump framebuffer, ramoops and RMTFS, and checks that these tracked fixed ranges do not overlap.
- Expected tuples: GPU `0x8c415000 + 0x2000`; splash `0x9d400000 + 0x2400000`; ramdump framebuffer `0xaf000000 + 0x1000000`; ramoops `0xb0000000 + 0x400000`; RMTFS `0xf6301000 + 0x200000`.
- This is a static compiled-DTB gate, not proof of bootloader handoff or complete memory-map equivalence. CI run after the change is pending; no boot success is claimed.

## 2026-12-23 — CI confirmation for fixed reserved-memory ranges

Main experimental build run [51283402261](https://github.com/synarwars/SynThink-6.12/actions/runs/51283402261) completed successfully after correcting the validator regex in commit `2e16e33f3f36a2e4020480c40183c70e2218c4dc`. The build job and BakaSU source-preflight job both passed. The build artifact is [17641227798](https://github.com/synarwars/SynThink-6.12/actions/runs/51283402261/artifacts/17641227798).

The successful build exercised static checks against both compiled panel DTBs, including exact 64-bit address/size tuples for:
- GPU firmware: `0x8c415000 + 0x2000`
- Continuous splash framebuffer: `0x9d400000 + 0x2400000`
- Ramdump framebuffer: `0xaf000000 + 0x1000000`
- Ramoops: `0xb0000000 + 0x400000`
- RMTFS: `0xf6301000 + 0x200000`

The validator also rejects overlap among these five tracked ranges. This is not a complete reserved-memory map comparison and does not prove bootloader display handoff, runtime memory allocation, Android init or boot success.

The separate KGSL compile/link compatibility probe [51283402219](https://github.com/synarwars/SynThink-6.12/actions/runs/51283402219) passed full kernel build, Module.symvers generation, external module MODPOST and final module link. This does not resolve the DRM/MSM versus KGSL production ownership conflict and is not runtime GPU evidence.

**Hardware acceptance is still pending.** No test has yet demonstrated the complete sequence POCO logo -> Android bootanimation -> interactive homescreen. No experimental artifact is approved for flashing. A test image must preserve the known-good ROM ramdisk/boot metadata and have a verified recovery route before a controlled device test.


## 2026-12-23 — thermal and boot-service configuration gates

The inactive-component audit found SDM845 LMh was only inherited as a module from generic arm64 defconfig. The beryllium fragment now requests built-in `CONFIG_QCOM_LMH=y`. The artifact validator now requires resolved built-in thermal/TSENS/QFPROM/CPUFreq-HW and USB gadget settings, and verifies both SDM845 LMh nodes in each compiled beryllium DTB.

The final revision's CI is pending; the earlier run was cancelled before checkout/build and is not a validation result. The exact source-level inventory is in `progress/INACTIVE-COMPONENTS-AUDIT.md`.

The NT11205 Novatek driver is not a match for the beryllium NT36672 touchscreen and remains disabled as a substitute. SE14 stays disabled until its live mux, rails, IRQ and reset are verified. KGSL production remains disabled until GPU ownership and Android userspace ABI are resolved.

No physical boot result is available. POCO logo -> bootanimation -> interactive homescreen remains an unverified acceptance gate; experimental artifacts are not approved for flashing.


## 2026-12-23 — final LMh/config validator CI result

- Main experimental build [51285191136](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136) completed SUCCESS at commit `7c558da5d4836bd56473571420e64940131dc8b9`.
- The successful build ran the final resolved-config and compiled-DTB validator. It checked built-in thermal/TSENS/QFPROM/CPUFreq-HW and USB gadget settings, and required both SDM845 LMh nodes in the compiled beryllium DTBs, in addition to the prior panel, UFS/DRM and reserved-memory assertions.
- Artifact [17643490500](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136/artifacts/17643490500) is labelled `beryllium-experiment-not-for-flashing`. This is not a boot.img and must not be treated as a hardware-tested release.
- KGSL probe [51285191186](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191186) passed full kernel and external-module compile/link checks only. It does not prove runtime GPU functionality and does not authorize enabling KGSL production alongside DRM/MSM.
- The BakaSU source-preflight job in the main build run was cancelled before checkout; it is being retried as an individual job. The earlier successful preflight run does not replace verification of this retry.
- Hardware checklist remains open: preserve known-good boot/recovery, verify exact ROM boot header/cmdline/ramdisk and Tianma DTB handoff, then collect device evidence for POCO logo -> bootanimation -> interactive homescreen. No hardware boot pass is recorded.


The BakaSU source-preflight job in run [51285191136](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136) was rerun and completed SUCCESS (job `158433147849`); report artifact [17643478420](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136/artifacts/17643478420). This is source/preflight CI evidence only. Device-side Manager detection and `su` remain untested and are not boot acceptance criteria.


## 2026-12-23 — peripheral handoff audit

The beryllium common DTS enables UFS, MDSS/DSI, GPU/GMU, USB peripheral, Wi-Fi, Bluetooth, WCD9340/sound, PMI8998 charger/WLED, ADSP/CDSP, modem, IPA and Venus source nodes. The current validator checks only a subset of these. This is a source-level inventory, not runtime proof.

Before the first controlled boot:
- Keep UFS, display, memory carveouts, thermal and USB gadget checks as mandatory boot gates.
- Do not assume Wi-Fi, Bluetooth, audio, modem, IPA or Venus are usable merely because their DTS nodes are enabled; verify matching config, firmware files, secure loading and Android vendor service compatibility.
- Camera sensor/module coverage is not established; do not add generic camera enables without exact hardware and ROM evidence.
- USB is explicitly peripheral mode for ADB-first diagnostics; host/OTG is a separate validation item.
- No physical boot pass is recorded. The required stages remain POCO logo, bootanimation and interactive homescreen, with pstore/dmesg/logcat evidence.


## 2026-12-23 — additional peripheral handoff gates

The compiled-DTB validator now requires the board's Bluetooth WCN3990, SDM845 sound-card, ADSP/CDSP, modem, IPA, Venus and Adreno 630 ZAP firmware-name declarations to survive DTB compilation. This guards against accidental DTS regressions in firmware handoff declarations. It does not prove that the ROM contains the firmware files, that the drivers probe, or that vendor services work.

The change is being tested in build run [51289080200](https://github.com/synarwars/SynThink-6.12/actions/runs/51289080200). Until it passes, this new gate is pending. Exact ROM boot-image metadata/ramdisk matching and physical boot evidence remain mandatory. Never treat a CI-built Image as proof of POCO logo -> bootanimation -> homescreen.


## 2026-12-23 — NT36672 port compile gate

The experimental beryllium build now compiles the minimal NT36672-family I2C input driver and fails validation if `CONFIG_TOUCHSCREEN_NT36XXX=y` is dropped by Kconfig. The SE14/I2C14 DT node is deliberately still required to be `disabled`; compiling the driver does not enable hardware probing and cannot by itself affect the current boot path. The driver source is not a flashable or device-validated touchscreen implementation yet.

Before enabling the node, verify the live ROM FDT pinmux, I2C controller ownership, IRQ wiring/trigger, reset polarity and power rails; verify NT36672 trim ID and firmware variant; then test input events, suspend/resume, wake gesture and repeated cold boots. The boot acceptance target remains POCO logo -> bootanimation -> interactive homescreen.



## 2026-12-23 — latest beryllium build and post-build touchscreen correction

Main-branch Actions run [51290492811](https://github.com/synarwars/SynThink-6.12/actions/runs/51290492811) completed SUCCESS at source commit `8fcabab53ee404716782585755c31143e04e5c2b`. Both kernel build and BakaSU preflight jobs passed. The build produced Image, Image.gz, Tianma/EBBG DTBs and passed the current artifact validator; artifact [17644672240](https://github.com/synarwars/SynThink-6.12/actions/runs/51290492811/artifacts/17644672240) remains labelled not-for-flashing.

The build log confirms the pinned BakaSU v1.0.0 objects compiled and its manual-hook marker preflight passed. Manager detection, root shell, SELinux behavior and device-side hooks remain untested.

A subsequent review corrected the NT36672 I2C helper to use the controller's client address (0x62), not 0x01; 0x78 is the register selector. This post-run correction is commit `4a2a9fc26ded416006b068e031040237f813d212` and needs a new CI build. The SE14 DT node remains disabled. No boot image is approved and no physical boot result exists.

Acceptance remains a controlled, recoverable hardware test proving POCO logo -> Android bootanimation -> interactive homescreen, followed by repeated cold boots and pstore/logcat review. CI success is not evidence of any of these stages.


### CI check for touchscreen I2C address fix
Full build [51294792262](https://github.com/synarwars/SynThink-6.12/actions/runs/51294792262) is testing commit `4a2a9fc26ded416006b068e031040237f813d212`. BakaSU preflight passed; the build job was still installing LLVM at the latest check. Do not treat the post-CI driver correction as validated until the build and artifact validator pass. Hardware boot remains untested.


## 2026-12-23 — touchscreen driver consolidation

The standalone experimental NT36xxx driver has been removed. NT36672A support is now being added to the existing shared `novatek-nvt-ts.c` using per-chip parameter validation (NT36672A chip ID 0x08 / wake type 0x01; NT11205 remains 0x05 / 0x05), preserving the existing contact decoder, IRQ type, reset GPIO and suspend/resume implementation. The beryllium fragment and artifact validator now require `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y`.

This consolidation is pending a new CI compile. SE14/I2C14 remains disabled until live pinmux, IRQ, reset polarity, address and board power rails are verified. No physical touchscreen or boot result is claimed.


### Consolidated Novatek driver build gate
Run [51295839127](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127) is testing the shared NT36672A/NT11205 driver extension and new config. BakaSU preflight passed; kernel build was installing LLVM at the latest poll. No touchscreen DT binding or physical boot is included in this compile gate.


## 2026-12-23 — latest build evidence, boot still unverified

- Full build run [51295839127](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127) completed successfully at `2b805789ce7f69506fe290cdad326a917edcbbce`. The consolidated Novatek shared driver, pinned BakaSU v1.0.0 and all configured kernel objects compiled; Image, Image.gz and both beryllium panel DTBs were generated.
- Artifact [17647626258](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127/artifacts/17647626258) remains an experimental kernel/DTB bundle, explicitly NOT FOR FLASHING. It is not a boot.img and does not include a ROM-verified ramdisk/header/cmdline package.
- No hardware result is recorded for POCO logo -> bootanimation -> interactive homescreen. Do not infer a boot pass from CI. Do not flash this artifact as-is.
- Before any controlled device test: compare the exact current ROM boot image metadata, ramdisk and first-stage fstab; package only the verified Tianma DTB for the active MP v2.1 panel; verify memory/reserved-region handoff and preserve recovery/rollback. Collect early pstore/serial if boot fails before ADB; otherwise run the read-only evidence collector.
- After reaching Android, require visible bootanimation, interactive launcher, stable SurfaceFlinger/display and touch, UFS/system/vendor/cust mounts, and repeat cold boots. Record pstore, dmesg and logcat. Touch SE14 and production GPU ownership are still unresolved gates.


## Current checkpoint — 2026-12-23

- Full experimental build [51295839127](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127) passed: Image/Image.gz, both panel DTBs, shared Novatek driver and BakaSU v1.0.0 source build/preflight.
- Current artifact [17647626258](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127/artifacts/17647626258) is NOT FOR FLASHING and is not a boot.img.
- New validator checks for board/MSM IDs and panel power/reset/DSI wiring are being exercised by [build run 51303993471](https://github.com/synarwars/SynThink-6.12/actions/runs/51303993471). Await completion before recording a pass.
- GPU ownership, SE14 touch activation, exact ROM boot-image repacking, firmware/userspace matrix and physical boot remain open. No POCO logo -> bootanimation -> homescreen success has been recorded.
- Preserve recovery and the original ROM boot image. Do not flash the experimental artifact.


## 2026-12-23 — EBBG board-compatible validator correction

- Full build run [51303993471](https://github.com/synarwars/SynThink-6.12/actions/runs/51303993471) completed kernel compilation and emitted Image/Image.gz, but the new validator rejected the EBBG DTB because it required the Tianma root compatible for both panel variants.
- The source DTS correctly uses `xiaomi,beryllium` for Tianma and `xiaomi,beryllium-ebbg` for EBBG. Updated `scripts/validate-beryllium-artifacts.py` to validate the expected root compatible per DTB, without weakening board-ID/MSM-ID, panel-power, DSI or reserved-memory checks (commit `1319f2ee52de34504439f06b23f17c0e91df1104`).
- KGSL compile/link probe [51303993655](https://github.com/synarwars/SynThink-6.12/actions/runs/51303993655) passed external-module MODPOST and .ko link. Runtime GPU ownership and userspace compatibility remain unresolved.
- The next main build must pass the corrected compiled-DTB validator before these checks are marked green. No boot.img or flashable ZIP is approved; physical POCO logo -> bootanimation -> homescreen evidence remains outstanding.


## 2026-12-23 — exact boot image and appended DTB inspection

The supplied POCO F1 evidence archive was inspected and its SHA-256 manifest was recomputed successfully.

- `boot.img`: 64 MiB, Android boot header v1, page size 4096, kernel address `0x8000`, ramdisk address `0x01000000`, kernel payload size `0x00f8a7c9`, ramdisk size `0x0014c8f4`. The kernel payload is a gzip stream followed by five contiguous FDT blobs; this is the ROM's observed appended-DTB format.
- Matching FDT is appended candidate index 4 (fifth entry), model `Xiaomi Technologies, Inc. Beryllium MP v2.1`, board ID `69/0x45`, MSM ID `321/0x141` + `0x20001`. This matches the common 6.12 beryllium board/MSM ID cells.
- `dtbo.img` is 8 MiB and all bytes are zero. Do not assume overlay content or append DTBOs based on its filename.
- `vbmeta.img` is 128 KiB and begins with AVB0. Device context reports `verifiedbootstate=green` and `vbmeta_device_state=locked`. Treat custom boot-image acceptance as an AVB/bootloader gate; do not modify vbmeta as a shortcut.
- The original v1 ramdisk is gzip-compressed cpio (3,030,432 bytes after decompression, 19 entries). Its fstab first-stage mounts `system`, `cust` as `system_ext`, and `vendor` from the physical by-name partitions as ext4; the kernel cmdline identifies the UFS boot device.
- Required repack format: preserve the exact v1 header fields, original ramdisk, cmdline and load addresses; replace only the kernel payload with a verified gzip kernel plus the correct single panel DTB; update all size/hash fields correctly; enforce the 64 MiB boot partition bound. The original five-DTB appended table must not be copied blindly because the 6.12 Tianma and EBBG outputs share board ID 69.
- Prior captured live display evidence identifies Tianma NT36672A as the active panel, so Tianma is the primary candidate; EBBG remains a separate variant. Do not concatenate both same-ID panel DTBs and assume deterministic selection.

## 2026-12-23 — CI parser correction

- Run [51309871031](https://github.com/synarwars/SynThink-6.12/actions/runs/51309871031) produced Image/Image.gz but its validator rejected `qcom,board-id` due a parser regex escaping error. The compiled DTBs were downloaded and decoded independently; both actually contain the expected board ID and MSM ID.
- Numeric-cell parsing is now corrected in commit `7785ecc5281438558120052939502f6d5d27e9c9`. Fresh validation run [51310588131](https://github.com/synarwars/SynThink-6.12/actions/runs/51310588131) must complete before the DTB validator is marked green.
- KGSL external compile/link probe [51309870799](https://github.com/synarwars/SynThink-6.12/actions/runs/51309870799) passed. This does not yet prove runtime KGSL UAPI, vendor EGL, SurfaceFlinger, bootanimation or homescreen.


## 2026-12-23 — appended-FDT kernel payload generation

- The known-good ROM kernel payload layout is a gzip stream followed immediately by a single selected FDT; the original boot image's kernel field contains five contiguous FDTs after the gzip member.
- Added `scripts/append-beryllium-dtb.py`. It checks the compressed kernel expands exactly to `Image`, validates FDT magic/total size, board ID `<69 0>`, MSM ID `<321 0x20001>`, expected panel/root compatibles, then appends exactly one DTB without padding.
- Local prototype tested against run-62 kernel outputs: Tianma payload 15,609,465 bytes (SHA-256 `087a9d36ab6b6ac660357d61f80917c84b25d174bb2bd25384adf8d7936621e7`); EBBG payload 15,609,441 bytes (SHA-256 `9915207bc4f7733be65be0a48d998a285bb790093abd49cd3f2822fea267d474`).
- Commit `46506243e5971bce71dc6fa7ba9ea17b08588f17` integrates both variants into CI and makes Tianma the primary `Image.gz-dtb` because prior captured live display evidence identifies NT36672A as the active panel. EBBG remains a separate variant because both DTBs share board ID 69.
- New full CI [51312022597](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597) must pass before these outputs are considered validated. The outputs are still not a complete boot.img; no original ramdisk/header/cmdline repack or AVB acceptance has been established.


## 2026-12-23 — boot-header-v1 repack candidate

- CI artifact [17654406287](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597/artifacts/17654406287) passed appended-FDT build validation. Primary Tianma payload SHA-256: `a142e4acb2585b523b50c356bd1a1303324f67d6c76076c51a40d8f468d97d49`; EBBG alternate: `cb23c6fff790bed913cc3fba52e5882982705e79e3939963236e03b24fc3d435`.
- SynThink-5.4 release boot images were audited in CI run [51312452610](https://github.com/synarwars/SynThink-6.12/actions/runs/51312452610). None has the exact captured live-ROM ramdisk hash, so none is reused.
- Added `tools/bootchain/repack-boot-v1.py`, which requires the exact captured ramdisk and cmdline, checks the v1 header and 64 MiB partition, verifies the supplied vbmeta's internal hash/RSA4096 signature and signed VERIFICATION_DISABLED flag, then updates only the kernel payload size and boot image ID while preserving the original ramdisk/header/cmdline/load addresses. It does not modify vbmeta.
- Local repack against the supplied exact boot.img and CI Tianma payload passed structural checks. Candidate SHA-256: `3997d41dbbf042616599b382cec6a1ce2c87102754d16b87465b919c7985ae1c`. This is not proof of hardware boot; physical logo/bootanimation/homescreen remains untested.


## 2026-12-23 — local boot-header-v1 repack candidate

- CI now emits validated `Image.gz-dtb` payloads. Tianma primary SHA-256 `a142e4acb2585b523b50c356bd1a1303324f67d6c76076c51a40d8f468d97d49`; EBBG alternate SHA-256 `cb23c6fff790bed913cc3fba52e5882982705e79e3939963236e03b24fc3d435`.
- Added `tools/bootchain/repack-boot-v1.py`. It checks the exact live-ROM ramdisk SHA and cmdline, Android header v1/page size/load addresses, 64 MiB partition bound, FDT trailer, AVB vbmeta internal SHA/RSA4096 signature and signed VERIFICATION_DISABLED bit. It preserves the original ramdisk and cmdline, updates kernel_size and the boot header SHA1 ID, and never changes vbmeta.
- Local candidate built from the supplied live-ROM boot image + CI Tianma payload: 64 MiB, kernel payload 15,610,043 bytes, original ramdisk 1,362,164 bytes preserved exactly. Candidate SHA-256 `3997d41dbbf042616599b382cec6a1ce2c87102754d16b87465b919c7985ae1c`.
- This verifies the image container and boot metadata only. It does not verify bootloader handoff, early kernel probes, display, touch, Android init, bootanimation or homescreen. Keep the original boot image and recovery route; do not treat the candidate as a daily-use release until the device test passes.

## 2026-12-23 — latest main CI: appended payload and KGSL link gates

- Main build [51312022597](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597) completed successfully. It built Image and Image.gz, compiled both panel DTBs, generated single-FDT appended payloads, and passed the strict artifact validator.
- Primary Tianma payload SHA-256: a142e4acb2585b523b50c356bd1a1303324f67d6c76076c51a40d8f468d97d49; size 15,610,043 bytes. Separate EBBG payload SHA-256: cb23c6fff790bed913cc3fba52e5882982705e79e3939963236e03b24fc3d435; size 15,610,019 bytes. Both share board/MSM IDs, so they remain separate artifacts and Tianma is the primary candidate based on the captured active panel.
- Artifact [17654406287](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597/artifacts/17654406287), archive SHA-256 212b1da7e750222f1509d2d36c62e69d723a7a25849c231c2ae2e59b7c36c8b0. Artifact name deliberately remains beryllium-experiment-not-for-flashing.
- KGSL probe [51312022545](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022545) completed full kernel build, generated Module.symvers, compiled the pinned Qualcomm KGSL candidate as an external module, passed MODPOST and linked msm_kgsl.ko. This does not validate GPU probe, secure SCM aperture availability, device-node/UAPI behavior, vendor EGL/Vulkan/HWC or SurfaceFlinger.
- BakaSU v1.0.0 source preflight passed in the same main workflow. Runtime Manager, su, SELinux and reboot checks remain open.
- The CI payload is not a complete boot image. The physical boot gates remain open: bootloader handoff, kernel init, Android bootanimation, touch, and interactive homescreen. Do not flash this artifact as a finished kernel.
- Next engineering gate: make the header-v1 repack reproducible in CI against the exact ROM base, checking original ramdisk/cmdline/header preservation and the 64 MiB boot partition limit. Keep AVB/vbmeta unchanged and preserve rollback. Then resolve the sole GPU driver owner and continue peripheral validation.


## 2026-12-23 — boot-base audit correction and repacker regression

The reference inventory workflow [51313355050](https://github.com/synarwars/SynThink-6.12/actions/runs/51313355050) completed successfully as a workflow, but its report says NO_MATCH: all three public SynThink-5.4 release boot images differ from the captured live-ROM ramdisk SHA. Do not interpret the green workflow status as proof of a compatible boot base, and do not substitute those images.

Added a synthetic header-v1 repacker regression test at tests/test_boot_v1_repack.py and wired it into the boot audit workflow. Run [51315445527](https://github.com/synarwars/SynThink-6.12/actions/runs/51315445527) is the first CI execution. The test mocks vbmeta verification and therefore validates repack/container preservation only, not AVB cryptography, the exact ROM base, or hardware boot. The exact ROM base/vbmeta are not among the current repository Actions artifacts or Releases, so reproducible exact-base repacking in CI remains open.


## 2026-12-23 — repacker regression CI result

Run [51315445527](https://github.com/synarwars/SynThink-6.12/actions/runs/51315445527) passed the synthetic header-v1 regression in 0.248 s. The test checks 64 MiB output size, unchanged cmdline and non-kernel header bytes, preserved ramdisk, and updated kernel payload size/boot ID. Its vbmeta verifier is mocked; this does not validate AVB cryptography or a real ROM-base repack. The same run again reports NO_MATCH for the three public SynThink-5.4 boot images. Exact-base CI repacking and physical boot remain open.


## 2026-12-23 — CI fail-closed regression expansion

Run [51315672295](https://github.com/synarwars/SynThink-6.12/actions/runs/51315672295) passed the synthetic repacker invariants. The test output explicitly identifies vbmeta verification as mocked, avoiding any implication of real AVB signature verification. Added negative cases for malformed Android boot base and malformed vbmeta input; CI run [51316718741](https://github.com/synarwars/SynThink-6.12/actions/runs/51316718741) completed successfully with all 3 regression tests passing. The 5.4 public release boot images remain NO_MATCH for the captured live-ROM ramdisk. The exact user-supplied base/vbmeta and local structurally validated candidate are documented in KNOWN-GOOD-4.9, but the private inputs are not present in current repo releases or Actions artifacts, so exact-base repacking is not reproduced in CI. No physical 6.12 boot validation is available.


## 2026-12-23 — latest CI result

- Run [51316718741](https://github.com/synarwars/SynThink-6.12/actions/runs/51316718741) completed successfully: 3 synthetic repacker regression tests passed, including malformed boot-image and malformed vbmeta rejection. The vbmeta verifier remains mocked in these tests; no AVB cryptographic claim is made.
- Public SynThink-5.4 reference audit artifact [17654568275](https://github.com/synarwars/SynThink-6.12/actions/runs/51316718741/artifacts/17654568275) reports `NO_MATCH` for all three release images because their ramdisk SHA-256 differs from the captured working ROM. Matching cmdline/header fields do not override this mismatch.
- No hardware test has established POCO logo -> bootanimation -> interactive homescreen. Continue treating all generated kernel/DTB artifacts as experimental and not for flashing.
- README intentionally untouched; progress is recorded in `progress/STATUS.md` and this validation document.


## 2026-12-23 — first-stage config regression gate

The experimental artifact validator now fails closed if Kconfig drops built-in first-stage dependencies: initrd/devtmpfs, ext4 and F2FS security, fscrypt and UFS inline crypto, AES/XTS/CTS/HMAC/SHA512, Binder/BinderFS, SELinux, and pstore. These checks cover kernel-side prerequisites visible from the captured ROM fstab and legacy ramdisk; they do not prove that the installed vendor firmware, key provisioning, encryption metadata, or Android init can mount userdata successfully. The change is in commit [510c4e8](https://github.com/synarwars/SynThink-6.12/commit/510c4e8b36c27991edd65872092d0a8a5c991090). CI [51317834413](https://github.com/synarwars/SynThink-6.12/actions/runs/51317834413) is still running; treat the new assertions as pending until it completes.
