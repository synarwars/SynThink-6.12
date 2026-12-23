#!/usr/bin/env bash
# Collect Android boot-stage evidence from a connected beryllium device.
# This script does not flash, reboot, or modify the device.
set -euo pipefail

command -v adb >/dev/null 2>&1 || { echo "adb is required (Android platform-tools)." >&2; exit 2; }
mkdir -p "${1:-boot-evidence}"
OUT="${1:-boot-evidence}/beryllium-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT"

adb devices -l | tee "$OUT/adb-devices.txt"
SERIAL="$(adb get-serialno 2>/dev/null || true)"
if [[ -z "$SERIAL" || "$SERIAL" == "unknown" ]]; then
  echo "No authorized adb device. If Android did not boot, boot recovery and collect /sys/fs/pstore there." | tee "$OUT/NO-ADB-DEVICE.txt"
  exit 3
fi
printf '%s\n' "$SERIAL" > "$OUT/serial.txt"

adb shell getprop > "$OUT/getprop.txt" 2>&1 || true
adb shell cat /proc/cmdline > "$OUT/cmdline.txt" 2>&1 || true
adb shell cat /proc/uptime > "$OUT/uptime.txt" 2>&1 || true
adb shell 'for p in sys.boot_completed dev.bootcomplete init.svc.bootanim init.svc.surfaceflinger; do printf "%s=" "$p"; getprop "$p"; done' > "$OUT/boot-stage-properties.txt" 2>&1 || true
adb logcat -b all -d -v threadtime > "$OUT/logcat-all.txt" 2>&1 || true
adb shell dmesg > "$OUT/dmesg.txt" 2>&1 || true
adb shell 'for f in /sys/fs/pstore/*; do [ -f "$f" ] || continue; echo "===== $f ====="; cat "$f"; done' > "$OUT/pstore.txt" 2>&1 || true
adb shell 'ls -la /sys/fs/pstore' > "$OUT/pstore-list.txt" 2>&1 || true

{
  echo "serial=$SERIAL"
  echo "sys.boot_completed=$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')"
  echo "init.svc.bootanim=$(adb shell getprop init.svc.bootanim 2>/dev/null | tr -d '\r')"
  echo "init.svc.surfaceflinger=$(adb shell getprop init.svc.surfaceflinger 2>/dev/null | tr -d '\r')"
} | tee "$OUT/summary.txt"

echo "Evidence saved to: $OUT"
