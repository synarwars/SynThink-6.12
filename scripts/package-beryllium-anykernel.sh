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
MODULE_ROOT="${GITHUB_WORKSPACE}/out/modules-root/lib/modules"
MODULE_RELEASE_DIR="$(find "$MODULE_ROOT" -mindepth 1 -maxdepth 1 -type d ! -name build -print -quit)"
test -n "$MODULE_RELEASE_DIR"
KGSL_MODULE="$(find "$MODULE_ROOT" -type f -name msm_kgsl.ko -print -quit)"
test -n "$KGSL_MODULE" && test -s "$KGSL_MODULE"
MODULE_COUNT="$(find "$MODULE_ROOT" -type f -name '*.ko' | wc -l)"
test "$MODULE_COUNT" -gt 0
MODULE_LOADLIST="${GITHUB_WORKSPACE}/out/BERYLLIUM-MODULES-LOAD.txt"
test -s "$MODULE_LOADLIST"
MODULE_LOAD_COUNT="$(wc -l < "$MODULE_LOADLIST")"
test "$MODULE_LOAD_COUNT" -gt 1
test -s "$(find "$MODULE_ROOT" -type f -name modules.dep -print -quit)"
test -s "$(find "$MODULE_ROOT" -type f -name modules.alias -print -quit)"

