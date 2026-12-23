# Known-good 4.9 reference (user supplied)

## Boot image inspection
- SHA-256: daeabf584cbb0ee332927d84781feed61e5bb18fa76f607f8eb7272ee56064ff
- File size: 67108864 bytes (64 MiB), matching reported boot partition size.
- Android boot magic; header version 1, page size 4096.
- Kernel size 16295881 bytes; ramdisk size 1362164 bytes; both gzip streams.
- Decompressed kernel version string: Linux version 4.9.337-Chimera-V4.
- Header recovery DTBO size 0; this does not establish the contents of the separate DTBO partition.
- Header command line includes androidboot.hardware=qcom, androidboot.boot_devices=soc/1d84000.ufshc and androidboot.usbcontroller=a600000.dwc3.
- Image is a reference only; no replacement boot image has been validated.

## User-reported running device
- Model: Xiaomi Technologies, Inc. Beryllium MP v2.1.
- Compatible output: qcom,sdm845-mtp / qcom,sdm845 / qcom,mtp (NUL-separated in DT).
- ROM property: Arrow-v13.1-EXTENDED; Android 13.
- boot and bootdevice/by-name/boot resolve to /dev/block/sde45.
- ro.boot.dtb_idx reported -1347440721; meaning not established.
- ramoops platform device b0000000.ramoops present; DT reg output corresponds to base 0xb0000000, size 0x400000 (4 MiB; big-endian cells).
- CONFIG_PSTORE, PSTORE_CONSOLE, PSTORE_PMSG, PSTORE_RAM enabled; pstore mounted, no files at time of capture. No previous crash log was available.
- /proc/bootconfig produced no output. No conclusion about boot failure stage follows from empty pstore.

## Remaining
- Compare reference DTB/DTBO, ramdisk and vendor interfaces against 6.12; do not assume compatibility from header alone.
- Obtain a boot failure log if available and validate POCO logo -> bootanimation -> interactive homescreen on hardware.
- BakaSU integration and verification remain pending.

## Additional inspection — 2026-12-23
- Rechecked SHA-256 and boot header against the uploaded image locally.
- Extracted the ramdisk in memory; it contains init and fstab.qcom. The fstab explicitly uses /dev/block/by-name/system -> /system, cust -> /system_ext, vendor -> /vendor with ext4 and first_stage_mount. Preserve these mounts when comparing with 6.12.
- Header command line includes earlycon=msm_geni_serial,0xA84000, console=ttyMSM0,115200n8, androidboot.hardware=qcom, androidboot.boot_devices=soc/1d84000.ufshc and androidboot.usbcontroller=a600000.dwc3.
- The uploaded image is not committed. Do not publish its ramdisk or device-specific data.
- At the time of the initial review, upstream 6.12 beryllium DTS lacked the downstream ramdump/ramoops nodes. These have now been added using the model-matched MP v2.1 FDT values; the resulting compiled DTB and runtime ramoops registration still require CI/device verification.
- Separate DTBO partition contents and the exact cause of any 6.12 boot failure remain unknown.


## DTBO partition capture — 2026-12-23
- User verified `/dev/block/by-name/dtbo` resolves to `/dev/block/sde37`, size 8 MiB. A full 8 MiB dump and a separate 4 KiB header read both contain only zero bytes; the supplied dump SHA-256 is `2daeb1f36095b44b318410b3f4e8b5d989dcc7bb023d1426c492dab0a3053e74`.
- The DTBO partition is therefore present as a block device but currently provides no usable Android DT table header or overlay payload. Do not synthesize a DTBO or assume no overlay is needed; compare the live booted device tree and bootloader behavior before packaging.
- The separate 4 KiB `dtbo-check.img` uploaded later was also all-zero; it is a header sample, not a valid overlay image.


