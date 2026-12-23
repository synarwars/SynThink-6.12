# SynThink 6.12 — inactive component audit

Date: 2026-12-23  
Branch: `main`  
Scope: beryllium boot-critical and SoC support paths. This is a source/config audit, not physical-device validation.

## Changes made

- `CONFIG_QCOM_LMH` was inherited as a module (`m`) from generic arm64 defconfig. The SDM845 Qualcomm Kconfig explicitly notes that LMh must be configured by the kernel on SDM845. The beryllium fragment now requests `CONFIG_QCOM_LMH=y` so CPU thermal/current mitigation is built into the boot kernel rather than depending on a loadable module.
- `scripts/validate-beryllium-artifacts.py` now fails if LMh is not resolved as built-in, if key thermal/TSENS/QFPROM/CPUFreq-HW and USB gadget symbols are not built-in, or if either SDM845 LMh DT node is absent from a compiled beryllium DTB.

## Source-level state

| Component | Current state | Reason / next gate |
|---|---|---|
| UFS core/platform/QCOM + QMP PHY | Requested built-in | Root-storage path; verify resolved config and device mount path. |
| GENI SE + GENI I2C | Requested built-in | Required I2C transport; SE14 remains deliberately disabled. |
| DRM MSM / DPU / DSI / 10nm PHY | Requested built-in | SDM845 display path; production GPU ownership remains a separate unresolved issue. |
| Tianma NT36672A display panel | Requested built-in | Active panel candidate; hardware panel identity must be confirmed on device. |
| EBBG FT8719 display panel | Requested built-in | Alternate DTB variant; do not use on Tianma panel hardware. |
| TSENS + QFPROM | Present in base config / generic defconfig | Verify resolved config and live thermal zones on device. |
| Qualcomm LMh | Changed from inherited module to requested built-in | New CI config/DTB assertions pending. Device thermal response still untested. |
| DWC3 Qualcomm glue + gadget/configfs/FunctionFS | Requested built-in | ADB and gadget path; host/dual-role behavior needs device test. |
| BakaSU v1.0.0 | Built-in Manual Hook source and previous CI build passed | Runtime Manager and root shell remain unverified. |
| Generic Novatek NVT touchscreen | Driver in tree is NT11205-specific and not the beryllium NT36672 controller | Do not enable as a substitute. Minimal NT36672 port remains pending. |
| SE14 I2C controller | Deliberately disabled | Shared I2C/SPI/UART pinmux and rails/IRQ/reset need live FDT/device confirmation. |
| KGSL production driver | Not enabled as production owner | External candidate compile/link probe passed, but DRM/MSM vs KGSL ownership and Android KGSL UAPI need resolution. |
| Wi-Fi node / peripheral firmware | Not validated as part of boot path | Requires ROM DT and firmware audit; do not enable blindly. |

## Boot acceptance gates

1. CI must pass the new resolved-config and compiled-DTB assertions after the LMh change.
2. Verify exact boot image header, cmdline, ROM ramdisk/fstab and selected Tianma DTB against a known-good ROM image before producing any flashable package.
3. Preserve the existing recovery route and known-good boot image.
4. On hardware, collect serial/pstore/logcat evidence and confirm each milestone separately: POCO logo, Android bootanimation, interactive homescreen, then repeated cold boots.
5. Verify thermal zones, LMh behavior, touch input, display, UFS mounts, USB/ADB, root Manager and reboot only after baseline boot is stable.

No experimental artifact is approved for flashing. A successful CI build does not prove bootanimation or homescreen.


## CI status update