mkdir -p "$OUT_DIR"
for panel in tianma ebbg; do
  stage="$(mktemp -d "${RUNNER_TEMP:-/tmp}/synthink-ak3-${panel}.XXXXXX")"
  cp -a "${AK3_DIR}/." "$stage/"
  rm -rf "$stage/.git" "$stage/.github"
  rm -f "$stage/Image" "$stage/Image.gz" "$stage/Image.gz-dtb" "$stage/dtb" "$stage/dtb.img"
  install -m 0644 "${BOOT_DIR}/Image.gz-dtb-${panel}" "$stage/Image.gz-dtb"
  mkdir -p "$stage/modules/lib/modules"
  # Ship the complete modules_install tree, not just KGSL: retain every built .ko and depmod metadata.
  cp -a "$MODULE_ROOT/." "$stage/modules/lib/modules/"
  install -m 0644 "$KGSL_MODULE" "$stage/modules/msm_kgsl.ko"
  install -m 0644 "$MODULE_LOADLIST" "$stage/modules/modules.load"
  STAGED_MODULE_COUNT="$(find "$stage/modules/lib/modules" -type f -name '*.ko' | wc -l)"
  test "$STAGED_MODULE_COUNT" -eq "$MODULE_COUNT"
  while IFS= read -r module; do
    case "$module" in kernel/*.ko) ;; *) echo "Invalid module load entry: $module" >&2; exit 1 ;; esac
    test -s "$stage/modules/lib/modules/$(basename "$MODULE_RELEASE_DIR")/$module"
  done < "$stage/modules/modules.load"
  test -s "$stage/modules/lib/modules/$(basename "$MODULE_RELEASE_DIR")/modules.dep"
  test -s "$stage/modules/lib/modules/$(basename "$MODULE_RELEASE_DIR")/modules.alias"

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

install_kernel_modules() {
  local vendor_module="/vendor/lib/modules/msm_kgsl.ko"
  local module_tree="/vendor/lib/modules/synthink-6.12"
  local module_version_dir
  local vendor_rc="/vendor/etc/init/init.synthink-modules.rc"

  [ -s "$AKHOME/modules/msm_kgsl.ko" ] || abort "KGSL module is missing from this package."
  [ -d "$AKHOME/modules/lib/modules" ] || abort "Complete kernel module tree is missing from this package."
  [ -s "$AKHOME/modules/modules.load" ] || abort "Beryllium module load list is missing from this package."
  mount /vendor 2>/dev/null || true
  mount -o rw,remount /vendor 2>/dev/null || abort "Cannot mount /vendor read-write; refusing to flash a kernel without its modules."
  mkdir -p /vendor/lib/modules /vendor/etc/init || abort "Cannot prepare vendor module directories."
  if [ -e "$module_tree" ]; then
    [ -f "$module_tree/.synthink-owned" ] || abort "Refusing to overwrite an unowned /vendor/lib/modules/synthink-6.12 tree."
    rm -rf "$module_tree" || abort "Cannot replace previous SynThink module tree."
  fi
  [ ! -e "$vendor_module" ] || [ -e "$vendor_module.synthink-backup" ] || cp -p "$vendor_module" "$vendor_module.synthink-backup" || abort "Cannot back up existing KGSL module."
  cp -a "$AKHOME/modules/lib/modules" "$module_tree" || abort "Cannot install complete kernel module tree."
  : > "$module_tree/.synthink-owned"
  module_version_dir="$module_tree/$(find "$AKHOME/modules/lib/modules" -mindepth 1 -maxdepth 1 -type d | sed 's#^.*/##' | head -n 1)"
  [ -d "$module_version_dir" ] || abort "Kernel release directory missing from installed module tree."
  cp "$AKHOME/modules/msm_kgsl.ko" "$vendor_module" || abort "Cannot install KGSL compatibility copy."
  rm -f /vendor/etc/init/init.synthink-kgsl.rc
  {
    echo "on late-fs"
    while IFS= read -r module; do
      case "$module" in kernel/*.ko) ;; *) abort "Invalid module path in load list: $module." ;; esac
      [ -s "$module_version_dir/$module" ] || abort "Required module missing after install: $module."
      echo "    insmod $module_version_dir/$module"
    done < "$AKHOME/modules/modules.load"
  } > "$vendor_rc" || abort "Cannot generate module init actions."
  chmod 0644 "$vendor_module" "$vendor_rc"
  restorecon "$vendor_module" "$vendor_rc" 2>/dev/null || true
  restorecon -RF "$module_tree" 2>/dev/null || true
  mount -o ro,remount /vendor 2>/dev/null || true
}

dump_boot;
install_kernel_modules;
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
It installs the complete modules_install tree (all built .ko files and
depmod metadata) under /vendor/lib/modules/synthink-6.12. Its generated
modules.load file contains the dependency-ordered beryllium KGSL, QRTR/IPA,
RMNET, Bluetooth and Qualcomm audio modules; the vendor init action loads
those selected modules at late-fs. Unrelated architecture modules are shipped
but not force-loaded. It does not write vbmeta,
vendor_boot, dtbo, modem, or other partitions.
This is an experimental test build, not proof of successful device boot.
Keep a known-good boot backup and recovery access before installation.
EOF
  (cd "$stage" && zip -qr "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" .)
  unzip -t "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" >/dev/null
  unzip -l "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" | grep -q 'Image.gz-dtb'
  unzip -p "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" anykernel.sh | grep -q '^PATCH_VBMETA_FLAG=0;'
  unzip -l "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" | grep -q 'modules/msm_kgsl.ko'
  unzip -l "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" | grep -q 'modules/modules.load'
  unzip -Z1 "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" | grep -q 'modules/lib/modules/'
  ZIP_MODULE_COUNT="$(unzip -Z1 "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" | grep -E '^modules/lib/modules/.+[.]ko$' | wc -l)"
  test "$ZIP_MODULE_COUNT" -eq "$MODULE_COUNT"
  unzip -Z1 "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" | grep -q 'modules/lib/modules/.*/modules.dep'
  unzip -Z1 "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" | grep -q 'modules/lib/modules/.*/modules.alias'
  ZIP_LOAD_COUNT="$(unzip -p "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" modules/modules.load | wc -l)"
  test "$ZIP_LOAD_COUNT" -eq "$MODULE_LOAD_COUNT"
  unzip -p "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" anykernel.sh | grep -q 'install_kernel_modules'
  echo "PASS: ${panel} installer contains all ${ZIP_MODULE_COUNT} built .ko files and a ${ZIP_LOAD_COUNT}-entry dependency-ordered beryllium load list."
  sha256sum "${OUT_DIR}/SynThink-6.12-${panel}-${SHORT_SHA}.zip" >> "${OUT_DIR}/SHA256SUMS"
  rm -rf "$stage"
done
cat "$OUT_DIR/SHA256SUMS"