## Embedded FDT catalogue extracted from the known-good boot image — 2026-12-23
- The Android boot v1 kernel payload is a gzip stream followed by an appended FDT area. The first gzip member decompresses to 32,997,856 bytes; 2,399,178 trailing bytes contain five valid FDT blobs.
- FDT candidates (zero-based):
  - 0: `Xiaomi Technologies, Inc. Beryllium P0 v2`, SHA-256 `aa64e1e483a5e0bf1672ea4089bd99032a3ffcd84d639d5c9edaa957eee55120`.
  - 1: `Xiaomi Technologies, Inc. Beryllium P0 v2.1`, SHA-256 `2823bd0484cb31b476c16df45a9286f1c6af9da146f6577fc739f4349a9c4b3c`.
  - 2: `Xiaomi Technologies, Inc. Beryllium P1 v2.1`, SHA-256 `2ca0b42602a695246534d521388279243268218ade6529b39232a17d044f610f`.
  - 3: `Xiaomi Technologies, Inc. Beryllium P2 v2.1`, SHA-256 `b5e8c043637c85d8d6e128915c45c1dd9f92e25cf249c5ba8fd822d4a29b55ad`.
  - 4: `Xiaomi Technologies, Inc. Beryllium MP v2.1`, SHA-256 `59fe42136f02b9d0fb1048b02053cee3df0dd59147c082769dcbf0b1c1320d5b`.
- Candidate 4's root compatible list is `qcom,sdm845-mtp`, `qcom,sdm845`, `qcom,mtp`, matching the live `/proc/device-tree/model` and `compatible` output supplied by the user. This is a strong model/compatible match, not proof that the bootloader selected candidate 4; `ro.boot.dtb_idx=-1347440721` remains uninterpreted.
- Candidate 4 contains panel catalogue entries including EBBG FT8716, EBBG FT8719 and Tianma NT36672A, among other panels. The extracted strings alone do not identify which panel node was active for the running display. Do not assume the EBBG or Tianma choice without checking the active DSI display reference / booted tree.
- Added `scripts/extract-beryllium-boot-dtbs.py` to extract and hash FDT blobs from an Android boot v1 image without modifying the input. Usage: `python3 scripts/extract-beryllium-boot-dtbs.py boot-known-good.img --output-dir extracted-dtbs`.
- No extracted proprietary DTB binary or user boot image is committed to the repository.

- Parsed the candidate-4 display graph: `/soc/qcom,dsi-display@21` is marked with the boolean `qcom,dsi-display-active`; its label is `dsi_tianma_fhd_nt36672a_video_display`. Its `qcom,dsi-panel` phandle resolves to `/soc/qcom,mdss_dsi_tianma_fhd_nt36672a_video`, whose panel model is `TIANMA FHD NT36672A VIDEO PANEL` and type is `dsi_video_mode`. This is the active primary DSI panel indicated by the selected matching FDT candidate.
- The same FDT also contains EBBG FT8716 and FT8719 panel definitions, but no `qcom,dsi-display-active` marker was found on those display nodes in this active-display check. Keep EBBG as an alternate hardware variant; for this user's running ROM, Tianma NT36672A is the evidence-backed panel target.


## Reserved-memory values decoded from matching MP v2.1 FDT
- `ramdump_fb_region@af000000`: `reg = <0 0xaf000000 0 0x1000000>` (16 MiB), `compatible = "removed-dma-pool"`, `no-map` present.
- `ramoops@b0000000`: `reg = <0 0xb0000000 0 0x400000>` (4 MiB). Properties: `record-size=0x40000`, `console-size=0x40000`, `ftrace-size=0x40000`, `pmsg-size=0x200000`, `ecc-size=0`. No `no-map` or `reusable` flag is present on this node.
- The framebuffer region ends at `0xb0000000`, exactly where ramoops begins; the two reservations are adjacent and non-overlapping.
- The earlier 16 KiB interpretation was incorrect: `od -tx4` displayed the big-endian size cell byte-swapped on the little-endian host. The actual FDT bytes decode to 4 MiB.

- Candidate 4 bootloader match IDs decode to `qcom,board-id = <69 0>` and `qcom,msm-id = <321 0x20001>`, exactly matching the current 6.12 beryllium common DTS board-selection properties. The live property `ro.boot.dtb_idx=-1347440721` is `0xafafafaf` as an unsigned 32-bit value; it is not treated as a valid FDT index without bootloader-specific evidence.
