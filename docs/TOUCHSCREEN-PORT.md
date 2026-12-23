# Beryllium touchscreen port status

## Evidence from the working Linux 4.9 MP v2.1 device tree

The model-matched embedded FDT contains two touchscreen I2C nodes under `/soc/i2c@a98000`:

- `novatek@62`: compatible `novatek,NVT-ts`, address `0x62`, status `ok`; regulator names `vddio`, `lab`, `ibb`; reset/IRQ GPIO properties; two firmware configurations:
  - vendor `0x46`, hardware version `1`, firmware `novatek_nt36672_e10_hw01.fw`
  - vendor `0x46`, hardware version `2`, firmware `novatek_nt36672_e10_hw02.fw`
- `focaltech@38`: compatible `focaltech,focal`, address `0x38`; reset/IRQ GPIO properties; maximum 10 touches; display coordinates 1080 x 2246; project `e10`.

The presence of both nodes does not prove which physical controller responds on this particular handset. Both can be represented in a shared device tree for panel/touch hardware variants. The active controller must be confirmed from the working kernel's probe log or by observing which I2C driver binds.

## Source reference and current 6.12 gap

The public Chimera beryllium Linux 4.9 source at commit `ac5535a4959e7dd0047d8e9568e028db0fd3b07b` contains the matching vendor driver implementations:

- Novatek NT36xxx: `drivers/input/touchscreen/nt36xxx/` (`nt36xxx.c`, `nt36xxx_fw_update.c`, `nt36xxx_ext_proc.c`, `nt36xxx_mp_ctrlram.c`, headers and Kconfig/Makefile).
- FocalTech: `drivers/input/touchscreen/focaltech_touch/` (core, I2C, gesture, firmware/flash, ESD and support files); Kconfig includes `TOUCHSCREEN_FTS` and FT8719 support.

These vendor drivers are not yet ported into SynThink-6.12. Do not confuse the mainline `novatek-nvt-ts.c` driver with this device: its Kconfig description targets the Novatek NT11205 controller, not the `novatek,NVT-ts` NT36xxx driver from the working beryllium tree. Similarly, the generic EDT FT5x06 driver is not a substitute for the vendor `focaltech,focal` FT8719 implementation.

## Port requirements

1. Port the NT36xxx and FocalTech vendor drivers against Linux 6.12 APIs, keeping their device-tree compatible strings and regulator/GPIO behavior aligned with the known-good tree.
2. Add Kconfig/Makefile entries only after the source compiles; do not set a nonexistent or unrelated upstream symbol.
3. Include/locate the exact Novatek firmware files referenced by the DT node, and verify licensing and firmware packaging before enabling update paths.
4. Build both drivers so hardware variants remain supported, but confirm the active controller from the user's Linux 4.9 `dmesg` before deciding which probe path is expected to succeed.
5. Test I2C probe, IRQ, reset, suspend/resume, gesture/wakeup and multitouch on hardware. A successful compile alone is not touch validation.

## Current state

- Display: active Tianma NT36672A node identified; mainline panel driver exists and is now enabled in the 6.12 config fragment.
- Touch: vendor NT36xxx and FocalTech FT8719 drivers are still missing from 6.12. This remains a blocker for claiming functional touch or an interactive homescreen.