- Config/service audit [51285170832](https://github.com/synarwars/SynThink-6.12/actions/runs/51285170832) passed after the LMh fragment change. This confirms the config merge and service-overlay audit only.
- Full build and compiled-DTB validation [51285191136](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136) is still at toolchain installation; the new `CONFIG_QCOM_LMH=y` resolved-config assertion and LMh DT-node checks have not yet been exercised.
- KGSL probe [51285191186](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191186) is preparing kernel headers; it does not activate KGSL in the production experiment.


## CI outcome — 2026-12-23

The stale "pending" CI notes above are superseded by the final run results:

- Full experimental beryllium build [51285191136](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136) passed at commit `7c558da5d4836bd56473571420e64940131dc8b9`. The final artifact validator ran as part of the successful build, including the resolved built-in thermal/TSENS/QFPROM/CPUFreq-HW and USB checks, both LMh DT-node assertions, and the previously established panel/boot-critical DTB and reserved-memory checks.
- Artifact [17643490500](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136/artifacts/17643490500) is an experimental build only and is not approved for flashing.
- KGSL compatibility probe [51285191186](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191186) passed full-kernel build, Module.symvers, external module MODPOST and module verification. It does not prove the module can probe on beryllium or work with Android graphics userspace.
- The BakaSU preflight job in the main build run was cancelled before checkout and is being retried separately. Do not mark that individual job complete until its rerun reports success.

The component inventory remains unchanged in these important areas:
- LMh is now requested built-in and its config/DTB assertions have passed CI; actual thermal mitigation still needs hardware validation.
- KGSL production remains disabled pending a single-owner DRM/KGSL architecture decision and userspace ABI validation.
- SE14 remains disabled; the NT36672 minimal driver is not yet ported. Existing NT11205 driver is not a substitute.
- Wi-Fi/peripheral firmware and remaining hardware paths are still not fully audited.

Physical boot acceptance is still open: POCO logo -> bootanimation -> interactive homescreen has not been demonstrated. Keep experimental artifacts off-device until boot image/ramdisk/DTB matching and a recovery route are established.


### BakaSU preflight retry result
The cancelled preflight job was rerun successfully (job `158433147849`) in run [51285191136](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136). Its report artifact is [17643478420](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136/artifacts/17643478420). This closes the CI preflight cancellation, not runtime root validation.


## Peripheral DTS vs config coverage — 2026-12-23

| Path | Beryllium common DTS source state | Kernel/runtime state |
|---|---|---|
| UFS host + PHY | Enabled | Explicit built-in config and compiled-DTB assertions passed; device mount still untested |
| MDSS/DSI + panel | Enabled by common DTS and panel overlay | Explicit built-in config and panel assertions passed; panel handoff untested |
| GPU/GMU | Enabled | DRM/MSM built-in; KGSL ownership unresolved; no runtime proof |
| USB controller/PHY | Enabled; peripheral mode | DWC3 gadget built-in config passed; ADB/USB runtime untested |
| Wi-Fi | Node enabled, regulator supplies described | Driver/firmware/module compatibility with target ROM not proven |
| Bluetooth | WCN3990 child under UART6 enabled with supplies | Driver/firmware and userspace service compatibility unproven |
| Audio | WCD9340 codec and sound-card nodes described | Full Q6/LPASS/WCD driver config and firmware matrix not yet audited |
| Charger/backlight | PMI8998 charger and WLED nodes enabled | Driver/config/runtime behavior not fully validated |
| ADSP/CDSP/modem/IPA/Venus | Firmware-bearing nodes enabled | Exact firmware availability, secure boot loading and userspace compatibility unproven |
| Camera | No complete beryllium sensor/module matrix verified in this pass | Open; no speculative enablement |

DTS `status = "okay"` only describes the device tree. It does not prove a matching driver is built, firmware is present, probe succeeds, or Android userspace can use the device. Preserve this distinction in all status reports.


## 2026-12-23 — expanded compiled-DTB handoff checks

The artifact validator now checks that both compiled beryllium DTBs retain board DTS declarations for WCN3990 Bluetooth, SDM845 sound-card, ADSP/CDSP, modem, IPA, Venus and Adreno 630 ZAP firmware handoff. This is not firmware-presence or runtime evidence. The full build run [51289080200](https://github.com/synarwars/SynThink-6.12/actions/runs/51289080200) is pending at checkout/build; the extension is not marked passed until CI completes.

Do not enable unrelated drivers or claim these peripheral paths functional solely from DTB declarations. ROM vendor firmware and userspace compatibility remain open. Camera sensor mapping, NT36672 port, SE14 live pinmux, GPU ownership and hardware boot remain unresolved.



## 2026-12-23 — refreshed implementation state

- BakaSU v1.0.0 is no longer merely a future plan: the pinned submodule is wired into the kernel tree, `CONFIG_KSU=y` and Manual Hook are selected in the beryllium fragment, all nine manual-hook markers passed preflight, and the full build compiled `drivers/kernelsu` successfully in run [51290492811](https://github.com/synarwars/SynThink-6.12/actions/runs/51290492811). Runtime Manager/root verification remains pending.
- A minimal NT36672-family driver is present and its first version compiled in the same run. A post-build source review corrected its I2C slave addressing to use the client address 0x62; this correction is awaiting a fresh CI build. SE14 remains disabled and no touch operation is claimed.
- The compiled-DTB checks and source declarations do not prove firmware presence, driver probe, vendor service compatibility or peripheral operation.
- Still open: exact boot image/ramdisk/cmdline/DTB handoff; live SE14 mux/IRQ/reset/rails and NT36672 trim/firmware verification; DRM/MSM vs KGSL ownership; camera sensor/module matrix; Wi-Fi/Bluetooth/audio/modem/IPA/Venus firmware + userspace matrix; USB host/OTG; charging; runtime thermal/stutter and cold-boot tests.
- Hardware release gate remains POCO logo -> Android bootanimation -> interactive homescreen, then repeated cold boots. No current artifact is approved for flashing.


## 2026-12-23 — Novatek touchscreen implementation consolidated

The initial standalone NT36xxx driver experiment has been removed after review showed that the in-tree `novatek-nvt-ts.c` already provides the correct contact packet decoder, parameter parser, reset GPIO, IRQ trigger and suspend/resume framework. The shared driver now uses per-chip data for NT11205 (ID 0x05 / wake 0x05) and NT36672A (ID 0x08 / wake 0x01), with OF matching for both variants. The beryllium build selects `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y`; the duplicate driver/Kconfig object was removed.

This is a source integration improvement, not proof of touch operation. SE14/I2C14 remains disabled pending live FDT/electrical verification. The upstream generic regulator names are not assumed to match beryllium rails. A fresh full build and subsequent device tests remain required.


## 2026-12-23 — current main CI result (run 60)

- Full build [51295839127](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127) passed both jobs at commit `2b805789ce7f69506fe290cdad326a917edcbbce`.
- The shared Novatek driver selection (`CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y`) and per-chip NT36672A match data are compile-verified. The old duplicate standalone driver was removed. SE14 remains disabled; no physical touch functionality is claimed.
- BakaSU v1.0.0 source preflight passed all nine hook markers and automatic input-hook config; its kernel objects compiled. Runtime root/Manager behavior remains unverified.
- Compiled-DTB and resolved-config validator passed. Both panel DTBs, fixed reserved-memory declarations, peripheral firmware handoff markers, boot-critical built-in config and Image.gz byte-for-byte decompression were validated.

### Remaining inactive/unverified components
- GPU: DRM/MSM and KGSL have competing match ownership; production KGSL remains disabled until a single-owner design and ROM KGSL UAPI compatibility are proven.
- Touch: SE14 pinmux, interrupt trigger, reset polarity, rail contract and NT36672A firmware/chip ID require live device evidence before DT activation.
- Wi-Fi/Bluetooth/audio/modem/IPA/Venus: DT handoff declarations are present, but vendor firmware files, module ABI, remoteproc/probe and Android service compatibility are not verified.
- Camera: sensor/module/EEPROM/actuator and firmware mapping remains unknown; no speculative camera enablement.
- USB: current DTS is peripheral mode for ADB diagnostics; host/OTG and role switching need separate verification.
- Charger/backlight and thermal: source/config checks do not prove charging, backlight handoff or live thermal mitigation.
- Smoothness: no measured frame pacing, scroll latency, CPU/GPU frequency or sustained thermal data; do not apply OC/tuning before baseline boot.

No physical boot evidence exists. The release gate remains POCO logo -> bootanimation -> interactive homescreen. Artifact from run 60 is NOT FOR FLASHING. README untouched.
