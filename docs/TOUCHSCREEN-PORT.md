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

## Additional live input evidence from the working ROM (2026-12-23)
- User's `getevent -lp` output includes an input device named `NVTCapacitiveTouchScreen`, with multitouch X max 1080, Y max 2246 and 10 MT slots. This is consistent with the beryllium Novatek/NT36xxx path and makes NVT the first driver to validate for this handset.
- The pasted output also lists a `uinput-goodix` device around event enumeration, but the excerpt does not unambiguously map every device name to its `/dev/input/eventN` node. Do not infer the NVT event number from the truncated excerpt.
- A grep of dmesg for `novatek|nvt|focaltech|fts|touchscreen` returned no lines. That absence is inconclusive; the input device listing is positive evidence that an NVT-named input device exists on the running ROM.
- Implementation order: port and validate NT36xxx first against this observed runtime device; retain the FocalTech FT8719 path as a separate hardware-variant requirement because the matching FDT also contains `focaltech@38`. Do not bind both drivers to one physical controller or change the working 4.9 drivers.


## 2026-12-23 — Linux 6.12 compatibility work initiated

A dedicated CI probe now fetches the original beryllium NT36xxx implementation from the Chimera source at immutable commit `ac5535a4959e7dd0047d8e9568e028db0fd3b07b`, prepares the SynThink Linux 6.12 ARM64 headers and attempts a compile-only external-module build. The run is tracked at [51317844780](https://github.com/synarwars/SynThink-6.12/actions/runs/51317844780).

This does not yet integrate the driver. The legacy source includes firmware-update, proc/MP diagnostics and gesture code plus older kernel interfaces; those paths must be audited and ported rather than blindly enabled. The workflow collects compiler blockers as an artifact even if the legacy compile fails. Next steps are to fix compile errors, minimize or modernize unsafe legacy interfaces, then add a separate FT8719 port probe. Neither driver is hardware-validated, and touch must not be claimed functional.


## 2026-12-23 — incorrect upstream Novatek selection removed

- Removed `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y` from the beryllium fragment. Inspection of `drivers/input/touchscreen/novatek-nvt-ts.c` confirms it is an NT11205 driver for an Acer tablet, not the vendor NT36xxx controller identified on this POCO F1.
- Added `scripts/check-beryllium-touch-config.py` and a mandatory CI step. It fails if the unrelated NT11205 driver is accidentally selected and emits an explicit report that NT36xxx and FT8719 support are still blocked.
- This is a correctness fix, not a touchscreen implementation. The next implementation step is porting the exact Chimera NT36xxx and FocalTech vendor drivers and resolving Linux 6.12 API/build errors before enabling either.


## 2026-12-23 — NT36xxx source-fetch CI correction

- The first compatibility probe [51317844780](https://github.com/synarwars/SynThink-6.12/actions/runs/51317844780) did not reach compilation: GitHub upload-pack rejected fetching the pinned SHA directly (`not our ref`). The generated report misleadingly showed zero compiler errors because no compiler log existed; that run is a source-fetch failure, not a compatibility result.
- Verified via the upstream GitHub commit API that `main` currently resolves to the intended immutable source SHA `ac5535a4959e7dd0047d8e9568e028db0fd3b07b`.
- Corrected the workflow to fetch the advertised `refs/heads/main` ref, print the actual SHA, assert it equals the pin, then checkout that fetched ref. This avoids fetching an unadvertised SHA while retaining immutability through the SHA equality gate.
- The correction is committed in `d4640e0b1075642060a8f535bd47b5c6cd3f619f`; the path-filtered workflow will rerun. Driver port and Linux 6.12 compilation remain pending until that CI completes.


## 2026-12-23 — probe fetch failure diagnosed and corrected

The first probe run [51317844780](https://github.com/synarwars/SynThink-6.12/actions/runs/51317844780) failed before header preparation because Git could not fetch the pinned commit as a direct shallow ref (`not our ref`). This was a workflow source-fetch defect, not a compiler/API result. The upstream Chimera `main` branch API confirms that the pin `ac5535a4959e7dd0047d8e9568e028db0fd3b07b` is its current signed branch head. The workflow now fetches the branch into `refs/remotes/origin/main`, verifies the exact SHA, and checks out that fetched ref. A new run is required before reporting compile compatibility.


## 2026-12-23 — CI source-fetch failure corrected

- Probe run [51317844780](https://github.com/synarwars/SynThink-6.12/actions/runs/51317844780) did not compile the driver: the fetch step attempted an unavailable object SHA and exited `not our ref`. The previous empty error count was a reporting defect and is not a successful compile.
- GitHub's live branch API confirms the Chimera `main` ref at `ac5535a4959e7dd0047d8e9568e028db0fd3b07b`. The workflow now uses the branch ref, verifies the fetched commit against this exact SHA, and the report fails closed if source fetch, header prep, or compilation does not complete and produce object files.
- Re-run is triggered by the workflow correction. Driver remains unintegrated and disabled until a real compile and hardware validation pass.


## 2026-12-23 — CI compatibility results

- NT36xxx source compatibility probe [51323479853](https://github.com/synarwars/SynThink-6.12/actions/runs/51323479853) passed the full external-module compile: 7 objects, zero compiler errors. This is not a physical I2C/touch test.
- FocalTech FT8719 probe [51323479782](https://github.com/synarwars/SynThink-6.12/actions/runs/51323479782) compiled its translation units but failed MODPOST because three vendor externals have no provider in the current 6.12 link: `dsi_get_display_name`, `upgrade_func_ft8719`, `upgrade_func_ft5452`. Do not add dummy stubs: trace the actual vendor implementation and display API before deciding whether to port, replace or conditionally omit those paths.
- Both compatibility workflows now use `prepare modules_prepare` and compile the composite object only, avoiding a second full kernel Image/modules build in each driver-only job. This fast stage validates C compilation and relocatable object linkage; it intentionally does not replace a full MODPOST/export check or device validation.
- The next CI result must confirm the external-object target works and report any remaining undefined symbols separately.


## 2026-12-23 — latest Linux 6.12 probe results

- Novatek NT36xxx: [CI 51340322721](https://github.com/synarwars/SynThink-6.12/actions/runs/51340322721) passed source fetch, Linux 6.12 header preparation, compilation and composite-object link. Artifact [17666191839](https://github.com/synarwars/SynThink-6.12/actions/runs/51340322721/artifacts/17666191839). This is not I2C or hardware validation.
- FocalTech FT8719/FT5452: [CI 51340770175](https://github.com/synarwars/SynThink-6.12/actions/runs/51340770175) passed after adding both nested upgrade objects and removing the optional Visionox-only display-name helper from the temporary port. Artifact [17666322264](https://github.com/synarwars/SynThink-6.12/actions/runs/51340770175/artifacts/17666322264) contains 11 objects; focaltech_ts.o links successfully. The targeted legacy unresolved symbols dsi_get_display_name, upgrade_func_ft8719 and upgrade_func_ft5452 are absent from its undefined-symbol list.
- Remaining undefined kernel API references in the relocatable FocalTech object are expected at this stage because the fast compatibility job does not build or consume the final kernel Module.symvers. Full MODPOST remains a separate gate.
- Both probes use the pinned Chimera source commit ac5535a4959e7dd0047d8e9568e028db0fd3b07. The temporary port script changes are for compatibility assessment; neither driver has yet been imported into the production kernel tree or enabled in the beryllium config.
- DTS review found the upstream Chimera MP source declares Novatek 0x62 and FocalTech 0x38 under the SE14/I2C controller, with GPIO31/32 and shared display-related rails. The current SynThink 6.12 common DTS does not yet enable I2C14 or declare either touchscreen node. Do not activate both speculatively: they share resources, and the actual controller binding must be selected from device evidence and then tested.
- Hardware gates remain: I2C probe, controller identity/firmware, IRQ trigger, reset sequence, rail ownership, multitouch, gesture wake, suspend/resume and real boot-to-homescreen interaction.
