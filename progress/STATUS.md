# SynThink-6.12 — working progress

Last checked: 2026-12-23 (UTC)
Repository: https://github.com/synarwars/SynThink-6.12
Current working branch: work/bakasu-v1.0.0-integration
Current branch HEAD before this status correction: 2fb5b191094469461d74515c7825762fb37dc7b8
Mainline HEAD (unchanged): d46f70ce703b1c81abb7a5f449a9c3c74707c4c9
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
- Use the user's explicitly selected official BakaSU release v1.0.0, exact tag target 5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac. Do not use floating main or the previously considered ed005f8... pin.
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


## 2026-12-23 — continuation: CI and BakaSU v1.0.0

### Completed and verified
- CI speed workflow commit `8a71674527586539771305ac109d1eef2d40bd49` completed successfully: [Actions run 51209714353](https://github.com/synarwars/SynThink-6.12/actions/runs/51209714353).
- Artifact uploaded: [17611743439](https://github.com/synarwars/SynThink-6.12/actions/runs/51209714353/artifacts/17611743439). It remains explicitly experimental/not for flashing.
- ccache stats from that first cached run: 24 hits / 4628 calls (0.52%), 4604 misses; cache saved ~0.5 GiB. This is effectively a cold-cache baseline. Need a subsequent unchanged/near-identical build to measure repeat-build benefit.
- Previous artifact-validation run 51205759111 also completed successfully. Both CI successes prove compilation and artifact validation only, not hardware boot.
- Verified GitHub tag `v1.0.0` resolves to exact commit `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`; this replaces the earlier incorrect candidate pin. See `docs/BAKASU-6.12-INTEGRATION.md`.
- Inspected BakaSU v1.0.0 manual-hook checker. It requires the hook call markers in the kernel syscall/source paths and rejects legacy execve hook names. Confirmed SynThink 6.12 has `SYSCALL_DEFINE4(reboot, ...)` in `kernel/reboot.c`.

### Still not done / not verified
- BakaSU source is not yet integrated into the kernel tree; no CONFIG_KSU build, no manual hook patch, no Manager or root-shell test.
- Exact v1.0.0 hook prototypes and the full execve post-hook semantics still need source-level matching before patching. Do not mix hook code from floating main into the pinned release.
- The current beryllium config fragments are still preliminary/experimental, not a complete production device config.
- No matched boot.img/AnyKernel package has been created. The known-good 4.9 boot reference does not by itself prove 6.12 ramdisk/DTB/DTBO compatibility.
- No physical boot test is recorded: POCO logo -> bootanimation -> interactive homescreen remains unverified. Do not flash the current artifacts.

### Next work order
1. Complete exact v1.0.0 manual-hook API mapping and add BakaSU in an isolated build path.
2. Make the device config complete without disabling required Qualcomm services; compare vendor ABI and DTB/DTBO/reserved-memory with the working 4.9 setup.
3. Only then assemble a matching boot image and test on hardware with pstore/serial/logcat evidence at each boot stage.


### Documentation sync after review
- Corrected BakaSU tracking in `docs/BAKASU-6.12-INTEGRATION.md` to the user's selected immutable release pin (v1.0.0, `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`). Commit `9c8501d`.
- Updated `docs/PORT-STATUS.md` and `docs/BOOT-VALIDATION.md` with the successful CI run, cold-cache statistics, corrected BakaSU pin, and explicit boot gates. Commits `db0582d` and `5c8bcc5`.
- No README was changed.
- Latest actual repository HEAD must be rechecked after this progress write; current work still does not claim BakaSU integration or a successful physical boot.


### BakaSU v1.0.0 API mapping — source review
- Mapped pinned v1.0.0 Manual Hook function prototypes for execve pre/post, sys_read, newfstat return, fstat64 return, faccessat/stat (non-SUSFS), and sys_reboot.
- Confirmed reboot handler API is `ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg)` in pinned `kernel/supercall/supercall.c`.
- Updated `docs/BAKASU-6.12-INTEGRATION.md` (commit `fff ded490e3b4735c35cae78cef229b5acf0aca5`) with these exact APIs and call-site constraints.
- Still no kernel hook code has been inserted. Next step is to implement each call site with proper conditional guards and compile the BakaSU-enabled branch; do not claim BakaSU support yet.


Main HEAD immediately before this final progress sync: `4d3705b8fdb50b64ba23e8c4da26b76705eb70fd`.

- Actions run 51209714353 wall time: 23m 29s (00:35:29Z–00:58:58Z); conclusion success. This is one measurement, not proof of a warm-cache speedup.


## 2026-12-23 — continuation review and isolated BakaSU work branch

### Repository state checked
- Verified `main` HEAD is `d46f70ce703b1c81abb7a5f449a9c3c74707c4c9`; this supersedes the stale HEAD notes above.
- Created isolated branch `work/bakasu-v1.0.0-integration` from that exact main HEAD. BakaSU work will be staged here rather than mixing unverified syscall hooks into the mainline boot experiment.
- Re-read the beryllium config fragments and confirmed they explicitly label themselves preliminary/experimental, not a complete bootable device configuration. They enable a small set of generic/QCOM/DRM services only; this is not sufficient evidence of a production SDM845 vendor-compatible config.
- Re-read the BakaSU v1.0.0 integration plan and current source paths. The required hook sites are not yet patched.

### Newly recorded blockers (do not bypass)
- `fs/stat.c` has multiple native and compat syscall layouts. The compat stat64 pointer type and exact BakaSU v1.0.0 expectation must be reconciled before adding any cast or hook. No speculative pointer cast is acceptable.
- The existing CI workflow builds an experimental kernel Image/Image.gz and EBBG/Tianma DTBs only. It does not package a boot.img/AnyKernel ZIP and cannot prove the ROM's boot header, ramdisk, cmdline, DTBO, reserved-memory map, or vendor ABI are compatible.
- No boot-stage evidence from physical POCO F1 is available in this run. Logo, bootanimation, and homescreen gates remain unverified.

### Work performed in this continuation
- Opened the isolated BakaSU integration branch at `work/bakasu-v1.0.0-integration`.
- Confirmed the exact selected BakaSU pin remains v1.0.0 / `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`.
- No unsafe syscall hook patch or boot packaging change was committed: the compat stat ABI and device boot-chain inputs are still unresolved. This is an explicit hold point, not a claim of completion.

### Next implementation gates
1. Inspect pinned BakaSU v1.0.0 checker and declarations alongside every target syscall implementation, including native/compat stat paths; implement only after pointer/ABI matching is exact.
2. Add BakaSU source via immutable SHA on the isolated branch, run its own manual-hook checker, resolve Kconfig, then compile the BakaSU-enabled Image.
3. Build a real device config by comparing the known-good ROM's boot image, ramdisk/fstab/cmdline, DTB/DTBO and vendor interface. Do not guess missing files.
4. Only after those checks, create a matched boot package and request a device test with pstore/logcat/serial evidence for logo, bootanimation, homescreen and stability.

No README changes.


### BakaSU v1.0.0 source cross-check correction
- Compared the pinned tag's actual `kernel/tools/manual_hook_check.mk` and `kernel/feature/sucompat.h` against the current integration notes and official manual integration reference.
- Corrected the post-exec API note: v1.0.0 uses `ksu_handle_post_execve_common(...)` as the post hook paired with the `do_execveat_common` path; do not invent/use a `ksu_handle_post_execveat` symbol.
- Confirmed the v1.0.0 checker unconditionally searches for `ksu_handle_fstat64_ret` in `fs/stat.c`, even though the real fstat64 call site must still be guarded to the ABI that exists in this arm64/compat configuration.
- Confirmed the checker also requires `ksu_handle_faccessat`, `ksu_handle_stat`, `ksu_handle_newfstat_ret`, and the reboot hook in their respective source files. It rejects deprecated exec hook names.
- Updated `docs/BAKASU-6.12-INTEGRATION.md` in commit `f90e0c9fa34d3db5899fc04ae3489c036f692b8a` to correct the API mapping. This is documentation correction only; hook code remains unimplemented pending complete source/ABI review.


## 2026-12-23 — continued BakaSU source audit

### Completed in this continuation
- Re-checked the current mainline and isolated work branch. Main remains at `d46f70ce703b1c81abb7a5f449a9c3c74707c4c9`; work branch now contains the prior docs and this audit.
- Inspected the exact pinned BakaSU v1.0.0 `kernel/setup.sh`. Its normal setup path performs a floating `git pull`; do not use it unchanged for a reproducible kernel build. CI integration must clone and checkout the immutable SHA directly, then wire the source tree.
- Confirmed `ksu_handle_setresuid(uid_t, uid_t, uid_t)` is defined in `kernel/hook/setuid_hook.c`; hook belongs in `__sys_setresuid` so common helper callers are covered.
- Confirmed the pre-exec `ksu_handle_execveat(int *, struct filename **, void *, void *, int *)` and post-exec `ksu_handle_post_execve_common(int *, const char **, void *, void *, int *, int *)` implementations in pinned v1.0.0 source.
- Confirmed non-SUSFS `ksu_handle_faccessat` and `ksu_handle_stat` take `const char __user **` filename pointers.
- Confirmed the v1.0.0 manual checker requires `ksu_handle_input_handle_event` in `drivers/input/input.c` unless the auto input hook is enabled. This does not require touching FTS/NVT panel drivers.
- Updated `docs/BAKASU-6.12-INTEGRATION.md` in commit `002789739c9710252c9855a4465df54bb024e299`.

### Still not done
- BakaSU source has not yet been wired into the kernel build tree; no CONFIG_KSU build has run.
- Manual hook code for sys_read, stat return hooks, reboot, input, and exec/setresuid call sites has not been patched. The compat stat64 ABI still needs exact source matching.
- No successful BakaSU manager detection or root shell test.
- Device configuration and boot chain remain experimental. No matched boot.img/DTBO package, no POCO logo/bootanimation/homescreen evidence.
- Current branch has documentation/source audit changes only; no claim of functional root or boot readiness.

### Next exact implementation order
1. Finish matching the remaining five BakaSU handler prototypes/semantics to Linux 6.12 call sites, including native and compat stat return paths.
2. Add pinned source by exact SHA with deterministic CI wiring; enable `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`, disable incompatible auto setuid/initrc hooks for 6.12, and choose input hook strategy deliberately.
3. Patch hooks in the isolated branch, pass BakaSU's own manual checker, resolve config, and compile the BakaSU-enabled Image.
4. Only after the device config/boot-chain inputs are matched, build a test boot package and verify physical POCO F1 boot stages through homescreen.

No README changes.


## 2026-12-23 — continuation: exact BakaSU call-site review

### Work completed
- Re-checked the isolated branch head before editing: `73f249bf6fde0b09bfe1cac7aeca9c64b1cb9aa2`. Mainline remains separate; no README edit was made.
- Compared the pinned BakaSU v1.0.0 runtime implementation and manual-hook checker with SynThink Linux 6.12 source call sites.
- Confirmed `__sys_setresuid()` is the correct shared setresuid hook location; the syscall wrapper only delegates to it.
- Confirmed the native read syscall delegates to `ksys_read()`; the BakaSU handler expects addresses of mutable local buffer/count arguments. Compat read handling must be preserved.
- Confirmed stat.c contains conditional native and compat syscall paths. BakaSU's fstat64 return handler is itself guarded by `__ARCH_WANT_STAT64 || __ARCH_WANT_COMPAT_STAT64`; do not add unconditional calls or guessed pointer casts. Return-hook placement must follow successful copyout semantics.
- Confirmed reboot syscall argument is a local `void __user *arg`; BakaSU's handler expects its address (`void __user **`).
- Confirmed BakaSU's manual input hook belongs at the public `input_event()` entry point unless auto input hook is enabled. Avoid hooking the lower-level helper used by internal repeat/release paths; no FTS/NVT panel code needs to change.
- Updated `docs/BAKASU-6.12-INTEGRATION.md` in commit `6893ac530d2260eaac9e7a355c6e01bc8b65c980` with these source findings.

### Still not done / release blockers
- BakaSU v1.0.0 source is still not wired into Kbuild; no `CONFIG_KSU` build has run.
- Hook declarations/include path and complete stat native/compat return-path semantics are not yet fully resolved. No hook code was inserted in this pass; no checker/build pass is claimed.
- The existing CI still produces experimental Image/Image.gz and DTBs only. There is no matched boot.img/AnyKernel package or validated boot chain.
- No physical POCO F1 boot evidence exists for any stage. POCO logo, bootanimation, interactive homescreen, and stability are all unverified. Do not flash the experimental artifacts as a release.

### Next implementation sequence
1. Resolve BakaSU header inclusion/declarations and map every stat return hook to the exact native/compat syscall copyout path.
2. Add BakaSU by immutable SHA `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac` with deterministic CI wiring; do not use the floating `setup.sh` pull path.
3. Apply hooks on this isolated branch, run BakaSU's own manual-hook checker, resolve the config, then compile and archive a BakaSU-enabled test Image.
4. Keep device boot work gated on the exact known-good ROM boot header, ramdisk/fstab/cmdline, DTB/DTBO, reserved-memory and vendor ABI. Only hardware evidence can close logo → bootanimation → homescreen gates.

No README changes. Mainline is not modified by this isolated BakaSU work.


## 2026-12-23 — CI Action update

- Updated `.github/workflows/beryllium-build-experiment.yml` in commit `88c4128cab7c57ef6d6f85c9dcc0c790a20657d5`.
- Added a separate `bakasu-source-preflight` job. It fetches BakaSU v1.0.0 by immutable SHA `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`, verifies the checkout and required source/checker files, and uploads a readiness report that explicitly distinguishes source availability from kernel hook integration.
- Added the isolated work branch to the workflow push trigger. This commit triggered Actions run `51217604775`: https://github.com/synarwars/SynThink-6.12/actions/runs/51217604775
- At the time of this update, the main kernel `build` job had started and the BakaSU preflight job was queued. Final CI result is pending.
- This workflow change does not yet enable `CONFIG_KSU` or insert manual hooks. It is a reproducible pinned-source CI preflight alongside the existing experimental kernel build, not a working BakaSU kernel build. No flashable artifact or device boot claim is made.
