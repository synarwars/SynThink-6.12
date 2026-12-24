# POCO F1 beryllium vendor touchscreen sources

The vendor touchscreen sources in this directory were imported from:

- Repository: https://github.com/xMikkkaa/chimera_kernel_beryllium
- Pinned source commit: `ac5535a4959e7dd0047d8e9568e028db0fd3b07`

Included controllers:

- Novatek NT36672 E10 / NT36xxx, used by the Tianma panel DTB.
- FocalTech FT8719, used by the EBBG panel DTB.

The corresponding Novatek Intel HEX firmware files are stored in `firmware/`. CI validates their Intel HEX checksums and address records, converts the selected hardware revisions to binary, and embeds them through `CONFIG_EXTRA_FIRMWARE`.

The source files are kept in their upstream form. The CI build applies the narrow Linux 6.12 API compatibility transformations in `tools/compat/port-legacy-touch-notifier.py` to the build working tree before compiling the built-in drivers.

A successful compile or DTB validation is not evidence of hardware operation. I2C probing, regulator sequencing, IRQ/reset, firmware selection, touch reporting, gestures, and suspend/resume still require device testing.
