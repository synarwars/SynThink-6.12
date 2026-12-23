# NVT NT36xxx port audit — beryllium / Linux 6.12

Date: 2026-12-23
Target: POCO F1 (beryllium), SynThink-6.12
Scope: source/API and bus/DT audit only. This is not a production driver port.

## Source baseline

- Downstream reference: `xMikkkaa/chimera_kernel_beryllium`, tree `ac5535a4959e7dd004d8e9568e028db0fd3b07b`.
- Main controller source: `drivers/input/touchscreen/nt36xxx/nt36xxx.c`, blob `bdfe11ec099937907690456618f1c7f74771f157`.
- Header: `nt36xxx.h`, blob `fffbbe76615c61cb55bd0e743d9d8ff30c0e96a4`.
- This is the Xiaomi/Novatek NT36672-era driver, not the upstream NT11205 driver currently named `novatek-nvt-ts.c` in this 6.12 tree. The latter must not be enabled as a substitute.
- Reference header identifies I2C hardware address 0x62, input name `NVTCapacitiveTouchScreen`, 1080x2246, 10 contacts, and wake gestures. Firmware update is enabled in the old source and references `novatek_nt36672_e10.fw`.

## Confirmed porting work required

1. Convert legacy proc interfaces (`struct file_operations`) to 6.12 `struct proc_ops`, or omit diagnostic proc interfaces from the first bring-up.
2. Update I2C driver callbacks to the current 6.12 client-only probe/remove contract; preserve proper error unwinding and device-managed allocation where appropriate.
3. Replace old `class_create(THIS_MODULE, ...)` usage with the current class API.
4. Remove early-suspend compatibility paths; implement standard device PM and a panel/display integration that actually exists in this tree. The legacy `drm_notifier` / fb blank callback is not assumed available or equivalent in 6.12.
5. Replace integer GPIO lookup/request patterns with descriptor-based GPIO APIs and validate active levels, IRQ trigger and pinctrl against the live beryllium FDT.
6. Audit regulator acquisition, enable/disable ordering, deferred-probe handling and cleanup for vddio/LAB/IBB rails.
7. Separate the essential input/IRQ path from firmware-update, MP-test, ESD, debugfs/proc and vendor sysfs features. Do not carry all legacy interfaces into the first boot port.
8. Validate the firmware format, licensing/provenance and exact panel/controller variant before enabling boot-time firmware update. No firmware blob is added by this audit.

## Bus and DT blocker

- 6.12 SoC DTS declares `i2c14: i2c@a98000` but it is currently `status = "disabled"`.
- The same QUP SE address is represented by mutually exclusive I2C/SPI/UART controller nodes in the SoC description. Enabling I2C14 without confirming the board pinmux and live FDT risks selecting the wrong serial-engine function.
- Existing downstream beryllium evidence places NVT on SE14 at 0xa98000, address 0x62, IRQ GPIO 31 and reset GPIO 32. Those values are reference evidence only; IRQ polarity, GPIO controller mapping, pinctrl, and regulator names still require comparison with the user's live FDT.
- Therefore this change deliberately does not enable I2C14, add a touchscreen child node, or enable the driver in the production defconfig. A wrong IRQ/power/reset description could leave touch dead or disturb early boot.

## Safe next implementation sequence

- Build a minimal driver core first: I2C transport, reset/power sequencing, IRQ, multitouch reporting, suspend/resume.
- Keep firmware update, diagnostic proc, MP test and vendor sysfs out until the minimal input path builds and is tested.
- Add a dedicated compile-only CI target using the exact 6.12 toolchain and config, then enable the board node only after live-FDT confirmation.
- Device acceptance: NVT input device appears, all 10 slots report correctly, suspend/resume and wake gesture work, and repeated cold boots reach Android bootanimation and interactive homescreen.

## Current result

Audit completed; production port remains pending. No source driver or DTS was changed in this audit. No claim is made that NVT works on 6.12 hardware.
