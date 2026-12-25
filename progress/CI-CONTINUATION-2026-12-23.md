# SynThink-6.12 — CI continuation update
Date: 2026-12-23 UTC
Repository: https://github.com/synarwars/SynThink-6.12
Branch: main
Checked HEAD: 420580184d702535a4a195f46df02af7436eab3e

## Newly verified

- Latest main-branch FocalTech FT8719 compatibility probe: Actions run 51341238209, SUCCESS. The pinned source fetch and header preparation succeeded; compile step succeeded with 0 compiler errors and 11 object files. Artifact: https://github.com/synarwars/SynThink-6.12/actions/runs/51341238209/artifacts/17665408283
- Latest main-branch Novatek NT36xxx compatibility probe: Actions run 51341238277, SUCCESS. Source fetch and header preparation succeeded; compile step succeeded with 0 compiler errors and 5 object files. Artifact: https://github.com/synarwars/SynThink-6.12/actions/runs/51341238277/artifacts/17666631785
- Both probes are compile-only assessments. Their own reports explicitly state that no driver is integrated or enabled by these probes. They do not establish I2C binding, firmware loading, IRQ/reset/regulator correctness, suspend/resume, gestures, or touchscreen operation on the phone.
- The latest full beryllium build run inspected here is 51321405777 (run 77), SUCCESS for both jobs: BakaSU source preflight and kernel build. Its artifact 17656299703 is labelled experimental/not-for-flashing. This full build predates the latest main HEAD and therefore must not be represented as a build of HEAD 420580184d702535a4a195f46df02af7436eab3e.
- BakaSU v1.0.0 source pin and submodule verification passed in run 51321405777. This is not proof of manual-hook integration, Manager detection, working su, SELinux runtime, or device root.

## Still open — do not mark complete

- Run the full beryllium build against the current main HEAD and verify Image, Image.gz, Tianma + EBBG DTBs, appended-DTB payloads, resolved config and artifact validator.
- FTS/NT36xxx: compile compatibility is verified only. Production driver integration, device-tree activation, exact live mux/IRQ/reset/rail values, firmware and runtime touch/gesture behavior remain unverified. Keep both panel variants represented, but do not enable speculative panel hardware settings.
- GPU: production ownership remains unresolved between DRM/MSM and KGSL; keep single-owner selection and target ROM KGSL UAPI compatibility as blockers. External KGSL probe success is not runtime integration.
- BakaSU: source preflight passes, but required manual hooks and KSU-enabled build/runtime acceptance remain open.
- Remaining ROM-dependent peripherals and services (Wi-Fi, Bluetooth, audio, modem, IPA, Venus/video, camera, USB/OTG, charging, suspend and thermal) need source/config and device verification.
- No 6.12 hardware boot evidence is recorded for the full sequence POCO logo -> Android bootanimation -> interactive homescreen. A compile or repack check cannot prove this.
- No flashable release is approved. Preserve the known-good boot/recovery path; do not flash experimental artifacts.

## Next execution order

1. Run/verify full beryllium CI on the current main HEAD; inspect both jobs and all generated artifacts.
2. Resolve GPU single-owner architecture and validate required Android KGSL UAPI before production integration.
3. Complete device-specific touchscreen DT/firmware activation only from verified live-device evidence.
4. Continue peripheral/service compatibility checks and BakaSU manual-hook implementation with compile-time gates.
5. Perform controlled physical boot tests with pstore/serial/logcat evidence, separately recording logo, bootanimation, display/touch stability and interactive homescreen.
6. Only after stable homescreen boot, measure scroll/frame pacing, thermal and CPU/GPU behavior before applying performance tuning.

README was not modified. This file records CI evidence and remaining work only.


## Follow-up verification — full CI run #78

- Full build run 51362020087 completed SUCCESS on branch main, commit 1473edd32b1c9d3f4f6bb0ddb58c74b7e9ec8d2a. Both jobs passed: `build` and `bakasu-source-preflight`.
- Build artifact: https://github.com/synarwars/SynThink-6.12/actions/runs/51362020087/artifacts/17675725453 (78,? MB; explicitly labelled `beryllium-experiment-not-for-flashing`).
- Kernel build produced Image (40,862,208 bytes), Image.gz (15,501,435 bytes), Tianma appended payload (15,606,143 bytes), EBBG appended payload (15,606,119 bytes), and both panel DTBs. The validator passed gzip/raw byte consistency, appended DTB composition, resolved config and compiled-DTB checks.
- BakaSU preflight artifact 17674163247 confirms immutable v1.0.0 source pin, hook checker presence, nine manual-hook marker checks and automatic input-hook config. The build job also compiled the BakaSU objects. This remains compile/preflight evidence, not device proof of su, Manager handshake, policy behavior or boot-time root.
- The build's touchscreen guard still explicitly reports both vendor touch ports as BLOCKED/not integrated. Successful build must not be described as working touch.
- The service overlay `synthink_beryllium_services.fragment` itself is explicitly labelled experimental and not a bootable configuration. It is currently merged by the experimental workflow to exercise compilation and DTB gates; do not reclassify this output as release-ready.
- The validator checks that the panel node is enabled in each compiled DTB and validates GPU/GMU, DSI, UFS and firmware handoff markers. It does not verify actual panel power sequencing, firmware availability in the installed ROM, Android userspace service startup or the bootanimation/homescreen path.
- There is still no physical-device evidence for POCO logo -> bootanimation -> interactive homescreen. This is the primary release blocker. Keep all artifacts not-for-flashing until hardware boot is confirmed.

## Updated status

- CI compilation and artifact integrity: PASS for run #78.
- BakaSU source + compile-time integration: PASS for run #78; runtime root: NOT VERIFIED.
- GPU/DRM compile and DTB structural gate: PASS; KGSL/DRM runtime compatibility: NOT VERIFIED.
- Tianma and EBBG DTB variants: both generated and structurally validated; physical panel startup: NOT VERIFIED.
- FTS FT8719 and Novatek NT36xxx production integration: BLOCKED.
- Wi-Fi/Bluetooth/audio/modem/video/camera/USB/charging runtime: NOT VERIFIED.
- Bootanimation and homescreen: NOT VERIFIED; no hardware test evidence.


## Follow-up — whole-device boot readiness review (2026-12-23)

