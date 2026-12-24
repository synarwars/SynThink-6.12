#!/usr/bin/env bash
# Build separate recovery-flashable AnyKernel3 packages for each beryllium panel.
set -euo pipefail

: "${GITHUB_WORKSPACE:?}"
: "${GITHUB_SHA:?}"
: "${AK3_DIR:?}"
BOOT_DIR="${GITHUB_WORKSPACE}/out/arch/arm64/boot"
OUT_DIR="${GITHUB_WORKSPACE}/out/recovery-packages"
SHORT_SHA="${GITHUB_SHA:0:12}"

test -s "${BOOT_DIR}/Image.gz-dtb-tianma"
test -s "${BOOT_DIR}/Image.gz-dtb-ebbg"
test -s "${AK3_DIR}/tools/ak3-core.sh"
test -s "${AK3_DIR}/META-INF/com/google/android/update-binary"

mkdir -p "$OUT_DIR"
for panel in tianma ebbg; do
  stage="$(mktemp -d "${RUNNER_TEMP:-/tmp}/synthink-ak3-${panel}.XXXXXX")"
  cp -a "${AK3_DIR}/." "$stage/"
  rm -rf "$stage/.git" "$stage/.github"
  rm -f "$stage/Image" "$stage/Image.gz" "$stage/Image.gz-dtb" "$stage/dtb" "$stage/dtb.img"
  install -m 0644 "${BOOT_DIR}/Image.gz-dtb-${panel}" "$stage/Image.gz-dtb"

  cat > "$stage/anykernel.sh" <<'AK3'
# AnyKernel3 recovery installer for SynThink 6.12 / POCO F1 (beryllium).
properties() { '
kernel.string=SynThink 6.12
do.devicecheck=1
do.modules=0
do.systemless=0
do.cleanup=1
do.cleanuponabort=0
device.name1=beryllium
device.name2=Pocophone F1
device.name3=POCO F1
device.name4=
device.name5=
supported.versions=
supported.patchlevels=
'; }

BLOCK=/dev/block/bootdevice/by-name/boot;
IS_SLOT_DEVICE=0;
RAMDISK_COMPRESSION=auto;
# Never alter vbmeta flags. The ROM's own vbmeta is preserved.
PATCH_VBMETA_FLAG=0;

. tools/ak3-core.sh;

dump_boot;
write_boot;
AK3

  cat > "$stage/kernel_name" <<EOF
SynThink-6.12-${panel}
EOF
  cat > "$stage/INSTALL-NOTES.txt" <<EOF
SynThink 6.12 experimental recovery package
Device: POCO F1 / beryllium
Panel DTB: ${panel}
Source commit: ${GITHUB_SHA}
The installer replaces only the boot image kernel payload, preserving the
currently installed boot ramdisk and boot image parameters through AnyKernel3.
It does not write vbmeta, vendor_boot, dtbo, modem, or other partitions.
This is an experimental test build, not proof of successful device boot.
Keep a known-good boot backup and recovery access before installation.
EOF
  (cd "$stage" && zip -qr "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" .)
  unzip -t "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" >/dev/null
  unzip -l "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" | grep -q 'Image.gz-dtb'
  unzip -p "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" anykernel.sh | grep -q '^PATCH_VBMETA_FLAG=0;'
  sha256sum "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" >> "${OUT_DIR}/SHA256SUMS"
  rm -rf "$stage"
done
cat "$OUT_DIR/SHA256SUMS"
