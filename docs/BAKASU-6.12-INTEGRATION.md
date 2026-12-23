# BakaSU integration plan — Linux 6.12 / beryllium

Status: SOURCE-INTEGRATED AND BUILD-VERIFIED; runtime verification is pending. The pinned v1.0.0 submodule is wired into the build, the beryllium fragment enables built-in KSU Manual Hook, and the main build completed with the BakaSU objects and hook checker. Manager detection, root-shell behavior and boot stability remain unverified on hardware.

## Source pin and method
- BakaSU repository: https://github.com/Baka-SU/BakaSU
- Required release: `v1.0.0`
- Exact immutable tag target: `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`
- Release page: https://github.com/Baka-SU/BakaSU/releases/tag/v1.0.0
- Do not substitute the previously inspected `ed005f8...` commit or floating `main`.
- Upstream build guide: https://bakasu.org/guide/build
- Manual hook reference: https://bakasu.org/guide/manual-integrate
- Target is a non-GKI Qualcomm SDM845 kernel. Use `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y`; do not select Tracepoint Syscall Redirect.
- Linux 6.12 is newer than 6.8. The BakaSU LSM auto setresuid and auto initrc-read hooks are not valid for this version. They must be disabled and the manual hooks inserted at the correct call sites.
- The input hook can use BakaSU's input_handler integration (`CONFIG_KSU_MANUAL_HOOK_AUTO_INPUT_HOOK=y`) only while the core input handler remains compatible. It must be checked at build time.
- Do not enable SUSFS in this non-GKI port as a shortcut. BakaSU's guide says non-GKI SUSFS requires a separately matched manual backport.

## Required manual hook checklist
- [ ] `kernel/sys.c`: `ksu_handle_setresuid` inside `__sys_setresuid`.
- [ ] `fs/read_write.c`: `ksu_handle_sys_read` in `SYSCALL_DEFINE3(read, ...)`, guarded by `ksu_init_rc_hook`.
- [ ] `fs/exec.c`: pre/post `ksu_handle_execveat` hooks in `do_execveat_common`; post-hook must run on every return path.
- [ ] `fs/open.c`: `ksu_handle_faccessat` in the syscall wrapper.
- [ ] `fs/stat.c`: stat path hook and return hooks for newfstat/fstat variants, following the current BakaSU reference.
- [ ] `kernel/reboot.c`: `ksu_handle_sys_reboot` in `SYSCALL_DEFINE4(reboot, ...)`; the 6.12 source contains this exact syscall entry point (do not hook `kernel_restart()` or power-off helpers).
- [ ] Confirm BakaSU's compile-time manual-hook checker passes.
- [ ] Enable `CONFIG_KALLSYMS_ALL=y` for the first BakaSU test build to satisfy the documented static-symbol visibility path, then verify the resolved config.
- [ ] Build BakaSU as a separate test artifact; do not combine first integration attempt with boot-chain changes.

## Current source inspection
- `kernel/sys.c` contains `__sys_setresuid` and `SYSCALL_DEFINE3(setresuid)`.
- `fs/read_write.c` contains `ksys_read` and `SYSCALL_DEFINE3(read)`.
- `fs/exec.c` contains `do_execveat_common` and a shared `out_ret` label; patch must preserve post-hook coverage for all exits.
- `fs/open.c` contains `SYSCALL_DEFINE3(faccessat)`.
- `fs/stat.c` contains `newfstatat`, `newfstat`, and conditional 64-bit compatibility functions.
- Confirmed `kernel/reboot.c` has `SYSCALL_DEFINE4(reboot, ...)`; this is the required syscall entry point.
- BakaSU v1.0.0 `kernel/tools/manual_hook_check.mk` requires hook names in `kernel/sys.c`, `fs/read_write.c`, `fs/exec.c`, `fs/open.c`, `fs/stat.c`, and `kernel/reboot.c`; it rejects legacy `ksu_handle_execve`/`ksu_handle_post_execve` names.
- Matched key hook APIs against the pinned v1.0.0 source:
  - `ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags)`
  - `ksu_handle_post_execve_common(int *fd, const char **filename, void *argv, void *envp, int *flags, int *retval)`
  - `ksu_handle_sys_read(unsigned int fd, char __user **buf_ptr, size_t *count_ptr)`
  - `ksu_handle_newfstat_ret(unsigned int *fd, struct stat __user **statbuf_ptr)`
  - `ksu_handle_fstat64_ret(unsigned long *fd, struct stat64 __user **statbuf_ptr)` when the compat stat64 ABI is enabled.
  - For non-SUSFS Manual Hook mode, `ksu_handle_faccessat` and `ksu_handle_stat` take user filename pointers (not `struct filename **`).
  - `ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg)` is implemented in the pinned `kernel/supercall/supercall.c`.
- The pre/post exec hook must wrap `do_execveat_common`; post hook must run on every exit path at the shared return label before the filename is released. The reboot hook must be inserted into `SYSCALL_DEFINE4(reboot, ...)`, not restart helpers.
- Do not copy current `main`-branch snippets into the pinned release without verification.

## Acceptance criteria
1. Hook patch applies cleanly to the pinned SynThink source.
2. BakaSU Kconfig resolves to built-in KSU + Manual Hook with auto setresuid and auto initrc hooks disabled.
3. BakaSU's own hook checker passes and kernel build succeeds.
4. Device boots through POCO logo, bootanimation, and interactive homescreen.
5. BakaSU Manager detects the kernel and root shell works on the POCO F1.
6. Reboot, SELinux enforcing, app launch, input, and normal Android services remain functional.

