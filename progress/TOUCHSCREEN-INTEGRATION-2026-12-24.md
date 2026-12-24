# SynThink-6.12 — vendor touchscreen integration
Date: 2026-12-24

## Source and integration

- Vendor source is pinned to `xMikkkaa/chimera_kernel_beryllium` commit `ac5535a4959e7dd0047d8e9568e028db0fd3b07`.
- FocalTech FT8719 source, FT5452/FT8719 upgrade helpers, embedded firmware and FT8719 pramboot are committed under `drivers/input/touchscreen/focaltech_touch/`.
- Novatek NT36xxx source is committed under `drivers/input/touchscreen/nt36xxx/`.
- NT36672 E10 firmware Intel HEX sources for hardware revisions 01 and 02 are committed under `firmware/`.
- Parent Kconfig/Makefile reference both drivers. The main build ports the committed source in its working tree and builds both drivers built-in.
- The Intel HEX converter handles type-02 and type-04 address records, validates checksums and rejects conflicting overlaps. Main CI converts both selected firmware revisions and embeds them with `CONFIG_EXTRA_FIRMWARE`.

## CI evidence

| Workflow | Run | Result |
|---|---:|---|
| Main beryllium build on commit `5d30041` | [51547517382](https://github.com/synarwars/SynThink-6.12/actions/runs/51547517382) | In progress at kernel build step; vendor integration gate passed; BakaSU source preflight passed |
| FocalTech FT8719 compatibility probe | [51547517360](https://github.com/synarwars/SynThink-6.12/actions/runs/51547517360) | SUCCESS; 11 objects; 0 compiler errors |
| Novatek NT36xxx compatibility probe | [51547517324](https://github.com/synarwars/SynThink-6.12/actions/runs/51547517324) | SUCCESS; 5 objects; 0 compiler errors |
| KGSL compatibility probe before firmware-path fix | [51547517364](https://github.com/synarwars/SynThink-6.12/actions/runs/51547517364) | Failed because the full build could not find embedded Novatek firmware under `/lib/firmware`; this was not a KGSL source/API failure |
| KGSL compatibility probe after firmware-path fix | [51549015991](https://github.com/synarwars/SynThink-6.12/actions/runs/51549015991) | In progress |

The FTS/NVT probes are isolated compile checks. They do not validate hardware I2C probe, regulator sequencing, IRQ/reset, firmware selection, touch reporting, gestures, or suspend/resume. The main built-in kernel build must still finish successfully.

## Boot and installer constraints

- The supplied boot evidence reports a locked bootloader and `verifiedbootstate=green`. No vbmeta modification or blind boot-partition write is allowed.
- The supplied known-good boot image contains five appended board-ID DTBs: board `0x3c` with MSM IDs `0x20000` and `0x20001`, board `0x3d`, board `0x3e`, and board `0x45`.
- The current 6.12 DTS build only targets board ID `0x45` and emits Tianma/EBBG panel variants. The user's active board revision/panel selection is not proven by the archive.
- Therefore no flashable ZIP has been issued. A test installer must not overwrite boot while AVB is locked, and DTB coverage must be reconciled first.

## Next actions

1. Complete the main built-in kernel build and artifact validator.
2. Complete the KGSL compatibility probe after its firmware path fix.
3. Expand or otherwise validate board-ID DTB coverage against the actual beryllium board revisions.
4. Only prepare a guarded test ZIP after AVB unlock and panel/board matching are established.
