# BakaSU integration plan — Linux 6.12 / beryllium

Status: NOT INTEGRATED; v1.0.0 is pinned and source-specific hook requirements are being prepared. Implementation and device verification are pending.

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
  - `ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags)` is the pre-exec hook.
  - The pinned v1.0.0 integration reference uses `ksu_handle_post_execve_common(int *fd, const char **filename, void *argv, void *envp, int *flags, int *retval)` for the post-exec path; do not assume a `ksu_handle_post_execveat` API. Verify the exact common-hook call and filename lifetime against the v1.0.0 source before patching.
  - `ksu_handle_sys_read(unsigned int fd, char __user **buf_ptr, size_t *count_ptr)`
  - `ksu_handle_newfstat_ret(unsigned int *fd, struct stat __user **statbuf_ptr)`
  - `ksu_handle_fstat64_ret(unsigned long *fd, struct stat64 __user **statbuf_ptr)`; the pinned v1.0.0 checker searches for this hook name in `fs/stat.c` unconditionally, while the actual call site must be guarded to match the architecture's available stat64 ABI.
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


## Additional v1.0.0 source audit (2026-12-23)

### Integration script handling
- Inspected `kernel/setup.sh` at the exact selected commit. Its normal path clones the repository, performs `git pull`, and checks out a supplied ref afterward. Do not run this script as-is in CI for a reproducible release; prepare a clone and checkout the immutable SHA directly, then wire the driver symlink/Kconfig/Makefile entries explicitly.
- The exact immutable source remains `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`.

### Confirmed API detail
- `kernel/hook/setuid_hook.c` defines `ksu_handle_setresuid(uid_t ruid, uid_t euid, uid_t suid)`; its manual hook must be called in `__sys_setresuid`, not the syscall wrapper, so callers through the common helper are covered.
- `kernel/feature/sucompat.c` defines `ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags)` and `ksu_handle_post_execve_common(int *fd, const char **filename, void *argv, void *envp, int *flags, int *retval)`. The post handler is not a separate execveat symbol in the public non-SUSFS path.
- Non-SUSFS declarations for `ksu_handle_faccessat` and `ksu_handle_stat` take `const char __user **` filename pointers. This matters because the beryllium target is not being built with SUSFS.
- The manual checker also requires `ksu_handle_input_handle_event` in `drivers/input/input.c` unless `CONFIG_KSU_MANUAL_HOOK_AUTO_INPUT_HOOK=y`; this is a separate hook from touch-panel driver code. Do not change FTS/NVT panel drivers to satisfy it.

### Remaining API/source checks before patching
- Need to inspect the exact v1.0.0 declarations and implementation for `ksu_handle_sys_read`, `ksu_handle_newfstat_ret`, `ksu_handle_fstat64_ret`, `ksu_handle_sys_reboot`, and `ksu_handle_input_handle_event` and compare each with the exact 6.12 function signatures/return paths.
- In particular, the arm64 compat stat ABI must be identified before selecting the fstat64 hook site. The checker’s textual requirement is not permission to add a mismatched pointer cast.
- No source integration or kernel hook code is claimed complete by this audit.


## 2026-12-23 — Linux 6.12 call-site cross-check

The following call-site shapes were checked in the current SynThink `main` source against the pinned BakaSU v1.0.0 implementation/checker. This is an audit record, not a claim that hooks have been applied:

- `kernel/sys.c`: `__sys_setresuid(uid_t, uid_t, uid_t)` is the shared helper and the syscall wrapper delegates to it. Keep the manual setresuid hook in the helper, not only in `SYSCALL_DEFINE3(setresuid)`.
- `fs/read_write.c`: native `SYSCALL_DEFINE3(read, unsigned int fd, char __user *buf, size_t count)` currently delegates straight to `ksys_read(fd, buf, count)`. The BakaSU handler takes addresses of mutable local `buf` and `count`; patching must preserve the syscall's return behavior and separately account for compat dispatch.
- `fs/stat.c`: native `newfstatat` is conditional; legacy `stat64`, `fstat64`, and `fstatat64` are present under architecture guards, while compat `newfstatat` is separately defined. Pinned BakaSU implements `ksu_handle_fstat64_ret` only under `__ARCH_WANT_STAT64 || __ARCH_WANT_COMPAT_STAT64`. The actual hook must be placed only in the matching ABI path(s); no cast or unconditional call is approved. The return handlers must only be invoked after successful copyout / at the exact return semantics expected by BakaSU.
- `kernel/reboot.c`: the 6.12 syscall signature is `SYSCALL_DEFINE4(reboot, int magic1, int magic2, unsigned int cmd, void __user *arg)`; the BakaSU handler takes `void __user **arg`, so pass the address of the local argument pointer, not the pointer value.
- `drivers/input/input.c`: BakaSU's checker requires the handler in this file unless its auto input handler is selected. The public manual integration location is `input_event()`; do not put this in `input_handle_event()` indiscriminately, because that helper is also used by internal repeat/release paths. FTS/NVT panel drivers remain out of scope.
- The exact pinned runtime implementation confirms the handler definitions for sys_read, newfstat return, fstat64 return, and input event. The fstat64 implementation itself is compiled only for the matching stat64 ABI macros.

### Remaining blockers before source patch
- The target source still needs the precise include/declaration route for all BakaSU hook functions and the complete stat return-path analysis, including compat ABI selection.
- The v1.0.0 manual checker must be run against the integrated source tree after hook insertion; merely satisfying grep markers is not sufficient.
- No BakaSU source has been wired into Kbuild and no hook code has been committed as part of this audit.
