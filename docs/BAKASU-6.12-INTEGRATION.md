# BakaSU integration plan — Linux 6.12 / beryllium

Status: NOT INTEGRATED; implementation and device verification are pending.

## Source pin and method
- BakaSU repository: https://github.com/Baka-SU/BakaSU
- Inspected pin: `ed005f8dd0eef218ec2b8b7f06a22004797a9c09`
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
- [ ] `kernel/reboot.c`: `ksu_handle_sys_reboot` in the reboot syscall (locate and validate exact syscall implementation in this 6.12 source before patching).
- [ ] Confirm BakaSU's compile-time manual-hook checker passes.
- [ ] Enable `CONFIG_KALLSYMS_ALL=y` for the first BakaSU test build to satisfy the documented static-symbol visibility path, then verify the resolved config.
- [ ] Build BakaSU as a separate test artifact; do not combine first integration attempt with boot-chain changes.

## Current source inspection
- `kernel/sys.c` contains `__sys_setresuid` and `SYSCALL_DEFINE3(setresuid)`.
- `fs/read_write.c` contains `ksys_read` and `SYSCALL_DEFINE3(read)`.
- `fs/exec.c` contains `do_execveat_common` and a shared `out_ret` label; patch must preserve post-hook coverage for all exits.
- `fs/open.c` contains `SYSCALL_DEFINE3(faccessat)`.
- `fs/stat.c` contains `newfstatat`, `newfstat`, and conditional 64-bit compatibility functions.
- The exact reboot syscall location/signature has not yet been verified; do not assume the generic power-off/restart helper is the syscall entry point.

## Acceptance criteria
1. Hook patch applies cleanly to the pinned SynThink source.
2. BakaSU Kconfig resolves to built-in KSU + Manual Hook with auto setresuid and auto initrc hooks disabled.
3. BakaSU's own hook checker passes and kernel build succeeds.
4. Device boots through POCO logo, bootanimation, and interactive homescreen.
5. BakaSU Manager detects the kernel and root shell works on the POCO F1.
6. Reboot, SELinux enforcing, app launch, input, and normal Android services remain functional.

A successful compile is not evidence of root operation or device bootability.
