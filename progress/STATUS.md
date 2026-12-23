# SynThink-6.12 — working progress

Last checked: 2026-12-23 (UTC)
Repository: https://github.com/synarwars/SynThink-6.12
Current branch: main
Current HEAD after progress update: d414688c0e8ddbae16f06fe57ef5747aadef1804
Target: POCO F1 (beryllium), Android ROM using the user's known-good Linux 4.9.337-Chimera boot environment.

## Done and verified
- Linux 6.12.123 source tree is present.
- Upstream ARM64 LLVM baseline build passed (Actions run 51183580924); not a beryllium boot test.
- Beryllium experimental Image and both panel DTBs compiled successfully (Actions run 51199723567, source commit 092237dfae8adfa22fb34e57c4410a49072cb1f2).
- Image SHA-256: c3c07c595c8969168ace73101d586576a67077014619674095beaa296b24e8a1.
- EBBG DTB SHA-256: cb1d936f525e46e5639a87efe9e0d67885347c1d25918608be1d636e7ccf3588.
- Tianma DTB SHA-256: 4cb86f2687824529280a98c14cc34fd00c5082fc5c33a99768be5bdcbcc02d7c.
- Build artifact (Image, .config, manifest, EBBG/Tianma DTBs): https://github.com/synarwars/SynThink-6.12/actions/runs/51199723567/artifacts/17609425859
- User-supplied 4.9 reference boot image/ramdisk facts and physical system/vendor/cust mount behavior are documented in docs/KNOWN-GOOD-4.9.md. The image itself and private device data are not committed.
- Both panel DTB variants exist in the upstream tree and were built; actual panel operation remains untested.

## Not done / not verified
- No valid flashable boot.img or AnyKernel ZIP has been approved.
- No hardware boot pass: POCO logo -> bootanimation -> interactive homescreen is still untested. Static POCO logo hang is not ruled out.
- Exact working ROM DTB/DTBO and booted live DT comparison is incomplete, including reserved-memory/ramoops and display handoff.
- Device config/vendor ABI, first-stage init, storage, display, touch, GPU, audio, camera, Wi-Fi/modem, USB, charging, thermal and suspend require validation.
- BakaSU is not yet integrated. No CONFIG_KSU build, Manual Hook patch validation, Manager install or root test has been completed.
- Stutter/smoothness has not been measured on-device.

## BakaSU plan
- Use official Baka-SU/BakaSU source pinned at inspected commit ed005f8dd0eef218ec2b8b7f06a22004797a9c09 unless a newer tested pin is deliberately selected.
- For this non-GKI kernel, use Manual Hook; do not enable Tracepoint Syscall Redirect as the default hook mode.
- Integrate in a separate test build after the baseline device config is stable; verify compile, boot, Manager detection and su on device before declaring support.

## Immediate next steps
1. Compare known-good boot image header/ramdisk/fstab/cmdline and live DT/DTBO with the EBBG/Tianma 6.12 outputs.
2. Complete and validate the real beryllium config with required Qualcomm services; diagnostic config is not production.
3. Build a correctly matched boot image only after boot chain/DTB/DTBO comparison.
4. Hardware test with serial/pstore/logcat capture; record each gate separately: POCO logo, bootanimation, homescreen, stable operation.
5. Add BakaSU Manual Hook in an isolated build and verify Manager/root separately.

## Safety / release gate
Do not flash the current experimental artifact as a finished kernel. Compilation and DTB generation do not prove bootability. A release requires a successful hardware boot to homescreen and recovery/rollback readiness.

Detailed technical record: ../docs/PORT-STATUS.md and ../docs/BOOT-VALIDATION.md.


### BakaSU implementation detail checked
- The pinned BakaSU Manual Hook build check explicitly looks for hook call sites in kernel/sys.c (setresuid) and fs/exec.c (execveat). Enabling CONFIG_KSU and CONFIG_KSU_MANUAL_HOOK alone is insufficient; these hook points must be added/verified against this exact 6.12 source before the BakaSU build can pass. Do not enable optional auto-hook features without checking their required LSM/config dependencies.


## 2026-12-23 — artifact validation improvement
- Added `scripts/validate-beryllium-artifacts.py` and wired it into the experimental beryllium build workflow.
- The workflow now builds both `Image` and `Image.gz`; validator checks that `Image.gz` is a valid gzip stream and decompresses byte-for-byte to `Image`.
- Validator checks every positive setting in both beryllium config fragments against the resolved `.config`, requires EBBG and Tianma DTBs, and records SHA-256 hashes in the manifest.
- This improves build artifact integrity only. It does not create a boot.img, prove DTB/DTBO compatibility, integrate BakaSU, or establish a real device boot.

- Added `docs/BAKASU-6.12-INTEGRATION.md` with source-specific hook locations, Linux 6.12 constraints (manual setresuid and sys_read hooks), KALLSYMS_ALL first-pass requirement, non-GKI SUSFS caution, and explicit compile/device acceptance gates. BakaSU remains unintegrated until the exact reboot syscall and remaining hook signatures are safely patched and its checker/build pass.
- Current artifact-validation workflow run: 51205759111 (status checked separately; do not treat queued/in-progress as passed).


## 2026-12-23 — CI speed optimization
- Updated `.github/workflows/beryllium-build-experiment.yml` (commit 8a71674527586539771305ac109d1eef2d40bd49).
- Added persistent GitHub Actions cache for ccache (up to 3 GiB) and routed kernel compilation through `ccache clang`; repeat builds can reuse unchanged compiler outputs.
- Added branch-scoped concurrency with `cancel-in-progress: true` so a newer push cancels an obsolete in-flight build instead of queueing behind it.
- Kept config resolution, Image/Image.gz/DTB build and artifact validator intact; optimization is intended to reduce repeat-build time, not remove checks.
- First run after this change is a cold cache and will still compile most objects; speedup should be more visible on subsequent builds. Cache hit rate and elapsed time must be measured from Actions logs before claiming a quantified improvement.
- Existing run 51205759111 was already in progress before this workflow change; the new settings apply to future runs, not retroactively to that run.
