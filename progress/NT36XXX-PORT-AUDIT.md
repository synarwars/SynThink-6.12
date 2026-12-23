# NT36xxx / beryllium touchscreen port audit

Date: 2026-12-23
Target: SynThink Linux 6.12, POCO F1 (beryllium)

## Source identity
- Reference source: `xMikkkaa/chimera_kernel_beryllium`, `drivers/input/touchscreen/nt36xxx/`.
- Core driver blob: `bdfe11ec099937907690456618f1c7f74771f157`.
- Header blob: `fffbbe76615c61cb55bd0e743d9d8ff30c0e96a4`.
- The downstream directory is not just one file: it builds `nt36xxx.o`, `nt36xxx_fw_update.o`, `nt36xxx_ext_proc.o` and `nt36xxx_mp_ctrlram.o`. The core driver alone is about 59 KB; firmware update, extended proc and MP diagnostic files add about 26 KB, 25 KB and 55 KB respectively.

## Findings
- SynThink's existing `novatek-nvt-ts.c` explicitly supports NT11205; it is not a drop-in driver for the beryllium NT36672-family device.
- Downstream core driver is an older vendor implementation. It uses legacy integer GPIO APIs (`of_get_named_gpio_flags`, `gpio_request_one`, `gpio_to_irq`), raw regulator get/enable/put flows, legacy DRM notifier / fb notifier paths, and old input multitouch reporting. These interfaces need careful 6.12 adaptation and cleanup handling; copying the directory unchanged is not safe.
- Downstream driver parses vendor properties `novatek,irq-gpio`, `novatek,reset-gpio`, and `novatek,reset-tddi`; it also acquires rails named `vddio`, `lab`, and `ibb`. The device tree must supply the exact expected semantics before probe is enabled.
- Known beryllium hardware notes: I2C address 0x62, SE14 controller at 0xa98000, IRQ GPIO 31, reset GPIO 32, 1080x2246, 10 touch slots. Firmware names recorded from downstream are `novatek_nt36672_e10_hw01.fw` and `novatek_nt36672_e10_hw02.fw`.
- SE14 remains disabled in the current DT. The controller's I2C pinmux, active pin states, power rails, IRQ trigger/polarity and reset polarity must be matched to the live ROM FDT before enabling it. The fact that a source DTS has a disabled node is not proof that the pins are configured for I2C at runtime.

## Port plan
1. Keep existing NT11205 driver unchanged; do not bind it to NT36672.
2. Port only the minimum required NT36xxx path first: I2C read/write, power sequencing, reset, IRQ, multitouch reporting, probe/remove and suspend/resume.
3. Use modern managed GPIO/regulator APIs where semantics permit; preserve downstream timing and reset polarity only after confirming them from live FDT/device evidence.
4. Leave firmware flashing, proc/debug interfaces, ESD worker and MP factory diagnostics out of the first boot-critical port. Add them later as separately reviewed features if needed.
5. Add a compile-only Kconfig/CI target first. Keep DT node disabled until live pinctrl/regulator/IRQ evidence is available.
6. Only enable the node after the driver compiles, probe succeeds, touch events are stable, suspend/resume and wake gestures are verified, and cold boot still reaches homescreen.

## Current decision
- No NT36xxx source was copied or enabled in this audit.
- No SE14 DTS enablement or GPIO polarity changes were made.
- Touchscreen port is still pending; this audit reduces risk by identifying why the existing NT11205 driver and unmodified vendor directory are not interchangeable.
- This document does not claim touchscreen runtime or boot readiness.


## 2026-12-23 — minimal Linux 6.12 driver added

The first isolated driver implementation is now in `drivers/input/touchscreen/novatek-nt36xxx.c`. It ports only the core beryllium input path: firmware-info read/checksum, firmware resolution with 1080x2246 fallback, threaded I2C IRQ handling and ten-slot protocol-B reporting. Kconfig, Makefile and the experimental beryllium config now compile it; the artifact validator requires the resolved option.

The implementation intentionally avoids the legacy vendor driver's global singleton, old GPIO integer APIs, old DRM/fb notifier, proc/debug surfaces, firmware update worker and MP/ESD code. The existing NT11205 driver is untouched.

**Important:** this is compile-only at present. SE14/I2C14 remains disabled, so this driver cannot probe on the phone yet. No live pinmux, IRQ trigger, reset polarity, rail contract or exact chip trim-ID has been validated. Do not enable the DT node or claim touch works until these are verified. Firmware flashing, suspend/resume and wake gestures remain pending.



## 2026-12-23 — I2C address review correction

A source review found and corrected an important addressing error in the initial minimal port. The beryllium touchscreen is the I2C client at address `0x62`; the value `0x78` is the firmware-info register selector. The earlier helper incorrectly passed `0x01` as the I2C slave address. Commit `4a2a9fc26ded416006b068e031040237f813d212` now uses `client->addr` for both messages and keeps the register byte in the transfer buffer.

The correction is not yet covered by CI; a new full build must pass before this code is marked compile-verified. SE14 remains disabled and no touchscreen runtime behavior is claimed. The port still needs exact trim-ID and firmware-variant checks, board-specific power/reset sequencing, suspend/resume, ESD handling and gesture wake before any DT enablement.


### Address-fix CI status
Full build [51294792262](https://github.com/synarwars/SynThink-6.12/actions/runs/51294792262) is running for commit `4a2a9fc26ded416006b068e031040237f813d212`. BakaSU preflight passed; build is still installing LLVM at the last check. The address correction is not compile-verified until this run completes successfully.


## 2026-12-23 — implementation superseded by shared upstream Novatek driver extension

The first standalone `novatek-nt36xxx.c` experiment has been removed. The kernel already carries `novatek-nvt-ts.c`, which has the correct NT11205/NT36xxx-style 6-byte contact packet decoder, parameter block reader, per-contact slot state, IRQ trigger parsing, reset GPIO and suspend/resume support. A public upstream NT36672A patch supplied the chip-specific values and OF matching model.

The existing driver now has per-chip match data:
- NT11205: chip ID `0x05`, wake type `0x05` (unchanged behavior).
- NT36672A: chip ID `0x08`, wake type `0x01`.
- OF compatibles: `novatek,nt11205-ts` and `novatek,nt36672a-ts`.

The separate NT36XXX Kconfig/Makefile entry and custom source were removed; beryllium config and artifact validation now select/check `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y`. This avoids two independent Novatek I2C drivers and prevents the incorrect standalone packet/firmware-info assumptions from becoming the hardware binding.

**Still deliberately not enabled:** no `novatek,nt36672a-ts` child is added to SE14/I2C14. Live pinmux, IRQ trigger, reset polarity, I2C address and actual rail supply contract are not yet verified. Do not reuse generic `vcc/iovcc` regulator properties from the upstream reference without matching the beryllium board. The new consolidated code needs a fresh CI compile, then device-side parameter-ID, touch, suspend/resume and wake validation.


### Consolidated driver CI
Full build [51295839127](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127) is the current compile gate. BakaSU preflight passed; kernel build was installing LLVM at last poll. Prior runs were cancelled as later commits arrived; wait for run 60's final result.
