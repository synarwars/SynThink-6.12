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
- ramoops platform device b0000000.ramoops present; DT reg output corresponds to base 0xb0000000, size 0x4000 (16 KiB; big-endian cells).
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
- Upstream 6.12 beryllium common DTS does not contain a ramoops node matching the reported 4.9 node. The full booted DT and bootloader modifications must be compared before changing reserved memory; do not assume the 4.9 address is safe for 6.12.
- Separate DTBO partition contents and the exact cause of any 6.12 boot failure remain unknown.


## DTBO partition capture — 2026-12-23
- User verified `/dev/block/by-name/dtbo` resolves to `/dev/block/sde37`, size 8 MiB. A full 8 MiB dump and a separate 4 KiB header read both contain only zero bytes; the supplied dump SHA-256 is `2daeb1f36095b44b318410b3f4e8b5d989dcc7bb023d1426c492dab0a3053e74`.
- The DTBO partition is therefore present as a block device but currently provides no usable Android DT table header or overlay payload. Do not synthesize a DTBO or assume no overlay is needed; compare the live booted device tree and bootloader behavior before packaging.
- The separate 4 KiB `dtbo-check.img` uploaded later was also all-zero; it is a header sample, not a valid overlay image.