A successful compile is not evidence of root operation or device bootability.


## Main-branch audit — 2026-12-23
- CI run 51217604775 completed successfully on the isolated work branch: source preflight and experimental kernel build both passed. This is not a BakaSU-enabled build.
- The same pinned-source preflight is now being tracked on main so future main changes report the exact v1.0.0 pin and the current hook-marker readiness without silently claiming integration.
- Rechecked the pinned checker: Linux 6.12 requires manual setresuid and sys_read hooks (the automatic LSM paths are rejected at >=6.8); input may use BakaSU's input_handler auto hook if its integration remains enabled. Manual exec hook marker names are execveat and post_execve_common, not the obsolete post_execveat name.
- Current source audit on main: setresuid, sys_read, execveat/post_execve_common, faccessat, stat/return hooks, and reboot hooks have not been added yet. Keep CONFIG_KSU disabled until the full patch is implemented and the pinned checker passes.
- The exact reboot syscall entry is available in kernel/reboot.c; the reboot hook must be wired to that syscall, not restart/poweroff helpers.
- Do not package or flash a boot image until the known-good ROM boot header/ramdisk/DTB/DTBO and first-stage mount behavior are matched.


## Input hook and build-trigger audit — 2026-12-23
- The pinned BakaSU v1.0.0 checker also requires `ksu_handle_input_handle_event` in `drivers/input/input.c` unless BakaSU's automatic input-handler hook is explicitly enabled. The main preflight now checks this marker.
- Main CI path filters now include kernel, fs, input, include, and Qualcomm beryllium DTS source changes so future hook and device-tree commits trigger validation.
- The current main source does not yet contain the input hook or the other mandatory manual hooks. This is a blocker, not a successful integration.


## 2026-12-23 — build integration status correction

- Main CI run [51281459624](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459624) compiled the KernelSU/BakaSU object tree with `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y` and `CONFIG_KSU_MANUAL_HOOK_AUTO_INPUT_HOOK=y`. The build log includes `drivers/kernelsu/hook/setuid_hook.o` and the core KSU objects. Earlier statements that no BakaSU code was integrated are superseded.
- The separate source-preflight job checked the pinned source SHA and presence of manual-hook marker strings, but its marker list currently expects `ksu_handle_post_execveat`. The API mapping above identifies `ksu_handle_post_execve_common` for the pinned v1.0.0 post-exec hook. A simple grep marker is not sufficient to prove API correctness.
- Immediate blocker: inspect the exact pinned v1.0.0 declarations and reconcile `fs/exec.c` pre/post hook call sites, types, and every return path. Update the preflight to validate the exact expected symbol and signature, then rerun the BakaSU checker/build.
- Build success is compile evidence only. Manager detection, root-shell `su`, SELinux enforcing, app launch, input and reboot still require on-device validation after baseline boot.
- Do not claim BakaSU support complete until the source-specific checker, build and device runtime gates all pass.

## 2026-12-23 — pinned v1.0.0 post-exec API reconciliation

- Re-read the exact immutable v1.0.0 source at `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`, specifically `kernel/feature/sucompat.c` and `kernel/tools/manual_hook_check.mk`.
- Correction: the pinned v1.0.0 source DOES expose `ksu_handle_post_execveat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags, int *retval)`, which delegates internally to `ksu_handle_post_execve_common`. The existing SynThink `fs/exec.c` declaration and call to `ksu_handle_post_execveat` therefore match the pinned public manual-hook wrapper. The earlier concern that the kernel must call `ksu_handle_post_execve_common` directly was incorrect.
- The pinned checker requires the `ksu_handle_execveat` marker and rejects obsolete whole-word `ksu_handle_execve` / `ksu_handle_post_execve` names; it does not independently assert the post-hook marker. SynThink's own preflight currently checks `ksu_handle_post_execveat`, and the source call is present at the shared `out_ret` label before `putname(filename)`, covering the function's normal return paths after the early IS_ERR guard.
- BakaSU source preflight and compilation passed in run [51281459624](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459624). This closes the previously raised name-mismatch concern for the pinned wrapper, but runtime support remains unverified until device boot, Manager detection and `su` tests pass.


## 2026-12-23 — current main build and hook-site audit

- Main run [51283402261](https://github.com/synarwars/SynThink-6.12/actions/runs/51283402261) completed successfully after the reserved-memory validator correction. The BakaSU preflight and kernel build jobs both passed.
- Rechecked the current main source call sites: setresuid in `kernel/sys.c`; init-rc read in `fs/read_write.c`; execveat and post-execveat in `fs/exec.c`; faccessat in `fs/open.c`; stat/newfstat/fstat64 return hooks in `fs/stat.c`; and sys_reboot in `kernel/reboot.c`.
- The input event hook is not a direct call in `drivers/input/input.c`; the current config explicitly selects BakaSU's automatic input-handler hook via `CONFIG_KSU_MANUAL_HOOK_AUTO_INPUT_HOOK=y`. Keep this distinction explicit in future audits.
- The current build's successful completion is compile/checker evidence only. It does not establish that the kernel boots, that BakaSU Manager recognizes it, or that `su` works under the ROM's SELinux policy.
- Remaining runtime gates: POCO logo -> bootanimation -> interactive homescreen, Manager detection, root-shell test, SELinux enforcing, app launch/input, and reboot behavior. Do not label BakaSU support production-ready until these pass on device.