- Main-branch full CI run 51363175708 (run #79) completed SUCCESS at commit 0dde922ad442cdb591eb547f83e5bd78b309b62c. Both `build` and `bakasu-source-preflight` jobs passed. This confirms repeatable compilation/preflight only; it does not change the hardware-boot status.
- Reviewed the active build workflow and both beryllium config fragments. The build starts from generic `arch/arm64/configs/defconfig` and merges device fragments; this repository currently has no dedicated beryllium defconfig. The main fragment explicitly calls itself preliminary/not a complete Android device config, and the services fragment explicitly says it is not a bootable configuration. Therefore the current resolved config is a compile-test baseline, not a proven ROM-compatible baseline. Do not silently substitute another defconfig or enable guessed settings.
- Reviewed device tree handoffs beyond display: UFS host/PHY, USB DWC3/PHY, WLAN/IPA, Bluetooth WCN3990, audio/LPASS/WCD9340, modem, ADSP/CDSP, Venus, GPU/ZAP, battery/charger, thermal LMH and reserved-memory declarations are present in the beryllium DTS. Presence of nodes/firmware-name strings does not prove driver binding, firmware availability, or userspace service readiness.
- Existing artifact validator already checks core first-stage dependencies (UFS, ext4/f2fs, fscrypt/inline crypto, SELinux, binder, USB gadget, thermal/LMH, CPUFreq, display and board DTB handoffs). However it does not yet provide a complete ROM-baseline comparison or runtime proof for Wi-Fi, audio, camera, charging, modem, suspend/resume, touch and root.
- Camera and sensor path are not established by the current evidence. Avoid enabling generic camera/media options or adding unverified DT nodes as a boot fix; map actual beryllium device tree, ROM modules and firmware dependencies first.
- Current production blockers remain: no dedicated verified beryllium baseline defconfig; service overlay remains experimental; GPU DRM/KGSL runtime ownership/UAPI not verified; vendor FT8719 and NT36xxx drivers not integrated; BakaSU root is compile/preflight-only; no physical boot log proving POCO logo -> Android bootanimation -> interactive homescreen.
- Safety decision: keep generated images labelled experimental/not-for-flashing. Do not claim a boot fix from CI-only evidence. Next code work should establish a ROM-compatible baseline and expand fail-closed config/DTB gates across storage, security, power/thermal, USB, network, audio, camera and sensors before any release packaging.
- README unchanged.


## Whole-system boot-path audit — run #79 and source review

- Run 51363175708 (run #79), commit 0dde922ad442cdb591eb547f83e5bd78b309b62c, completed SUCCESS. Both `build` and `bakasu-source-preflight` passed. Build artifact 17674518912 is still explicitly `beryllium-experiment-not-for-flashing`; the successful CI result is compile/structural evidence only.
- The audit scope is broader than display. Reviewed the ARM64 baseline config, device fragment, services overlay and beryllium common DTS for boot/storage, CPU/thermal, power/regulators, USB, network, Bluetooth, audio, camera/video and modem/IPA paths.

### Findings outside display

- **Boot/storage/security:** UFS host/platform/QCOM, ext4/F2FS, fscrypt/inline crypto, Binder, SELinux and ramoops/pstore are selected in the device fragment. The build verifies selected config and compile output, but not the actual ROM fstab, encryption key handoff, firmware availability or mount success.
- **CPU/thermal/power:** CPU frequency framework and energy model are inherited from the generic ARM64 defconfig; TSENS is enabled in the device fragment. QCOM LMH is explicitly built-in in the device fragment. Still missing is a beryllium-specific resolved-config/runtime check for CPUFreq policy and OPP tables, cpuidle, cooling-device registration, thermal trips and charger/battery telemetry. Do not add speculative frequency/voltage overclocks before these are verified.
- **USB:** DWC3 QCOM wrapper and configfs gadget functions are selected built-in in the device fragment. USB PHY/role-switch/OTG and actual ADB enumeration still require validation against the booted ROM and cable/host behavior.
- **Wi-Fi/Bluetooth:** Generic defconfig currently leaves CFG80211, MAC80211, ATH10K/SNOC and BT_QCOMSMD as modules. The current workflow builds Image/Image.gz/DTBs, not a complete installable module set. The common DTS enables WLAN and describes WCN3990 Bluetooth supplies, but that alone does not prove firmware, module loading, calibration/NVRAM or radio operation. These remain open; do not mark wireless complete.
- **Audio:** SDM845 ASoC card is a module in the generic defconfig and the build does not package modules. WCD9340 and sound-card DTS nodes exist, but codec/LPASS/ADSP firmware, module load and playback/capture remain unverified.
- **Camera/video/modem/IPA:** QCOM CAMSS, Venus and IPA are module-configured in the generic defconfig; no module package/runtime validation is part of the current workflow. Modem/ADSP/CDSP/IPA DTS firmware names are declared but the kernel CI does not confirm that matching firmware files exist in the target ROM or that remote processors boot.
- **Charging:** PMI8998 charger node is enabled in DTS, but battery/charger driver binding, power-supply registration, charging current and thermal safety are not tested by compile CI.
- **Touch:** FT8719 and NT36xxx compile probes remain isolated compile-only tests; neither port is production-integrated or proven on device.

### Required work before a bootable release

1. Establish a matching beryllium ROM baseline for module policy and firmware inventory, then build/package every required module (or deliberately select built-in only where dependencies and size permit). Current CI does not produce a complete module installation payload.
2. Add resolved-config gates for SDM845 CPUFreq/OPP/cpuidle, thermal/cooling, regulator/power-supply, USB PHY/role, WLAN/BT, audio/LPASS, camera/ISP, Venus, IPA and remoteproc dependencies. A symbol being present in generic defconfig is not enough; it must survive `olddefconfig` for this device.
3. Validate all DTB references and firmware names against the exact ROM firmware inventory; retain separate Tianma and EBBG panel variants and avoid guessed GPIO/rail changes.
4. Run device tests with pstore/serial/logcat evidence for each milestone: kernel handoff, storage + init, POCO logo, Android bootanimation, then interactive homescreen. Only the last milestone plus working touch and stable services qualifies as boot success.

**Release gate remains closed:** there is no physical device evidence for bootanimation or homescreen, and the current experimental artifact must not be flashed as a release. No README changes.


## Follow-up — run #79 and expanded non-display boot checks

- Run #79 (Actions ID 51363175708) completed SUCCESS on `main`; both `build` and `bakasu-source-preflight` passed.
- Inspected run #79 artifact 17674518912 directly. It contains Image (40,862,208 bytes), Image.gz (15,501,583 bytes), Tianma/EBBG appended images and both DTBs. The manifest continues to mark the output EXPERIMENTAL / NOT FLASHABLE.
- Touchscreen guard still reports vendor FTS FT8719 and Novatek NT36xxx as not integrated. Do not treat the separate compile-only compatibility probes as active touch support.
- Expanded `scripts/validate-beryllium-artifacts.py` to fail if resolved config drops SDM845 boot-time clock, regulator, pinctrl, interconnect, mailbox, reserved-memory, RPMh, SMEM, LLCC, OCMEM, command-db, thermal or CPU-frequency providers. Added a distinct `BOOT-READINESS-CONFIG.txt` report with first-stage storage/encryption, Android security/IPC, platform power/memory/thermal, and USB checks.
- Updated the Actions artifact path to retain the new report. These are resolved-config checks only; they do not prove firmware availability, device driver probe, peripheral operation, Android userspace startup or a successful boot to homescreen.
- The next push-triggered CI run must execute the expanded validator before its result is accepted. Run #79 predates this validator change and therefore does not validate the new gates.
- Non-display work remains open: verify actual Wi-Fi/Bluetooth, audio, modem/IPA, Venus/video, camera, USB/OTG, charging, suspend/resume and thermal behavior against the target ROM/device. Preserve the current conservative hardware settings until live-device evidence is available.
- No physical boot evidence yet for POCO logo -> Android bootanimation -> interactive homescreen. No artifact is approved for flashing.

README was not modified.


## Cross-subsystem boot-readiness work — 2026-12-23

- Added `scripts/check-beryllium-boot-config.py`. It audits the resolved `out/.config` for boot-critical Android prerequisites: initramfs/devtmpfs, ext4 + F2FS, Binder/BinderFS, SELinux/network prerequisites, UFS host/platform/QCOM support, fscrypt + inline encryption crypto, TSENS/LMH thermal protection, and pstore.
- Wired this static gate into `.github/workflows/beryllium-build-experiment.yml` immediately after `olddefconfig`; its report is included in the CI artifact as `BOOT-CONFIG-AUDIT.txt`. The gate fails when a required option is missing; ROM-dependent optional stacks are reported for review rather than enabled blindly.
- This is deliberately broader than display: it checks storage/data decryption, Android IPC/security, thermal safety and crash diagnostics. It does not claim those services are runtime-working.
- Source review of `sdm845-xiaomi-beryllium-common.dtsi`: UFS controller + PHY are enabled with device regulator/reset references; USB DWC3 is currently configured as `peripheral` (ADB/device mode, not proof of OTG host); Wi-Fi, WCN3990 Bluetooth, audio, modem, IPA and Venus nodes reference firmware under `qcom/sdm845/beryllium/`. The installed ROM firmware set and actual driver probe still need runtime validation.
- Both panel DTB variants enable their panel nodes (Tianma NT36672A and EBBG FT8719). That only establishes source/DTB structure, not panel power-on or Android display service startup.
- Important unresolved boot-chain item: kernel Image/DTB compilation does not build or validate the target ROM's boot image header, ramdisk, fstab, cmdline, vendor modules or init service dependencies. The separate boot-base reference audit exists but must be tied to the exact target ROM baseline before a release artifact can be approved.
- No hardware evidence yet confirms the required sequence POCO logo -> Android bootanimation -> interactive homescreen. All current kernel artifacts remain experimental/not-for-flashing.

## Current CI changes pending verification

- Commit `e797dc2979e7dbf008d1a1273a817da6d480f24b`: introduced the boot-critical config audit script.
- Commit `933eedfa410611f97ccbce5287c9a3aad12eb544`: corrected report line formatting.
- Commit `7a54f8519003dbf884fac35f463c7a81bd58ee3d`: wired the audit into the full beryllium Actions build and artifact collection.
- Awaiting full CI result for the updated main branch; do not mark this new gate passed until its artifact and job logs are inspected.


## Run #88 artifact inspection and module-build follow-up

- Run 51365007244 (run #88) completed SUCCESS on `main`, commit `d039c0a018012c60a96d06d53be01f0b811187a4`. Both `build` and `bakasu-source-preflight` passed. Artifact 17676456607 was downloaded and its reports and resolved `.config` were inspected directly.
- Static boot audit passed for UFS, ext4/F2FS, fscrypt/inline crypto, Binder, SELinux, TSENS/LMH and pstore. The compiled DTB gate also passed for the Tianma and EBBG panel variants and the declared SDM845 peripheral handoff markers.
- The resolved config shows several peripheral stacks as modules: CFG80211/MAC80211, BT_QCOMSMD, QCOM_IPA, SDM845 ASoC, CAMSS and Venus. The old workflow built only `Image Image.gz dtbs`, so those `=m` components were not compiled or staged in the artifact. This was a concrete CI packaging gap, not proof those features were absent from source.
- Fixed that gap in `.github/workflows/beryllium-build-experiment.yml`: CI now runs the kernel `modules` target, stages modules with `modules_install`, records `MODULE-COUNT.txt` and `MODULE-INVENTORY.txt`, and uploads a `beryllium-modules.tar.gz` plus the staged module tree. Added host `kmod` dependency for module installation/depmod.
- This module bundle is a build product only. It must be matched to the exact ROM kernel/module ABI, signing policy, vendor module list and firmware inventory before installation. Do not assume all generic defconfig modules belong on the target ROM or are loadable just because they compile.
- Touchscreen report in run #88 still says FT8719 and NT36xxx are not integrated. The current DTB checks do not establish touch input. No physical device boot evidence exists for logo -> bootanimation -> homescreen.
- Next CI run must validate the new module build and artifact packaging. If it fails, fix the actual compiler/install error before changing peripheral config. Do not mark modules, wireless/audio/camera, touch, charging or boot as complete from config-only evidence.
- No README changes.

## Follow-up — run #90 module build and artifact-size correction

- Full CI run #90 (Actions ID 51368409090) completed SUCCESS on main at commit 0b6bca4050ae3a2a679399b9704216d273b67384. Both the build and BakaSU source-preflight jobs passed.
- Build log confirms the `modules` target completed, `modules_install` staged the module tree under `out/modules-root/lib/modules/6.12.123-g0b6bca4050ae`, the module count was non-zero, and the compressed module archive was created. This closes the earlier gap where configured =m drivers were not compiled/staged in CI. It does not establish module/ROM ABI compatibility or device runtime operation.
- Run #90 artifact 17680478157 uploaded successfully, but its total size is 4,014,361,674 bytes. The workflow included both the compressed module archive and the full unstripped installed module tree, duplicating content and inflating artifact size.
- Corrective workflow commit 63d269c4c5139e219e39171ef13a473c3faa2fae on main now sets `INSTALL_MOD_STRIP=1`, emits `MODULE-PACKAGE-SUMMARY.txt`, and uploads the compressed archive plus inventory/reports without separately uploading the full module tree. This should reduce artifact size while retaining the modules payload. A new CI run must verify the correction.
- Current open device blockers are unchanged: FTS FT8719 and NVT NT36xxx production ports are not integrated; the generic module set is not yet compared against a specific target ROM; charger driver selection and runtime need validation; GPU DRM/KGSL ownership and Android UAPI compatibility remain unresolved; and no physical POCO logo -> bootanimation -> interactive homescreen evidence exists.
- No image is approved for flashing. README remains unchanged; progress is recorded here.


## Whole-system continuation — 2026-12-24

### CI run #94 — current main baseline

- Full Beryllium build run #94 (Actions ID 51390401759) completed SUCCESS on commit 00f5ac88c1d6876cfb87963d9fff3e9cfa1520b9. Build and BakaSU source-preflight jobs both passed. Elapsed build workflow time: 30m 08s (17:08:31–17:38:39 UTC).
- Artifact 17688919569, 95,394,373 bytes (~91 MiB), SHA-256 `32a15fda5d644e240cfe14ff81d2bb88527666e7df75e28e13464cdbf2a5c42a`. It contains Image, Image.gz, both Tianma/EBBG Image.gz+DTB payloads, both DTBs, resolved config and audit reports, plus a 17 MiB compressed module archive with 1,274 modules.
- The resolved-config report passes required first-stage storage/encryption, Binder/SELinux, UFS, thermal/LMH, USB DWC3 gadget/PHY and PMI8998 SMB2 charger symbols. Both panel-specific appended DTB payloads pass the structural/integrity validator.
- BakaSU v1.0.0 source pin and manual-hook source markers pass preflight. Runtime root, Manager handshake and policy behavior remain unverified.
- KGSL Linux 6.12 compatibility probe #60 passed as a compatibility probe only; it does not integrate KGSL as the production GPU owner or prove Android userspace UAPI compatibility.
- FocalTech FT8719 probe #42 and Novatek NT36xxx probe #46 passed compile-only compatibility jobs. The production vendor drivers remain absent from this tree; the touchscreen guard correctly marks both as BLOCKED/not integrated. Do not enable unrelated upstream NT11205 as a substitute.
- Config audit #22 passed for the services fragment, but the services overlay is still explicitly experimental and not a validated ROM baseline. The main build continues to use a preliminary config merged with that overlay; successful compilation is not boot certification.

### Whole-device findings and remaining blockers

- **Boot chain / image format:** current artifacts are kernel payloads, not a boot.img. The repository has a header-v1 repacker and a separate reference audit against SynThink-5.4 release images. The reference release provides boot-4.9-gua.img, boot-working.img and boot.img, but no vbmeta image. The repacker deliberately requires a verifiable vbmeta image with verification-disabled flags, exact 64 MiB boot partition, exact live-ROM ramdisk hash and exact cmdline. No verified candidate boot image or safe flash ZIP can be produced from run #94 alone.
- **Storage / encryption / init:** resolved config and DTB checks pass for UFS, ext4/F2FS, initramfs/devtmpfs and fscrypt/UFS inline crypto. Actual ROM fstab, key handoff, mount sequence and Android init remain untested.
- **Power / charging / thermal:** SMB2 charger is now built-in and required by the static gate; regulator binding, battery telemetry, charging and thermal behavior still require runtime checks.
- **USB:** DWC3 gadget, QMP USB and QUSB2 PHY are now required built-ins; ADB enumeration, role switching and OTG are not runtime tested.
- **Wi-Fi / Bluetooth / modem / IPA:** selected modules are built and staged, but their ABI, firmware/NVRAM, remoteproc startup and ROM module-load policy are not matched to the target ROM.
- **Audio / camera / video:** ASoC, CAMSS/Venus and dependencies are compiled where selected, but firmware, module loading, codec, camera sensors and media pipelines are not validated on hardware.
- **GPU / display:** DRM/MSM is the configured GPU owner and the KGSL compatibility probe passes, but runtime KGSL/DRM ownership, userspace UAPI, panel power sequencing and frame presentation are unverified.
- **Touch:** FT8719 and NT36xxx production drivers are not integrated; touchscreen input and gesture functionality remain blocked.
- **BakaSU:** source pin/preflight and compilation pass; runtime su and Manager integration remain unverified.
- **Boot milestones:** no physical evidence yet for POCO logo -> Android bootanimation -> interactive homescreen. All current artifacts remain NOT FLASHABLE.

### CI validator corrections

- Fixed escaped newline sequences in the generated BOOT-READINESS-CONFIG.txt writer so the report is emitted as readable multi-line text rather than literal `\\n` characters.
- Tightened boot-base reference matching to require a 64 MiB image, Android boot header v1, 4096-byte page size, 1648-byte header, non-empty kernel/ramdisk, no second stage or recovery_dtbo, expected load addresses, exact captured ramdisk SHA-256 and exact cmdline. This avoids accepting a superficially similar but incompatible boot base.
- The next push-triggered Actions runs must validate these changes. README remains untouched.

### Release decision

- Do not publish or flash a ZIP until the stricter boot-base audit identifies a matching base and the required vbmeta verification data is available, the boot image is repacked and verified, module/firmware dependencies are mapped to the target ROM, and device testing proves bootanimation and homescreen. A ZIP that merely writes an unvalidated kernel could hard-brick or strand the phone at the POCO logo.


## Whole-system continuation — run #96 and Android Device Mapper follow-up (2026-12-24)

- Full build run #96 (Actions ID 51526422945) completed SUCCESS on main at `08c8c14a17f8102398bcbf635847efef1bc5cd2e`; build and BakaSU preflight both passed. Elapsed workflow time: 30m 55s (06:25:34–06:56:29 UTC).
- Artifact 17744913237 (95,925,376 bytes) was inspected directly. It contains Image/Image.gz, both Tianma/EBBG appended kernel+DTB payloads, both DTBs, audit reports and a compressed module bundle. The module inventory reports 1,269 staged modules. The resolved config confirms built-in DM core/crypt/verity/FEC/snapshot, USB DWC3 gadget and both USB PHYs, PMI8998 SMB2 charger, SELinux and BakaSU Manual Hook.
- KGSL compatibility probe #62 (Actions ID 51526422762) completed SUCCESS. It verifies that the external KGSL candidate compiles/links against the generated kernel symbols; it is not yet integrated as the device's production GPU owner and does not validate Android userspace UAPI or runtime GPU startup.
- Added Android Common 6.12 Device Mapper targets `dm-default-key` and `dm-bow` from AOSP kernel_common commit `105b5745f1d771060aa9fb7f75821f69bb2298fd`. Added their Kconfig/Makefile entries, enabled them built-in in the beryllium fragment, extended the boot-config and artifact gates, and added `drivers/md/**` to the Actions path filter so these source changes cannot bypass CI. These are compatibility candidates; the exact target ROM fstab/dm table still must confirm whether either target is actually requested.
- Current hardware-critical blockers remain: production FTS FT8719 and Novatek NT36xxx are not integrated; GPU DRM/KGSL ownership and UAPI are unresolved; target ROM boot image/VBMeta pair is not verified; firmware and module ABI inventory is not matched to the ROM; runtime charger, USB, Wi-Fi, Bluetooth, audio, camera, modem, suspend/resume and thermal behavior are untested.
- No physical device evidence proves POCO logo -> Android bootanimation -> interactive homescreen. The build artifact remains experimental/not-for-flashing. Do not create a ZIP that writes an unverified kernel into a guessed boot image; the boot-base audit found no exact matching boot image/VBMeta pair.
- README was not modified.


## CI failure triage and Device Mapper compatibility correction — 2026-12-24

- Run #97 (Actions ID 51531866164) on commit `c90e2195a396b0e63e891b7eef0657a80ea49ee1` failed during compilation in `drivers/md/dm-default-key.c`. The source expects newer blk-crypto APIs absent from this kernel tree: `enum blk_crypto_key_type`, `BLK_CRYPTO_KEY_TYPE_HW_WRAPPED`, `BLK_CRYPTO_MAX_ANY_KEY_SIZE` and `bio_should_skip_dm_default_key()`. This is a source/API mismatch, not a compiler-resource or CI timeout issue.
- KGSL probe run 51531866081 failed at the same dm-default-key compile error before it could provide a valid KGSL compatibility conclusion. Do not interpret that as a KGSL-specific failure; rerun after the common build blocker is removed.
- Novatek NT36xxx probe 51531866185, FocalTech FT8719 probe 51531866192 and beryllium config audit 51531866224 completed SUCCESS. These remain compile-only touch probes and static config evidence, not production driver integration or hardware tests.
- Corrective action: remove only the incompatible `dm-default-key` candidate from this 6.12 tree/config/gates. Retain `dm-bow` for separate compile validation. The supplied target `fstab.qcom` specifies `fileencryption=ice` on userdata and does not itself establish a metadata-encryption dm-default-key mapping; do not enable an unsupported target without an actual target-ROM dm table proving it is needed.
- No kernel artifact from failed run #97 is approved for packaging. Build and KGSL checks must be rerun after this correction. Installer packaging remains blocked until a fresh successful kernel build and image repack validation.
- Uploaded boot evidence identifies the target as POCO F1/beryllium, single-slot, with a 64 MiB boot partition. `Boot49/boot-known-good.img` exactly matches the captured `boot.img` SHA-256 `daeabf584cbb0ee332927d84781feed61e5bb18fa76f607f8eb7272ee56064ff`; the alternate `Boot49/boot.img` is a different image and must not be substituted. The captured device context reports bootloader locked and verifiedbootstate green; VBMeta flags alone are insufficient to authorize bypassing AVB or rewriting vbmeta.
- The example AnyKernel3 installer uses `magiskboot` to dump/repack the currently installed boot partition and writes the repacked boot image. Its extra STRESS module changes CPU/GPU/memory/cpuset policy; that module is intentionally excluded from a SynThink-6.12 kernel-only installer.
- README unchanged. No flashable ZIP has been produced or approved; no hardware bootanimation/homescreen evidence exists.

## Touchscreen integration correction — 2026-12-24 (after run #100)

- Run #99 (51543880836, commit ce26c33) stopped during vendor source import because the pinned Chimera commit SHA omitted its final b. Run #100 (51544152269, commit beb9f3c) corrected the immutable SHA; both FTS and NT36xxx Linux 6.12 API-port steps then passed.
- Run #100 stopped in the firmware conversion step before kernel compilation. The Intel HEX files contain type-02 Extended Segment Address records; the converter previously ignored their segment base and detected a false overlapping-byte conflict at address 0x0.
- Corrected the converter to process type-02 records as segment << 4, while retaining type-04 Extended Linear Address support. Checksum, duplicate-byte conflict and contiguous-address validation remain fail-closed.
- Corrected the touch integration gate to check the post-port filenames (nt36xxx_main.c and focaltech_core_main.c), validate the converted firmware outputs, and verify that the Kconfig/Kbuild entries are present.
- Split controller nodes by panel variant: common DTSI now contains only shared I2C14 and GPIO31/32 pinctrl wiring; Tianma DTB contains only Novatek NT36xxx at 0x62; EBBG DTB contains only FocalTech FT8719 at 0x38. This prevents both drivers from competing for the same IRQ/reset GPIOs on one panel.
- The next main-branch CI run must prove firmware conversion, touch gate, DTB compilation and both built-in driver object links before the integration is marked build-verified. Hardware probe/IRQ/firmware/touch/suspend-resume are still unverified.
- No flashable ZIP has been created. The known locked/green AVB state and mismatched boot hash descriptor still prevent a safe boot-partition installer. README unchanged.


## In-tree vendor touchscreen integration — 2026-12-24

- Pinned vendor source: `xMikkkaa/chimera_kernel_beryllium` commit `ac5535a4959e7dd0047d8e9568e028db0fd3b07`.
- Added the FocalTech FT8719 driver source, FT8719/FT5452 upgrade helpers and embedded firmware/pramboot files to `drivers/input/touchscreen/focaltech_touch/`.
- Added the Novatek NT36xxx driver source and the NT36672 E10 hardware-revision Intel HEX firmware files to `drivers/input/touchscreen/nt36xxx/` and `firmware/`.
- The Intel HEX converter now handles both type-02 Extended Segment Address and type-04 Extended Linear Address records, validates record checksums, and rejects conflicting overlaps. CI converts the two selected Novatek hardware revisions into binary firmware for `CONFIG_EXTRA_FIRMWARE`.
- The main build workflow is being changed to port the committed in-tree sources directly instead of cloning the Chimera source during CI. This also makes the Kconfig source directories available to independent DTB, FTS, NVT and KGSL workflows.
- Main build run #101 (`51544670162`, commit `9337e183`) passed vendor source import/port, firmware conversion and the touchscreen integration gate. The kernel compile step was still running when the build pipeline was moved to permanent in-tree sources; no compile conclusion is recorded from that run.
- Current DTB coverage is still limited to the two panel variants and board ID `0x45`. The supplied known-good boot image contains five board-ID DTBs (`0x3c` with MSM IDs `0x20000` and `0x20001`, `0x3d`, `0x3e`, and `0x45`). The actual board ID selected on the user's device is not established by the evidence archive.
- Hardware validation remains pending: controller I2C probe, power rails, GPIO/IRQ, firmware loading, touch reporting, gestures, and suspend/resume.
- Flashable ZIP remains blocked: device evidence still reports a locked bootloader and green verified boot. Do not modify vbmeta or flash a boot image until AVB and board/panel DTB compatibility are resolved.
- README unchanged.


## Verified in-tree touchscreen build — 2026-12-24

- Main beryllium build run #102 (`51547517382`) completed SUCCESS on source commit `5d30041fa9edb5d94d3533b75024c733982239d3`.
- Main build jobs: kernel build SUCCESS; BakaSU v1.0.0 source preflight SUCCESS.
- Vendor touchscreen port gate SUCCESS. Both vendor drivers were compiled into the kernel as built-in objects:
  - Novatek NT36xxx: `nt36xxx_main.o`, firmware update, ext-proc and MP-control objects; `drivers/input/touchscreen/nt36xxx/built-in.a` linked.
  - FocalTech FT8719: `focaltech_core_main.o`, FT8719 and FT5452 upgrade helpers and other core objects compiled.
- Resolved configuration reports `CONFIG_TOUCHSCREEN_NT36XXX=y`, `CONFIG_TOUCHSCREEN_FTS=y`, `CONFIG_TOUCHSCREEN_FTS_FT8719=y`, and `CONFIG_FW_LOADER=y`.
- Artifact ID `17754820797`, 97,346,351 bytes, named `beryllium-experiment-not-for-flashing`. It contains Image, Image.gz, Tianma/EBBG Image.gz-dtb payloads, both DTBs, both Novatek firmware binaries, module bundle (1,269 modules), resolved config and audit reports.
- Image.gz SHA256: `2c28ace37fc1a04df285743366e376494b6a2245817b376ef810ac3d5cd6084d`.
- Tianma Image.gz-dtb SHA256: `170de13a37d2f063aeb63f1c60c23d6139b30decfda18ed9ca05c1431bab168a`.
- EBBG Image.gz-dtb SHA256: `697a74aea93ccbd385cc046f192b245633bf76c92d43ae698d79badf8cd276c0`.
- Build manifest explicitly labels the artifact experimental and not device-validated. Hardware I2C/IRQ/reset/firmware/touch/gesture/suspend-resume and Android bootanimation/homescreen remain unverified.
- KGSL probe on the touchscreen commit failed before reaching KGSL MODPOST because that separate workflow did not apply the same Linux 6.12 touchscreen port transformations. The errors were in NT36xxx legacy proc_ops, GPIO/pinctrl includes, firmware API and I2C callbacks; this is a workflow setup gap, not evidence of KGSL failure. The KGSL workflow is being aligned with the main build port step before retry.
- No flashable ZIP: provided device evidence still indicates locked bootloader/green AVB and an inconsistent boot hash descriptor. The current artifact deliberately does not patch or contain a boot ramdisk/AVB package.
- README unchanged.


## ArrowOS ROM vbmeta re-analysis — 2026-12-25 (authoritative correction)

- Directly inspected the user-supplied `arrowos.zip`: `boot.img` is 67,092,480 bytes and `vbmeta.img` is 4,096 bytes. The archive also contains system, system_ext and vendor transfer lists, but no full filesystem/init scripts; therefore it does not by itself prove how Android boot properties are spoofed.
- Parsed AVB header using the official field order: rollback_index is the 64-bit field at byte offset 112, flags is the 32-bit field at byte offset 120, and rollback_index_location is at byte offset 124. This ROM has rollback_index=3, flags=3, rollback_index_location=0. Both AVB flag bits are set: HASHTREE_DISABLED and VERIFICATION_DISABLED. Do not confuse rollback_index=3 with flags=3; both independently happen to be 3 in this image.
- Verified the vbmeta internal SHA-256 and RSA-4096 signature successfully. The signed `boot` hash descriptor uses SHA-256, image_size=24,154,112 bytes, and its digest matches the supplied boot.img prefix exactly: `52b72de5f579fd397510224d035f1ff0188fda0d91a920a4073892964cf03d00`.
- Supplied ArrowOS boot.img parses as Android boot header v1, page size 4096, header_size 1648, kernel load address 0x8000, ramdisk load address 0x01000000, no second stage and no recovery_dtbo. Its ramdisk SHA-256 is `3d9b5ceeffa782ebed2a9563c4082d34f808c95a6d240aa8aa27ae062a15da6c`. Its cmdline exactly matches the beryllium baseline expected by the repacker. File size is 16 KiB below the 64 MiB boot partition capacity, so the repacker must pad its output to the partition size rather than reject this ROM image.
- Prior progress text incorrectly described the earlier captured-device vbmeta evidence as the governing target. That is superseded: use this exact ArrowOS boot.img + vbmeta.img pair for boot-chain baseline work. The prior assistant response that retracted flags=3 was itself incorrect; this section is authoritative.
- Code correction in progress: make the repacker verify the vbmeta RSA signature and signed boot hash descriptor against the supplied ROM base, preserve that ROM's ramdisk/cmdline dynamically, and pad the candidate to 64 MiB. Keep vbmeta unchanged. Candidate remains untested on hardware; flags=3 means the ROM vbmeta declares verification and hashtree disabled, but this does not substitute for checking the device's actual bootloader behavior.
- CI run #103 (51629683797) and KGSL probe (51629683822) were in progress at the last poll; check their final outcomes after the repacker update. README remains unchanged.


## ArrowOS multi-DTB boot compatibility — 2026-12-25

- Decompressed the kernel stream from the supplied ArrowOS `boot.img` and enumerated its concatenated FDT bundle: 17 FDTs total, including five Beryllium board identities:
  - board `0x3c`, MSM `0x20000` (P0 v2)
  - board `0x3c`, MSM `0x20001` (P0 v2.1)
  - board `0x3d`, MSM `0x20001` (P1 v2.1)
  - board `0x3e`, MSM `0x20001` (P2 v2.1)
  - board `0x45`, MSM `0x20001` (MP v2.1)
- These Beryllium reference FDTs are the same size for the v2.1 set and differ only in a few bytes, including board identity/model string. The previous SynThink artifact carried only board `0x45` and appended one FDT, which did not cover the full ROM board matrix.
- The ROM reference DTBs show both `novatek@62` and `focaltech@38` nodes on I2C controller `0xa98000`; both nodes are present/enabled in the inspected board-0x45 FDT. Current SynThink source still keeps panel-specific touch nodes separate (Tianma/Novatek and EBBG/FocalTech) pending a safe ownership review of their shared GPIO31/32 and runtime probe behavior. Do not blindly enable both in one tree.
- Added `scripts/expand-beryllium-board-dtbs.py` to generate the five observed board/MSM identity combinations from each compiled panel DTB by changing only the two root identity properties. The original compiled panel DTBs remain intact.
- Updated `scripts/append-beryllium-dtb.py` to require and append all five FDTs for the selected panel, matching the multi-FDT structure observed in ArrowOS. Updated the artifact validator to require all ten DTBs (five board identities x two panel variants) and verify each identity and appended bundle.
- Updated the Android boot-v1 repacker to validate a contiguous FDT bundle rather than assuming exactly one FDT. Added regression coverage for one- and two-FDT bundles.
- The expansion logic was exercised locally against the downloaded SynThink run-#102 Tianma and EBBG DTBs: it generated ten DTBs. Both five-FDT bundles passed decompression-boundary and board/MSM identity validation. This is structural validation only; no device boot is claimed.
- Main build and boot-chain audit are being rerun for these changes. The ROM vbmeta remains unchanged; the exact ArrowOS vbmeta signature and original boot descriptor verification remain the baseline. README unchanged.


## Recovery packaging and KGSL reference review — 2026-12-25

- Inspected the user-supplied `Hydra-Kernel-OC844.zip`. It is an AnyKernel3 recovery package for Beryllium: it dumps the currently installed boot image, repacks it with the supplied `Image.gz-dtb`, and writes only the boot partition. Its reference script sets automatic vbmeta patching; SynThink packaging deliberately does **not** copy that behavior.
- Added `scripts/package-beryllium-anykernel.sh`. It creates two distinct recovery packages, one for Tianma and one for EBBG, each carrying that panel's complete five-FDT board/MSM matrix. It pins AnyKernel3 to `41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1`, validates ZIP integrity and embedded kernel payload, and records SHA-256 sums.
- Added a build-workflow step to generate and upload the panel-specific packages. Installer targets only `/dev/block/bootdevice/by-name/boot`, preserves the installed boot ramdisk through AnyKernel3, and sets `PATCH_VBMETA_FLAG=0`; it does not write vbmeta, vendor_boot, dtbo, modem or other partitions.
- Package status is **CI build pending**. Even after the ZIP passes CI, it remains an experimental test package until the correct panel is selected and a physical recovery flash verifies boot to Android bootanimation and homescreen. Preserve a known-good boot backup and recovery access.
- Reviewed the requested GPU references:
  - Akedore-NEO Beryllium uses a downstream `drivers/gpu/msm` KGSL stack, with `QCOM_KGSL`, Adreno A6xx, GMU, IOMMU, devfreq and governors.
  - NGK's Beryllium tree uses the same legacy KGSL architecture, with separate `msm_kgsl_core` and `msm_adreno` objects.
  - These are downstream KGSL implementations, not a config-only toggle. Current SynThink 6.12 has upstream DRM/MSM GPU and DPU combined in the DRM driver, while the pinned Qualcomm KGSL candidate is an external module compatibility probe. Simply enabling both drivers or adding a second compatible to the same GPU node risks double-binding the Adreno 630.
- KGSL is **not yet enabled in the main kernel config**. Next port work must establish a mutually exclusive KGSL GPU binding while retaining DPU display, adapt the KGSL device-tree resources/firmware/SCM/SMMU path, and pass build plus runtime UAPI checks. Do not label the current external-module probe as an activated working GPU driver.
- Expanded DTB review confirms the existing validator checks all ten generated panel/board DTBs, board/MSM identities, panel/touch exclusivity, UFS/PHY, DPU/DSI, GPU/GMU, reserved-memory ranges, LMH nodes and several firmware/peripheral handoffs. This is structural validation, not runtime proof. Camera sensor, audio, wireless, modem, charging and peripheral service/firmware availability still need ROM-baseline comparison and device testing.
- README unchanged.


## Follow-up implementation — recovery ZIP and broader DTB gates — 2026-12-25

- Recovery packaging implementation is committed: `scripts/package-beryllium-anykernel.sh` and the main build workflow now produce separate Tianma and EBBG AnyKernel3 ZIPs from the five-FDT bundles. AnyKernel3 is pinned to `41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1`; shell syntax was checked locally. The installer explicitly sets `PATCH_VBMETA_FLAG=0`, dumps/re-packs the installed boot image, and writes only the boot partition.
- The main build with package generation is still running; no ZIP artifact is claimed until the workflow completes and the uploaded artifact is inspected.
- Expanded `scripts/validate-beryllium-artifacts.py` so every one of the ten DTBs must also leave the Beryllium USB controller/HS PHY/QMP PHY, Wi-Fi, IPA, modem remoteproc, ADSP, CDSP and Venus video codec nodes enabled. Existing gates for UFS, display/DSI, GPU/GMU, panel/touch, reserved-memory, LMH and firmware handoffs remain.
- KGSL reference mapping is now recorded in `docs/KGSL-6.12-PORT-PLAN.md`. The requested downstream repos use a legacy KGSL binding with explicit KGSL SMMU context-bank children and `qcom,gpu-gmu`; the current mainline tree uses DRM Adreno bindings. The KGSL candidate compile probe remains separate; the normal kernel still does not claim KGSL activation.
- Latest CI triggered by commit `44efa14221ffb84f4a8236aa3646479e735d1812`: main build run `51639713374`, KGSL compatibility probe run `51639713364`. Both were pending at the time of this update.
- README unchanged.


## Verification recheck — actual recovery artifacts and GPU state (2026-12-25)

Inspected the completed Actions output from run 51639755246 at commit 58e229f6c6e4ed891286ac6ab2c6bbff50ca13fe, including downloading and opening the uploaded artifact and both nested recovery ZIPs.

### Confirmed PASS
- Main build job and BakaSU v1.0.0 source-preflight job completed SUCCESS.
- Build produced both recovery ZIPs:
  - `SynThink-6.12-tianma-58e229f6c6e4.zip`, SHA-256 `d63a92506ed13f4823823e46d255af9857f83622872960b2a82818a4f2804b39`.
  - `SynThink-6.12-ebbg-58e229f6c6e4.zip`, SHA-256 `f88e48133464ab9b65e4671fc2de097ff8ed7222d9a753e7cf78a60a2f43ea68`.
- Both nested ZIPs pass ZIP integrity testing and contain AnyKernel3 backend, `Image.gz-dtb`, device name checks for Beryllium, and an installer that dumps/re-packs the installed boot image. `PATCH_VBMETA_FLAG=0`; installer writes only `/dev/block/bootdevice/by-name/boot` and does not intentionally alter vbmeta/vendor_boot/dtbo.
- Both panel payloads contain five appended FDTs for the board/MSM matrix: (0x3c,0x20000), (0x3c,0x20001), (0x3d,0x20001), (0x3e,0x20001), (0x45,0x20001). Ten compiled DTBs (five per panel) pass the current structural identity/panel validation.
- The artifact includes the 1269 built module files as a separate `beryllium-modules.tar.gz`, plus kernel images, DTBs and Novatek firmware. It does NOT put that module archive into either AnyKernel3 ZIP.
- KGSL compatibility probe run 51639713364 completed SUCCESS. The pinned Qualcomm KGSL source builds as an isolated external `msm_kgsl.ko`, passes MODPOST and final .ko link against generated Linux 6.12 Module.symvers.

### Still NOT complete / release blockers
- KGSL is not enabled or integrated into the production kernel config or DTB. The actual .config has no `CONFIG_QCOM_KGSL`; `CONFIG_DRM_MSM=y` remains the GPU implementation. The probe artifact explicitly says it is external-only and not integrated. No /dev/kgsl-3d0 or Android KGSL ioctl/UAPI runtime proof exists.
- The inner recovery ZIPs set `do.modules=0` and contain no .ko files. The separately archived 1269-module bundle is not installed by those ZIPs. ROM-dependent Wi-Fi, Bluetooth, IPA, camera/video and most Qualcomm audio/LPASS components are configured as modules; they cannot be presumed usable with this kernel unless the matching modules are installed and verified against the target ROM. Current ZIPs are therefore kernel-payload test packages, not complete all-subsystem packages.
- The generated 5-FDT matrix and current validator check board/MSM IDs, panel compatibles, touch-panel exclusivity, and selected boot-critical UFS/PHY, DPU/DSI, GPU/GMU, reserved-memory, thermal/LMH, USB, Wi-Fi/IPA, modem remoteproc, ADSP, CDSP and Venus node handoffs. This is structural DTB validation only. It does not validate every node/property/interrupt/clock/regulator or actual peripheral driver binding.
- Current validator deliberately fails if KGSL is enabled while DRM/MSM still owns the GPU node. This is a guard, not KGSL activation.
- FTS/Novatek drivers compile as built-in objects and the panel-specific DTS nodes/firmware are included, but physical I2C probe, IRQ/reset polarity, rail sequencing, firmware selection, touch/gestures and suspend/resume are not verified.
- Wi-Fi, Bluetooth, audio, camera, modem/IPA, charging, USB/OTG, suspend/resume and thermal behavior remain without device runtime evidence. The ROM module/firmware inventory has not yet been fully compared with the produced module set.
- No device test demonstrates POCO logo -> Android bootanimation -> interactive homescreen. Do not claim successful boot or stable GPU acceleration from CI.
- The ZIPs are technically generated AnyKernel3 recovery packages, but they remain experimental. Use only with known-good boot backup and recovery access; do not call them release-ready.

### Next required work
1. Port KGSL into the main tree with a single GPU owner: retain DRM KMS/DPU display while preventing DRM Adreno GPU component ownership, and add the matching legacy KGSL DT resources/SCM/SMMU/GMU/firmware/devfreq paths. Then build the main kernel with KGSL enabled and run the Android KGSL UAPI acceptance tests.
2. Compare all 1269 built module paths and vermagic/dependencies with the exact target ArrowOS ROM modules and firmware; package only validated matching modules into a separate tested install mechanism or build required drivers in-tree. Do not blindly install all modules.
3. Expand DTB checks to validate every device-specific enabled node's compatible, reg, interrupts, clocks, resets, power domains, interconnects, regulators, GPIOs and firmware references against the ROM's known-good FDT.
4. Keep separate Tianma/EBBG packages and add a robust panel/board mismatch guard before flashing; verify the exact AnyKernel3 unpack/repack result with the supplied ArrowOS boot header/ramdisk/cmdline.
5. Physical-device test the selected package with recovery logs, pstore/dmesg and logcat. Record separate milestones for kernel handoff, storage/init, POCO logo, bootanimation, homescreen, GPU acceleration, touch and peripherals.

README unchanged. Branch remains main.


## ArrowOS boot FDT inventory cross-check — 2026-12-25

Re-parsed the actual `boot.img` inside the user-supplied `arrowos.zip` instead of relying on the earlier five-entry summary.

- The boot kernel payload has a gzip stream followed by **17 concatenated FDT blobs**.
- Of those 17, **five are Beryllium** and match the board/MSM identities used by the SynThink panel matrix:
  - board 0x3e / MSM 0x20001 — Beryllium P2 v2.1
  - board 0x3d / MSM 0x20001 — Beryllium P1 v2.1
  - board 0x45 / MSM 0x20001 — Beryllium MP v2.1
  - board 0x3c / MSM 0x20000 — Beryllium P0 v2
  - board 0x3c / MSM 0x20001 — Beryllium P0 v2.1
- The other 12 are Qualcomm reference-platform FDTs (QRD/RUMI/CDP/MTP/SIM/4K display) and are not Beryllium board identities. The SynThink recovery payload intentionally carries the five Beryllium IDs only, with separate Tianma and EBBG panel trees (five FDTs per ZIP), rather than shipping unrelated Qualcomm reference-platform trees.
- Current DTB validator checks all ten generated FDTs for the five board/MSM identities, panel compatibility and panel-specific touchscreen exclusivity; required enabled UFS/PHY, display/DSI, GPU/GMU, USB/PHY, Wi-Fi, IPA, modem remoteproc, ADSP, CDSP and Venus nodes; WCN3990/audio/firmware handoff markers; panel rails/reset/data lanes; fixed GPU/framebuffer/ramdump/ramoops/memory reserved regions and overlap; LMH nodes; and enabled I2C14.
- This is still a defined structural gate, not a complete property-by-property comparison of every DT node against all 17 ArrowOS FDTs and not runtime proof. Continue broader DT review against the exact ROM FDT, especially camera/sensor, charger/power supply, audio/LPASS, modem/IPA, WLAN/BT and GPU KGSL/SMMU resources.
- README unchanged.


## KGSL / Adreno 630 in-tree port — 2026-12-25

- User-reported failure is a POCO logo hang; compile-only success is not an acceptable endpoint. This change moves KGSL from the isolated external-module probe into the main kernel build.
- Added the Qualcomm KGSL source as a pinned submodule at `drivers/gpu/msm`, commit `9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473`. The source contains the A630 target, A6xx GMU/HFI, ringbuffer, devfreq and IOMMU implementations.
- Added KGSL Kconfig and in-tree Makefile wiring. The build-preparation script removes the upstream Kbuild's external-build fallback that forcibly sets `CONFIG_QCOM_KGSL=m`, preserving the device fragment's built-in `CONFIG_QCOM_KGSL=y`.
- Enabled KGSL, upstream compatibility mode, QFPROM/NVMEM, ARM SMMU and devfreq governor dependencies in the Beryllium fragment. CI now fails if these settings are dropped by `olddefconfig` or if `out/drivers/gpu/msm/msm_kgsl.o` is not produced.
- GPU ownership split: KGSL exclusively binds the SDM845 Adreno node through its existing `qcom,adreno` compatible and provides the Android KGSL device ABI. DRM/MSM remains enabled for DPU/DSI display, but its GPU component matcher no longer claims the `qcom,adreno` node. This avoids two drivers probing the same GPU.
- Explicitly enabled the existing SDM845 Adreno SMMU node in the Beryllium common DTS. Existing GPU/GMU nodes and ZAP firmware-name handoff are retained; no proprietary firmware is copied into the repository.
- This is now an actual source/config/ownership integration, not yet a successful main-kernel build. The next gate is CI compilation and link of built-in KGSL, then review of any compiler/link errors. Runtime still requires the ROM's matching `a630_zap.mbn`, Android KGSL userspace ABI, GPU power/GMU/SMMU operation and device logs. Do not claim the boot hang is fixed until a device reaches bootanimation and homescreen.
- README unchanged; work is on `main` and tracked in this progress directory.

- Follow-up ownership audit before the new build: DRM has a second, independent Adreno platform-driver OF match table in `adreno_device.c`, in addition to the component matcher in `msm_drv.c`. Both would otherwise match the same `qcom,adreno` node. Removed that second match as well and extended the KGSL preparation gate to fail if either DRM match table claims the KGSL-owned node. This prevents a dual-probe race while retaining DRM DPU/DSI.


## CI failure analysis — KGSL in-tree integration — 2026-12-25

- Main build run 51650117589 failed in the `Resolve configuration and build` step. Its source preparation, pinned KGSL checkout, BakaSU source verification and touchscreen preparation steps passed, but the kernel compilation did not.
- Exact compiler blocker in the pinned KGSL submodule: `drivers/gpu/msm/adreno_coresight.c:257` initializes a Linux 6.12 CoreSight callback with the old three-argument signature. The kernel's `enable` callback now expects four arguments, including `struct coresight_trace_id_map *`. Clang reports `-Wincompatible-function-pointer-types`; compilation stops at `adreno_coresight.o`.
- Independent KGSL compatibility probe run 51650117533 failed at the same full-kernel compilation stage, before MODPOST and before the external KGSL module build. Its artifact upload found no module/log output. This is not a passing KGSL probe.
- The latest main CI artifact 17794262167 is only a small failure-diagnostic artifact; it is not a kernel image or recovery ZIP. No new flashable package was produced by this failed run.
- Current action: keep KGSL enabled only as an experimental integration under CI; fix the CoreSight API compatibility in the pinned-source preparation patch, rebuild the full kernel, and require both built-in object/link gates and the independent MODPOST probe to pass. Do not suppress the compiler diagnostic or remove CoreSight functionality blindly.
- Remaining release blockers are unchanged: verified Beryllium ROM baseline, complete validated module/firmware matching, BakaSU runtime/manual-hook acceptance, panel-specific physical touch/panel validation, GPU firmware/GMU/SMMU/UAPI runtime, peripheral validation, and actual POCO logo -> bootanimation -> interactive homescreen evidence.
- README unchanged; main branch only.


## KGSL CoreSight Linux 6.12 API compatibility patch — 2026-12-25

- Rechecked latest main CI run 51653932760 (run 118): failed; the progress-only push retriggered the same kernel workflow and reproduced the KGSL CoreSight callback API incompatibility. No successful build/package exists from this run.
- Inspected the pinned KGSL implementation and this tree's actual `include/linux/coresight.h`: Linux 6.12 `coresight_ops_source.enable` requires four parameters (`csdev`, `event`, `enum cs_mode`, `struct coresight_trace_id_map *`). The KGSL wrapper only provided the older three-parameter callback.
- Updated `tools/compat/prepare-kgsl-upstream.py` to apply a guarded Linux 6.12 adapter that accepts the trace-ID map and passes the existing mode to the unchanged KGSL implementation. Existing 6.4-and-earlier and intermediate API branches are retained. The script fails closed if the expected wrapper changes or the adapter is absent/duplicated.
- Patch commit: `8ab1f703ad6ee30c36710332f6135f1ba583b0ce`. This change is on `main`; it triggers a fresh full CI build. It is a source compatibility fix, not yet a passing build.
- Next gates: verify the preparation script runs; compile and link built-in KGSL into vmlinux; pass independent KGSL MODPOST/link probe; produce and inspect panel-specific AnyKernel3 ZIPs; then device-test boot and all hardware paths. No new ZIP should be flashed until these gates pass.
- README unchanged.


## GPU link failure found and corrected — 2026-12-25

- Rechecked full build run #120 (Actions ID `51656287715`, commit `db42fcfc`). The CoreSight API compatibility adapter passed its preparation step, but the full link failed at `vmlinux.o` with duplicate symbols between `drivers/gpu/msm/` KGSL and `drivers/gpu/drm/msm/adreno/` (`a6xx_gmu_*`, `a6xx_hfi_*`, `adreno_zap_shader_load`).
- Root cause: removing `qcom,adreno` from DRM OF match tables did not remove the DRM Adreno object files from the `msm.o` composite. The earlier 'exclusive owner' statement was therefore premature.
- Corrected `drivers/gpu/drm/msm/Makefile` to link only `$(msm-display-y)` into the MSM DRM composite. This keeps DPU/DSI display support but excludes the duplicate DRM Adreno GPU backend. KGSL remains the sole Adreno 630 implementation.
- Hardened `tools/compat/prepare-kgsl-upstream.py` so CI enforces this object-level exclusion and fails if the old `$(adreno-y)` composite link returns. Existing OF-match checks remain.
- Corrected the stale touchscreen fragment comment: the vendor NT36xxx and FT8719 sources are staged/compiled in CI, while device-specific runtime binding and panel behavior remain unverified.
- Commits on `main`: `20d725dc` (DRM object link), `88d6ceb4` (fail-closed KGSL preparation guard), `89e40473` (touch status comment). README untouched.
- The separate KGSL external-module probe #80 also failed before MODPOST because it builds the same kernel tree and hit the duplicate-symbol link. It is not evidence of a successful KGSL module.
- Required next gate: rerun full build and probe on current main; verify `vmlinux` links, KGSL is built-in, DPU/DSI objects remain present, and no DRM Adreno A6xx objects enter the final composite. Even after CI passes, GPU firmware/GMU/SMMU, Android KGSL userspace ABI and actual device operation remain unverified.
- No claim of bootanimation or homescreen success. No experimental image is approved for flashing.

## Re-audit: Resolve configuration warnings and KGSL/DRM link architecture — 2026-12-25

- Reopened full build run #120 (`51659134854`, commit `c7573401`) and inspected the complete `Resolve configuration and build` log. The previous duplicate-symbol fix was incomplete: removing `$(adreno-y)` from DRM's `msm.o` composite also removed the implementations still referenced by `msm_drv.c` (`adreno_load_gpu`, `adreno_register`, `adreno_unregister`). The next link failed with those three undefined symbols. CoreSight functions were also unresolved because `CORESIGHT` was not enabled while KGSL CoreSight objects were selected.
- Reworked ownership: KGSL is now configured as `m`, DRM MSM's complete Adreno backend is retained for its registration/API references, and the beryllium `qcom,adreno` match remains removed from DRM so the beryllium GPU node is reserved for KGSL. `CONFIG_CORESIGHT=y` and `CONFIG_QCOM_KGSL_CORESIGHT=y` are explicit. This architecture is not yet validated by CI or device boot.
- The repeated warnings around lines 5,700–7,200 grouped into 82 duplicate governor macro definitions; 81 repetitions of an orphan static declaration `kgsl_regulator_disable_wait`; unused KGSL IOMMU error labels; three upstream KGSL helpers compiled but unused in upstream-compat mode; plus one-off missing-prototype/unused-variable warnings in KGSL and legacy touchscreen sources. Node/URL deprecation notices came from GitHub Actions runtime, not kernel compilation.
- `tools/compat/prepare-kgsl-upstream.py` now removes the Qualcomm GKI governor assignment/compiler define so kernel Kconfig is authoritative; removes the orphan KGSL static declaration; removes only unused IOMMU labels while preserving cleanup calls; marks compatibility-only helpers `__maybe_unused`; and verifies DRM's Adreno composite is retained while the beryllium GPU match is absent.
- The build workflow now checks resolved KGSL module/CoreSight configuration, builds `modules` together with the kernel, verifies `msm_kgsl.ko`, and rejects unresolved external module dependencies before packaging.
- The AnyKernel packaging script now includes `modules/msm_kgsl.ko` and installs it to `/vendor/lib/modules/` with a vendor init action to load it after `post-fs`. This modifies files on the vendor partition; it does not write vbmeta, vendor_boot, or dtbo. This installer path has not been exercised on a real recovery/device and remains experimental.
- Current commits: `1816a21b` (KGSL module + CoreSight config), `4c52aa9d` (restore DRM Adreno backend), `bb9dd565` and `2bac11e7` (KGSL warning/config prep), `3ae02960`, `91e278f0`, `dacd0dd2`, `770ce865`, and `23cb69be` (workflow/module packaging checks).
- Remaining warning work: one-off missing-prototype and unused-variable warnings from KGSL/touch sources have not yet all been resolved. Do not call the warning log clean until a fresh CI log confirms it. Do not call KGSL runtime loaded/working until device logs confirm `/dev/kgsl-3d0`, GMU/HFI startup, SMMU attach and Android userspace rendering.
- Next gate: fresh CI must pass preparation, Kconfig resolution, full `vmlinux` link with DRM Adreno retained, KGSL `.ko` build/MODPOST, module dependency check, packaging and both panel ZIP validations. No claim of bootanimation or homescreen until actual device evidence.


## Follow-up warning cleanup — touchscreen APIs and DM-BOW — 2026-12-25

- Revisited the compiler warnings in the old Resolve configuration/build log instead of treating all `warnings generated` as harmless. The old log contained 64 distinct warning diagnostics (225 emitted instances), including repeated KGSL governor macro redefinitions, the KGSL orphan static prototype, KGSL unused labels/helpers/locals, missing prototypes in Novatek and FocalTech, DM-BOW missing prototypes, and a nested-make jobserver warning.
- The KGSL preparation script on `main` now removes the conflicting `CONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR` assignment and command-line define from Qualcomm's `gki_k2c.conf`, making kernel Kconfig the sole source of that string. It also removes the orphan `static` declaration and unused IOMMU labels without removing cleanup operations, marks compatibility-only helpers `__maybe_unused`, and gives same-file GPU helpers internal linkage. The earlier macro/unused-function/unused-label warnings were from the pre-fix log and still require confirmation from a fresh compile.
- Added shared prototypes to `drivers/input/touchscreen/nt36xxx/nt36xxx.h` for Novatek firmware update, gesture, MP/self-test and metadata helpers, including forward declarations for `seq_file`, `device_node` and `work_struct`.
- Added shared declarations to FocalTech headers for `fts_get_dev`, IRQ synchronization, charger mode, gesture sysfs and firmware helper interfaces. These are declarations only; they do not alter touch IRQ, DT2W, firmware selection or runtime behavior.
- Scoped DM-BOW helpers and callbacks in `drivers/md/dm-bow.c` as `static` because their references are confined to that translation unit. This removes missing-prototype warnings without changing callback registration or module init/exit behavior.
- Commits: `0fbdf6b0` (NVT forward declarations), `53cf0213` (NVT API prototypes), `8b31ca2f` (FTS core/gesture prototypes), `64ac0db3` (FTS firmware prototypes), `fb6d7f23` (DM-BOW internal linkage). The KGSL warning cleanup and modular architecture are recorded in commits `bb9dd565`, `2bac11e7`, `8c178c92`, and `051bfaad`. README untouched.
- Fresh full build run #51662193674 is currently running from `fb6d7f23`; at the last check it had completed BakaSU source preflight and was still in checkout/build setup. No fresh warning-free compile or successful final link has yet been established. The older KGSL probe #51661774718 is not a release gate; later workflow commit `f08ee055` makes that redundant external probe manual-only.
- Next verification: inspect the fresh compiler log after the build reaches C compilation; require zero warnings in the targeted KGSL, NVT, FTS and DM-BOW files, successful `vmlinux` link, KGSL `.ko` build/MODPOST and dependency checks, then inspect both panel packages. Do not claim device boot, `/dev/kgsl-3d0`, touch gestures, root runtime, bootanimation or homescreen without hardware evidence.

## Latest warning-gate CI state — 2026-12-25

- The previous full build #51662193674 (`fb6d7f23`) was cancelled by later source/workflow commits before reaching a meaningful compile result. It is not a failure of the new touch/DM-BOW changes and is not a passing build.
- Current full build queued: #51662422751, commit `ac8d21b2`, URL `https://github.com/synarwars/SynThink-6.12/actions/runs/51662422751`. It includes the warning fixes, warning-log capture and targeted warning gate.
- The build workflow no longer starts a full kernel build for progress-only commits. It now captures compiler output in `out/build.log` and fails if warnings reappear in KGSL, Novatek, FocalTech, DM-BOW, or the generated Adreno governor config. This is a targeted regression gate, not a global suppression of compiler warnings.
- Novatek NT36xxx Linux 6.12 port probe #51662165951 passed after the new header declarations. FocalTech FT8719 probe #51662165992 was still completing its final step at the last check; no pass is claimed yet.
- Current source changes on `main` include NVT shared declarations (`0fbdf6b0`, `53cf0213`), FTS shared declarations (`8b31ca2f`, `64ac0db3`), DM-BOW internal linkage (`fb6d7f23`), warning-gate capture (`eb80b72b`, corrected regex `ac8d21b2`), and progress-only trigger correction (`d5fb2ee5`).
- The older full-build log remains evidence of the pre-fix warnings only. Fresh run #51662422751 must show the targeted warnings are absent and must pass `vmlinux`, KGSL module link/dependency checks, packaging and both panel ZIP validations before build integration is considered clean.
- The root source preflight can pass independently; BakaSU runtime, KGSL GPU operation, panel touch/DT2W, complete peripheral behavior, and POCO logo → bootanimation → interactive homescreen still require device validation. README remains untouched.

## Latest CI warning gate and rerun — 2026-12-25

- Added a compile-log gate in `.github/workflows/beryllium-build-experiment.yml`: the full build writes `out/build.log` and fails if compiler warnings are emitted from KGSL, the FTS/NT36xxx sources, DM-BOW, or the generated governor macro. No global `-Wno-*` suppression was added.
- Corrected the gate's ERE path escaping so it matches literal `dm-bow.c` and `autoconf.h` filenames, and the governor warning pattern matches the actual diagnostic ordering (`warning:` precedes `CONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR`). Commit: `6c6de922`.
- Warning cleanup commits on main: `d3f5387f` (KGSL static/internal helpers and unused locals), `0fbdf6b0` and `53cf0213` (Novatek shared declarations), `8b31ca2f` and `64ac0db3` (FocalTech core/gesture/firmware declarations), and `fb6d7f23` (DM-BOW internal linkage). CI must confirm these changes actually eliminate the targeted diagnostics.
- The previous run #51662422751 was cancelled when the warning-gate regex was corrected before its compile result could be accepted. Fresh full build run #51662567803 is now running from commit `6c6de922`; at this update it is in checkout/setup, before configuration or compilation. BakaSU preflight and kernel build results for this run are not yet available.
- The external KGSL compatibility probe is manual-only now because the production build includes the KGSL module and performs its own MODPOST/dependency checks. The separate touch probes remain compile-only and are not device-runtime evidence.
- Do not mark warnings clean until run #51662567803 reaches the compile step and the warning gate passes. Do not mark the kernel bootable until a real POCO F1 test proves logo → bootanimation → interactive homescreen.


## Re-audit after full compile attempt — 2026-12-25

- Full build run #51662567803 (commit `6c6de922`) **FAILED** during KGSL compilation; it did not reach final link, module MODPOST/dependency validation, AnyKernel packaging, or ZIP generation. Do not use its uploaded partial artifact for flashing.
- Exact compiler blocker: `drivers/gpu/msm/kgsl_iommu.c:2681` uses `goto err;` but the compatibility script had removed the corresponding label. The same source also emitted an unused `err` label warning in a different function at line 2962. The cleanup had matched repeated label text across functions and was unsafe; this is now replaced by per-function label analysis that retains labels referenced by `goto` and removes only unused labels.
- The same compile exposed `kgsl_regulator_disable_wait` as a global function without a prior prototype. The old cleanup removed its static declaration but left the function externally linked. The preparation step now gives this translation-unit-private helper internal linkage instead of deleting a declaration and leaving a warning.
- Fix commit: `32086a3bf5cd7a8595ab2831f564fccb08a6108f` (KGSL IOMMU label cleanup + regulator helper linkage). A fresh full CI compile is required to validate this fix; no passing result is claimed yet.
- The partial artifact from run #51662567803 contains only the small subset of files that existed before the compile stopped; AnyKernel step was skipped. It is not a kernel release.
- Remaining gates unchanged: full compile with warning gate, successful `vmlinux` link, KGSL `.ko` + MODPOST + dependency check, both panel-specific AnyKernel ZIPs, boot-image/DTB checks, then real-device verification through POCO logo → bootanimation → interactive homescreen. Root, GPU/GMU/SMMU, touch/DT2W, peripherals, thermal, charging and stutter runtime are not verified by source presence alone. README untouched.


## Scope coverage audit — 2026-12-25

- Static review found the current device config is still explicitly marked preliminary: `synthink_beryllium.fragment` says it is not a complete Android device config, and `synthink_beryllium_services.fragment` says it is not a bootable configuration. The workflow currently starts from generic ARM64 `defconfig`, then overlays these fragments; it is not yet a ROM-matched beryllium defconfig.
- The boot-config checker currently enforces storage/DM, SELinux, UFS, encryption, thermal, USB, charger and touch symbols, but treats Wi-Fi, Bluetooth, IPA, audio and media/camera as informational ROM-dependent items. The generic base defconfig has several of these as modules (including CFG80211, MAC80211, BT, QCOM_IPA and MEDIA_SUPPORT); the recovery ZIP currently installs only `msm_kgsl.ko`, while the other module outputs are archived separately. This means module availability and ROM compatibility for those services are not yet proven or packaged in the flash ZIP.
- Touch gate validates source presence, config strings, DT declarations, and firmware conversion; it does not prove the controller's runtime I2C binding, IRQ/reset polarity, selected firmware, gesture/DT2W, suspend/resume, or actual touch input. Do not equate this static gate with working touch.
- AnyKernel packaging modifies `/vendor/lib/modules` and writes `/vendor/etc/init/init.synthink-kgsl.rc`; this installer path has not been tested on recovery or device. It preserves the existing boot ramdisk through AnyKernel3 and avoids vbmeta/vendor_boot/dtbo writes, but vendor remount, init import, SELinux labeling and KGSL module load still require runtime verification.
- Consequently the current tree is not yet complete against the full request. Outstanding audits include ROM-matched config/module inventory; Wi-Fi/Bluetooth/modem/IPA; audio; camera/media; CPU frequency/idle/governors; memory/zram/swap; thermal mitigation; USB/OTG/charging; display DPU/DSI/panel; KGSL/GMU/SMMU and Android userspace ABI; root runtime; stutter/performance; and end-to-end boot to interactive homescreen. No device-level claims are made.
- The first rerun after the IOMMU fix exposed a separate guard bug: the helper-linkage patch searched for a literal backslash-n instead of a newline and intentionally aborted before build. Corrected in commit `5e18a77a16f7746e9ed93245ef9ea286d2fb7f3e`; new CI run #51671359085 is queued. This was a preparation-script guard failure, not a compiler result.


## Cross-check against the beryllium reference defconfig — 2026-12-25

- Compared the current Linux 6.12 generic ARM64 `defconfig` + fragments with the device-specific `beryllium_defconfig` in the original Chimera source (reference only; it is a Linux 4.9 downstream config and cannot be copied wholesale into 6.12).
- Confirmed gaps in the current 6.12 config path: generic `defconfig` has no explicit `CONFIG_ZRAM`, `CONFIG_SWAP`, or `CONFIG_CPU_IDLE` setting; the old beryllium reference enabled swap, zram, CPU idle and schedutil. The 6.12 default config also leaves several relevant service stacks as modules (CFG80211/MAC80211, BT, QCOM_IPA, MEDIA_SUPPORT, QCOM CAMSS/VENUS, SND_SOC_QCOM/SDM845/WCD934X, USB_CONFIGFS, and UFS QCOM before fragment overrides). The current AnyKernel ZIP packages only KGSL, so any other required module must either be made built-in after dependency validation or deliberately packaged/loaded with a ROM-compatible policy.
- The reference beryllium config includes device-specific Wi-Fi/BT, WCN3990 Bluetooth FM, UFS inline crypto, thermal, USB gadget, and audio/camera settings. Those symbols differ significantly from upstream 6.12; each needs a symbol/driver mapping and dependency check rather than blind copying.
- Next source/config work after the KGSL compile gate: build a 6.12-specific device config coverage matrix, add explicit zram/swap and CPU-idle config if Kconfig supports them, resolve which service drivers must be built-in vs ROM-provided modules, and extend fail-closed checks to verify the resolved `.config` and package contents. No claim that camera, audio, network, zram/swap or all peripheral support is complete.


## Display-to-bootanimation audit and KGSL build blocker — 2026-12-25

- Latest full CI #51671359085 **failed** during kernel compile; it did not finish Image/Image.gz validation and skipped the AnyKernel ZIP step. Its 228 KB uploaded artifact is partial diagnostics only, not a flashable kernel.
- Exact KGSL blocker: `governor_msm_adreno_tz.c` could not find internal Linux header `governor.h`. Kbuild used `-I$(KERNEL_SRC)/drivers/devfreq`, but `KERNEL_SRC` is unset in this in-tree build. The prep script now changes this to `-I$(srctree)/drivers/devfreq`. The same run showed three unused IOMMU labels; replaced the generic cleanup parser with exact function-scoped edits that preserve `of_node_put()` and every live goto target while removing only the compiler-reported unused labels.
- Display chain audit: the beryllium `mdss` parent, DSI host `mdss_dsi0`, and 10nm DSI PHY are enabled; both panel compatibles map to actual built-in panel drivers. However the SDM845 DPU child `mdss_mdp` had no explicit status override. Added `&mdss_mdp { status = "okay"; }` so the DPU path is explicitly enabled and checked.
- Added explicit `CONFIG_DRM_FBDEV_EMULATION=y` to expose the DRM fbdev compatibility node, and extended config/artifact gates to require DRM MSM, DPU, DSI, 10nm PHY, both panel drivers, backlight class and PMI8998 WLED. The artifact validator now checks the DPU child in addition to MDSS and DSI.
- Static panel mapping: Tianma `tianma,fhd-video` -> `panel-novatek-nt36672a.c`; EBBG `ebbg,ft8719` -> `panel-ebbg-ft8719.c`. Both nodes declare vddio/vddpos/vddneg, reset GPIO, backlight and four DSI lanes. These facts do not establish successful panel initialization or working display.
- Important remaining risk: generic upstream DRM fbdev emulation is not proven compatible with the target ROM's proprietary Qualcomm HWC/SurfaceFlinger stack. It does not guarantee legacy Qualcomm MSM framebuffer/overlay ioctl compatibility. The reserved bootloader splash carveout is present but is not linked through a `memory-region` phandle to the MDSS device; splash handoff remains unverified.
- Bootanimation is rendered by Android userspace (SurfaceFlinger/HWC), not by the kernel itself. Kernel requirements are a functioning panel/DSI/DPU scanout and a userspace-compatible display interface. Only a real ROM boot can prove POCO logo → bootanimation → homescreen. No device-level proof is available from CI.
- Still to verify: exact Tianma/EBBG panel init and power sequences against vendor panel data; runtime framebuffer/DRM nodes, HWC ABI, splash handoff, brightness, modeset/refresh, suspend/resume, and bootanimation on both panel variants. Do not flash current artifacts.


## EBBG panel initialization port — 2026-12-25

- Compared the Linux 6.12 EBBG panel driver against the exact beryllium vendor panel DTSI from Chimera commit `ac5535a4959e7dd0047d8e9568e028db0fd3b07b`. The existing DRM driver had omitted the entire 439-byte vendor on-command sequence and 18-byte off-command sequence, sending only generic DCS sleep/display commands. That was a real display initialization gap.
- Ported the complete original EBBG FT8719 GCDB command payloads into `panel-ebbg-ft8719.c`, with a bounds-checked packet parser preserving packet types (DCS short write, DCS write-with-parameter, DCS long write, generic long write) and each vendor delay. Added the vendor HSE video flag and rollback of panel regulator enable if initialization fails. Commit: `92e487fa6c325a203c5de11ab7f43e0ee8bb696c`.
- Updated the shared LAB/IBB voltage constraints to the 5.5 V values specified by the original Tianma and EBBG panel supply entries. Added a fail-closed artifact check for the EBBG vendor init sequence and Tianma panel command tables.
- This is source-level porting, not yet a compile or panel hardware validation. The latest full CI run still needs to complete against these changes. HWC/SurfaceFlinger compatibility and bootanimation remain device-test gates.


## Continuous-splash framebuffer allocator binding — 2026-12-25

- Followed the upstream MSM DRM implementation: `msm_init_vram()` reads `memory-region` from its MDSS device node and allocates the VRAM pool through `dma_alloc_attrs()`. The beryllium DT previously reserved the bootloader splash framebuffer at `0x9d400000/0x2400000` but did not mark it as a DMA pool or bind it to MDSS. That left the DPU/fbdev VRAM handoff path incomplete.
- Corrected the reserved region to `compatible = "shared-dma-pool"; no-map;` and attached it to `&mdss` with `memory-region = <&cont_splash_mem>`. Linux 6.12 `of_reserved_mem` supports this shared DMA pool with `no-map`; the MDSS platform device receives the coherent allocation pool through `of_dma_configure`. The artifact validator now fails if either the pool compatibility or MDSS phandle is missing.
- This fixes the static memory-pool wiring expected by upstream MSM DRM's VRAM allocator; it still does not prove that the actual bootloader splash pixels are preserved through DPU probe or that Android HWC takes over successfully. Both require boot testing.


## KGSL label cleanup guard correction — 2026-12-25

- Full build #51679873627 stopped before compilation in the KGSL preparation step. The exact multi-line string replacement for the unused IOMMU labels did not match the submodule checkout, so the fail-closed guard aborted; no kernel compile or AnyKernel package occurred. The partial 118 KB artifact is diagnostics only.
- Replaced that brittle whole-block match with function-scoped regex removal of only the two compiler-reported unused labels in `kgsl_iommu_setup_context_common()` and the one unused `err` label in `kgsl_iommu_setup_context_standard()`. Cleanup calls, live `goto err_node_put`, and return paths remain intact.
- The continuous-splash DMA pool now also has explicit config requirements `CONFIG_OF_RESERVED_MEM=y` and `CONFIG_DMA_COHERENT_POOL=y` in the services fragment and both fail-closed config gates, so MDSS can actually receive the shared reserved pool through `of_dma_configure`.


## Full requested-scope cross-check — 2026-12-25 (continuation)

- Verified panel command payloads against the exact Chimera beryllium DTSI: Tianma's 286 DCS parameter writes in the 6.12 driver match all 286 vendor records in exact order; the two vendor no-parameter commands are issued by the driver as DCS sleep-out/display-on. EBBG's 439-byte on-command and 18-byte off-command arrays match the original vendor DTSI byte-for-byte. The EBBG packet parser handles DCS short, DCS parameter, DCS long and generic long writes with original delays.
- Verified the 6.12 device tree has an SDM845 audio card node, WCD9340 codec node, WCN3990 Bluetooth node and WCN3990 Wi-Fi node with their regulator supplies. The DTS side exists, but resolved generic defconfig still has important audio, Bluetooth, Wi-Fi/ath10k and IPA components as modules; the AnyKernel installer currently installs only KGSL. These stacks are not yet proven to load from the target ROM and are not yet packaged as a complete module set.
- ZRAM/SWAP and CPU idle are not explicitly enabled in the current beryllium fragment; the original 4.9 reference config enabled them. CPU frequency currently has CPUFREQ and ondemand/userspace but lacks explicit schedutil. These are outstanding memory/performance config tasks; do not claim memory/stutter goals are complete.
- Camera remains a major gap: the SDM845 SoC DTS contains a CAMSS controller, but the beryllium common DTS does not enable it or define the camera sensor/actuator/EEPROM graph. The original Chimera camera DTSI uses downstream Qualcomm camera bindings; those are not directly compatible with upstream V4L2 CAMSS. No working camera claim is made.
- Found a stale validator contradiction to correct after the current build run: `scripts/validate-beryllium-artifacts.py` currently rejects any `CONFIG_QCOM_KGSL=` line even though the intended design and workflow explicitly require `CONFIG_QCOM_KGSL=m`. The correct gate must require exactly `m`, not reject the module. This may cause a late validation failure even if compile succeeds.
- Current full build run #51680142975 has passed the KGSL preparation step, BakaSU source verification and touchscreen integration gate; `Resolve configuration and build` is running. No final compile/package result yet.


## Firmware and userspace display ABI inventory — 2026-12-25

- Repository API check: SynThink-6.12 currently has no GitHub releases. Its tracked `firmware/` directory contains only three Novatek NT36672 E10 Intel HEX touchscreen images (generic, hw01, hw02); no ath10k/WCN3990 Wi-Fi firmware, camera sensor firmware, or other vendor peripheral blobs are tracked there. This is an inventory fact, not a reason to stop the work; ROM/vendor firmware loading must be checked against the actual target image and device.
- Upstream MSM DRM path confirmed: `msm_drv.c` calls `msm_fbdev_setup()`; `msm_fbdev.c` allocates a framebuffer from the MSM VRAM carveout. The new MDSS shared-DMA pool binding is therefore necessary for the fbdev framebuffer allocator. It creates a standard fbdev compatibility interface, not a guarantee of Qualcomm downstream `MSMFB` overlay ioctl compatibility.
- Bootanimation dependency chain: Android bootanimation is rendered by SurfaceFlinger through the ROM's Composer/HWC service. The kernel now has explicit MDSS/DPU/DSI/panel/fbdev/splash-pool wiring, but the exact vendor HWC ABI and real modeset/scanout are not yet validated. Do not claim bootanimation or homescreen readiness from DTB success.


## Failure analysis and corrective patch — 2026-12-25

- Inspected full Actions job log for run #51680142975 (job 159753325933). The build failed in `drivers/gpu/msm/adreno_a6xx_rgmu.c`, not in the panel/display code:
  - `a6xx_rgmu_enable_clks()` dereferenced `rgmu->rgmu_clk`, `rgmu->gpu_clk`, `rgmu->num_clks`, `rgmu->clks`, and `rgmu->pdev`, but the compatibility preparation script had removed the required `struct a6xx_rgmu_device *rgmu` local.
  - Clang reported 13 `use of undeclared identifier 'rgmu'` errors. The same script's comment said it was removing dead locals from `a6xx_rgmu_clock_set()`, but its first broad text replacement matched the earlier `a6xx_rgmu_enable_clks()` function instead. This was the root cause of the current failure.
- Corrected `tools/compat/prepare-kgsl-upstream.py` in commit `ab2bcde99c63158a5a08e96b6a3e237c6ff7ee43`:
  - Cleanup is now scoped to the exact `a6xx_rgmu_clock_set()` function.
  - The required RGMU local in `a6xx_rgmu_enable_clks()` is preserved and explicitly asserted by the preparation script.
  - The patch refuses to proceed if the expected function-local source pattern changes.
- Corrected a second latent CI failure in `scripts/validate-beryllium-artifacts.py` in commit `34d65ab267998ccb438d780dc074203a159f0135`:
  - Removed the contradictory check that rejected every `CONFIG_QCOM_KGSL=` setting.
  - Validator now requires `CONFIG_QCOM_KGSL=m`, rejects `=y`, and checks KGSL/DRM DPU/DSI/fbdev config together.
- Display source audit (static only):
  - Both panel-specific DTS files set `&display_panel` to `status = "okay"`; the common DTS keeps the template panel disabled until the selected Tianma or EBBG overlay enables it.
  - The common DTS enables MDSS, MDP/DPU, DSI controller and 10nm PHY; it binds the bootloader splash reserved-memory pool to MDSS via `memory-region = <&cont_splash_mem>`.
  - Artifact validator checks compiled DTBs for MDSS/DPU/DSI, enabled panel, four DSI lanes, panel power/backlight/reset/endpoint, splash pool and fixed reserved-memory ranges.
  - Both vendor panel command tables were previously compared byte-for-byte against the pinned Chimera vendor DTSI (Tianma on/off and EBBG on/off sequences); that is static table equivalence, not proof of panel power-up on the phone.
  - DRM MSM fbdev emulation is enabled and its source allocates a DRM framebuffer; this does **not** establish Qualcomm downstream `MSMFB` overlay ioctl compatibility with the target ROM's Composer/HWC. The actual Android bootanimation path remains unproven until the target ROM HWC/Composer successfully opens the display, performs modeset/scanout and presents SurfaceFlinger buffers.
- The failed run did not reach packaging; its uploaded artifact contains only partial build/config outputs and must not be flashed.
- Next required gate: a new full main-branch CI run must pass KGSL compile, link/modpost, module dependency checks, artifact validation and both AnyKernel packaging steps. Then separately verify target-ROM HWC compatibility and physical boot through bootanimation to homescreen. No hardware boot success is claimed.
- README remains untouched.


## CI run #51683814863 — second failure and next correction (2026-12-25)

- Inspected job `159765436325` logs. The RGMU undefined-identifier failure is gone; KGSL and the rest of the kernel compile/link path ran through module build.
- The run then failed at the deliberate warning gate, not at C compilation or MODPOST. Six missing-prototype warnings were emitted:
  - `governor_msm_adreno_tz.c`: `suspend_time_ms`, `compute_work_load`, `msm_adreno_tz_init`, `msm_adreno_tz_exit`.
  - `governor_gpubw_mon.c`: `devfreq_gpubw_init`, `devfreq_gpubw_exit`.
- Added explicit API declarations in the compatibility preparation script (commit `6cdf30f1bf7963e4ae0d1e877e9c09440735cf06`) and corrected the insertion helper to use actual newline characters and be idempotent (commit `266a73e121ef8a0b3f4e08baa60f6442ca19503c`).
- Latest CI run triggered by commit `266a73e`: #51690527983. It is pending/queued at the time of this note. Link: https://github.com/synarwars/SynThink-6.12/actions/runs/51690527983
- Do not mark the six warning fixes as validated until the new KGSL build step passes and the warning gate is clear.
- The prior run skipped AnyKernel ZIP creation, so no new flash package exists from #51683814863.

## CI run #51690527983 — KGSL governor declaration type conflict (2026-12-25)

- Inspected full build job 159787634594 logs. The failure is a real compiler error in drivers/gpu/msm/governor_msm_adreno_tz.c, not a warning-gate failure:
  - compute_work_load has conflicting types.
  - The call site sees struct devfreq_msm_adreno_tz_data * as an incompatible pointer type because the inserted prototype appeared before msm_adreno_devfreq.h declared the shared struct tag. In C, that made the parameter-list tag a distinct prototype-scope type.
- Corrected tools/compat/prepare-kgsl-upstream.py in commit 1dbd2c71127c86c1398ab0f82cec5da135615590: place the governor API declarations immediately after #include "msm_adreno_devfreq.h", where the shared struct definition is already visible. This preserves the actual upstream function signature rather than weakening type checking or suppressing the diagnostic.
- This correction is committed to main; it is not build-validated yet. The next full CI run must confirm the governor compiles, all KGSL objects link, MODPOST/module dependency validation passes, warning gate is clear, and both AnyKernel packages are generated.
- Run #51690527983 failed before packaging; its partial artifact is not a flashable kernel.
- Display/boot path remains a separate release blocker: the static MDSS/DPU/DSI/panel/splash checks and vendor command-table comparisons do not prove the ROM Composer/HWC can use this DRM interface. Required proof is actual target-ROM display bring-up through SurfaceFlinger bootanimation and interactive homescreen. No boot success is claimed.
- README remains untouched.

## Display source-to-driver binding recheck (2026-12-25)

- Rechecked the actual upstream driver match tables, not only the DTB validator:
  - The inherited SDM845 DPU node is compatible with qcom,sdm845-dpu; drivers/gpu/drm/msm/disp/dpu1/dpu_kms.c contains that exact match and selects dpu_sdm845_cfg.
  - The DSI controller node is compatible with qcom,mdss-dsi-ctrl; drivers/gpu/drm/msm/dsi/dsi.c matches it and obtains the 10nm PHY through the DT phys phandle.
  - Both in-tree panel drivers expose their corresponding compatibles: tianma,fhd-video and ebbg,ft8719. The previously audited vendor command tables remain static source-equivalence evidence only.
  - The common DT enables MDSS, MDP/DPU, DSI and PHY and attaches the splash carveout to MDSS. This is a valid static driver-binding chain; it is not proof that regulators, clocks, reset, DSI link, panel scanout or Android compositor work on the phone.
- Android bootanimation/home-screen gate is still open. DRM fbdev emulation does not implement or prove the target ArrowOS vendor Composer/HWC ABI. Need confirm whether the exact ROM HWC supports upstream DRM/KMS or requires Qualcomm downstream MSMFB interfaces, then obtain runtime SurfaceFlinger/Composer logs and physical display evidence.
- Current build config review also confirms synthink_beryllium.fragment is explicitly preliminary and synthink_beryllium_services.fragment is explicitly experimental. The latter only adds mailbox/reserved-memory/AOSS/OCMEM/LLCC/command DB and DRM DPU/DSI symbols; it is not a full device config.
- Do not mark Wi-Fi, Bluetooth, audio, camera, modem/IPA, Venus, charging, thermal, suspend/resume, touch or BakaSU root runtime complete based solely on node presence, config selection, source preflight or object compilation. Recovery packaging currently installs KGSL only; any additional required modules need a ROM-aware module/firmware loading plan.
- No physical bootanimation or homescreen test has been run/recorded. No release-ready or all-features-complete claim is justified yet.

## CI run #167 / #51698205540 — build compiled, display artifact gate failed (2026-12-25)

- Recovered and inspected the completed job log for job 159812980783. The KGSL governor prototype correction worked: the full kernel and module compilation completed, module installation/depmod completed, and the inventory gate found 1,269 .ko paths. The previous compiler error is resolved in this run.
- The run failed later in scripts/validate-beryllium-artifacts.py, before AnyKernel packaging. Exact failure: display-subsystem@ae00000 missing memory-region = <&cont_splash_mem>. The artifact is therefore NOT a flashable release ZIP; only an explicitly not-for-flashing diagnostic artifact was uploaded.
- Root cause found by tracing drivers/gpu/drm/msm/msm_drv.c:msm_init_vram(): it calls of_parse_phandle(dev->dev->of_node, "memory-region", 0). The DRM master device passed by dpu_kms.c is the DPU platform device (compatible qcom,sdm845-dpu), not the MDSS parent. The prior DT change attached the carveout to &mdss, so the DPU allocator could not see it.
- Corrected the DTS in commit fdd910058c95d35ce2782ab54a99085ba760bf24: removed memory-region from &mdss and attached it to &mdss_mdp (display-controller@ae01000), retaining explicit status okay. This is the node that maps to the device whose of_node is read by msm_init_vram().
- Corrected the validator in commit 3838b4d95b9ab61073853e4c8c930c82b91de30 to require the splash phandle on display-controller@ae01000 rather than the MDSS parent. The check is not disabled; it now validates the correct consumer node.
- CI #167 had compiled Image.gz-dtb for both panel variants and all ten board/MSM DTB identities; SHA256 values from the run: Tianma 127d36cae905b9168a6a5182e76532618e3ff9dafaa8fc08459462741f2a5e9d; EBBG 451855da1abf3076af47375c6be29e7d024c73521bea8bd577ae76ed60626f46. These are compile/structure artifacts, not proof of panel output.
- Need next CI to verify the corrected DPU memory-region gate, finish AnyKernel ZIP packaging, inspect module package contents/dependencies, and keep the no-flash status until runtime validation.
- Android display remains unproven beyond source binding: SurfaceFlinger/Composer HWC compatibility and actual bootanimation/home-screen scanout still require target-ROM runtime proof. No boot success claim.
- README untouched.

## Explicit feature-coverage audit (2026-12-25; source/config review, not device validation)

Status below is based on current main-branch beryllium config fragments and recovery packaging script. A missing config line means the feature is not explicitly selected by these fragments; final merged .config and ROM-specific dependencies still need verification.

| Requested area | Current evidence | Status / blocker |
|---|---|---|
| Boot image / ramdisk safety | AnyKernel3 uses installed boot as base, sets PATCH_VBMETA_FLAG=0, does not write vendor_boot or dtbo | Static installer design only; do not flash until full ZIP and device test pass |
| Display / bootanimation | DRM MSM, DPU, DSI, 10nm PHY, Tianma/EBBG panel drivers selected; splash carveout now moved to DPU node; DPU compatible maps to sdm845 config | Build/DTB checks pending after carveout correction; ArrowOS Composer/HWC + Gralloc ABI and actual scanout not proven. Bootanimation/home screen remains open |
| GPU | KGSL pinned, CONFIG_QCOM_KGSL=m, QFPROM/SMMU/CoreSight/devfreq selected; installer copies KGSL only | Compile/module packaging can be validated; /dev/kgsl-3d0, init timing, SELinux and vendor HWC/EGL operation need device proof |
| Root | BakaSU v1.0.0 pinned; KSU manual hook config selected; source preflight passes | Runtime root not tested |
| Touch FTS / NT36xxx | Both vendor source trees and firmware staged; built-in options selected; separate source compatibility workflows | CI compile is not I2C probe/IRQ/reset/firmware/gesture/suspend-resume validation; don't alter working DT2W without runtime evidence |
| CPU / scheduler / stutter | No device performance benchmark or frame-time trace recorded | Not proven fixed; do not claim smoothness |
| RAM / swap / ZRAM | beryllium config fragment has no explicit CONFIG_SWAP or CONFIG_ZRAM selection | Not implemented/verified in device-specific config; check Kconfig dependencies before enabling |
| Audio | No explicit SDM845/WCD934x ASoC selection in beryllium fragment | Not implemented/verified |
| Wi-Fi / Bluetooth / modem / IPA | No explicit beryllium WLAN/BT/IPA service selection in device fragment; firmware inventory is not complete for these stacks | Not implemented/verified; vendor firmware and module-load integration required |
| Camera | No camera sensor/actuator/EEPROM/CCI graph or explicit CAMSS configuration in beryllium fragments; ROM relies on proprietary Qualcomm camera stack | Not implemented/verified; upstream CAMSS alone is not equivalent to the downstream proprietary camera ABI |
| USB / OTG | DWC3 QCOM, gadget, QMP USB, QUSB2 PHY and configfs selected | Config/build check pending; host/OTG, gadget, ADB and charging runtime not tested |
| Charging / battery | SMB2 charger driver selected | Config/build check only; PMI8998 IRQ/thermal/charge current/USB detection runtime not tested |
| Thermal | TSENS and QCOM LMH selected | Partial enablement only; all thermal zones/trips/cooling maps/CPU-GPU mitigation need runtime audit |
| Storage / encryption | UFS host/QCOM, ICE/inline crypto and Android dm targets selected | Config/build only; mount/decryption/OTA/recovery not tested |

Packaging limitation discovered: scripts/package-beryllium-anykernel.sh currently stages only msm_kgsl.ko into the AnyKernel ZIP, although the build compiles and installs a much larger module inventory. The separate module tarball is not automatically proof that the ROM loads those modules. Before claiming full device functionality, enumerate every required .ko dependency, firmware, load order, init/ueventd/SELinux rule, and either build required components in or package/install them safely.

Do not mark the request fully implemented until the final .config audit, complete module+firmware packaging audit, clean CI gates, target-ROM HWC ABI verification, and physical boot test (POCO logo -> bootanimation -> unlocked interactive homescreen) are all complete. Performance, camera, radio, audio, and touch require feature-specific runtime checks too.
