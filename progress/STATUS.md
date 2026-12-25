# SynThink-6.12 — working progress

## 2026-12-25 03:45 UTC — latest CI failure and display-validator correction

- Latest completed full build at this checkpoint: [run 51703281926](https://github.com/synarwars/SynThink-6.12/actions/runs/51703281926), FAILED during compiled-DTB artifact validation; kernel Image, Image.gz, both panel DTB sets and appended multi-FDT payloads had already been generated. AnyKernel ZIP packaging was skipped.
- Exact failure: validator searched compiled/decompiled DTS text for source label syntax `memory-region = <&cont_splash_mem>`. The DTS label is not preserved as text in a compiled DTB; the property is represented by a numeric phandle. This was a validator defect, not evidence that the DPU node lacks the property.
- Source DTS currently places `memory-region = <&cont_splash_mem>` on `&mdss_mdp`, which is the SDM845 `display-controller@ae01000` node. The framebuffer reserved-memory node is `framebuffer@9d400000`.
- Corrected `scripts/validate-beryllium-artifacts.py` to validate the compiled phandle relationship from `display-controller@ae01000:memory-region` to `framebuffer@9d400000:phandle`, rather than comparing a source-level label string. Commits: `a56cc0a7a632d1f55b3d724db98f03c814bc7523` and regex correction `0aaf2bd0615f263b3de5c85ea6812b72993e0d30`.
- CI was automatically triggered by the script changes: [run 51718968320](https://github.com/synarwars/SynThink-6.12/actions/runs/51718968320) and [run 51718982275](https://github.com/synarwars/SynThink-6.12/actions/runs/51718982275). At the time of this note, neither has a completed successful result; inspect the newest run before proceeding.
- Display/bootanimation remains NOT VERIFIED. Passing a DTB phandle gate only proves the reserved-memory reference is encoded; it does not prove DPU probe, DSI panel init, backlight, framebuffer handoff, SurfaceFlinger/HWC/Gralloc compatibility, Android bootanimation scanout or homescreen.
- Full feature-coverage audit is recorded in `progress/CI-CONTINUATION-2026-12-23.md` (entry dated 2026-12-25). Important outstanding gaps: ZRAM/swap not explicitly selected; audio/radio/camera stacks not fully implemented/verified; module ZIP currently stages only `msm_kgsl.ko` despite a larger compiled module inventory; GPU ownership and Android userspace ABI still need device validation; FTS/NVT compile probes do not prove I2C/IRQ/reset/gesture runtime.
- Do not flash or declare complete until clean full CI, full installer/module/firmware audit, target ROM display ABI checks, and physical milestones POCO logo -> Android bootanimation -> interactive homescreen are evidenced. README remains untouched.

Last checked: 2026-12-23 (UTC)
Repository: https://github.com/synarwars/SynThink-6.12
Branch: `main` only
Target: POCO F1 (beryllium), Android ROM with known-good Linux 4.9.337-Chimera boot environment.

## Current authoritative status — supersedes older notes below

### Completed in source and CI
- Linux 6.12.123 source tree and beryllium experimental build workflow are present on `main`.
- Full build [51311375253](https://github.com/synarwars/SynThink-6.12/actions/runs/51311375253) passed kernel Image/Image.gz, both Tianma + EBBG DTBs, resolved config checks, compiled-DTB board/display/reserved-memory validation, and BakaSU v1.0.0 preflight.
- Artifact [17653478139](https://github.com/synarwars/SynThink-6.12/actions/runs/51311375253/artifacts/17653478139) is a validated Image/config/DTB bundle from before appended-DTB generation was added. It is still not a ROM-matched boot.img and not for flashing.
- BakaSU v1.0.0 is pinned at `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`; manual-hook source preflight and KernelSU object compilation pass. Manager detection, `su`, SELinux runtime and reboot remain untested on device.
- Shared Novatek driver has NT11205 and NT36672A match data; duplicate standalone driver was removed and shared driver compiles. SE14/I2C14 remains disabled pending verified mux/IRQ/reset/rail settings.
- Qualcomm KGSL candidate passed full Linux 6.12 build, Module.symvers generation, external module compile, MODPOST and .ko link in [51311375306](https://github.com/synarwars/SynThink-6.12/actions/runs/51311375306). This is compile/link only, not a production driver integration or runtime GPU result.
- Added `scripts/append-beryllium-dtb.py` and wired it into CI in commit `46506243e5971bce71dc6fa7ba9ea17b08588f17`. It generates one-DTB payloads in the observed ROM format: `Image.gz-dtb` (Tianma primary), `Image.gz-dtb-tianma`, and `Image.gz-dtb-ebbg`.

### Latest completed CI
- Full build [51312022597](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597) passed the appended-DTB assembler and updated artifact validator; BakaSU source preflight also passed. The log confirms Image (40,862,208 bytes), Image.gz (15,505,335 bytes), Tianma Image.gz-dtb (15,610,043 bytes; SHA-256 a142e4acb2585b523b50c356bd1a1303324f67d6c76076c51a40d8f468d97d49), and EBBG Image.gz-dtb (15,610,019 bytes; SHA-256 cb23c6fff790bed913cc3fba52e5882982705e79e3939963236e03b24fc3d435) were generated and validated.
- Artifact [17654406287](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597/artifacts/17654406287) SHA-256: `212b1da7e750222f1509d2d36c62e69d723a7a25849c231c2ae2e59b7c36c8b0`. It contains raw/compressed kernel, both DTBs, and three appended-DTB payloads.
- KGSL probe [51312022545](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022545) passed full kernel build, Module.symvers, external module compile, MODPOST and .ko link. The pinned candidate is Qualcomm KGSL commit 9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473; this remains isolated external-module validation, not production integration or runtime proof.
- Boot-base reference audit [51312452610](https://github.com/synarwars/SynThink-6.12/actions/runs/51312452610) passed. None of the SynThink-5.4 release boot images matches the exact live-ROM ramdisk, so they are not substituted.
- Next step is a controlled physical boot test of the locally repacked candidate while preserving the original boot/recovery path.

### Not done / not verified
- A 64 MiB Android boot-header-v1 candidate has now been locally repacked from the exact supplied live-ROM boot.img using the CI Tianma Image.gz-dtb. Header, boot ID, 64 MiB bound, original ramdisk SHA and full cmdline all verify. Candidate SHA-256: `3997d41dbbf042616599b382cec6a1ce2c87102754d16b87465b919c7985ae1c`. It is not a CI artifact and is not device-boot-validated; no flashable ZIP/release is approved.
- No 6.12 hardware evidence yet for POCO logo -> Android bootanimation -> interactive homescreen. The candidate has not been booted on the phone; CI and static repack checks cannot prove this.
- GPU ownership is unresolved: DRM/MSM and KGSL both match the GPU compatible; production KGSL remains disabled until a single-owner design and Android KGSL UAPI compatibility are proven.
- Touchscreen DT activation remains gated on live SE14 mux, IRQ trigger, reset polarity, rails and controller firmware/chip identity.
- Wi-Fi, Bluetooth, audio, modem, IPA, Venus/video, camera sensor/module mapping, USB host/OTG, charger, suspend and runtime thermal behavior need ROM/vendor/device verification.
- No measured scroll/frame-pacing baseline exists; no OC or performance tweak should be applied before stable boot and thermal/frequency measurements.
- Preserve current known-good boot/recovery path. Experimental artifacts must not be flashed as a finished kernel.

### Immediate engineering order
1. Complete current CI validation and fix any failing board/display assertions before changing device configuration.
2. Resolve GPU driver ownership using the target ROM's actual KGSL UAPI and graphics userspace.
3. Reproduce the locally inspected header-v1 repack as a deterministic CI artifact from the exact ROM boot base and the validated Tianma payload; assert preserved header fields, ramdisk/cmdline hashes, and 64 MiB partition bound before considering a controlled device test.
4. Verify firmware/module/userspace coverage for each peripheral without enabling speculative drivers.
5. Perform controlled hardware boot tests with pstore/serial/logcat and record each stage independently.
6. Only after stable homescreen boot, measure scrolling stutter, CPU/GPU behavior and thermal limits before tuning.

README is intentionally untouched. Detailed records continue below as historical checkpoints; newer entries supersede older status statements.

### BakaSU implementation detail checked
- The official BakaSU v1.0.0 manual-hook checker now passes on the pinned source in the latest completed full build; KernelSU objects compile. Do not mark root support runtime-complete until Manager detection, `su`, SELinux enforcing, input hooks and reboot behavior are tested on POCO F1.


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


## 2026-12-23 — main-branch continuation and CI result
- The previous CI run 51217604775 completed with conclusion SUCCESS. Both `bakasu-source-preflight` and the existing experimental kernel build jobs passed. This confirms the pinned source checkout and the existing Image/Image.gz/DTB build path only; it does not mean BakaSU was integrated or that a device boot succeeded.
- Main remains the active development branch. The isolated experiment branch is not the continuation target.
- Added the pinned BakaSU v1.0.0 source/hook-readiness preflight to the main workflow. It records missing hook markers in an artifact while explicitly keeping KSU disabled; this is an audit gate, not a root-support claim.
- Re-audited the pinned v1.0.0 checker against Linux 6.12 source. The manual setresuid and sys_read hooks are mandatory because automatic LSM hooks are unsupported at >=6.8. The exec hook must use execveat + post_execve_common names. No hook implementation has been merged yet.
- Still open: complete BakaSU source integration and all required manual hooks; CONFIG_KSU-enabled compile; KSU Manager/root-shell test; production beryllium config; live DT/DTBO/reserved-memory and display-handoff match; boot image/ramdisk compatibility; actual POCO logo -> bootanimation -> interactive homescreen hardware test; peripheral/stability/stutter measurements.
- No README changes. No flashable package is approved. Do not report boot success without device evidence.

- CI workflow review found and corrected a report-formatting escape in the new preflight step (commit 5a8db725fb72e655971719402e4ee37ce3ce89c1). A fresh main-branch CI run is expected; inspect its report artifact and final conclusion before treating this audit as validated.


## 2026-12-23 — CI result and source-trigger hardening
- Main CI run 51218291459 completed SUCCESS: both `bakasu-source-preflight` and `build` jobs passed. Artifacts: BakaSU preflight 17615261923 and experimental kernel output 17614858720.
- Read the preflight job log: all nine currently audited syscall/file hooks are MISSING. BakaSU is therefore not integrated; `CONFIG_KSU` remains disabled. The successful preflight means only the pinned v1.0.0 source checkout and report generation succeeded.
- Added the missing input-event manual-hook marker to the preflight audit (`drivers/input/input.c:ksu_handle_input_handle_event`).
- Expanded the main CI path filter to run when kernel, fs, input, include, or Qualcomm beryllium DTS sources change. This prevents source-level integration commits from bypassing the build workflow.
- Commit `ccd460d8ee8ac1308d16100cbe262b9ff2ca7cb9` contains the CI trigger and input-hook audit update; a new main CI run is triggered by this commit.
- Still open: actual BakaSU source import/Kbuild wiring; all manual hook implementations and checker pass; KSU-enabled build; Manager/root-shell verification; production config and vendor ABI; matched boot image/ramdisk/DTB/DTBO; hardware validation through POCO logo, bootanimation and homescreen. Do not flash current experimental artifact.
- No README changes.


## 2026-12-23 — boot evidence tooling
- Added `scripts/collect-beryllium-boot-evidence.sh` (commit `b6f4533fb92666c6f117944c01341ec1c835b6f4`). It collects boot-stage properties, logcat, dmesg where permitted, kernel cmdline, uptime and pstore from an adb-connected device; it does not flash or reboot.
- Documented recovery-side pstore collection for failures before Android adb starts, and explicit acceptance criteria beyond the POCO logo: bootanimation, stable display/touch and interactive homescreen.
- CI path filters now include all `scripts/**` changes, so updates to validation/evidence tooling trigger the beryllium workflow.
- Hardware boot remains untested; this tooling cannot itself prove a successful boot.


## 2026-12-23 — user boot baseline and CI repair

### New device evidence (user-supplied; Linux 4.9 working ROM)
- Re-verified uploaded `boot-known-good.img` locally: 64 MiB, SHA-256 `daeabf584cbb0ee332927d84781feed61e5bb18fa76f607f8eb7272ee56064ff`; Android boot magic, header v1, page size 4096, kernel 16,295,881 bytes, ramdisk 1,362,164 bytes.
- User confirmed DTBO symlink resolves to `/dev/block/sde37`, partition size 8 MiB. Full partition dump and 4 KiB header sample are entirely zero; the full dump SHA-256 is `2daeb1f36095b44b318410b3f4e8b5d989dcc7bb023d1426c492dab0a3053e74`. This is an empty partition image, not a valid DTBO payload. Do not fabricate an overlay or conclude the bootloader requires none.
- Live device reports Beryllium MP v2.1 / SDM845, Arrow-v13.1-EXTENDED Android 13; boot partition is `/dev/block/sde45`, 64 MiB. Ramoops node is at base `0xb0000000`, size `0x400000` (4 MiB; decoded from the four big-endian DT cells). Pstore is mounted and empty at capture time.
- Earlier 16 KiB interpretation was wrong: `od -tx4` displayed big-endian cells byte-swapped. The exact matching FDT decodes ramoops size as 4 MiB.

### CI result and repair
- Actions run [51219069517](https://github.com/synarwars/SynThink-6.12/actions/runs/51219069517): kernel `build` job SUCCESS and experimental artifact `17615820693` uploaded; BakaSU preflight FAILED due to an extra shell continuation backslash before the input-hook marker. This is a workflow syntax error, not a kernel compile failure.
- Fixed the continuation in `.github/workflows/beryllium-build-experiment.yml`; the fix triggers a new main-branch CI run. Verify both jobs and the preflight artifact before marking this workflow repair complete.
- BakaSU remains unintegrated: this job only checks pinned v1.0.0 source and hook markers. Do not enable KSU or claim root support yet.

### Still open — boot path
- The user-provided DTBO block partition is zero-filled. Exact bootloader-selected DTB and overlay behavior still need confirmation from the live flattened tree and bootloader evidence; the observed `ro.boot.dtb_idx=-1347440721` is not interpreted yet.
- The prior report of five embedded FDT candidates in the 4.9 kernel image must be independently parsed and mapped to the beryllium board/panel before using any as 6.12 device tree input. Do not assume every FDT candidate is a valid board match.
- No 6.12 boot image/AnyKernel package is approved and no hardware boot has been performed. POCO logo -> bootanimation -> interactive homescreen remains the mandatory acceptance path.
- Next: inspect the repaired CI run; parse/identify all DTBs in the known-good image and compare against live device tree + upstream 6.12 beryllium DTS; complete device config and vendor ABI review before image assembly.
- README remains untouched.


### Embedded DTB comparison update
- Independently decompressed the gzip kernel member in the uploaded 4.9 boot image and parsed the trailing FDT area: five valid DTBs were found (not five random magic matches).
- Candidate index 4 has exact model `Xiaomi Technologies, Inc. Beryllium MP v2.1` and compatible list `qcom,sdm845-mtp, qcom,sdm845, qcom,mtp`, matching the live device tree identity. Candidate 4 SHA-256: `59fe42136f02b9d0fb1048b02053cee3df0dd59147c082769dcbf0b1c1320d5b`.
- The same DTB includes panel definitions for EBBG FT8716/FT8719 and Tianma NT36672A. This is a panel catalogue, not proof of which panel was active; active DSI selection still needs to be decoded from the live tree.
- Added `scripts/extract-beryllium-boot-dtbs.py` for reproducible, read-only extraction and hashing of appended FDTs from Android boot v1 images. User image and extracted binary DTBs remain uncommitted.
- Upstream 6.12 beryllium EBBG DTS declares `ebbg,ft8719`; Tianma DTS declares `tianma,fhd-video` and `novatek,nt36672a`. Common DTS defines reserved-memory entries but currently no matching ramoops node. Do not copy reserved-memory values or panel choice blindly; compare active live-tree references and full region layout first.
- Corrected the ramoops size interpretation: `od -tx4` byte-swapped the big-endian cell on the little-endian host; the actual FDT and live DT decode to 4 MiB.


### Active display identification from matching DTB
- Parsed the active DSI display graph in matching FDT candidate 4, not just printable strings.
- `/soc/qcom,dsi-display@21` carries boolean `qcom,dsi-display-active`, label `dsi_tianma_fhd_nt36672a_video_display`, and `qcom,dsi-panel` phandle `0x36d`.
- Phandle `0x36d` resolves to `/soc/qcom,mdss_dsi_tianma_fhd_nt36672a_video`; model `TIANMA FHD NT36672A VIDEO PANEL`, type `dsi_video_mode`.
- For the user's currently running ArrowOS/beryllium MP v2.1 reference, Tianma NT36672A is therefore the evidence-backed active display target. EBBG FT8716/FT8719 remains an alternate panel variant in the same DTB, not the active panel indicated by this node.
- 6.12 already has a Tianma DTS entry with compatible `tianma,fhd-video` and `novatek,nt36672a`; keep both Tianma and EBBG DTBs built for hardware variants, but prioritize Tianma when matching this user's device. Still verify panel driver/probe and bootloader display handoff on hardware before any boot claim.


### Reserved-memory fix applied to 6.12
- Added the exact downstream `ramdump_fb_region@af000000` reservation (16 MiB, `removed-dma-pool`, `no-map`) and `ramoops@b0000000` reservation (4 MiB) to `sdm845-xiaomi-beryllium-common.dtsi`, matching the model-matched working FDT.
- Matched ramoops buffer properties: record 256 KiB, console 256 KiB, ftrace 256 KiB, pmsg 2 MiB, ECC 0. The ramdump framebuffer region ends at the ramoops base; no overlap.
- Enabled `CONFIG_PSTORE`, `CONFIG_PSTORE_CONSOLE`, `CONFIG_PSTORE_PMSG`, `CONFIG_PSTORE_RAM`, and `CONFIG_PSTORE_COMPRESS` in the preliminary beryllium config so 6.12 can expose crash evidence like the working 4.9 kernel.
- These source/config changes are now on main and trigger a new compile/DTB validation run. This is not yet hardware validation; confirm the reserved-memory nodes survive the compiled DTB and that pstore registers on device.


### Bootloader board-selection cross-check
- Matching FDT candidate 4 contains `qcom,board-id=<69 0>` and `qcom,msm-id=<321 0x20001>`; these match the existing 6.12 common DTS root properties exactly.
- Live `ro.boot.dtb_idx=-1347440721` converts to unsigned `0xafafafaf`; do not interpret it as a selected-DTB index without bootloader-specific evidence. AOSP documents that a valid `androidboot.dtb_idx` is the zero-based index selected by the bootloader; the observed sentinel-like value is not assumed to be one.


### Active Tianma panel driver config
- Audited Linux 6.12 `drivers/gpu/drm/panel/Kconfig`: `DRM_PANEL_NOVATEK_NT36672A` exists and requires GPIOLIB, OF, DRM_MIPI_DSI and BACKLIGHT_CLASS_DEVICE.
- Added `CONFIG_GPIOLIB=y`, `CONFIG_BACKLIGHT_CLASS_DEVICE=y`, and `CONFIG_DRM_PANEL_NOVATEK_NT36672A=y` to the beryllium fragment. The service overlay already requests MSM DSI, DPU and the SDM845 10 nm DSI PHY.
- This is based on the active Tianma NT36672A node in the matching 4.9 MP v2.1 FDT. CI must confirm Kconfig retains these options and builds the panel driver; hardware display and bootanimation remain unverified.


### Current branch checkpoint
- Latest recorded main HEAD: `1aef3f0b21a2af33499d5706e42c11dd631c8e08`.
- Main build experiment is being rerun after the ramoops/reserved-memory and Tianma panel config changes. Check the newest Actions run for both resolved-config retention and DTB compile before treating these changes as build-verified.
- No flashable package, no device boot pass, and no homescreen evidence yet. Keep the hardware acceptance gate unchanged.


### Touchscreen driver audit — blocker identified
- Matching 4.9 MP v2.1 FDT contains `/soc/i2c@a98000/novatek@62` (`novatek,NVT-ts`, address 0x62, status ok, two firmware profiles hw01/hw02) and `/soc/i2c@a98000/focaltech@38` (`focaltech,focal`, address 0x38, 10 touch points, 1080x2246 coordinates, project e10). Both nodes exist; DT presence alone does not establish which physical IC binds on this handset.
- The Chimera 4.9 source commit `ac5535a4959e7dd0047d8e9568e028db0fd3b07b` has matching vendor drivers under `drivers/input/touchscreen/nt36xxx/` and `focaltech_touch/`.
- Current 6.12 mainline `novatek-nvt-ts.c` is for NT11205, not this beryllium NT36xxx node; generic EDT FT5x06 is not a substitute for `focaltech,focal` FT8719. Do not enable the wrong upstream driver as a shortcut.
- Neither vendor driver is integrated in SynThink-6.12 yet. This is a remaining blocker for claiming touch works or homescreen is interactive. Added `docs/TOUCHSCREEN-PORT.md` with exact node data, source paths, firmware names, and port requirements.
- Next implementation phase: port both vendor drivers against Linux 6.12 APIs, add exact firmware assets as needed, compile both, then verify I2C binding and multitouch on hardware. Avoid modifying the already identified Tianma display node while doing this.


### Boot DTB packaging constraint
- All five embedded 4.9 FDT candidates were decoded: board IDs are 0x3c (P0), 0x3d (P1), 0x3e (P2), and 0x45 (MP); the matching candidate 4 is board ID 0x45 / 69 and MSM ID 0x141 / 0x20001.
- Both current 6.12 EBBG and Tianma DTS variants inherit common board ID 69 / MSM ID 321,0x20001. Do not append both to one boot image and assume the bootloader can distinguish them. For this user's MP v2.1 / active Tianma hardware, package only the Tianma DTB for the first boot experiment; keep EBBG as a separate variant until unique selection is proven.
- Added this constraint to `docs/BOOT-VALIDATION.md`; no boot image packaging has been performed yet.


### Boot-critical bus/storage built-in config
- Audited the base ARM64 defconfig and found `CONFIG_SCSI_UFS_QCOM=m`, `CONFIG_I2C_QCOM_GENI=m`, and `CONFIG_PHY_QCOM_QMP=m`. For this device, UFS is the root storage path, and `i2c@a98000` is explicitly `qcom,geni-i2c` (touchscreen bus). Leaving these as modules is unsafe when the ROM ramdisk does not carry matching 6.12 modules.
- Promoted `QCOM_GENI_SE`, `I2C_QCOM_GENI`, `I2C_QUP`, `SCSI_UFSHCD`, `SCSI_UFSHCD_PLATFORM`, `SCSI_UFS_QCOM`, `PHY_QCOM_QMP`, and `INPUT_EVDEV` to built-in in the beryllium fragment. The new config audit/build must confirm Kconfig retains all requested values.
- This specifically addresses UFS root-device availability and the GENI I2C transport for touch. It does not replace the still-missing NT36xxx/FTS vendor touchscreen drivers.


### Display backlight dependency
- The active Tianma panel DT uses the PMI8998 WLED backlight provider. Linux 6.12 Kconfig exposes `BACKLIGHT_QCOM_WLED` for PMI8998, but the generic ARM64 defconfig did not request it.
- Added `CONFIG_BACKLIGHT_QCOM_WLED=y` to the beryllium fragment so the display brightness path is built-in rather than relying on a module absent from the legacy ramdisk.


### Ramdisk and first-stage mount audit
- Parsed the uploaded boot image ramdisk locally: gzip cpio decompresses to 3,030,432 bytes with 19 entries; no `/lib/modules` or module tree is present in the boot ramdisk.
- `fstab.qcom` uses ext4 `first_stage_mount` for `system`, `cust`→`system_ext`, and `vendor`; kernel command line uses `androidboot.boot_devices=soc/1d84000.ufshc`.
- This confirms why UFS host + Qualcomm UFS hooks + QMP PHY must be built-in for the first-stage root path. The latest config now requests all three as built-in; verify resolved config and actual Image build.
- The touchscreen bus at `/soc/i2c@a98000` is QCOM GENI I2C; GENI SE/I2C GENI are now built-in. Missing vendor NT36xxx/FTS drivers remain the input blocker.


### USB/ADB evidence path
- The generic ARM64 defconfig had `CONFIG_USB_CONFIGFS=m`; the supplied ramdisk has no kernel module tree. This risks losing Android's FunctionFS/ADB path and makes early boot diagnostics harder.
- Added `CONFIG_USB_DWC3_QCOM=y`, `CONFIG_USB_CONFIGFS=y`, and `CONFIG_USB_CONFIGFS_F_FS=y` to keep the QCOM DWC3 peripheral wrapper and FunctionFS built-in for ADB/evidence collection. The config audit/build must verify the resolved values.


### /data encryption and UFS ICE requirements
- The supplied `fstab.qcom` mounts userdata with `fileencryption=ice` and supports both ext4 and F2FS. The generic ARM64 defconfig did not request fscrypt or block inline crypto.
- Added built-in `FS_ENCRYPTION`, `FS_ENCRYPTION_INLINE_CRYPT`, `BLK_INLINE_ENCRYPTION`, `BLK_INLINE_ENCRYPTION_FALLBACK`, `SCSI_UFS_CRYPTO`, and required AES-XTS/CTS/HMAC/SHA512 algorithms. With `SCSI_UFS_QCOM=y`, the Qualcomm inline crypto engine is selected by Kconfig.
- This closes an important potential /data mount failure before Android services/home screen. The new config audit/build must confirm these options survive dependency resolution; runtime fscrypt/ICE still needs hardware validation.


### Adreno KGSL / Android graphics ABI blocker
- Repository audit confirms SynThink-6.12 currently has upstream `drivers/gpu/drm/msm` but no KGSL implementation / `QCOM_KGSL` symbol. The working Chimera 4.9 source contains a downstream `drivers/gpu/msm/` KGSL tree (85 files).
- User's working ROM reports `ro.hardware.egl=adreno`, `ro.hardware.vulkan=adreno`, and QTI display allocator / display-color HAL services. Google Project Zero documents that Qualcomm proprietary Adreno userspace talks to `/dev/kgsl-3d0` through ioctls and mmap; Android's Qualcomm KGSL Kconfig describes KGSL as required for hardware-accelerated OpenGL/compute/Vulkan.
- Upstream DRM/MSM is not a drop-in KGSL UAPI. Therefore enabling the Tianma panel and DRM DPU/DSI is necessary but not sufficient to guarantee SurfaceFlinger/bootanimation. This is now a high-risk blocker for the requested logo→bootanimation→homescreen acceptance.
- Added `docs/ADRENO-ABI-BOOT-RISK.md` with sources and port plan. Next: confirm `/dev/kgsl-3d0` and KGSL logs on the working 4.9 device, then assess porting a compatible SDM845/Adreno 630 KGSL implementation to 6.12 without binding both KGSL and DRM/MSM to the same GPU node.
- Do not claim bootanimation or homescreen until vendor EGL/HWC and SurfaceFlinger are validated on device.


### Adreno 630 DTB comparison
- The matching 4.9 FDT's GPU node is `/soc/qcom,kgsl-3d0@5000000`, compatible `qcom,kgsl-3d0` / `qcom,kgsl-3d`, status `ok`, chip ID `0x06030001`, base `0x05000000`; it includes the KGSL SMMU at `0x05040000`, `qcom,kgsl-hyp` PAS ID 13 with `a630_zap`, and GPU reserved region at `0x8c415000`.
- 6.12 currently enables upstream `qcom,adreno-630.2` / DRM MSM with GMU and ZAP firmware path, but not KGSL's proprietary UAPI. Hardware driver presence is not equivalent to vendor EGL compatibility.


### Latest CI checkpoint — 2026-12-23
- Config audit run [51222686895](https://github.com/synarwars/SynThink-6.12/actions/runs/51222686895) completed SUCCESS after the fscrypt/UFS ICE additions. No requested settings were reported missing. The audit log confirms UFS Qualcomm, GENI I2C, QMP PHY, USB configfs, FS_ENCRYPTION, BLK_INLINE_ENCRYPTION, AES-XTS and CTS are resolved to the requested built-in values.
- Main build run [51222686933](https://github.com/synarwars/SynThink-6.12/actions/runs/51222686933) is still IN_PROGRESS at the resolve-config/build step; no kernel artifact is available yet.
- BakaSU source preflight in run 51222686933 completed SUCCESS and checked out immutable v1.0.0 SHA `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`; all ten audited manual hooks remain MISSING. BakaSU stays disabled; this is not root support.
- Current source/config build SHA: `0d50c432a4838602ab3276f2814579e106b05890`. Documentation/progress-only commits after it do not alter the build inputs.

### Working Linux 4.9 KGSL runtime baseline — 2026-12-23
- User-provided live sysfs/device evidence confirms `/dev/kgsl-3d0` exists as character device major 234, minor 0.
- `/sys/class/kgsl/kgsl-3d0` is populated and links to `/sys/devices/platform/soc/5000000.qcom,kgsl-3d0`; platform driver `kgsl-3d` is bound to that device. This confirms the working Linux 4.9 ROM has a registered and bound KGSL platform driver, not merely a GPU DT node.
- Runtime `gpu_model`: `Adreno630v2`.
- Runtime `gpu_available_frequencies`: 844000000, 710000000, 596000000, 520000000, 414000000, 342000000, 257000000, 144000000 Hz.
- Runtime `gpuclk` at capture: 257000000 Hz (257 MHz); this is a point-in-time current frequency, not the maximum.
- Runtime devfreq governor: `msm-adreno-tz`.
- Runtime `gpubusy` returned `50020 1000597`; if interpreted as busy-time/total-time counters, this sample is approximately 5.0%. Preserve raw values; do not treat as a benchmark or infer counter units without source confirmation.
- The queried `version` attribute produced no output; no KGSL version string is established by this capture.
- Earlier empty dmesg grep remains inconclusive; absence of matching log lines does not negate the bound driver and live sysfs interface.
- This is now the concrete 4.9 runtime ABI/behavior reference for the 6.12 Adreno/KGSL port. It strengthens the graphics compatibility blocker: 6.12 must provide compatible KGSL char-device/ioctl/mmap and expected sysfs/devfreq behavior for the proprietary Adreno userspace. DRM/MSM presence alone is not equivalent.
- Still not established: actual GL/Vulkan rendering test, frequency transition test, thermal throttling behavior, firmware/GMU health, and equivalent runtime behavior on SynThink 6.12.

## 2026-12-23 — GPU and touchscreen runtime evidence; next port targets

### Confirmed on the user's working Linux 4.9 ROM
- KGSL: `/dev/kgsl-3d0` exists (major 234, minor 0); `/sys/class/kgsl/kgsl-3d0` is populated; `kgsl-3d` is bound to `5000000.qcom,kgsl-3d0`.
- GPU model is `Adreno630v2`; available frequencies are 844/710/596/520/414/342/257/144 MHz; current frequency at capture was 257 MHz; devfreq governor is `msm-adreno-tz`. Raw gpubusy sample `50020 1000597`; units not independently confirmed.
- User's input listing contains `NVTCapacitiveTouchScreen`, with MT coordinate maxima 1080x2246 and 10 slots. This prioritizes NT36xxx as the first touch driver to validate. The excerpt does not establish the exact event node mapping; no inference is made from the adjacent `uinput-goodix` line.

### Source review and documentation changes
- Reviewed Qualcomm-maintained `qualcomm-linux/kgsl` branch `gfx-kernel.le.0.0`, observed immutable branch head `9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473`. It declares an A630 target and includes A6xx/GMU/KGSL components plus `QCOM_KGSL_UPSTREAM`, but Kbuild expects Qualcomm platform config/dependencies. This is a candidate for an isolated Linux 6.12 compatibility probe, not a drop-in integration.
- Added `docs/KGSL-6.12-PORT-PLAN.md` with the runtime ABI baseline, pinned candidate, DT binding constraints, work order and explicit acceptance gates.
- Updated `docs/ADRENO-ABI-BOOT-RISK.md` with runtime evidence and candidate review.
- Updated `docs/TOUCHSCREEN-PORT.md`: live NVT-named input device is now positive evidence; port NT36xxx first, retain FT8719 as separate variant, and do not infer an event node from truncated output.
- No driver code has yet been ported or enabled. KGSL 6.12 compatibility build has NOT RUN; NVT/FTS 6.12 port remains NOT DONE.

### CI result — previous main build
- Main workflow run [51222686933](https://github.com/synarwars/SynThink-6.12/actions/runs/51222686933) is now confirmed COMPLETED SUCCESS. Both `build` and `bakasu-source-preflight` jobs succeeded. The build job compiled Image/Image.gz and DTBs and ran the artifact validator; this remains an experimental build, not a boot.img or hardware boot result.
- BakaSU preflight only verified pinned source checkout/report generation; all ten manual hooks were previously reported missing. BakaSU is still not integrated and root support is NOT verified.

### Remaining boot blockers / release gate
- No KGSL driver integration or Linux 6.12 compatibility build; no vendor EGL/Vulkan/SurfaceFlinger validation.
- No NT36xxx or FocalTech FT8719 vendor driver port in 6.12; touch is not verified.
- No production boot image/AnyKernel package and no physical boot test. POCO logo -> bootanimation -> interactive homescreen remains NOT VERIFIED.
- No stutter, GPU thermal, suspend/resume, camera, audio, modem/Wi-Fi, USB/charging or long-run stability measurements on 6.12.
- Do not flash the current experimental Image/DTB artifact as a finished kernel. Do not claim homescreen until actual device evidence confirms it.
- README was not modified.

### KGSL 6.12 compatibility probe added
- Added `.github/workflows/kgsl-compat-probe.yml` (commit `08d0d65e7b391d90792dd42cba4f2bcbb1477a06`). It fetches Qualcomm KGSL at immutable SHA `9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473`, verifies the A630 target and upstream-compat Kconfig option, prepares SynThink 6.12 headers, and attempts an isolated external-module build. It does not add KGSL to the shipping kernel or alter the GPU DT binding.
- No Actions run for this new workflow was visible in the first run-list check; probe result is therefore PENDING, not passed. Inspect the Actions page for `KGSL Linux 6.12 compatibility probe` and use its log artifact to drive API fixes.
- The probe is deliberately isolated: do not enable KGSL in the production fragment or change the current DRM/MSM DT binding until compilation, dependencies and single-driver ownership are resolved.
- New port document: `docs/KGSL-6.12-PORT-PLAN.md`. Updated `docs/ADRENO-ABI-BOOT-RISK.md` and `docs/TOUCHSCREEN-PORT.md` with the user's live runtime evidence and exact next steps.
- Recent documentation commits: KGSL plan `474b30b590f7c6cc84f836527f489b8af6a15a52`; Adreno baseline/candidate `0490aab36eeabd0eee6c5f9300cae317bb658c9a`; NVT input evidence `818f84a62dd43556b37774bc1bb0446f54eedfc1`; status sync `9bd1d2a02dedcd2a7fa013cb46a5b0080c84fd41`; probe workflow `08d0d65e7b391d90792dd42cba4f2bcbb1477a06`.
- No kernel driver code was imported, no production GPU/touch config was changed, and no boot image was packaged in this step. This avoids introducing an uncompiled KGSL or touch driver into the only active branch.
- README was not modified.


## 2026-12-23 — KGSL Linux 6.12 probe result (run 51227445946)

- Workflow [51227445946](https://github.com/synarwars/SynThink-6.12/actions/runs/51227445946) completed with FAILURE in the isolated external-module compile. Source checkout/pin verification and SynThink 6.12 header preparation both passed; failure occurred only in `kgsl_iommu.o`.
- Exact compiler errors: undeclared `qcom_scm_set_gpu_smmu_aperture()` and `qcom_scm_set_gpu_smmu_aperture_is_available()` at `kgsl_iommu.c:1449,1454`. The probe artifact is [17618078687](https://github.com/synarwars/SynThink-6.12/actions/runs/51227445946/artifacts/17618078687).
- Source inspection shows Qualcomm KGSL selects these APIs under `(LINUX_VERSION_CODE >= 6.13) || !defined(CONFIG_QCOM_SCM_ADDON)`; the alternate branch calls `qcom_scm_kgsl_set_smmu_aperture()` and assumes the Qualcomm SCM add-on interface. Linux 6.12 does not expose the newer GPU aperture APIs in its standard SCM header, so this candidate's current 6.12 build path is not self-contained.
- This is an SCM API/dependency mismatch, not evidence that the Adreno 630 GPU or KGSL UAPI is fundamentally incompatible. Do not fix by inventing declarations, silently stubbing the SCM call, or defining the add-on macro without providing and validating its implementation.
- Next action: inspect the candidate's intended SCM add-on header/implementation and Qualcomm platform dependency set; choose either a minimal, correctly implemented SCM backport compatible with the 6.12 tree or a verified supported downstream SCM add-on. Then rerun the isolated probe. Keep KGSL disabled in the production kernel until this passes.
- No production kernel source, GPU binding, or config was changed by this failed probe. The probe remains an isolated experiment.
- README was not modified.

### Current boot gate remains unchanged
- No boot.img/AnyKernel release package is approved and no physical SynThink 6.12 boot has been demonstrated.
- Required evidence remains: POCO logo handoff, bootanimation, interactive homescreen, display/touch stability, then repeated cold boots with pstore/logcat review. Do not flash this probe or label the kernel bootable.


### Status correction — latest Actions verification
- Rechecked run 51222686933: both `build` and `bakasu-source-preflight` jobs are completed SUCCESS. The earlier line describing it as in progress was stale and is superseded by this correction.
- Rechecked run 51227445946: source fetch and header preparation passed; the isolated KGSL module compile failed on the missing SCM aperture APIs described above.
- Latest documentation sync commits: status failure record `8ab7635c442073ae64fb8fe3bf57dafc5332cfb5`; KGSL port plan blocker record `8f33c4ee73f2ac9ae3aefa6054b8685bc0f10a96`. This status correction is the next main-branch commit.

## 2026-12-23 — DT ramoops reservation corrected

- Found a concrete mismatch in `sdm845-xiaomi-beryllium-common.dtsi`: SynThink-6.12 had reserved 4 MiB at `0xb0000000` for ramoops, while the user's captured working Linux 4.9 MP v2.1 FDT reserves only `0x4000` (16 KiB) at that address.
- The old 6.12 sub-buffer sizes (record 256 KiB, console 256 KiB, ftrace 256 KiB, pmsg 2 MiB) could not fit inside the known-good 16 KiB reservation. This risks overlapping memory outside the ramoops region or failing ramoops initialization depending on parser/driver behavior.
- Corrected the 6.12 DTS to use the matching 16 KiB reservation and 4 KiB record, console and pmsg buffers; removed the oversized ftrace buffer. Change: commit `9f7283121fb358eb323a03ab920a0e3d211a582b`.
- This is a boot-diagnostics/reserved-memory safety correction based on the user's live 4.9 FDT evidence. It does not prove the rest of the memory map is boot-safe.
- The beryllium experimental build workflow should run from this DTS push. Await DTB compilation and artifact validation before treating the change as build-verified.
- README was not modified.


### CI triggered by the ramoops DTS fix
- Push `9f7283121fb358eb323a03ab920a0e3d211a582b` automatically started:
  - Beryllium experimental build: run `51228194272`
  - Beryllium DTB checks: run `51228194268`
- Both were IN_PROGRESS at the latest check. Do not mark the DTS correction build-verified until both relevant jobs complete successfully.


## 2026-12-23 — Qualcomm SCM GPU aperture API backport

- Added the missing secure-monitor API to the 6.12 Qualcomm SCM implementation:
  - internal command ID `QCOM_SCM_MP_CP_SMMU_APERTURE_ID = 0x1b`;
  - exported availability query `qcom_scm_set_gpu_smmu_aperture_is_available()`;
  - exported operation `qcom_scm_set_gpu_smmu_aperture(context_bank)`, using the SCM MP service and the same four-argument descriptor as current upstream.
- Added public declarations in `include/linux/firmware/qcom/qcom_scm.h`. This is a real SCM call plus availability check, not a KGSL stub or unconditional success path.
- Source implementation follows current upstream Linux SCM implementation: https://github.com/torvalds/linux/blob/master/drivers/firmware/qcom/qcom_scm.c. The KGSL candidate's Linux 6.12 code can now resolve the API at compile time, subject to CI validation.
- Commits: `5b9ad2c9456e926f0b48978418c72103b3ce913e` (command ID), `1c8709419f5dc5caffb596f8a31822fbfb506eb1` (implementation), `d8f2b0c9d23d8cd383c76609442ef791ab367ff0` (public declarations).
- Runtime safety gate remains: the ROM secure firmware must advertise this SCM call. If unavailable, KGSL must not proceed as though the aperture was configured. No A630 GPU runtime, KGSL UAPI, or userspace graphics validation has been performed yet.
- These changes do not enable KGSL in the production configuration and do not change the GPU DT binding.


### Validation update after latest checks
- Beryllium DTB check run `51228194268` completed SUCCESS for the ramoops DTS correction at commit `9f7283121fb358eb323a03ab920a0e3d211a582b`.
- Beryllium experimental build run `51228194272` was still running at the latest poll; a newer build run `51228428163` was queued after SCM API backport commits. Await the newer run for the current main source.
- KGSL compatibility probe runs `51228364564` and `51228428126` were in progress after the SCM API backport. The latter uses the latest SCM header/API commit `d8f2b0c9d23d8cd383c76609442ef791ab367ff0`; its compile result is the decisive next check.
- The DTB check passing verifies compilation only; it does not establish hardware memory-map correctness or boot success.


## 2026-12-23 — KGSL probe correction and current gate
- Beryllium experimental build run [51228428163](https://github.com/synarwars/SynThink-6.12/actions/runs/51228428163) completed SUCCESS for the kernel build and BakaSU source-preflight jobs. This remains an experimental Image/Image.gz/DTB compile result, not a boot test or proof of BakaSU integration.
- KGSL probe run [51228462195](https://github.com/synarwars/SynThink-6.12/actions/runs/51228462195) compiled the KGSL source files and linked `msm_kgsl.o`, then failed at MODPOST because the isolated probe had only run `modules_prepare` and had no kernel `Module.symvers`. This is a probe harness limitation: Linux Kbuild documents that `modules_prepare` does not create `Module.symvers`, and MODPOST needs that symbol list. It is not a new KGSL source compile error.
- Corrected `.github/workflows/kgsl-compat-probe.yml` to build the composite object target `msm_kgsl.o` and verify the output, avoiding an invalid MODPOST check in the header-only probe. Workflow commit: `ab26809f0569f985bc3d5f9449a4edcec55ee3b0`. A new probe run will be triggered by the workflow change; its result is pending.
- For a final module/MODPOST check, build the complete matching kernel first and use its generated `Module.symvers`; do not suppress unresolved symbols or call a MODPOST failure a pass.
- Still NOT DONE: KGSL in-tree integration; full module MODPOST against real kernel symbols; GPU DT binding and SCM firmware availability; runtime KGSL ioctl/mmap/devfreq; proprietary EGL/Vulkan and SurfaceFlinger validation; complete BakaSU hooks/integration; physical boot to bootanimation and interactive homescreen.
- Boot gate unchanged: no flashable release is approved and no claim that the device passes the POCO logo. Must validate POCO logo -> bootanimation -> interactive homescreen on hardware with recovery/rollback and boot evidence.
- No README changes.


## 2026-12-23 — beryllium panel-variant config gap fixed
- Audited both device-tree variants against their actual DRM panel drivers. Tianma DTB selects `tianma,fhd-video` / `novatek,nt36672a`; EBBG DTB selects `ebbg,ft8719`.
- The EBBG FT8719 driver and its Kconfig/Makefile entries already exist in the Linux 6.12 tree, but the shared beryllium config fragment enabled only `CONFIG_DRM_PANEL_NOVATEK_NT36672A=y`. Therefore an EBBG build could produce a DTB whose panel compatible had no built-in matching driver.
- Fixed `arch/arm64/configs/synthink_beryllium.fragment` to also set `CONFIG_DRM_PANEL_EBBG_FT8719=y` (commit `213d6792c0e0f0d27c779977a28d8d5ecbdd27ed`). This keeps both panel variants build-capable; it does not select the user's active panel automatically and does not prove either panel initializes on hardware.
- The beryllium build workflow is expected to validate the added positive config symbol and rebuild Image/Image.gz plus both DTBs. Await CI result before treating the config fix as build-verified.
- KGSL compatibility probe run 51229865190 was still compiling/linking the composite object at the last check; no final conclusion yet. The previous MODPOST failure was caused by missing `Module.symvers` in the modules_prepare-only probe.
- Still NOT VERIFIED: physical boot stages (POCO logo -> bootanimation -> interactive homescreen), display handoff/panel bring-up, touchscreen, KGSL runtime and proprietary EGL/Vulkan, BakaSU Manual Hook integration, and peripheral/stability testing. No flashable release approved. README untouched.


## 2026-12-23 — validation results after latest source changes
- Corrected KGSL compatibility probe [51229865190](https://github.com/synarwars/SynThink-6.12/actions/runs/51229865190) completed SUCCESS. It compiled all candidate source objects and linked `msm_kgsl.o` as AArch64 relocatable ELF. Artifact: [17620061010](https://github.com/synarwars/SynThink-6.12/actions/runs/51229865190/artifacts/17620061010). One unused-function warning remains. This is compile/link validation only; no MODPOST, final .ko, integrated driver, or device runtime test.
- New EBBG/Tianma config validation is running after commit `213d6792c0e0f0d27c779977a28d8d5ecbdd27ed`: experimental build run [51230201589](https://github.com/synarwars/SynThink-6.12/actions/runs/51230201589), KGSL probe [51230201586](https://github.com/synarwars/SynThink-6.12/actions/runs/51230201586), and config audit [51230201723](https://github.com/synarwars/SynThink-6.12/actions/runs/51230201723). At this status update, all are still in progress; do not report them as passed.
- Panel driver audit found that EBBG DTB binds to `ebbg,ft8719`, and the driver exists in Linux 6.12, but the shared beryllium fragment previously enabled only the Tianma NT36672A panel. Added `CONFIG_DRM_PANEL_EBBG_FT8719=y` so both generated panel variants have their matching DRM panel driver enabled. Commit `213d6792c0e0f0d27c779977a28d8d5ecbdd27ed`. Config/build CI will verify this symbol resolves.
- No change to the active-panel selection: user-provided ROM evidence points to Tianma as active; EBBG remains a separate variant. Do not put both same-board-ID DTBs into one selection list without a verified selection mechanism.
- Boot status remains NOT VERIFIED. No boot image has been approved or tested on the POCO F1. Success still requires observed bootanimation and interactive homescreen, not only a POCO logo or successful compile. README untouched.


## 2026-12-23 — correction: ramoops reservation is 4 MiB
- Rechecked the user's corrected live MP v2.1 FDT decode: ramoops at 0xb0000000 reserves 0x400000 (4 MiB), not 0x4000 (16 KiB). The earlier 16 KiB interpretation was caused by reading big-endian DT cells with byte-swapped host output; that interpretation was wrong.
- Restored the common DTS reservation to 4 MiB and restored the bounded 4.9-compatible pstore layout: record 256 KiB, console 256 KiB, ftrace 256 KiB, pmsg 2 MiB. This is within the verified 4 MiB region.
- The previous 16 KiB DTS change is superseded and must not be used for a boot image. New DTB/build CI is required for this correction.
- Latest validation after the EBBG panel config change: beryllium build run 51230201589 SUCCESS (artifact 17621310270); KGSL composite-object probe run 51230201586 SUCCESS (artifact 17618264818); config audit run 51230201723 SUCCESS (artifact 17620625207). These are compile/config checks only, not device boot evidence.
- Boot gate remains open: no approved boot.img/AnyKernel and no verified POCO logo -> bootanimation -> interactive homescreen. README untouched.


### CI tracking after ramoops correction
- Restoring the verified 4 MiB ramoops reservation in commit c179a06caed0cc69689f82672819fd0b3d7351fb triggered a fresh beryllium experimental build (run 51232008049) and DTB check (run 51232008077).
- At this status sync, the BakaSU source-preflight subjob in run 51232008049 has passed; kernel build and DTB compile jobs are still in progress. Do not mark the ramoops correction build-verified until both runs complete successfully.
- The previous EBBG/Tianma build, KGSL object probe and config audit passed (runs 51230201589, 51230201586 and 51230201723 respectively). Those results predate the ramoops correction and do not validate the new DTS yet.
- No BakaSU kernel source has been imported and no manual hook has been added. KGSL remains an isolated composite-object probe, not an in-tree driver or .ko. Touchscreen drivers remain unported. No boot.img or flashable package is approved.


## 2026-12-23 — BakaSU v1.0.0 source integration and Manual Hook port
- Added BakaSU as a pinned Git submodule at `KernelSU`, exact commit `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`; added `drivers/kernelsu` symlink to `../KernelSU/kernel`, plus Kconfig and Makefile wiring. The source is now part of the repository tree through the submodule rather than downloaded dynamically at build time.
- Added kernel-side Manual Hook points in `kernel/sys.c` (setresuid), `fs/read_write.c` (read/init.rc), `fs/exec.c` (execveat pre/post), `fs/open.c` (faccessat), `fs/stat.c` (stat/newfstat/fstat64), and `kernel/reboot.c` (reboot). The input path uses BakaSU's automatic input-handler hook configuration, not a duplicate manual event hook.
- Enabled `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`, disabled the unsupported >=6.8 LSM auto-hooks for setresuid and init.rc, enabled automatic input-handler hook, and enabled `CONFIG_KALLSYMS_ALL=y` to satisfy BakaSU's static symbol resolution requirements without widening SELinux internals.
- Updated build workflow to checkout and verify the exact submodule commit, then build BakaSU in the kernel tree. Updated preflight to check the actual 6.12 execveat post-hook marker and input auto-hook config. BakaSU's own `manual_hook_check.mk` in Kbuild remains authoritative.
- These changes are committed but NOT YET BUILD-VERIFIED. The next CI run must pass Kconfig resolution, all BakaSU manual/static symbol checks, and full kernel link. If it fails, fix the actual compiler/checker diagnostics before enabling any release.
- Ramoops correction to 4 MiB was independently validated by successful build run 51232008049 and DTB run 51232008077. No physical boot has been performed; no bootanimation/home-screen claim and no flashable image approval.
- README untouched.


### CI checkout correction for the BakaSU submodule
- First config/KGSL CI attempt after adding BakaSU wiring failed during Kconfig parsing: the workflows used the default checkout without submodules, so `drivers/kernelsu/Kconfig` was absent in the runner workspace. This is a CI checkout configuration error, not a compiler failure in BakaSU or KGSL.
- Fixed `.github/workflows/beryllium-config.yml`, `beryllium-dtb.yml`, and `kgsl-compat-probe.yml` to checkout submodules. The main experimental build already checks out submodules and verifies the pinned BakaSU commit and symlink before configuration.
- Beryllium build run 51232844671: BakaSU source-preflight SUCCESS; full build still running at this update. Wait for its Kconfig/manual-hook checker and final link result.
- Earlier failed attempts: config audit run 51232790572 and KGSL probe run 51232790620 stopped at `drivers/Kconfig: can't open file drivers/kernelsu/Kconfig`; do not treat those as source compile failures. Rerun with submodules enabled.
- No README changes; physical boot gate remains unverified.


### Touchscreen port audit (NVT)
- The only Novatek driver already in this 6.12 tree, `novatek-nvt-ts.c`, is for NT11205 and is not a match for the beryllium NT36xxx/NT36672A path. Do not enable it for this device.
- The Chimera 4.9 reference contains the correct downstream driver `drivers/input/touchscreen/nt36xxx/`, DT compatible `novatek,NVT-ts`, I2C address 0x62 under SE14 (`i2c@a98000`), reset GPIO 32, IRQ GPIO 31, vddio/LAB/IBB supplies, and firmware variants `novatek_nt36672_e10_hw01.fw` / `hw02.fw`. This is strong source-tree evidence but still needs comparison against the live user's FDT before applying GPIO polarity and rail changes.
- Current 6.12 `i2c14` controller at 0xa98000 is disabled in upstream DTS. The beryllium common DTS has no touchscreen child node. Enabling it without the exact touch IRQ polarity, regulator mapping and pinctrl would risk breaking boot or touch; therefore it remains disabled until the driver/DT port is complete.
- Audited downstream driver compatibility gaps: procfs `file_operations` need conversion to `proc_ops`; old `class_create(THIS_MODULE, ...)` API needs 6.12 form; legacy probe/remove and early-suspend paths need modernization; display notifier and optional diagnostic proc interfaces need careful separation from the core touch IRQ/input path. No vendor code was blindly copied or enabled yet.
- A modern upstream NT36xxx I2C implementation supports NT36672A-class chips but does not include wake gestures; the user's downstream source contains additional gesture/firmware behavior. The final port must preserve required wake behavior and use the correct chip-specific firmware/rails rather than substituting a generic driver blindly.


### Latest CI checkpoint (2026-12-23)
- BakaSU preflight in run 51232844671 completed SUCCESS and reports all required manual-hook markers PRESENT plus automatic input-handler hook CONFIGURED. Artifact: https://github.com/synarwars/SynThink-6.12/actions/runs/51232844671/artifacts/17621011636
- Config audit run 51233010049 SUCCESS (both base and service-enabled config audit steps passed).
- DTB compile run 51233016157 SUCCESS.
- KGSL composite-object compile/link run 51233023726 SUCCESS; artifact 17621885047. Still not an integrated KGSL driver or runtime proof.
- Full Beryllium build run 51232844671 remains IN_PROGRESS in the combined config/build step at this update. No result is claimed until that step finishes.


## 2026-12-23 — BakaSU build blocker isolated and CI ordering corrected

- Full beryllium build run [51232844671](https://github.com/synarwars/SynThink-6.12/actions/runs/51232844671) completed FAILURE during BakaSU compilation. The pinned submodule checkout, Kconfig resolution, BakaSU version detection, and its Manual Hook/static-symbol checker all passed. The first compiler errors are missing generated SELinux header `flask.h` in BakaSU translation units that include SELinux policy headers.
- Root cause: Linux 6.12 generates `security/selinux/flask.h` through the SELinux Kbuild target, but the BakaSU objects are compiled earlier in the parallel driver build and do not depend on that generated header. This is a generated-header build-order issue; it is not a missing manual hook and not evidence of a BakaSU API mismatch.
- Updated `.github/workflows/beryllium-build-experiment.yml` to explicitly build `security/selinux/flask.h` after configuration and before the parallel Image/Image.gz/DTB build, then assert the generated file exists. Workflow fix commit is recorded by the GitHub Actions push; a new main-branch build is triggered by this workflow change.
- The failed run did produce an artifact containing preliminary Image/DTB outputs, but it is explicitly not a successful complete build and is not for flashing. Do not use it as a release artifact.
- BakaSU is now past source preflight and compile-time hook checks, but root is NOT yet build-verified until the next full link succeeds; Manager install and `su` remain device tests.
- KGSL remains an isolated composite-object probe only; NVT NT36xxx remains unported and disabled pending correct live-FDT electrical details. No production KGSL/touch binding has been enabled.
- No boot.img/AnyKernel package is approved. No physical boot test exists: POCO logo handoff, bootanimation, and interactive homescreen all remain unverified. Do not flash current experimental artifacts.
- README was not modified.


### Follow-up correction — generated SELinux header include path
- Source inspection of the pinned BakaSU v1.0.0 Kbuild confirms it adds source-tree SELinux include paths, while Linux Kbuild generates `flask.h` in the output tree at `out/security/selinux/flask.h`. Therefore pre-generating the header alone is insufficient unless that output directory is also on the compiler include path.
- Added `KCFLAGS="-I$GITHUB_WORKSPACE/out/security/selinux"` to the full kernel build after the generated-header prebuild step. This makes the generated output header visible to BakaSU translation units without copying generated files into the source tree or modifying upstream BakaSU.
- Follow-up workflow commit: 9660e89640db7fb67080b6c130fe34af4e1698e9. The prior run 51234707401 may be superseded by branch concurrency; only the newest run's complete result should be used. Await the next full build and inspect the exact compile/link result.
- README untouched; boot and hardware validation remain unverified.


## 2026-12-23 — SELinux configuration corrected for Android/BakaSU

- Latest full build run [51234798083](https://github.com/synarwars/SynThink-6.12/actions/runs/51234798083) failed before kernel compilation: Kbuild reported `No rule to make target 'security/selinux/flask.h'`. Inspection confirmed the previous generated-header step was invalid because `CONFIG_SECURITY_SELINUX` was not enabled, so the SELinux subdirectory Makefile (which defines the flask.h generator rule) was never descended into.
- Enabled `CONFIG_SECURITY=y`, `CONFIG_SECURITY_NETWORK=y`, `CONFIG_SECURITY_SELINUX=y`, and `CONFIG_SECURITY_SELINUX_BOOTPARAM=y` in the beryllium base fragment. This aligns the kernel security configuration with the Android ROM's SELinux policy model and allows Kbuild to expose the actual generated-header rule. This is a meaningful config change and must be validated against the merged .config and full build.
- Retained the explicit generated-header prebuild and output include path in the CI workflow. The next CI run must confirm that `out/security/selinux/flask.h` is generated and BakaSU objects compile/link.
- Config commit: 8769946b020afe2fc7bbf1fdbc3a71a8020ba8c7; workflow commit: cb02874dad43045e270ebf447ac556a3de99dece.
- BakaSU manual-hook preflight passed in the previous run, but full build and root functionality are not yet verified. KGSL is still only an object probe; NVT NT36xxx is not ported/enabled.
- No boot image or flashable package is approved. POCO logo -> bootanimation -> interactive homescreen is not yet verified on hardware. Keep all current build artifacts marked experimental/not for flashing.
- README untouched.


## 2026-12-23 — SELinux Kconfig dependency correction
- Main build run 51235298438 failed before compiling kernel objects: Kbuild reported `No rule to make target 'security/selinux/flask.h'`. The BakaSU source preflight job passed.
- Root cause identified from the Linux 6.12 SELinux Kconfig: `CONFIG_SECURITY_SELINUX` depends on `CONFIG_SECURITY_NETWORK`, `CONFIG_AUDIT`, `CONFIG_NET`, and `CONFIG_INET`. The fragment enabled SELinux and network security but did not explicitly enable AUDIT, so `olddefconfig` could silently drop SELinux and omit the generated-header target.
- Corrected `synthink_beryllium.fragment` by enabling `CONFIG_AUDIT=y`.
- Added a fail-fast post-`olddefconfig` assertion for AUDIT, SECURITY, SECURITY_NETWORK, SELinux, SELinux bootparam, NET and INET before requesting `flask.h`. This prevents another misleading downstream missing-target failure.
- Pending: rerun CI; confirm resolved .config and generated `out/security/selinux/flask.h`; then diagnose any actual BakaSU/compiler/linker errors. This is not a successful kernel build or device boot.
- Boot acceptance remains POCO logo → bootanimation → interactive homescreen; no hardware pass has been demonstrated. No flashable image is approved. README untouched.


## 2026-12-23 — SELinux header generation target correction
- Run 51236105465 confirmed all post-`olddefconfig` security assertions passed, including `CONFIG_AUDIT=y`, `CONFIG_SECURITY_SELINUX=y`, `CONFIG_NET=y`, and `CONFIG_INET=y`. BakaSU v1.0.0 source preflight also passed.
- The remaining failure was the workflow's direct top-level goal `security/selinux/flask.h`: although `security/selinux/Makefile` defines the generated header rule, invoking that subdirectory target from the top-level Kbuild did not descend into the security directory.
- Replaced the invalid direct goal with a deterministic sequence: build host tools via `make ... scripts`, verify `out/scripts/selinux/genheaders/genheaders`, invoke that exact Linux SELinux generator to create both `out/security/selinux/flask.h` and `out/security/selinux/av_permissions.h`, and assert both files are non-empty before parallel kernel/BakaSU compilation.
- This corrects the CI orchestration; it does not establish a successful kernel build, BakaSU runtime root, or hardware boot. Run #40 failed at the invalid target; run #41 is expected from this commit. README untouched.


## 2026-12-23 — Full kernel + BakaSU build passed (CI run #41)

- Main-branch workflow run [51236677830](https://github.com/synarwars/SynThink-6.12/actions/runs/51236677830), commit `d542e7e6f619ec8dbd8ddd5cd00c120de222209e`, completed SUCCESS for both `build` and `bakasu-source-preflight`.
- The build log confirms the pinned BakaSU v1.0.0 source was checked out at `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`; BakaSU objects compiled, including init, policy, hooks, SELinux integration, symbol resolver and supercall objects, and `drivers/kernelsu/built-in.a` was archived successfully.
- Full kernel link completed: `vmlinux`, `System.map`, `arch/arm64/boot/Image`, and `Image.gz` were generated. Artifact validation passed for config, raw/compressed kernel consistency, and both beryllium panel DTBs.
- Build outputs: Image SHA256 `d50fc2909b29519b58ac9acffc97cf738f190bf91a9b09c7afff1537604c1095`; Image.gz SHA256 `839305d35aff0c96085fb47735aa1d394e04dd7990c40f79a765b5cdc61b2c63`; Tianma DTB SHA256 `adbd18ddfa7f9a5258f11899b53c176e85af99c31de15fba6984d98ef888f610`; EBBG DTB SHA256 `847ee722e5df2d9b77d061cbacb81e7544cc2ec312cb531473f2c2ea24582fcd`.
- Experimental artifact: `beryllium-experiment-not-for-flashing`, artifact ID `17623591512`, 31,678,236 bytes. It contains .config, build manifest, Image, Image.gz and both DTBs. Explicitly NOT for flashing; it has no validated ROM-matched boot image/ramdisk packaging.
- This is the first complete full-link build evidence for BakaSU in this tree. It does NOT prove that BakaSU Manager installs or `su` works at runtime; device verification remains pending.
- Remaining high-risk blockers: no NVT NT36xxx 6.12 port or verified touch DT node; KGSL remains a compile probe and is not integrated as the production userspace GPU driver; active panel/display/GPU/userspace stack not tested on device; boot image header/ramdisk/cmdline/DTB selection and reserved memory not yet validated against the target ROM; no device boot evidence.
- Acceptance gate remains actual device sequence: POCO logo handoff -> Android bootanimation -> interactive homescreen, followed by touch, GPU/EGL/Vulkan, storage/decryption, Wi-Fi/mobile data, USB/ADB, charging, thermal and sustained-load checks. No claim of boot success is made.
- README untouched.


## 2026-12-23 — NVT NT36xxx source/API audit

- Retrieved the exact downstream NT36xxx driver from Chimera beryllium: `nt36xxx.c` blob `bdfe11ec099937907690456618f1c7f74771f157`, header `nt36xxx.h` blob `fffbbe76615c61cb55bd0e743d9d8ff30c0e96a4`. This is the appropriate legacy controller family reference; the existing 6.12 `novatek-nvt-ts.c` is for NT11205 and is not a substitute.
- Audit identified legacy proc `file_operations`, old `class_create(THIS_MODULE,...)`, old I2C callback signatures, integer GPIO lookups, early-suspend / vendor DRM notifier dependencies, and tightly coupled firmware-update/MP/debug paths. These need a deliberate minimal-core port, not a blind copy.
- Confirmed the 6.12 SoC DTS currently has QUP SE14 at `0xa98000` disabled. The downstream board reference associates NVT with SE14, address 0x62, IRQ GPIO 31, reset GPIO 32, and vddio/LAB/IBB rails. These remain reference values until verified against the user's live FDT and pinmux.
- Added `progress/NVT-NT36XXX-PORT-AUDIT.md` with source hashes, compatibility worklist, bus/DT risks and a safe staged port plan.
- Deliberately did not enable I2C14, add an NVT DT child, enable the driver, or change touch/boot paths. This avoids making an unverified IRQ/power/pinctrl change that could break input or early boot.
- Next implementation: isolate and port the minimal I2C + power/reset + IRQ + multitouch core to 6.12, add a compile-only CI target, then validate live FDT before production DT enablement. Firmware update, proc diagnostics, MP tests and vendor-specific display notifications stay out of first bring-up.
- This is source/API audit progress only; NVT runtime and the required POCO logo -> bootanimation -> homescreen sequence remain unverified. README untouched.


## 2026-12-23 — KGSL validation raised from composite link to full module MODPOST

- Inspected the successful isolated KGSL probe log: run [51236099182](https://github.com/synarwars/SynThink-6.12/actions/runs/51236099182) compiled and linked `msm_kgsl.o`, but intentionally did not run MODPOST because `modules_prepare` alone does not generate a real kernel `Module.symvers`.
- Updated `.github/workflows/kgsl-compat-probe.yml` in commit `a3b1c18c15bf89db2a039791216ce8038dd16600`: the probe now performs a full Linux 6.12 `Image modules` build to generate `out/Module.symvers`, then asks Kbuild to build the external KGSL module through `modules`, and checks for both `msm_kgsl.o` and `msm_kgsl.ko` plus the real symbol-version file.
- This deliberately tests more than the previous object-only probe: unresolved exported symbols, MODPOST issues, and final module link errors can now surface. It does not integrate KGSL into the production kernel config or DTS, and does not prove GPU runtime compatibility.
- CI result for this new stricter gate is pending at the time of this update. If it fails, use the exact MODPOST/compiler diagnostic to resolve the next dependency; do not paper over missing symbols.
- NVT minimal-core port, production KGSL binding/UAPI, ROM-matched boot image and device boot remain incomplete. Boot acceptance still requires POCO logo -> Android bootanimation -> interactive homescreen with device evidence. README untouched.


## CI workflow repair and rerun (2026-12-23)

- The first attempt to strengthen the KGSL gate generated malformed YAML in the verification block; GitHub created workflow runs with no executable jobs (runs 51240441638, 51240460905 and 51240467493). This was a workflow-file generation error, not a kernel or KGSL compiler failure.
- Replaced the complete workflow file in commit `e0c4b74c3874fe7a7493f47314c86c8b37d3e003` rather than applying another partial text replacement. The current file now has distinct steps for full kernel build, Module.symvers verification, external KGSL `modules`/MODPOST, and final `.ko` existence checks.
- A valid CI result is still pending. Until that run completes, the prior successful result only proves `msm_kgsl.o` composite compilation/link; it does not prove a loadable module.


## 2026-12-23 — latest KGSL MODPOST retry and status reconciliation

- Rechecked current `main` HEAD: `16df052ae58c05a9857ee2464da291689eb92460`. The previous entry above records the repaired workflow and pending run.
- KGSL full-build/MODPOST workflow run [51240508286](https://github.com/synarwars/SynThink-6.12/actions/runs/51240508286) reached the full-kernel `Image modules` step after checkout, dependency installation, pinned KGSL fetch, and 6.12 header preparation all succeeded. GitHub marked that attempt cancelled while kernel compilation was actively producing objects; there is no compiler diagnostic establishing a source failure. The external-module MODPOST and final `.ko` checks were skipped as a consequence.
- Re-ran the cancelled KGSL job using GitHub Actions. Retry is currently in progress (job ID `158307239960`); inspect its final result and logs before updating the KGSL gate to pass/fail. This retry uses the same corrected workflow and pinned candidate.
- BakaSU status reconciliation: the later main-branch full build [51236677830](https://github.com/synarwars/SynThink-6.12/actions/runs/51236677830) successfully compiled and archived the pinned BakaSU v1.0.0 objects with Manual Hook integration. This supersedes earlier sections that said BakaSU source was not integrated / KSU disabled. However, it remains a compile-time integration only: no Manager installation, root-shell (`su`) test, or runtime device verification has been supplied.
- KGSL status remains: candidate source compiles/links as a composite object in the earlier probe; full kernel `Module.symvers` + external-module MODPOST + final `.ko` are still pending the retry. Do not call KGSL integrated or runtime-ready.
- NVT NT36xxx remains audited but not ported/enabled. No touch driver or GPIO/power/pinctrl changes were made in this continuation.
- Boot acceptance remains unproven: no verified ROM-matched boot image, no safe flash package, and no physical log evidence for POCO logo -> Android bootanimation -> interactive homescreen. Do not flash the current experimental artifacts or state that boot succeeds.
- Work is confined to `main`; README remains untouched. Continue recording both completed and pending work in this directory.


### Follow-up after documentation sync
- Documentation update commit: `95733d5c700e39d84b1df3bb8fd7c2583fb8f641` (KGSL plan now records the cancellation and retry). This push also triggered a fresh KGSL workflow run [51250191909](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909).
- Two validation attempts are currently active: retry of the cancelled earlier run [51240508286](https://github.com/synarwars/SynThink-6.12/actions/runs/51240508286), and the fresh main-commit run [51250191909](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909). Both have passed job setup; the retry is installing dependencies while the fresh run is checking out. Neither has reached the full kernel build yet. Use whichever run completes first as the strict MODPOST result; do not count duplicate attempts as separate passes.
- Latest recorded source/doc HEAD at this note: `95733d5c700e39d84b1df3bb8fd7c2583fb8f641`. README untouched.


## 2026-12-23 — KGSL full kernel + external module MODPOST passed

- Strict compatibility run [51250191909](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909) completed SUCCESS. All stages passed: dependency/toolchain setup, pinned KGSL source verification, SynThink 6.12 header preparation, full `Image modules` kernel build, generation of non-empty `out/Module.symvers`, external KGSL module build through MODPOST, and final `msm_kgsl.o` + `msm_kgsl.ko` existence/type checks.
- Pinned candidate: `9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473`. Output identified as AArch64 ELF relocatable object and AArch64 ELF relocatable kernel module. Artifact: [17629808526](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909/artifacts/17629808526). One non-fatal warning remains: unused `kgsl_regulator_disable_wait` declaration in `kgsl_pwrctrl.h`.
- This is now stronger evidence than the earlier composite-only probe: external MODPOST and final module link succeeded against the generated kernel symbol table. It still does NOT mean the KGSL driver is integrated into the production kernel config/DT, that the module can load on beryllium, that secure firmware advertises the SCM aperture command, or that Adreno userspace/EGL/Vulkan works.
- Retry run [51240508286](https://github.com/synarwars/SynThink-6.12/actions/runs/51240508286) also completed SUCCESS with all steps, corroborating the result.
- Next GPU work: inspect exact KGSL Kconfig/Kbuild dependencies and beryllium DT resources (regulators, clocks, interconnects, IOMMU/context banks, GMU/ZAP/firmware, aperture resources); decide built-in versus module and resolve the mutually exclusive DRM/MSM binding. Do not enable production binding until this hardware/resource audit and runtime-safe selection are complete.
- Other blockers unchanged: NVT NT36xxx minimal 6.12 port not implemented; no ROM-matched boot image or physical boot logs; bootanimation and homescreen are not verified. README untouched.


## 2026-12-23 — Adreno DRM/KGSL ownership conflict audited

- Added [progress/GPU-DRIVER-OWNERSHIP-AUDIT.md](GPU-DRIVER-OWNERSHIP-AUDIT.md) after inspecting the actual 6.12 SDM845 GPU/GMU DT nodes, beryllium config, DRM Adreno component match table, and pinned KGSL platform-driver match table.
- Concrete finding: current beryllium DT uses `qcom,adreno-630.2` + `qcom,adreno`; both upstream DRM/MSM and the pinned KGSL driver match the generic `qcom,adreno` fallback (and both also match legacy `qcom,kgsl-3d0`). Current config builds `CONFIG_DRM_MSM=y`; beryllium DTS enables GPU and GMU. Enabling KGSL blindly would create two driver stacks competing for one platform device and could break GPU startup/SurfaceFlinger/bootanimation.
- KGSL candidate's successful external `.ko` build is recorded, but production integration remains deliberately blocked until driver ownership and KMS component architecture are resolved. No GPU DT or production config changed in this audit.
- Audit identifies current OPP ceiling as 710 MHz; no 800+ MHz OPP/overclock was added. Voltage, binning, thermal and sustained-load evidence is absent, so raising the table would be unsafe.
- Remaining: NVT NT36xxx port; actual ROM graphics stack confirmation; KGSL/DRM ownership architecture; ROM-matched boot packaging; physical boot evidence. POCO logo -> bootanimation -> homescreen remains unverified. README untouched.


## 2026-12-23 — continuation checkpoint after Adreno ownership audit

### Verified repository state
- Active branch remains `main`; current HEAD at this checkpoint: `b4248064b1d543cc5791d54eafbd7c29c3bc99a6`.
- The latest completed strict KGSL compatibility run remains SUCCESS: [51250191909](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909). It built the full kernel, generated non-empty `Module.symvers`, passed external KGSL MODPOST and linked `msm_kgsl.ko`. This is compile/link evidence only.
- A subsequent KGSL probe [51257470915](https://github.com/synarwars/SynThink-6.12/actions/runs/51257470915) was observed IN_PROGRESS at checkpoint: checkout, dependency installation, pinned KGSL fetch and kernel header preparation had passed; full kernel build was still running. Do not mark it successful until its final conclusion is checked.
- The latest ownership audit is committed in `progress/GPU-DRIVER-OWNERSHIP-AUDIT.md`. Both DRM/MSM and the pinned KGSL platform driver match the generic `qcom,adreno` compatible used by the SDM845 GPU node. Production KGSL enablement remains blocked until a single-owner architecture is proven.
- The minimal Novatek NT36xxx driver remains an audit-only item. The legacy source is not yet ported; I2C14 and the touch node remain disabled pending live-FDT/pinctrl/IRQ/regulator validation. Do not enable the unrelated NT11205 driver as a substitute.
- The beryllium fragments are still marked preliminary/experimental. BakaSU v1.0.0 compile evidence and its runtime Manager/root test must be tracked separately; do not treat an external source preflight as proof of device root.

### Work still required — ordered by boot risk
1. Resolve the GPU stack ownership against the ROM's actual KGSL UAPI/vendor EGL/HWC expectations; keep the production DT and config unchanged until there is a safe single owner.
2. Complete the boot-critical hardware configuration and vendor ABI audit, especially UFS/ICE, Qualcomm interconnect/clock/power, display handoff and memory reservations.
3. Port a minimal NT36xxx input path for Linux 6.12 (I2C, regulators/reset, IRQ, multitouch, PM) as a separately compiled unit; leave firmware-update and legacy diagnostics out of first bring-up.
4. Validate the generated Tianma DTB against the working MP v2.1 FDT and assemble a test boot image only with the exact ROM ramdisk/header/cmdline and a recovery path.
5. Perform physical cold-boot tests and collect pstore/serial/logcat. Acceptance is POCO logo -> bootanimation -> interactive homescreen with stable display/touch; CI cannot establish this.

### Release/flash gate
- No current CI artifact is approved for flashing.
- Do not raise the GPU OPP ceiling above the known 710 MHz table without electrical/thermal validation.
- Do not enable KGSL and DRM on the same platform device, and do not enable the NVT node before live-FDT validation.
- README was not modified.


## 2026-12-23 — continuation check (13:12 WIB)

### Current repository / CI
- Rechecked GitHub API: branch `main` HEAD is `3f21b1c16a5067a081e069b1495f82332fa5c25d`. Work remains on `main`; no experimental branch was used.
- KGSL compatibility run [51257470915](https://github.com/synarwars/SynThink-6.12/actions/runs/51257470915) is still `in_progress`. Its only job is `kgsl-compat-probe` (job ID `158331277810`). Steps 1–5 passed (checkout, dependencies, pinned KGSL fetch, kernel header preparation); step 6, full `Image modules` build / `Module.symvers`, is still running. External KGSL MODPOST and final module checks have not started. Job-log download currently returns 404 while the job is active; use the step summaries and recheck after completion. Do not call this run a pass or a hang based on elapsed time alone.
- The latest strict completed result remains run [51250191909](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909): full kernel build, non-empty `Module.symvers`, external KGSL MODPOST, and `msm_kgsl.ko` link passed. It is compile/link evidence only.

### Work remaining — no scope reduction
- GPU: resolve single-owner DRM/MSM versus KGSL architecture and ROM KGSL UAPI/vendor EGL/HWC requirements before production enablement. Do not bind both drivers to the same `qcom,adreno` device.
- Touch: minimal NT36xxx port and compile gate remain pending; do not enable I2C14 or its touch node until live FDT/pinctrl/IRQ/rail validation.
- Boot chain: complete production beryllium config and vendor ABI review; verify UFS/ICE, interconnect/clock/power, display handoff, reserved memory and bootargs against the known-good ROM.
- Packaging: no boot.img/AnyKernel artifact is approved. Preserve the exact ROM ramdisk/header/cmdline and require a recovery route before device testing.
- Device acceptance: no new physical device evidence has been supplied. POCO logo -> Android bootanimation -> interactive homescreen is still unverified; capture pstore/serial/logcat at each gate. Do not claim a boot pass from CI.
- BakaSU: pinned v1.0.0 compile integration exists in the main build history; Manager install and runtime `su` still require device verification.

### Integrity
- No README change.
- No production GPU binding, touchscreen DTS enablement, or unvalidated overclock was introduced in this continuation.
- Current artifacts remain experimental and not for flashing.


## 2026-12-23 — KGSL strict probe pass and CI cache improvement

- Run [51257470915](https://github.com/synarwars/SynThink-6.12/actions/runs/51257470915) completed SUCCESS. All steps passed, including full `Image modules`, non-empty `out/Module.symvers`, external KGSL build through MODPOST, final `msm_kgsl.o` and `msm_kgsl.ko` checks, and log upload. This confirms repeatable compile/link compatibility only; it does not prove KGSL production binding or runtime operation on beryllium.
- To address repeated long full-kernel compile time in this probe, updated `.github/workflows/kgsl-compat-probe.yml` to install and use ccache, persist `~/.cache/ccache` with a key tied to the pinned KGSL SHA and beryllium config fragments, and report cache statistics. The first run after this change is a cold/warm-cache measurement; speedup is not yet claimed.
- The workflow change is committed on `main` as `aa98e0eae21bd98f511eddebadcf748ea319ad8e`; it triggers a fresh CI run. Verify the run and inspect cache statistics before considering the optimization proven.
- Still pending: resolve DRM/KGSL single-owner architecture; port and compile-test minimal NVT NT36xxx; finish boot-critical vendor ABI and memory/display/UFS audits; assemble a ROM-matched test boot image only after validating ramdisk/header/cmdline/DTB; perform physical boot tests.
- Boot status is unchanged: no hardware evidence for POCO logo -> Android bootanimation -> interactive homescreen. CI success cannot establish this. No current artifact is approved for flashing. README untouched.


## 2026-12-23 — KGSL probe #21 and cache baseline

- Rechecked main HEAD: `dbe907d88d7a3ccb703f8179b7623ab9422e1786`; branch remains `main`.
- KGSL compatibility probe [51265072249](https://github.com/synarwars/SynThink-6.12/actions/runs/51265072249) completed SUCCESS. Checkout, dependency install, ccache restore, pinned KGSL fetch, SynThink header preparation, full kernel `Image modules`, non-empty `Module.symvers`, external KGSL MODPOST, final `msm_kgsl.o`/`.ko` checks, cache stats and artifact upload all passed. Probe artifact: [17636924224](https://github.com/synarwars/SynThink-6.12/actions/runs/51265072249/artifacts/17636924224).
- ccache report: 9,914 cacheable calls; 119 hits (1.20%), 9,795 misses (98.80%), cache size 1.1/5.0 GiB. This is a low-hit baseline, not evidence of a useful warm-cache speedup. Full kernel build stage ran from 06:23:22Z to 07:19:15Z (about 56 minutes); this probe is still long. Need inspect restore-key behavior and compare the next same-key run before claiming acceleration.
- No source/runtime conclusion changes: KGSL still is not production-bound; the DRM/KGSL single-owner conflict remains unresolved. The successful external module link does not prove /dev/kgsl, EGL/Vulkan, SurfaceFlinger or bootanimation.
- Still pending: production beryllium config and vendor ABI/boot-critical service audit; safe GPU ownership; minimal NT36xxx port with live-FDT validation; ROM-matched boot image/ramdisk/DTB packaging; actual cold-boot evidence through POCO logo, bootanimation and interactive homescreen. No flashable artifact approved.
- README untouched; no unvalidated GPU DT binding, touchscreen enablement or overclock introduced.

 
## 2026-12-23 — compiled-DTB boot gate added

- Audited the actual beryllium Tianma/EBBG DTS overlay and resolved config. The board overlays enable their respective panel nodes; the common tree enables MDSS/DSI, UFS host/PHY and the Adreno GPU/GMU. The shared SE14 I2C controller remains disabled intentionally because its pinmux, rails, IRQ and reset polarity have not been validated against live FDT.
- Extended `scripts/validate-beryllium-artifacts.py` to decode both compiled DTBs using the kernel-built `scripts/dtc/dtc` and fail closed unless UFS host/PHY, MDSS, DSI, panel, GPU and GMU nodes are enabled; verify Tianma/EBBG panel compatibles; keep SE14 I2C disabled; and require boot-critical UFS/QMP/GENI/DRM/panel drivers built-in in resolved Kconfig. It also rejects KGSL being enabled alongside the current DRM/MSM ownership.
- Commits: initial gate `4a89edd428c64b387674dff160a94ea7332f6bc6`; regex/decoder validation correction `e8991b6048666107125c73b27b3c92895f04fe1b`. CI triggered by the initial commit: KGSL probe [51280775027](https://github.com/synarwars/SynThink-6.12/actions/runs/51280775027) started; the main experimental build [51280774966](https://github.com/synarwars/SynThink-6.12/actions/runs/51280774966) was cancelled by the subsequent push and must be rerun against the final validator revision.
- The new checks are static DTB/config gates, not proof of runtime display or boot. The shared GPU driver ownership issue remains open; the checks intentionally do not claim GPU runtime readiness.
- Pending: verify final validator CI; resolve GPU DRM/KGSL ownership; validate SE14 live FDT and port NT36xxx; audit full vendor boot ABI/ramdisk/boot header; perform actual cold boot through bootanimation and interactive homescreen. No flashable image approved; README untouched.

 
## 2026-12-23 — validator CI failure fixed

- Investigated experimental build run [51280831700](https://github.com/synarwars/SynThink-6.12/actions/runs/51280831700). The kernel itself completed linking and produced Image/Image.gz; BakaSU compile/config steps had passed. The job failed only because the validator looked for `scripts/dtc/dtc` while the out-of-tree build correctly placed the generated host tool at `out/scripts/dtc/dtc`.
- Fixed the validator to invoke the built output-tree dtc and updated the manifest check description. Commit: `cf6c7a80a0a2d9681b241a718dcfc634c2f0e22d`.
- ccache on the failed run: 4,728 hits / 4,738 cacheable calls (99.79%); 10 misses. This confirms the restored cache is now effective on the same build configuration.
- CI must rerun against this fix. Do not treat the earlier run as a completed boot-gate pass. The kernel build was successful but artifact validation failed; DTB node checks have not yet passed.


## 2026-12-23 — strict artifact validator and BakaSU-enabled CI result

### Completed and verified
- Main branch CI run [51281459624](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459624) completed SUCCESS at source commit `cf6c7a80a0a2d9681b241a718dcfc634c2f0e22d`. Both `build` and `bakasu-source-preflight` jobs passed.
- The compiled-artifact validator passed after the out-of-tree dtc path correction. It verified resolved config, Image/Image.gz consistency, and both compiled beryllium panel DTBs, including the required boot-critical node and compatible checks.
- Image SHA-256: `2d7d1f7b63d52f81802deb7886a7649746ae3fb6df2d9bcc49cb5c6102d99434`.
- Image.gz SHA-256: `c1cb71e6cca5e051cf126a501fd461b0d109f7a0ca8f6ab6b411047012d2a1bb`.
- Tianma DTB SHA-256: `adbd18ddfa7f9a5258f11899b53c176e85af99c31de15fba6984d98ef888f610`.
- EBBG DTB SHA-256: `847ee722e5df2d9b77d061cbacb81e7544cc2ec312cb531473f2c2ea24582fcd`.
- Experimental artifact [17640721743](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459624/artifacts/17640721743) contains Image, Image.gz, resolved .config, manifest and both DTBs. It is explicitly not for flashing.
- Build log confirms BakaSU/KSU objects were compiled into the kernel, including setuid hook and the KernelSU core. The config fragment enables `CONFIG_KSU=y`, Manual Hook and the input-handler hook. This supersedes earlier statements in this file that BakaSU source was wholly unintegrated.
- Main build cache reported 4,728 hits / 4,738 cacheable calls (99.79%); the validator-path failure is resolved.
- KGSL compatibility probe [51281459643](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459643) completed SUCCESS. The full kernel generated Module.symvers and the pinned external KGSL candidate passed MODPOST and .ko linking. Artifact [17641155719](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459643/artifacts/17641155719). This is compile/link compatibility only, not production GPU binding or runtime proof.

### Important remaining checks
- BakaSU preflight currently checks for the legacy `ksu_handle_post_execveat` marker and reports success, while the pinned v1.0.0 API mapping in `docs/BAKASU-6.12-INTEGRATION.md` names `ksu_handle_post_execve_common`. The preflight is therefore not authoritative. Reconcile the actual call-site signature and post-exec return coverage against the exact pinned v1.0.0 source, then make the checker validate exact API names/signatures. Do not declare BakaSU fully validated from this CI alone.
- KSU compilation passed, but BakaSU Manager detection, `su`, SELinux-enforcing behavior and runtime hooks remain untested on device.
- GPU DRM/KGSL single-owner architecture remains unresolved. The external KGSL module link does not authorize enabling KGSL or changing the production GPU DT binding.
- NT36xxx/NVT port and live SE14 pinmux/rail/IRQ/reset validation remain pending. Keep the I2C14 touch node disabled.
- ROM-matched boot.img/ramdisk/header/cmdline/DTB arrangement and recovery route remain pending. No boot image or AnyKernel ZIP is approved.
- No physical boot evidence exists for POCO logo -> Android bootanimation -> interactive homescreen. CI cannot prove this. Hardware test and pstore/serial/logcat evidence are mandatory before claiming boot success.
- README untouched; all tracking remains in progress/docs.

## 2026-12-23 — BakaSU post-exec hook audit corrected

- Rechecked exact BakaSU v1.0.0 pinned source SHA `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac`. Its `kernel/feature/sucompat.c` defines `ksu_handle_post_execveat(int *, struct filename **, void *, void *, int *, int *)`, a wrapper that calls the internal `ksu_handle_post_execve_common`.
- SynThink `fs/exec.c` uses the matching `ksu_handle_post_execveat` declaration and calls it at shared `out_ret` before releasing `filename`. Therefore the prior warning that this was an obsolete/mismatched symbol was incorrect; the v1.0.0 wrapper is valid.
- Pinned checker requires `ksu_handle_execveat`, rejects obsolete whole-word `ksu_handle_execve` and `ksu_handle_post_execve`, and does not itself require a post-hook marker. SynThink preflight's extra post_execveat check is a useful additional guard.
- Build/preflight CI [51281459624](https://github.com/synarwars/SynThink-6.12/actions/runs/51281459624) remains successful. BakaSU is compile-integrated; device runtime is still pending.
- Remaining boot gates unchanged: resolve GPU runtime ownership; port and validate NT36xxx/SE14; match ROM boot chain; physically verify bootanimation and homescreen. No flashable package approved.

## 2026-12-23 — NT36xxx 6.12 port audit added

- Added `progress/NT36XXX-PORT-AUDIT.md` (commit `806d1ef534dbc1bc6454db71a36b91ae09eeeebc`) based on the exact Chimera beryllium downstream source blobs.
- Confirmed existing 6.12 `novatek-nvt-ts.c` targets NT11205 and is not the NT36672 driver required by beryllium.
- Identified legacy GPIO/regulator/notifier/input interfaces in downstream NT36xxx. The vendor directory also includes firmware update, proc and MP diagnostic components; first port should be a minimal I2C/power/reset/IRQ/multitouch/PM driver, not a blind copy of the entire directory.
- No driver or DTS enablement was made; SE14 stays disabled pending live FDT validation of pinmux, rails, IRQ and reset polarity. This is deliberate to avoid a boot-time probe regression.
- BakaSU source-level post-exec wrapper concern was corrected in commits `575a565`, `6515c2d`, and `8c75e53`: the exact v1.0.0 wrapper `ksu_handle_post_execveat` is valid and calls the internal common helper.
- Remaining: implement and compile minimal NT36xxx; validate live SE14; resolve GPU owner and boot ABI; physical cold boot through bootanimation and homescreen.

## 2026-12-23 — reserved-memory validation added

- Added a compiled-DTB check for five fixed beryllium carveouts: GPU firmware memory (0x8c415000/0x2000), continuous splash framebuffer (0x9d400000/0x2400000), ramdump framebuffer (0xaf000000/0x1000000), ramoops (0xb0000000/0x400000), and RMTFS (0xf6301000/0x200000).
- Validator checks exact 64-bit address/size tuples and rejects overlap among these fixed regions. This extends static boot/display/firmware handoff checks; it does not establish that all reserved memory matches every bootloader firmware allocation.
- Code commits: `4caf83fc10bd9f77a72eae4c5bfa79d92c38b4f3` (initial check), `2e16e33f3f36a2e4020480c40183c70e2218c4dc` (regex correction).
- CI triggered by the script change is pending. Do not mark this validation as passed until the current main run completes successfully.
- Remaining high-risk work: GPU DRM/KGSL ownership, minimal NT36xxx port and live SE14 evidence, ROM-matched boot packaging, and physical boot acceptance. No flashable image is approved; bootanimation/homescreen remain unverified.

## 2026-12-23 — reserved-memory validator CI result

### Completed and verified
- Corrected the DTB validator regex in commit `2e16e33f3f36a2e4020480c40183c70e2218c4dc`.
- Main build run [51283402261](https://github.com/synarwars/SynThink-6.12/actions/runs/51283402261) completed SUCCESS. Both `build` and `bakasu-source-preflight` jobs passed.
- The build artifact [17641227798](https://github.com/synarwars/SynThink-6.12/actions/runs/51283402261/artifacts/17641227798) was uploaded as `beryllium-experiment-not-for-flashing`.
- The build ran the resolved-config, Image/Image.gz integrity, compiled-DTB node/panel, and fixed reserved-memory tuple checks. The five tracked ranges are GPU firmware, continuous-splash framebuffer, ramdump framebuffer, ramoops and RMTFS.
- KGSL compatibility run [51283402219](https://github.com/synarwars/SynThink-6.12/actions/runs/51283402219) completed SUCCESS, including full kernel build, Module.symvers generation, external KGSL MODPOST and module link checks. This is compile/link evidence only; production KGSL ownership and device runtime remain unresolved.
- BakaSU v1.0.0 source preflight passed in run 51283402261. This does not prove all runtime root operations or Manager detection.

### Still open / not verified
- No hardware boot evidence. POCO logo -> bootanimation -> interactive homescreen remains unverified.
- No ROM-matched boot.img/AnyKernel package is approved. Do not flash the experimental artifact.
- GPU ownership between DRM/MSM and KGSL remains unresolved; do not enable KGSL production or change the GPU DT binding based only on the external compile probe.
- NT36672 touch driver port and live SE14 pinmux/IRQ/reset/rail validation remain open. Keep the unverified SE14 node disabled.
- Complete ROM/vendor ABI and first-stage init compatibility, panel handoff, storage, touch, thermal, camera, audio, modem/Wi-Fi, USB/charging and suspend still require device validation.
- BakaSU Manager detection, `su`, SELinux enforcing behavior and reboot path still require physical device testing.

### Next gates
1. Preserve the known-good boot image and recovery route; compare boot header, cmdline, ramdisk/fstab and exact Tianma DTB selection before constructing any test image.
2. Resolve a single production GPU owner and verify KGSL/DRM userspace expectations before changing device-tree binding.
3. Port the minimal NT36672 driver against Linux 6.12 only after confirming live SE14 electrical/pinmux facts.
4. Collect serial/pstore/logcat evidence during a controlled test. Record each stage separately: POCO logo, bootanimation, interactive homescreen, then repeated cold boots.
5. Keep updating this directory; README remains untouched.


## 2026-12-23 — inactive-component audit and SDM845 LMh activation

- Source/config audit found `CONFIG_QCOM_LMH` was inherited as a module (`m`) from generic arm64 defconfig. SDM845's Qualcomm Kconfig states LMh must be configured from the kernel on this SoC.
- Updated `arch/arm64/configs/synthink_beryllium.fragment` to request `CONFIG_QCOM_LMH=y` (commit `26466ca812866c5397033de4bf8b3a8096512df5`).
- Expanded `scripts/validate-beryllium-artifacts.py` to require built-in thermal/TSENS/QFPROM/CPUFreq-HW and USB gadget symbols and verify both SDM845 LMh nodes are present in compiled DTBs (commit `7c558da5d4836bd56473571420e64940131dc8b9`).
- Added `progress/INACTIVE-COMPONENTS-AUDIT.md` (commit `f08906adaf19b283577a027bb3d2edee6827f3dd`) with the source-level enabled/inactive inventory and rationale for keeping risky paths disabled.
- **CI for the final script/config revision is pending.** An earlier build attempt was cancelled by push concurrency before checkout/build; do not treat that attempt as a validation result.
- The existing NT11205 Novatek driver is not the beryllium NT36672 touchscreen driver. It remains unsuitable as a substitute. SE14 remains disabled pending live pinmux/rails/IRQ/reset confirmation.
- KGSL production is still intentionally not enabled: the external probe is compile/link evidence only, and DRM/MSM vs KGSL ownership remains unresolved.
- Hardware boot remains unverified: POCO logo -> bootanimation -> interactive homescreen still needs a controlled device test. No experimental artifact is approved for flashing.


### CI follow-up
- Config/service audit run [51285170832](https://github.com/synarwars/SynThink-6.12/actions/runs/51285170832) completed successfully after the LMh fragment change; both config merge and service-enabled audit steps passed. Artifacts: `beryllium-config-audit` and `beryllium-services-experiment`.
- Final artifact build run [51285191136](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136) is still running at the LLVM/ccache installation step; the resolved-config build and new LMh/thermal/USB/DTB validator have not run yet. Do not mark the LMh change build-verified until this run completes.
- KGSL compatibility run [51285191186](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191186) is independently progressing through header preparation. It remains a compile/link probe, not a production driver activation.


## 2026-12-23 — LMh, thermal/USB validator and compatibility CI completed

### Completed and verified
- Main experimental build [51285191136](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136) completed SUCCESS at source commit `7c558da5d4836bd56473571420e64940131dc8b9`. The `Resolve configuration and build` step, artifact upload and remaining build steps all completed successfully.
- This run exercised the final validator revision: built-in thermal/TSENS/QFPROM/CPUFreq-HW and USB gadget configuration assertions, compiled-DTB checks for both SDM845 LMh nodes, plus the existing Image/Image.gz and reserved-memory checks.
- Experimental artifact [17643490500](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136/artifacts/17643490500) was uploaded as `beryllium-experiment-not-for-flashing`. Artifact digest: `sha256:9948a3741834339c29ef026cf2d763a8a6172a6bd959fbc149e38295fa67e667`.
- KGSL compile/link probe [51285191186](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191186) completed SUCCESS. It built the full kernel, generated `Module.symvers`, passed external KGSL MODPOST and final module verification. Artifact [17643312014](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191186/artifacts/17643312014) contains the compatibility-probe report. This remains compile/link-only evidence, not production GPU enablement or runtime proof.
- Config/service audit [51285170832](https://github.com/synarwars/SynThink-6.12/actions/runs/51285170832) passed as separately recorded.

### CI caveat
- The `bakasu-source-preflight` job in run 51285191136 was cancelled before checkout, while the kernel build job succeeded. It was explicitly re-run using GitHub's single-job rerun endpoint; the rerun result must be checked before marking that job passed. Previous successful preflight [51283402261](https://github.com/synarwars/SynThink-6.12/actions/runs/51283402261) remains valid for its earlier source revision.

### Still open / not verified
- No physical boot has been performed for this artifact. POCO logo -> Android bootanimation -> interactive homescreen remains unverified. No boot.img/AnyKernel package is approved for flashing.
- The external KGSL module probe does not settle the DRM/MSM versus KGSL production ownership or Android KGSL UAPI. Keep production KGSL disabled.
- Minimal NT36672 touchscreen port and live SE14 pinmux/rail/IRQ/reset evidence remain pending. Do not enable the unrelated NT11205 driver as a substitute.
- Exact ROM ramdisk/header/cmdline/DTB handoff, panel bootloader splash transition and recovery/rollback route remain required before a controlled hardware boot test.
- Wi-Fi/modem, audio, camera, USB host/dual-role, charging, suspend/resume and stutter performance still require device validation.

### Next work order
1. Check the rerun of the cancelled BakaSU preflight job.
2. Continue source-level audits and port work only where the live ROM FDT/electrical facts are known; keep SE14 and KGSL production disabled until their gates are satisfied.
3. Compare exact boot header/cmdline/ramdisk and active Tianma DTB handoff before creating any test boot image.
4. Preserve recovery and the known-good boot image; only then arrange a controlled device test with pstore/serial/logcat capture at logo, bootanimation and homescreen.
- README remains untouched.


### BakaSU preflight retry completed
- The previously cancelled `bakasu-source-preflight` job was rerun and completed SUCCESS (job ID `158433147849`) in run [51285191136](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136).
- Preflight report artifact [17643478420](https://github.com/synarwars/SynThink-6.12/actions/runs/51285191136/artifacts/17643478420) was uploaded. This verifies the pinned BakaSU v1.0.0 source fetch and preflight/report step at the tested commit; it does not prove Manager detection, root shell, SELinux or runtime hooks on hardware.
- Both jobs in run 51285191136 are now SUCCESS: `build` and `bakasu-source-preflight`.


## 2026-12-23 — beryllium peripheral and Android handoff audit

### Source-level findings
- Re-read `arch/arm64/boot/dts/qcom/sdm845-xiaomi-beryllium-common.dtsi` against the current config fragment and validator.
- The common beryllium DTS explicitly enables the UFS host/PHY, GPU/GMU, MDSS/DSI, USB controller/HS PHY/QMP PHY, IPA, Venus, ADSP/CDSP, modem PIL, Wi-Fi node, Bluetooth child under UART6, WCD9340 codec, sound card, and PMI8998 charger/backlight paths. This confirms the nodes are described/enabled in source, not that their drivers or firmware are all available at runtime.
- The current boot validator directly checks UFS/PHY, display/DSI, GPU/GMU, panel compatible/status, fixed reserved-memory ranges, LMh nodes, and SE14 disabled state. It does not yet validate the peripheral-node set above or the required firmware files against a complete vendor firmware manifest.
- The primary beryllium fragment explicitly requests UFS, GENI I2C, display, thermal, USB gadget, crypto, SELinux and BakaSU. It does not itself explicitly request the complete audio, WLAN/IPA, modem, camera or media acceleration driver stacks. Their presence in DTS must not be mistaken for built-in driver readiness.
- Camera remains especially open: no camera sensor/module/EEPROM/actuator DT match or firmware-to-driver matrix was established in this pass. Do not add generic camera nodes or enable unrelated drivers speculatively.
- USB is configured as `dr_mode = "peripheral"` in the common DTS. This is appropriate for the current ADB-first boot evidence path; USB host/OTG mode is not established by this config and needs separate ROM/hardware evidence.

### Completed
- Added a cross-check inventory of source-enabled peripheral nodes versus explicit kernel config coverage to this status record.
- Kept the existing conservative policy: no speculative driver enables, no GPU ownership change, no SE14 enablement, no overclock, and no flashable package.

### Still pending
- Resolve exact ROM vendor module/firmware inventory for WLAN/IPA, Bluetooth, modem, audio, camera, video and charging.
- Verify which of those paths are required before Android reaches homescreen and which can safely be deferred.
- Add compiled-DTB assertions for stable, confirmed peripheral nodes only after checking the exact decompiled node names and runtime ROM FDT.
- Hardware test UFS mounts, display handoff, USB/ADB, thermal zones, audio, radio, charging and camera after a safe baseline boot.

No physical boot evidence is available. The acceptance target remains POCO logo -> bootanimation -> interactive homescreen; CI success alone is not a boot pass. README untouched.


## 2026-12-23 — expanded peripheral DTB handoff validation

### Code change
- Extended `scripts/validate-beryllium-artifacts.py` to fail if the compiled beryllium DTB loses any of these board-specific handoff declarations: WCN3990 Bluetooth compatible, SDM845 sound-card compatible, ADSP/CDSP firmware names, modem MBA/modem firmware names, IPA firmware name, Venus firmware name and Adreno 630 ZAP firmware name.
- The check is deliberately limited to compiled-DTB declarations. It does not claim those blobs are present in the ROM vendor partition, that remoteproc/IPA probes successfully, or that Android services can use them.
- Commits: `7300eac954cc97f9bbef6ba6229dcd4c21ee2e77` (validator additions), `961f87c37d7f68c32d3293e8ccda99dd16d46030` (removed a non-operative placeholder from the validator).

### CI currently running
- Full beryllium build run [51289080200](https://github.com/synarwars/SynThink-6.12/actions/runs/51289080200), head `961f87c37d7f68c32d3293e8ccda99dd16d46030`: build and BakaSU preflight jobs started; checkout was still in progress at the last poll. Final validator result is pending.
- KGSL compatibility probe [51289080099](https://github.com/synarwars/SynThink-6.12/actions/runs/51289080099) is also running. It remains compile/link-only and must not be confused with runtime GPU proof.
- Do not mark this validator extension complete until run 51289080200 passes.

### Still open
- No safe beryllium boot image has been assembled against the exact ROM boot header, cmdline, ramdisk and active DTB handoff. No hardware boot proof exists.
- The NT36672 touchscreen port is not implemented; NT11205 remains unrelated and must not be enabled as a substitute.
- GPU production ownership (DRM/MSM vs KGSL) remains unresolved; KGSL production stays disabled.
- Firmware availability in the target ROM and module/userspace compatibility for Wi-Fi, Bluetooth, audio, modem, IPA and Venus remain unverified.
- Camera sensor/module mapping remains unknown. No generic camera driver enablement is justified.
- SE14 remains disabled pending live pinmux, IRQ, reset polarity and rail verification.
- No overclock or speculative service/driver enablement before a bootable baseline.

README untouched. Hardware acceptance remains POCO logo -> Android bootanimation -> interactive homescreen, then repeated cold boot and pstore/logcat review.


### CI checkpoint — BakaSU preflight passed; kernel build still running
- In run [51289080200](https://github.com/synarwars/SynThink-6.12/actions/runs/51289080200), job `bakasu-source-preflight` completed SUCCESS, including immutable source fetch, hook marker report and artifact upload.
- The separate `build` job passed checkout and pinned BakaSU submodule verification. At the latest poll it was still installing LLVM/build dependencies; configuration, compile and the expanded DTB validator had not yet run.
- KGSL probe [51289080099](https://github.com/synarwars/SynThink-6.12/actions/runs/51289080099) had passed checkout and dependency installation and was restoring its compiler cache; KGSL build/link stages remained pending.
- This checkpoint is not a kernel build pass and not boot evidence.


## 2026-12-23 — first NT36672-family touchscreen code port submitted to CI

### Implemented in source
- Added `drivers/input/touchscreen/novatek-nt36xxx.c`: isolated per-device state, raw I2C retry helper using the downstream firmware I2C address 0x01, firmware-info read/checksum and resolution handling, threaded IRQ path, ten-slot protocol-B multitouch reporting and managed input/IRQ allocation.
- Added `CONFIG_TOUCHSCREEN_NT36XXX` Kconfig option and Makefile wiring.
- Enabled `CONFIG_TOUCHSCREEN_NT36XXX=y` in the beryllium experimental fragment so CI compiles the driver.
- Added validator requirement for the resolved config and workflow path trigger for touchscreen source changes.
- Existing `novatek-nvt-ts.c` / NT11205 driver was not modified.

### Safety boundary
- The driver is compiled into the experimental kernel but is not bound to hardware: SE14 / I2C14 DT node remains disabled. This avoids touching a potentially shared SPI/UART mux or using unverified IRQ/reset polarity and rails.
- This is the first minimal input-path port, not a complete downstream feature port. Firmware flashing, lockdown/config selection, proc/debug interfaces, ESD recovery, factory MP tests, panel notifier integration, suspend/resume and double-tap wake remain unported.
- Firmware-info checksum failure falls back to beryllium's known 1080x2246 defaults; this does not independently identify the silicon. Before enabling the node, add/verify the exact NT36672 trim-ID and board firmware variant against live device evidence.
- No DT node was added or enabled; no touch hardware test is claimed.

### CI
- New full build is triggered by the source/config/workflow commits. Record the run ID and final compile/validator result here after CI completes.
- Acceptance before any DT enablement: driver compile, exact SE14 pinctrl + interrupt + reset + rail verification, verified chip/firmware identity, successful probe, ten-slot event validation, suspend/resume and wake testing, and cold-boot to Android homescreen.

README untouched.


### NT36672 CI run opened
- Full build: [51290492811](https://github.com/synarwars/SynThink-6.12/actions/runs/51290492811), source commit `8fcabab53ee404716782585755c31143e04e5c2b`. Checkout and pinned BakaSU submodule verification passed; LLVM/dependency installation was still running at the latest poll. Driver compilation and artifact validator are pending.
- Config audit: [51290463674](https://github.com/synarwars/SynThink-6.12/actions/runs/51290463674), still installing tools; resolved config audit pending.
- The source and config are intentionally compiled while the SE14 DT node remains disabled. This is not hardware activation or touch validation.



## 2026-12-23 — full build and BakaSU verification; touchscreen I2C correction

### CI result (source commit `8fcabab53ee404716782585755c31143e04e5c2b`)
- Full main-branch build [51290492811](https://github.com/synarwars/SynThink-6.12/actions/runs/51290492811) completed SUCCESS: both `build` and `bakasu-source-preflight` jobs passed.
- The kernel build compiled the NT36xxx object, the pinned BakaSU v1.0.0 submodule and all kernel objects; `Image`, `Image.gz`, both beryllium panel DTBs and the artifact validator completed successfully.
- Kernel SHA-256: Image `8dfb3393d3843a152e0f126ea291dc45293ee71a64a326e32b173b826d7125fd`; Image.gz `6cb176d55e39d0c6170cdd558ddf56030e221364a1cd208ac32da1b4e263206d`.
- Tianma DTB SHA-256: `adbd18ddfa7f9a5258f11899b53c176e85af99c31de15fba6984d98ef888f610`; EBBG DTB SHA-256: `847ee722e5df2d9b77d061cbacb81e7544cc2ec312cb531473f2c2ea24582fcd`.
- Experimental artifact [17644672240](https://github.com/synarwars/SynThink-6.12/actions/runs/51290492811/artifacts/17644672240), digest `sha256:eea354997b21ecd52c180f5b1d8eea2851a951e998ef35de78e8b36b32be124c`. It is still explicitly **not for flashing**.
- BakaSU preflight artifact [17644587646](https://github.com/synarwars/SynThink-6.12/actions/runs/51290492811/artifacts/17644587646) verified all nine configured manual-hook markers and the automatic input-hook config. Build log shows BakaSU objects compiled under `drivers/kernelsu`; source includes the Manual Hook call sites in `kernel/sys.c`, `fs/read_write.c`, `fs/exec.c`, `fs/open.c`, `fs/stat.c` and `kernel/reboot.c`. This proves source integration and compilation, not Manager/root runtime behavior.
- ccache: 4,729 hits / 4,740 cacheable calls (99.77%) on this run.

### Post-CI source review and correction
- Review found the first NT36xxx I2C helper incorrectly used `0x01` as the I2C slave address. The beryllium controller is on client address `0x62`; `0x78` is the firmware-info register selector, not the slave address.
- Corrected `drivers/input/touchscreen/novatek-nt36xxx.c` in commit `4a2a9fc26ded416006b068e031040237f813d212` so both I2C messages use `client->addr`. This fix is **after** run 51290492811 and requires a fresh CI compile before it is considered validated.
- SE14/I2C14 remains disabled. The port is not hardware-tested and still lacks verified trim-ID/firmware identification, power/reset sequencing, suspend/resume and DT2W.

### Still open / boot gate
- No physical boot evidence: POCO logo -> Android bootanimation -> interactive homescreen remains unverified. Do not flash the experimental artifact.
- Exact ROM ramdisk/header/cmdline/DTB handoff and a recovery/rollback route must be validated before a controlled test image.
- GPU DRM/MSM versus KGSL production ownership, camera sensor mapping, vendor firmware/module matrix for Wi-Fi/Bluetooth/audio/modem/media, USB host/OTG, charging and runtime thermal behavior remain open.
- No stutter/smoothness or sustained thermal measurements exist for 6.12.
- Next CI must compile the corrected I2C helper; then continue device-tree/hardware evidence gathering without enabling unverified SE14 or changing the production GPU owner.
- README remains untouched.


### CI validation of the I2C address correction — pending
- Commit `4a2a9fc26ded416006b068e031040237f813d212` triggered full build [51294792262](https://github.com/synarwars/SynThink-6.12/actions/runs/51294792262).
- BakaSU source-preflight completed SUCCESS (job `158454712145`). The build job passed checkout and pinned submodule verification; LLVM installation was still in progress at the latest poll. Compile and artifact validation are not yet complete.
- Do not mark the I2C correction compile-verified until the build job and artifact validator pass.


## 2026-12-23 — touchscreen port consolidated onto shared Novatek driver

### Design correction
- Review of the initial standalone NT36672-family driver found that the kernel already contains the maintained Novatek NT11205 driver with the correct 6-byte contact decoder, parameter block parser, IRQ trigger selection, reset GPIO handling, multitouch slot lifecycle and suspend/resume path.
- A public upstream patch for NT36672A adds per-chip match data and validates the actual parameter-block chip ID/wake type: NT36672A uses chip ID `0x08` and wake type `0x01`; NT11205 remains `0x05` / `0x05`.
- Ported that per-chip model to the existing `novatek-nvt-ts.c` in commit `ff72364502cd1ad750fdba9b70a7f1d57b96976c`. The NT11205 behavior retains its original values. Added OF compatibles `novatek,nt11205-ts` and `novatek,nt36672a-ts`.
- Removed the standalone `novatek-nt36xxx.c`, its custom Kconfig symbol and Makefile object to avoid duplicate drivers, duplicate protocol handling and conflicting ownership. The beryllium fragment and validator now require `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y`.
- This approach is based on the established shared input driver rather than the earlier minimal custom event parser. The patch intentionally does not enable a touchscreen DT node or invent power-rail properties.

### Validation status
- Full CI build for the consolidated driver is pending. The previous successful run [51294792262](https://github.com/synarwars/SynThink-6.12/actions/runs/51294792262) covered the now-superseded standalone implementation, not this consolidated change.
- SE14/I2C14 remains disabled until live ROM FDT confirms pin mux, IRQ trigger, reset GPIO polarity, controller address and power supply contract. The upstream NT36672A patch's generic `vcc/iovcc` regulator names are not blindly copied because beryllium downstream records different rails.
- No physical touch test or boot test is claimed. Firmware parameter block must report NT36672A chip/wake identifiers at probe; touch events, suspend/resume and cold boot still require hardware validation.
- README remains untouched.


### CI for consolidated Novatek driver
- Consolidated driver source/config/validator commits triggered full build [51295839127](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127), run number 60. BakaSU source preflight passed (job `158458236766`). Kernel build passed checkout and pinned submodule verification; LLVM installation was still in progress at last poll. Compile and artifact validation remain pending.
- Earlier builds 55–59 were cancelled by the workflow's newest-push concurrency policy while sequential source/config commits were being applied. Run 60 is the current definitive build for the consolidated source.


## 2026-12-23 — consolidated Novatek + BakaSU full CI result (run 60)

- Main-branch full build [51295839127](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127) completed SUCCESS at commit `2b805789ce7f69506fe290cdad326a917edcbbce`. Both `build` and `bakasu-source-preflight` jobs passed.
- The consolidated shared Novatek driver implementation is now compile-verified: `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y`; the prior standalone `novatek-nt36xxx.c` driver and duplicate Kconfig/Makefile wiring are removed. This validates compilation only; the SE14/I2C14 node remains disabled and touch hardware is not yet active or tested.
- BakaSU v1.0.0 immutable source pin `5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac` passed preflight; all nine configured Manual Hook markers and automatic input hook config were present. The full build compiled `drivers/kernelsu`. Manager detection, `su`, SELinux runtime and reboot behavior remain unverified on device.
- Build produced Image (40,862,208 bytes; SHA-256 `88e7b5ca0f924bb3f88dddd8ea23eb4c4f2d8c1208fa013c70604154ae18129b`), Image.gz (15,504,512 bytes; SHA-256 `99eebe8afefe712a5a3badad99d3827922f75b0a6388827c09a3885e633087db`), Tianma DTB (SHA-256 `adbd18ddfa7f9a5258f11899b53c176e85af99c31de15fba6984d98ef888f610`) and EBBG DTB (SHA-256 `847ee722e5df2d9b77d061cbacb81e7544cc2ec312cb531473f2c2ea24582fcd`). Artifact [17647626258](https://github.com/synarwars/SynThink-6.12/actions/runs/51295839127/artifacts/17647626258), ZIP digest `sha256:ea3741bd67e284f3fafe8f679f706b8258605e48195b9ddd097d6b5f13fcab77`.
- Validator output: `PASS: config, raw/compressed kernel consistency, and both panel DTBs`. Peripheral firmware handoff strings, fixed reserved-memory ranges, enabled boot-critical nodes and required built-in config assertions were also checked by the validator.

### Still pending — do not mark as bootable
- Resolve production Adreno ownership (DRM/MSM vs KGSL) against the target ROM's KGSL userspace ABI; do not enable both drivers on the same GPU node.
- Obtain and compare the exact working ROM boot image/header, ramdisk, cmdline, DTB/DTBO and first-stage mount data; preserve a verified recovery/rollback route. No ROM-matched boot.img has been assembled.
- Verify live SE14 mux/IRQ/reset/rails and NT36672A chip/firmware identity before enabling the touch DT node; then test touch, suspend/resume and wake.
- Verify actual ROM firmware/module/userspace compatibility for Wi-Fi, Bluetooth, audio, modem, IPA, Venus/video and charger; map camera sensors/modules; test USB host/OTG separately from the current peripheral-mode ADB path.
- Measure thermal behavior, CPU/GPU scheduling/frequency and scrolling stutter after a baseline boot; no performance tuning/overclock is approved before stable hardware measurements.
- Physical acceptance remains POCO logo -> Android bootanimation -> interactive homescreen, then stable display/touch and repeat cold boots with pstore/logcat review. No device boot evidence exists. Artifact remains NOT FOR FLASHING. README untouched.


## 2026-12-23 — ROM boot-chain evidence and CI continuation

### Captured boot-chain facts (from the supplied archive)
- Archive SHA checks passed for all three images: `boot.img` SHA-256 `daeabf584cbb0ee332927d84781feed61e5bb18fa76f607f8eb7272ee56064ff`; `dtbo.img` `2daeb1f36095b44b318410b3f4e8b5d989dcc7bb023d1426c492dab0a3053e74`; `vbmeta.img` `3b6cff9b5651357af3f46e7bb786af75e09c7b32f4697f9909b74259bf6780e2`.
- Device context is POCO F1 / beryllium, running `4.9.337-Chimera-V4`; verified boot is green and vbmeta device state is locked.
- Boot partition image is 64 MiB and uses Android boot header v1, 4096-byte pages, kernel load address `0x8000`, ramdisk load address `0x01000000`, kernel payload size `0x00f8a7c9`, and gzip ramdisk size `0x0014c8f4`. The ROM cmdline includes `androidboot.boot_devices=soc/1d84000.ufshc` and the captured serial console/earlycon arguments.
- The kernel payload is gzip followed by five contiguous appended FDT blobs. The fifth FDT is the matching MP v2.1 candidate: board ID `69/0x45`, MSM ID `321/0x141` + `0x20001`, model `Xiaomi Technologies, Inc. Beryllium MP v2.1`.
- The 8 MiB DTBO image is entirely zero-filled; do not assume any active DTBO overlays. The 128 KiB vbmeta image has AVB0 magic. Do not modify vbmeta or claim an unlocked flashing path while the supplied device state remains locked.
- The original gzip cpio ramdisk decompresses to 3,030,432 bytes and contains 19 entries including `init` and `fstab.qcom`. Fstab first-stage mounts `system`, `cust` as `system_ext`, and `vendor`; all are ext4. The boot-device path is UFS. Preserve the original ramdisk and command line for any controlled repack.

### Latest CI outcomes
- Run [51307393534](https://github.com/synarwars/SynThink-6.12/actions/runs/51307393534) passed the full Linux 6.12 build plus external Qualcomm KGSL MODPOST and module link. This is compile/link evidence only.
- Run [51309870799](https://github.com/synarwars/SynThink-6.12/actions/runs/51309870799) independently passed the same KGSL compile/link probe.
- Build [51309871031](https://github.com/synarwars/SynThink-6.12/actions/runs/51309871031) compiled Image/Image.gz but failed at DTB validation because the parser used over-specific board-id text matching. The downloaded compiled DTBs were independently parsed: both contain board ID `0x45,0` and MSM ID `0x141,0x20001`. This was a validator/parser issue, not missing identity in the DTBs.
- Updated `scripts/validate-beryllium-artifacts.py` to parse numeric cells instead of exact formatting. The first correction had an escaping error, now corrected in commit `7785ecc5281438558120052939502f6d5d27e9c9`. Fresh main build [51310588131](https://github.com/synarwars/SynThink-6.12/actions/runs/51310588131) and KGSL probe [51310588169](https://github.com/synarwars/SynThink-6.12/actions/runs/51310588169) are queued/running; do not mark the corrected validator passed until the build completes.

### Source/release review
- Reviewed the Chimera beryllium MP v2.1 DTS source: it identifies the same MP v2.1 family and board ID 69; P0/P1/P2 DTS variants use board IDs 60/61/62. The supplied boot image's appended list includes those board variants and the matching MP v2.1 entry.
- Reviewed Chimera V5-PGO-Thin-LTO and V5 release asset inventories: they provide NSE, SE and Dynamic ZIPs at OC805/820/835/844. These are Linux 4.9 reference packages, not safe Linux 6.12 artifacts to transplant.
- SynThink-6.12 currently has no published GitHub Releases. BakaSU v1.0.0 official release is present and its pinned source preflight continues to pass.

### Next implementation steps
1. Finish run 51310588131 and keep the compiled-DTB validation fail-closed.
2. Add a reproducible `Image.gz-dtb` assembly step using the ROM-observed gzip-plus-appended-FDT format. Generate separate Tianma and EBBG variants because both share board ID 69 and cannot be assumed uniquely selectable when concatenated together; use the previously captured Tianma active-panel evidence for the primary candidate.
3. Build a boot-header-v1 inspection/repack validator that preserves the original ramdisk, cmdline, page size and load addresses and verifies partition-size bounds. Keep AVB/vbmeta untouched.
4. Resolve KGSL production ownership/UAPI before attempting Android graphics bring-up; compile probe success does not provide `/dev/kgsl-3d0` or vendor EGL compatibility.
5. Continue peripheral, touch, thermal and stutter work after a safe baseline boot path is established.

README remains untouched. No flashable ZIP or boot image is approved; physical POCO logo -> bootanimation -> homescreen is not yet verified.


## 2026-12-23 — second validator-format correction and appended-DTB prototype

- Full build run [51310588131](https://github.com/synarwars/SynThink-6.12/actions/runs/51310588131) compiled Image/Image.gz and both DTBs, then failed only because the validator expected a literal DSI `data-lanes` string. The property exists in the compiled tree but dtc formatting is not stable enough for exact text matching.
- Updated DSI lane validation to parse numeric cells `(0,1,2,3)` in commit `4935dbba282ee7f9834e6e2d6668cbaab707cffb`. New main build [51311375253](https://github.com/synarwars/SynThink-6.12/actions/runs/51311375253) and KGSL probe [51311375306](https://github.com/synarwars/SynThink-6.12/actions/runs/51311375306) are running; BakaSU preflight already passed. Await final compiled-DTB result.
- Independently tested a Python appended-DTB assembler against the run-62 kernel artifact and both compiled panel DTBs. It verified gzip decompression equals raw Image and produced: Tianma payload 15,609,465 bytes (SHA-256 `087a9d36ab6b6ac660357d61f80917c84b25d174bb2bd25384adf8d7936621e7`); EBBG payload 15,609,441 bytes (SHA-256 `9915207bc4f7733be65be0a48d998a285bb790093abd49cd3f2822fea267d474`). This is a local proof of the ROM-observed gzip+single-FDT byte layout; the assembler still needs to be committed and run in CI.
- Qualcomm KGSL compatibility probe [51310588169](https://github.com/synarwars/SynThink-6.12/actions/runs/51310588169) passed full kernel build, MODPOST and external module link. It remains a compile probe, not a production integration or runtime GPU result.
- AVB review of the supplied vbmeta found global flags value `3` (HASHTREE_DISABLED and VERIFICATION_DISABLED bits) and a hash descriptor named `boot`. The descriptor digest did not match the captured boot.img in the initial independent check; the vbmeta/boot pair and actual bootloader policy therefore remain unreconciled. Do not modify vbmeta, claim a verified AVB path, or flash a modified boot image based on the green/locked properties alone. See Android's AVB format/tool documentation: https://android.googlesource.com/platform/external/avb/.


## 2026-12-23 — compiled-DTB validation passes; appended payloads added to CI

- Full build [51311375253](https://github.com/synarwars/SynThink-6.12/actions/runs/51311375253) passed: kernel Image/Image.gz, both panel DTBs, corrected numeric board/MSM/DSI-lane validation, required config and BakaSU source preflight.
- Artifact [17653478139](https://github.com/synarwars/SynThink-6.12/actions/runs/51311375253/artifacts/17653478139) SHA-256 `6d809a8b5105a4169bd29d181c3f5ab4a0ea0668aa13a5eb0de779b64244c3ed`. This artifact predates the appended-DTB CI packaging change and remains not for flashing.
- KGSL probe [51311375306](https://github.com/synarwars/SynThink-6.12/actions/runs/51311375306) passed full kernel build, Module.symvers generation, KGSL external module compilation, MODPOST and final module link.
- Added `scripts/append-beryllium-dtb.py` and integrated it into the build workflow in commit `46506243e5971bce71dc6fa7ba9ea17b08588f17`. It validates gzip-to-Image equality, FDT board/MSM IDs and per-panel compatible, then emits `Image.gz-dtb` (primary Tianma), `Image.gz-dtb-tianma`, and `Image.gz-dtb-ebbg`. The artifact validator now verifies each payload is exactly Image.gz + its single DTB and includes all three in the build manifest.
- CI for the new packaging step is running: full build [51312022597](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597), KGSL probe [51312022545](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022545). Do not mark appended-DTB outputs passed until these finish.
- Reviewed the SynThink-5.4 source release assets. Its `boot-4.9-gua.img` SHA-256 is `7ee552be8c2351a096c908ea99bf55dcf75a2b75fbf5509343a980aff5b68f5e`, `boot-working.img` is `b706c230efba7702c24122888465b1300c7c9f4daa6c8ca6842e3862c49ec2a9`, and `boot.img` is `40aa0fc9aa015793eddc6153b32794bdc88004ea3b2507cfe40971d68c7c8682`. None matches the supplied current boot archive's `boot.img` SHA-256 `daeabf584cbb0ee332927d84781feed61e5bb18fa76f607f8eb7272ee56064ff`; do not substitute those older release images for the current ROM backup.

The new CI outputs are still kernel payloads only, not a complete boot.img or flashable package. Original ramdisk/header/cmdline and AVB/locked-boot policy remain separate gates. No 6.12 hardware boot to bootanimation or homescreen has been verified.


## 2026-12-23 — full boot-header-v1 candidate repack validated locally

- CI full build [51312022597](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597) passed the appended-DTB generation and validator. Artifact [17654406287](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022597/artifacts/17654406287), SHA-256 `212b1da7e750222f1509d2d36c62e69d723a7a25849c231c2ae2e59b7c36c8b0`, includes Tianma/EBBG `Image.gz-dtb` payloads and build manifest. Tianma primary payload SHA-256 `a142e4acb2585b523b50c356bd1a1303324f67d6c76076c51a40d8f468d97d49`; EBBG payload SHA-256 `cb23c6fff790bed913cc3fba52e5882982705e79e3939963236e03b24fc3d435`.
- Independent artifact inspection confirmed both appended payloads decompress to the exact 40,862,208-byte Image and leave precisely one 104,708-byte Tianma FDT or 104,684-byte EBBG FDT after the gzip member.
- KGSL probe [51312022545](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022545) also passed full kernel build, MODPOST and .ko link. Still no runtime KGSL/UAPI or SurfaceFlinger proof.
- New boot-base audit [51312452610](https://github.com/synarwars/SynThink-6.12/actions/runs/51312452610) downloaded all three SynThink-5.4 release boot assets. All three have the same v1/page/cmdline family but none has the exact live-ROM ramdisk SHA-256 `6aaefd6b80c6abb98fd1e99647dd889d73cc91314e5f7bc26c92a1539620e5ec`; no old release image is used as a substitute.
- The supplied vbmeta header has flags `0x3`: AVB defines bit 0 as HASHTREE_DISABLED and bit 1 as VERIFICATION_DISABLED. Its internal SHA-256 and RSA4096 signature verify against its embedded public key. The boot hash descriptor does not match the captured boot image, consistent with the signed verification-disabled flag; do not change vbmeta. AVB flag definitions are in AOSP avbtool source: https://android.googlesource.com/platform/external/avb/.
- Added `tools/bootchain/repack-boot-v1.py`. It requires the exact captured ramdisk hash/cmdline, checks the signed vbmeta verification-disabled flag and signature, preserves the v1 header/ramdisk/cmdline/load addresses, updates kernel_size and SHA1 boot ID, and enforces the 64 MiB partition bound.
- Used the supplied live-ROM `boot.img` + CI Tianma payload to build and validate a local 64 MiB candidate: SHA-256 `3997d41dbbf042616599b382cec6a1ce2c87102754d16b87465b919c7985ae1c`. The original 1,362,164-byte ramdisk and full cmdline were preserved exactly; boot header v1, appended FDT, vbmeta signature and disabled-verification flag checks passed.

This is a structurally validated boot.img candidate, not a device-validated kernel. No physical POCO boot test has yet shown logo -> bootanimation -> homescreen. Do not treat it as a daily-use release until controlled device boot confirms display, touch, storage, thermal and root behavior.


## 2026-12-23 — CI repacker regression test and boot-base audit correction

- Latest reference-inventory run [51313355050](https://github.com/synarwars/SynThink-6.12/actions/runs/51313355050) completed its download/inspection steps, but its report explicitly says **NO_MATCH**: all three public SynThink-5.4 release boot images have a different ramdisk SHA-256 from the captured live-ROM base. A green workflow conclusion must not be described as a matching boot-base result. None of those three images is substituted.
- Added tests/test_boot_v1_repack.py, a synthetic regression test for header-v1 repacking. It checks that the original cmdline, non-kernel header fields, ramdisk bytes and 64 MiB partition size are preserved while the kernel payload size/boot ID are updated.
- Wired that test into .github/workflows/boot-chain-reference-audit.yml. Actions run [51315445527](https://github.com/synarwars/SynThink-6.12/actions/runs/51315445527) is the first CI execution of this regression test; its result must be checked before marking the test passed.
- Important scope: the test mocks vbmeta verification and uses a synthetic boot fixture. It validates repacker container invariants only; it is not an AVB test, does not rebuild the locally inspected ROM candidate in CI, and does not establish hardware boot.
- The exact live-ROM base and vbmeta used for the locally inspected candidate are not present among the current SynThink-6.12 Actions artifacts or its GitHub Releases. The old 5.4 release assets are confirmed non-matches. Do not claim reproducible CI repacking against the exact ROM base until a trusted, already-available repository/CI source for that exact base is located.
- No physical POCO F1 evidence yet for logo -> Android bootanimation -> interactive homescreen. Keep experimental artifacts non-flashable; README remains untouched.


## 2026-12-23 — repacker regression CI result

- Regression test [51315445527](https://github.com/synarwars/SynThink-6.12/actions/runs/51315445527) passed in 0.248 s. It verified the synthetic 64 MiB header-v1 container, unchanged cmdline/non-kernel header bytes and exact ramdisk preservation while updating kernel size and boot ID.
- Test artifact [17654537480](https://github.com/synarwars/SynThink-6.12/actions/runs/51315445527/artifacts/17654537480) contains the boot-base inventory report. It again confirms NO_MATCH for all three 5.4 release images.
- The test intentionally mocks vbmeta verification; it is not cryptographic validation and is not a real ROM-base repack. Exact-base CI repacking and hardware boot remain open.


## 2026-12-23 — CI fail-closed test expansion

- Run [51315672295](https://github.com/synarwars/SynThink-6.12/actions/runs/51315672295) passed the revised synthetic repacker test. The log now explicitly says vbmeta verification was mocked; it no longer emits a misleading 'AVB signature valid' line. The 5.4 release reference audit again reports NO_MATCH for all three images.
- Added two negative regression cases: reject a non-Android boot base and reject a file without the AVB0 vbmeta header. They passed in [51316718741](https://github.com/synarwars/SynThink-6.12/actions/runs/51316718741): all 3 tests completed successfully. The run's reference audit again found `ramdisk_match=False` for `boot-4.9-gua.img`, `boot-working.img`, and `boot.img`; all three are `NO_MATCH` despite matching header v1/page size/cmdline.
- Exact live-ROM base and vbmeta were previously inspected locally (see docs/KNOWN-GOOD-4.9.md), and a local candidate was structurally validated; those exact private inputs are not present in current repo releases or CI artifacts, so the CI has not reproduced that exact-base repack. This distinction is retained deliberately.
- Current build #66 and KGSL #37 remain compile-only evidence. No 6.12 device boot, bootanimation, homescreen, touch, GPU UAPI, or BakaSU runtime pass is recorded.


## 2026-12-23 — latest fail-closed audit completed

- [CI run 51316718741](https://github.com/synarwars/SynThink-6.12/actions/runs/51316718741) completed successfully. The repacker regression suite ran 3 tests and passed, including malformed Android boot input and malformed vbmeta rejection.
- The same run compared all three public SynThink-5.4 release boot images against the captured live-ROM reference. Each had header v1, 4096-byte page and matching cmdline, but a different ramdisk SHA-256; result remains `NO_MATCH`. None is a safe substitute base.
- Audit artifact: [17654568275](https://github.com/synarwars/SynThink-6.12/actions/runs/51316718741/artifacts/17654568275).
- No changes were made to README. The next CI engineering focus remains driver/config compatibility and deterministic boot-chain validation; no experimental artifact is approved for flashing. Hardware boot stages (POCO logo, bootanimation, interactive homescreen) remain unverified.


## 2026-12-23 — first-stage Android dependency gate

- Commit [510c4e8b36c27991edd65872092d0a8a5c991090](https://github.com/synarwars/SynThink-6.12/commit/510c4e8b36c27991edd65872092d0a8a5c991090) strengthens `scripts/validate-beryllium-artifacts.py`: resolved Kconfig must retain built-in initramfs/devtmpfs, ext4+F2FS security, fscrypt/UFS inline crypto, AES/XTS/CTS/HMAC/SHA512, Binder/BinderFS, SELinux and pstore. This specifically guards first-stage storage, encrypted userdata and early crash diagnostics instead of treating a successful Image build as sufficient.
- Build workflow run [51317834413](https://github.com/synarwars/SynThink-6.12/actions/runs/51317834413) was triggered automatically by the push and is currently queued. Its result is pending; do not count these new gates as passed until the run completes.
- This change does not enable unverified touch/GPU drivers or change DTS hardware ownership. GPU KGSL-vs-DRM, vendor NT36xxx/FTS porting, peripheral runtime validation and all physical boot stages remain open. README untouched.


## 2026-12-23 — NT36xxx Linux 6.12 compatibility probe started

- Added CI workflow `.github/workflows/nt36xxx-compat-probe.yml` to fetch the beryllium vendor NT36xxx driver at pinned source commit `ac5535a4959e7dd0047d8e9568e028db0fd3b07c`, prepare Linux 6.12 ARM64 headers and attempt an external-module compile.
- Workflow run [51317844780](https://github.com/synarwars/SynThink-6.12/actions/runs/51317844780) is queued for the pinned-source attempt. Earlier unpinned trial [51317824306](https://github.com/synarwars/SynThink-6.12/actions/runs/51317824306) was superseded by the pinned workflow and must not be treated as the authoritative result.
- The driver is not copied into the active kernel tree, not enabled in Kconfig, and not selected for the device. This is deliberate: the legacy source enables firmware update, proc/MP test and wake gesture paths and includes old kernel APIs; compile and code review must identify/resolve 6.12 incompatibilities before integration.
- Still open: port fixes, exact NT36xxx firmware matching, I2C/IRQ/reset/regulator validation, suspend/resume and multitouch on hardware; FocalTech FT8719 variant remains a separate pending port. No boot-stage claim changes.


## 2026-12-23 — KGSL secure-aperture gate and current CI state

- Commit `cac791368680d61d17883a855cb0353771115699` adds a pre-build CI audit to the pinned Qualcomm KGSL compatibility workflow. It checks the Linux 6.12 SCM command ID, API declarations/exports, and KGSL's secure-firmware availability gate plus fallback path.
- KGSL probe run [51317955671](https://github.com/synarwars/SynThink-6.12/actions/runs/51317955671) is currently running. The secure-aperture source audit is an additional gate; full kernel build, Module.symvers, KGSL MODPOST and .ko link are still pending for this run.
- NT36xxx vendor-driver compatibility run [51317844780](https://github.com/synarwars/SynThink-6.12/actions/runs/51317844780) is also running; its pinned-source fetch is in progress, then Linux 6.12 header preparation and compile attempt follow. No touch driver has been integrated or enabled as a result yet.
- Main experimental build run [51317834413](https://github.com/synarwars/SynThink-6.12/actions/runs/51317834413) was cancelled by a subsequent push during dependency installation, before configuration/build. It is not a build result; rerun after the focused compatibility probes settle to avoid repeated cancellation.
- README untouched. No change to production GPU ownership or touchscreen DTS/driver selection has been made. Bootanimation and homescreen remain unverified on hardware.


## 2026-12-23 — touchscreen driver identity correction and CI gate

### Completed
- Removed `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=y` from the beryllium fragment. The in-tree source identifies that driver as NT11205 for an Acer tablet; it is not the beryllium vendor NT36xxx controller.
- Added `scripts/check-beryllium-touch-config.py` and wired it into the experimental build workflow. The report explicitly marks the vendor NT36xxx and FocalTech FT8719 ports as blocked rather than claiming touch support.
- Updated `scripts/validate-beryllium-artifacts.py` so it no longer requires the unrelated driver and fails if it is re-enabled.
- Updated `docs/TOUCHSCREEN-PORT.md` and `docs/PORT-STATUS.md`. README was not changed.

### CI
- Build run [51318062860](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062860) was triggered from validator commit `e4ef3ba5`; result is pending at this checkpoint.
- Earlier intermediate runs were cancelled by newer commits while the config/validator correction was being applied. Treat only the final run above as authoritative.

### Still blocked
- Port the actual Chimera NT36xxx and FocalTech FT8719 drivers to Linux 6.12 and compile them before enabling either.
- Verify live SE14 pinmux, IRQ, reset polarity and regulator ownership before enabling the I2C controller/touch nodes.
- No hardware touch or full boot test is claimed. Bootanimation and interactive homescreen remain unverified.


## 2026-12-23 — FocalTech FT8719 compatibility probe started

- Added `.github/workflows/focaltech-compat-probe.yml` to fetch the beryllium Chimera touchscreen source at immutable commit `ac5535a4959e7dd0047d8e9568e028db0fd3b07c`, prepare Linux 6.12 ARM64 headers, and attempt a compile-only build of the FocalTech core/FT8719 source.
- CI run [51318208575](https://github.com/synarwars/SynThink-6.12/actions/runs/51318208575) is queued. This is a compatibility probe only; it does not add or enable FTS in the shipping config or bind it to the device.
- NT36xxx probe run [51317996500](https://github.com/synarwars/SynThink-6.12/actions/runs/51317996500), KGSL probe run [51318062914](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062914), and main experimental build run [51318062860](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062860) are active after the latest source updates. Their outcomes must be checked before changing driver ownership or declaring a compile pass.
- README untouched. No hardware boot, bootanimation, homescreen, or runtime touch/GPU success is claimed.


## 2026-12-23 — touchscreen source-fetch issue corrected

- The first pinned NT36xxx probe [51317996500](https://github.com/synarwars/SynThink-6.12/actions/runs/51317996500) did not reach compilation: GitHub's upload-pack rejected fetching the commit SHA directly (`not our ref`). This was a source-fetch transport issue, not a Linux 6.12 compiler result.
- Corrected both NT36xxx and FocalTech probe workflows to fetch the `main` ref and assert its fetched HEAD exactly equals the recorded immutable source SHA before checkout/compile. This preserves pinning while avoiding the unsupported direct-SHA fetch.
- NT36xxx retry [51318297905](https://github.com/synarwars/SynThink-6.12/actions/runs/51318297905) is running; FocalTech retry [51318307940](https://github.com/synarwars/SynThink-6.12/actions/runs/51318307940) is queued. The earlier FocalTech run [51318208575](https://github.com/synarwars/SynThink-6.12/actions/runs/51318208575) is from the old fetch implementation and must not be treated as authoritative.
- KGSL probe [51318062914](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062914) has passed the new SCM aperture API/safety source gate and completed kernel header preparation; full kernel build and external KGSL module link are still running.
- README remains untouched. No touch or GPU driver is promoted into production config based only on these compile probes.


## 2026-12-23 — NT36xxx source-fetch correction

- Reviewed NT36xxx probe run [51317844780](https://github.com/synarwars/SynThink-6.12/actions/runs/51317844780): it did not reach compilation. The checkout step attempted to fetch the pinned SHA as an unadvertised shallow ref and failed with `not our ref`; the generated zero-error report was therefore not a compile result.
- Verified the immutable source pin directly against the upstream Chimera `main` branch API: `ac5535a4959e7dd0047d8e9568e028db0fd3b07c` is the current signed branch commit. Corrected the workflow to fetch `refs/heads/main` into an explicit remote-tracking ref, assert the exact SHA, and checkout that fetched ref.
- Expanded probe path filters to rerun when relevant Linux 6.12 kernel, input, include, or ARM64 sources change. Compile is skipped if source fetch fails, and the summary reports the fetch step outcome rather than treating an absent log as zero compile errors.
- Fix committed as `c010ede11134d0988340e1512f2b5559074bf639`. Awaiting fresh CI before claiming NT36xxx compile status. No touch driver has been enabled in the production config.


## 2026-12-23 — FTS/NT36xxx Linux 6.12 port probes restarted

- Fixed the FocalTech FT8719 probe with the same explicit immutable-source fetch pattern as NT36xxx: fetch Chimera `main` into `refs/remotes/origin/main`, assert the pinned commit, then checkout the verified ref. The probe now skips compile if source fetch fails and reports fetch outcome; relevant kernel/input/include/ARM64 changes trigger revalidation.
- FocalTech workflow fix commit: `9c2b87271ad9a5dab864ca7053cbe8de84373000`.
- NT36xxx corrected probe [51318411704](https://github.com/synarwars/SynThink-6.12/actions/runs/51318411704) is currently fetching the pinned source; compilation has not yet started.
- FocalTech earlier run [51318411580](https://github.com/synarwars/SynThink-6.12/actions/runs/51318411580) was triggered before the latest fetch/report correction and is still in progress. The corrected workflow will trigger again from the new commit.
- Both touch drivers remain disabled/unintegrated until their real Linux 6.12 compile results and device-specific IRQ/reset/regulator/firmware review pass. No claim of working touch or homescreen is made.


## 2026-12-23 — GPU and touchscreen port continuation

- Qualcomm KGSL compatibility run [51318062914](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062914) completed successfully. It passed the explicit SCM GPU-aperture API/availability gate, full Linux 6.12 kernel build and Module.symvers generation, external KGSL MODPOST, and final AArch64 `msm_kgsl.ko` link. Artifact: [17656291517](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062914/artifacts/17656291517). This remains compile/link evidence only; no KGSL runtime probe, device node, EGL/Vulkan, or SurfaceFlinger test has passed.
- Touchscreen source-pin audit found a one-character SHA mismatch in both legacy-driver probes. The actual Chimera `main` head is `ac5535a4959e7dd0047d8e9568e028db0fd3b07b`; workflows and this source reference have been corrected to that immutable SHA.
- New corrected Novatek probe: [51318817426](https://github.com/synarwars/SynThink-6.12/actions/runs/51318817426); corrected FocalTech probe: [51318817288](https://github.com/synarwars/SynThink-6.12/actions/runs/51318817288). Both were queued at this update; neither is counted as a compile result yet.
- Earlier failed touchscreen runs stopped at source SHA verification before compiling. They are source-fetch failures, not Linux 6.12 driver API compile failures. Do not interpret their zero compiler-error counts as successful builds.
- Vendor NT36xxx and FocalTech FT8719 source remain isolated compile candidates; neither is integrated/enabled in the production kernel config. Device-tree pinctrl/IRQ/reset/rail mapping, firmware availability, runtime probe, suspend/resume, gestures and touch tests remain open.
- README unchanged.


## 2026-12-23 — continued driver and GPU validation

### Passed
- Main beryllium experimental build [51318062860](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062860) completed successfully at source commit `e4ef3ba5e4248679631f6552518d0a7b1045bb38`. The resolved-config guard, wrong-NT11205-driver guard, full Image/Image.gz build, Tianma/EBBG DTB builds, appended-DTB generation and strict artifact validation all passed.
- Build artifact [17655178715](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062860/artifacts/17655178715) is still explicitly experimental / not for flashing. Image SHA256 `838e17b1db01716689b665ba310779fcd32ae1f7b354261ccea891d6c4fdec1d`; Image.gz SHA256 `0939944a302d8bae61d5ff22301e6e166c7ad7a7db95212a6f1b862cd80cf78b`; Tianma Image.gz-dtb SHA256 `80a0a93c58401493f1b7574be6916fecaed68fdd88717c26ab26a674e34f49f5`; EBBG Image.gz-dtb SHA256 `f8047add96a8863adc483e8d3252eee6640df31a21526cfac219b6ae91015af2`.
- KGSL candidate compatibility probe [51317955671](https://github.com/synarwars/SynThink-6.12/actions/runs/51317955671) completed successfully: full kernel build, Module.symvers, KGSL MODPOST and .ko link passed. ccache recorded 39,718 hits / 49,568 cacheable calls (80.13%). Artifact [17656662097](https://github.com/synarwars/SynThink-6.12/actions/runs/51317955671/artifacts/17656662097). This remains compile/link and SCM source-audit evidence only; GPU probe, KGSL device node/UAPI, vendor EGL/Vulkan/HWC and SurfaceFlinger are not validated.

### Touchscreen probe retry
- First NT36xxx run [51318297905](https://github.com/synarwars/SynThink-6.12/actions/runs/51318297905) and FocalTech run [51318307940](https://github.com/synarwars/SynThink-6.12/actions/runs/51318307940) failed during source checkout, before header preparation or compilation. Their generated reports showing zero compiler errors are NOT compile passes; no compile was attempted.
- Checkout workflows were revised to use a shallow sparse clone of Chimera main, verify the fetched HEAD equals the pinned source SHA `ac5535a4959e7dd0047d8e9568e028db0fd3b07c`, and only then stage source for compilation.
- Retry runs: NT36xxx [51318854221](https://github.com/synarwars/SynThink-6.12/actions/runs/51318854221) and FocalTech [51318864581](https://github.com/synarwars/SynThink-6.12/actions/runs/51318864581). Their source-fetch and Linux 6.12 compile outcomes are pending at this update. Older intermediate retries are superseded.
- Do not enable either driver in the production config until source fetch, compilation, Kconfig integration, and hardware probe/IRQ/reset/regulator validation pass.

### Still not achieved
- No physical POCO F1 boot from this 6.12 kernel is recorded. POCO logo -> bootanimation -> interactive homescreen remains unverified.
- GPU ownership and Android userspace ABI remain unresolved despite KGSL compile/link success.
- Touchscreen runtime, BakaSU Manager/`su`, SELinux runtime, panel handoff, UFS mounts, USB, charging, audio, camera, modem, Wi-Fi/Bluetooth and thermal/performance measurements remain open.
- README remains untouched. All generated kernel/DTB artifacts remain experimental and not approved for flashing.


## 2026-12-23 — CI queue and source-probe hardening

- Corrected both legacy touchscreen source pins to the actual Chimera `main` SHA `ac5535a4959e7dd0047d8e9568e028db0fd3b07b`. The earlier `...07c` pin was one character wrong and caused source-fetch failures before compilation.
- Corrected FocalTech probe reporting: it now records fetch and compile outcomes, requires object output, fails closed on compile errors or skipped stages, and uploads the diagnostic report. Added workflow concurrency so repeated pushes do not keep starting duplicate full header builds.
- Added equivalent concurrency serialization to the NT36xxx and KGSL probes. The beryllium experimental build already had branch concurrency.
- Corrected/serialized probe runs now executing: NT36xxx [51319061196](https://github.com/synarwars/SynThink-6.12/actions/runs/51319061196), FocalTech [51319045019](https://github.com/synarwars/SynThink-6.12/actions/runs/51319045019), KGSL [51319083749](https://github.com/synarwars/SynThink-6.12/actions/runs/51319083749). These are pending; do not count them as passes.
- Last completed KGSL result remains [51318062914](https://github.com/synarwars/SynThink-6.12/actions/runs/51318062914) SUCCESS for SCM gate + full kernel + external module MODPOST/link. It still does not validate runtime GPU or boot.
- Firmware source review found three matching Novatek Intel HEX firmware files in the Chimera source (`novatek_nt36672_e10.fw.ihex`, `...hw01.fw.ihex`, `...hw02.fw.ihex`). Convert/checksum/size validation and Android firmware-loader placement remain to be implemented; do not enable the legacy firmware updater until verified.
- No vendor touchscreen driver has been integrated or enabled yet. No physical POCO F1 boot, bootanimation, homescreen, or touch runtime pass is recorded.
- README unchanged.


## 2026-12-23 — touchscreen probe setup blocker isolated

- The first corrected NT36xxx/FT8719 source fetch succeeded and verified Chimera main at the pinned commit. The following header-preparation step failed before driver compilation because `drivers/kernelsu/Kconfig` was absent: these standalone probe workflows checked out the kernel repository without initializing its `KernelSU` submodule.
- This was a CI harness dependency issue, not a touchscreen source/API compiler result. No compile pass or compile failure is claimed for either driver from those attempts.
- Fixed both workflows to checkout submodules (`submodules: true`) before Kconfig preparation. Latest retry runs are NT36xxx [51319159057](https://github.com/synarwars/SynThink-6.12/actions/runs/51319159057) and FocalTech [51319167677](https://github.com/synarwars/SynThink-6.12/actions/runs/51319167677); source fetch, header preparation and compile outcomes are pending.
- Do not enable either driver based on these CI setup retries. A successful Linux 6.12 compile is the next gate, followed by controlled hardware validation of I2C probe, IRQ, reset, regulators, suspend/resume and touch reporting.


## 2026-12-23 — vendor touchscreen source now compiles far enough to expose DRM API gap

- With the `KernelSU` submodule checked out, both pinned Chimera source fetches and Linux 6.12 header preparation succeeded in NT36xxx run [51319159057](https://github.com/synarwars/SynThink-6.12/actions/runs/51319159057) and FT8719 run [51319167677](https://github.com/synarwars/SynThink-6.12/actions/runs/51319167677).
- Both driver compile attempts then stopped at the same first blocker: `fatal error: drm/drm_notifier.h: file not found` (NT36xxx `nt36xxx.c:34`; FocalTech `focaltech_core.c:39`). This header is a Chimera/vendor-only DRM blank notifier, absent from upstream Linux 6.12. No driver object or module was produced; these are compile failures, not passes.
- The NVT path also calls the vendor-only `drm_panel_reset_skip_enable()`; merely copying the missing header or stubbing that call would leave display/touch coordination incomplete. Next port task is to replace the legacy notifier dependency with a deliberate Linux 6.12 display blank/unblank integration and preserve touch suspend/resume/gesture ordering, then rerun both compile probes.
- The failed probe reports are uploaded with runs [51319159057](https://github.com/synarwars/SynThink-6.12/actions/runs/51319159057) and [51319167677](https://github.com/synarwars/SynThink-6.12/actions/runs/51319167677). Both drivers remain disabled and unintegrated.
- Do not claim touch works or enable either driver until the port compiles cleanly and device-level IRQ/reset/regulator/gesture tests pass.


## 2026-12-23 — firmware and legacy notifier port

- Novatek firmware audit [51319332864](https://github.com/synarwars/SynThink-6.12/actions/runs/51319332864) completed SUCCESS. All three Chimera Intel HEX images converted with per-record checksum validation, contiguous-address validation, exact 118,784-byte size, and firmware-version/complement validation.
  - `novatek_nt36672_e10.fw`: SHA-256 `bba5f11bc1f63b6d9dafd144609156078be19c97b7c5534d7b5185a5816477b6`.
  - `novatek_nt36672_e10_hw01.fw`: SHA-256 `180710c2b44268dee470224612fcee60d84a5ade3a3403866590049a38d57575`.
  - `novatek_nt36672_e10_hw02.fw`: SHA-256 `da8ddaa29f555a6cdf7860640b23cc3570a007f6c2addea2fb5466769d6f3ca1`.
  - Validated firmware artifact: [17655403666](https://github.com/synarwars/SynThink-6.12/actions/runs/51319332864/artifacts/17655403666). These binaries are build artifacts only; no firmware-loader path has been enabled in the kernel.
- Both legacy touch drivers fetched successfully at the corrected Chimera source pin, then their first compile attempt stopped on the same obsolete vendor header `drm/drm_notifier.h`.
- Added a guarded compile-probe adapter at `tools/compat/port-legacy-touch-notifier.py`: it maps the legacy screen-blank callback to Linux fbdev blank notifications, removes the vendor-only panel-reset-skip calls from the isolated NVT probe, and leaves the upstream source repository untouched. The probe enables CONFIG_FB only in its temporary compile config; production config is unchanged.
- Re-run after adapter: NT36xxx [51319735662](https://github.com/synarwars/SynThink-6.12/actions/runs/51319735662) and FocalTech [51319772481](https://github.com/synarwars/SynThink-6.12/actions/runs/51319772481) are in progress; no compile pass claimed yet. Runtime screen-blank notification behavior must be verified on target ROM because fbdev event delivery is not guaranteed by a DRM-only display stack.
- KGSL revalidation [51319083749](https://github.com/synarwars/SynThink-6.12/actions/runs/51319083749) completed SUCCESS after workflow serialization: secure SCM gate, full kernel build, Module.symvers, external KGSL MODPOST and final .ko link all passed. Still compile/link only.
- Current blockers remain: touch driver API compile, hardware-specific IRQ/reset/pinctrl/rail mapping, firmware loading, KGSL sole-driver ownership/UAPI runtime, Android first-stage boot, bootanimation and homescreen. README unchanged.


## 2026-12-23 — touchscreen probe dependency correction

- The first notifier-adapter reruns [51319735662](https://github.com/synarwars/SynThink-6.12/actions/runs/51319735662) and [51319772481](https://github.com/synarwars/SynThink-6.12/actions/runs/51319772481) did not reach driver compilation. Their Kconfig preparation failed because the external probe checkout omitted the KernelSU submodule required by `drivers/kernelsu/Kconfig`.
- Fixed both probe workflows to checkout submodules, retained isolated `CONFIG_FB=y` for the fbdev notifier compatibility adapter, and gated compilation on successful source fetch and header preparation.
- Current reruns: NT36xxx [51320053970](https://github.com/synarwars/SynThink-6.12/actions/runs/51320053970), FocalTech [51320053954](https://github.com/synarwars/SynThink-6.12/actions/runs/51320053954). Both are pending; no driver compile result is claimed.
- The failure was in the probe environment, not a touchscreen driver compile error. The first confirmed driver-level blocker remains the obsolete `drm/drm_notifier.h` include, now handled by the guarded adapter before the next compile attempt.


## 2026-12-23 — latest serialized touchscreen attempts

- The first post-submodule runs [51320053970](https://github.com/synarwars/SynThink-6.12/actions/runs/51320053970) and [51320053954](https://github.com/synarwars/SynThink-6.12/actions/runs/51320053954) were cancelled during dependency installation by newer main-branch pushes; they did not reach header preparation or driver compilation.
- The current latest serialized attempts are [NT36xxx 51320189210](https://github.com/synarwars/SynThink-6.12/actions/runs/51320189210) and [FocalTech 51320189450](https://github.com/synarwars/SynThink-6.12/actions/runs/51320189450). At this checkpoint both are running; the compile stage has not yet been reached.
- Current main beryllium build [51320189400](https://github.com/synarwars/SynThink-6.12/actions/runs/51320189400) has passed BakaSU submodule verification and is installing the LLVM build dependencies; the full kernel build remains pending.
- Keep cancelled attempts distinct from source/compile failures. Do not claim touchscreen or kernel boot success until the current attempts and hardware acceptance gates complete.


## 2026-12-23 — DRM panel notifier bridge and next touch API blockers

### Kernel-side changes
- Added `include/drm/drm_notifier.h` and a blocking notifier chain in `drivers/gpu/drm/drm_panel.c`. Panel unprepare now emits early powerdown before panel teardown and normal powerdown after success; prepare emits early unblank before panel initialization and normal unblank after success. Failed transitions send the inverse normal event so touch state can recover.
- Added gesture reset coordination to the DRM panel core and connected the Tianma NT36672A panel reset path to retain its reset line when NVT gesture wake requests it. This must still be checked on hardware; no gesture/runtime claim is made.
- The complete kernel build [51320189400](https://github.com/synarwars/SynThink-6.12/actions/runs/51320189400) passed with these DRM changes. Both panel DTB outputs and strict artifact validation passed. Artifact [17657600989](https://github.com/synarwars/SynThink-6.12/actions/runs/51320189400/artifacts/17657600989); it remains not for flashing.
- KGSL probe [51320189413](https://github.com/synarwars/SynThink-6.12/actions/runs/51320189413) passed full kernel build, Module.symvers, MODPOST and external module linking. Compile-only; no runtime GPU proof.

### Touchscreen Linux 6.12 blockers found
- After the notifier bridge was added, the legacy driver compile advanced and exposed API incompatibilities rather than missing display headers.
- NT36xxx compile [51320738813](https://github.com/synarwars/SynThink-6.12/actions/runs/51320738813): 14 errors. Main blockers: `file_operations` -> `proc_ops`, legacy `of_get_named_gpio_flags`, missing pinctrl consumer declarations, Linux 6.12 `class_create` signature, and I2C probe/remove callback signatures.
- FocalTech compile [51320748181](https://github.com/synarwars/SynThink-6.12/actions/runs/51320748181): 16 errors. Main blockers: missing pinctrl/of-GPIO headers, legacy `of_get_named_gpio_flags`, `file_operations` -> `proc_ops`, and I2C probe/remove callback signatures.
- Extended the temporary port script to adapt those APIs for compile probes and enabled Qualcomm pinctrl in `synthink_beryllium.fragment`. These are probe-side source transformations only; the vendor drivers are not yet integrated into the kernel tree.
- Latest validation runs: NT36xxx [51321405770](https://github.com/synarwars/SynThink-6.12/actions/runs/51321405770), FocalTech [51321405873](https://github.com/synarwars/SynThink-6.12/actions/runs/51321405873), and full build [51321405777](https://github.com/synarwars/SynThink-6.12/actions/runs/51321405777). Outcomes pending at this update.

### Still open
- Both touch drivers must compile with zero errors, then be integrated with Kconfig/Makefile and firmware/pinctrl/IRQ/reset details reviewed. Probe success alone is not runtime touch proof.
- GPU ownership/ABI, UFS/first-stage mounts, USB, charging, audio, camera, modem, Wi-Fi/Bluetooth, BakaSU runtime, thermal/performance and actual boot stages remain open.
- No physical boot has reached verified bootanimation or interactive homescreen. Do not flash experimental artifacts. README untouched.


## 2026-12-23 — touch-driver CI fetch correction and rerun

- Corrected the interpretation of NT36xxx probe [51317844780](https://github.com/synarwars/SynThink-6.12/actions/runs/51317844780): it failed at source retrieval (`not our ref`), skipped header preparation and compilation, and its earlier `0 compiler errors` line was not a compile result. NT36xxx is still not compiled or integrated.
- Verified the live Chimera `main` branch SHA via GitHub API: `ac5535a4959e7dd0047d8e9568e028db0fd3b07b`. The probe workflow's expected SHA matches that branch and the source fetch now clones the branch then asserts the exact fetched SHA before copying driver sources.
- Corrected the touch port report to fail closed unless source fetch, header prep and compile all succeed and at least one object is produced. The report now prints `N/A — compile not run` when no compiler log exists.
- Rerun [NT36xxx CI 51323479853](https://github.com/synarwars/SynThink-6.12/actions/runs/51323479853) is in progress; checkout has not yet completed at the time of this update. FocalTech workflow [51323479782](https://github.com/synarwars/SynThink-6.12/actions/runs/51323479782) is queued/pending; no compile result yet.
- Touch drivers remain disabled and unintegrated pending successful compile, code review of API adaptations, and real I2C/IRQ/reset/firmware testing. No claim of touch functionality or homescreen boot is made.
- README remains untouched. No experimental boot artifact is approved for flashing.


## 2026-12-23 — touchscreen CI results and fast-probe redesign

### Latest completed source compatibility results
- NT36xxx/NVT probe [51323479853](https://github.com/synarwars/SynThink-6.12/actions/runs/51323479853) completed successfully against Chimera source pin `ac5535a4959e7dd0047d8e9568e028db0fd3b07b`: source fetch verified, Linux 6.12 headers prepared, 7 driver object files produced, zero compiler errors. Artifact: [17663770608](https://github.com/synarwars/SynThink-6.12/actions/runs/51323479853/artifacts/17663770608). This was a full external module build and took about 54 minutes; it is compile evidence only, not a hardware probe.
- FocalTech/FT8719 probe [51323479782](https://github.com/synarwars/SynThink-6.12/actions/runs/51323479782) compiled its C translation units but failed at MODPOST on three unresolved vendor externals: `dsi_get_display_name`, `upgrade_func_ft8719`, and `upgrade_func_ft5452`. Artifact: [17663355443](https://github.com/synarwars/SynThink-6.12/actions/runs/51323479782/artifacts/17663355443). These must be mapped to real implementations/exports or deliberately removed with behavior-safe alternatives; do not fake stub implementations.
- Neither driver is enabled in the production beryllium config or claimed functional on hardware.

### CI speed change committed to main
- NT36xxx workflow update: `aac2084edf89afc7ff5f17700a5e3c07c98c9ef7`.
- FocalTech workflow update: `eb25d1b66b2622aa87a4372838ab57290189bb42`.
- Both compatibility jobs now run `prepare modules_prepare` rather than redundantly building the entire `Image modules` kernel, then compile/link only the composite driver object. This removes the expensive duplicate kernel Image/modules build from the compatibility-only jobs; it deliberately does not claim MODPOST/export resolution. The main beryllium build remains the full Image/DTB validation gate.
- Next verify both updated workflows actually reach their object targets. If the external-object target syntax is rejected, fix from the observed log rather than reverting to a 55-minute duplicate build.
- FocalTech MODPOST externals remain a separate unresolved integration item; this faster object probe must not hide or mark those symbols resolved.

### Boot acceptance remains blocked on physical testing
- No CI result proves POCO logo -> Android bootanimation -> interactive homescreen. Preserve the exact known-good ROM boot header/ramdisk/cmdline and keep experimental artifacts not for flashing until device evidence exists.
- Open: resolve FocalTech vendor externals, runtime touch controller identity/IRQ/reset/rails/firmware, GPU single-driver ownership, BakaSU runtime, full peripheral verification, boot-stage test, and post-boot stutter/thermal measurements.
- README remains untouched.


## 2026-12-23 — latest touchscreen compatibility CI checkpoint

### Completed
- Novatek NT36xxx compatibility probe [51340322721](https://github.com/synarwars/SynThink-6.12/actions/runs/51340322721) passed after the fast header-preparation path; the pinned Chimera source was fetched and its composite driver object linked. Artifact: [17666191839](https://github.com/synarwars/SynThink-6.12/actions/runs/51340322721/artifacts/17666191839).
- FocalTech FT8719/FT5452 compatibility probe [51340770175](https://github.com/synarwars/SynThink-6.12/actions/runs/51340770175) passed after correcting the temporary source-port script. Artifact: [17666322264](https://github.com/synarwars/SynThink-6.12/actions/runs/51340770175/artifacts/17666322264).
- FocalTech report confirms 11 objects produced, including both nested firmware-upgrade objects and successful relocatable link of focaltech_ts.o.
- Removed the optional legacy Visionox-only dsi_get_display_name() gate from the temporary FocalTech port copy. Neither beryllium panel DTS sets focaltech,check-display-name; no fake DSI provider was added. Inspection of the linked object confirms the three previously identified vendor externals (dsi_get_display_name, upgrade_func_ft8719, upgrade_func_ft5452) are no longer undefined.
- The earlier failed FTS run [51340342274](https://github.com/synarwars/SynThink-6.12/actions/runs/51340342274) was a port-script regex matching defect, not a C compile failure; the corrected run above is authoritative.

### Still open / not claimed
- These are external compile + relocatable-link probes only. They do not run full kernel MODPOST against the final Module.symvers, do not integrate either driver into the in-tree Kconfig/Makefile, and do not prove I2C probe, IRQ, reset, regulators, firmware update, gestures, suspend/resume or multitouch on hardware.
- Current SynThink beryllium DTS still has no active I2C14 touchscreen node/pinctrl configuration. The Chimera MP source contains both Novatek and FocalTech nodes, but they share the same GPIO31/32 and power resources; do not blindly enable both on one physical handset. Use observed controller/panel variant evidence to select a safe node before activation.
- No new full beryllium kernel build was triggered by these tools/compat probe-only changes. The last full kernel build remains [51321405777](https://github.com/synarwars/SynThink-6.12/actions/runs/51321405777) SUCCESS; it proves Image/DTB build and artifact validation only.
- No 6.12 physical boot evidence exists. POCO logo → Android bootanimation → interactive homescreen remains unverified; no experimental artifact is approved for flashing.

README remains untouched.


## 2026-12-23 — GPU ownership and BakaSU configuration audit

### GPU / graphics
- Reconfirmed the working ROM's KGSL runtime baseline: /dev/kgsl-3d0 (major 234, minor 0), bound kgsl-3d platform driver, Adreno630v2, msm-adreno-tz governor and the recorded frequency table. The current 6.12 resolved config has DRM_MSM=y and no production QCOM_KGSL selection.
- Qualcomm KGSL candidate 9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473 previously passed full kernel Image/modules, generated Module.symvers, external-module MODPOST and msm_kgsl.ko link in [51312022545](https://github.com/synarwars/SynThink-6.12/actions/runs/51312022545). This is not runtime GPU proof.
- Static ownership audit found two independent DRM/MSM GPU match lists: drivers/gpu/drm/msm/adreno/adreno_device.c and drivers/gpu/drm/msm/msm_drv.c. Both currently match qcom,adreno and qcom,kgsl-3d0. The KGSL candidate also matches qcom,adreno and qcom,kgsl-3d0. Therefore the current generic compatible is a real dual-bind risk.
- A naive DTS compatible addition is not accepted: KGSL's adreno probe has logic for separate legacy KGSL and generic Adreno nodes, while DRM MSM still lists the legacy KGSL compatible. Also, DRM MSM's render open path calls adreno_load_gpu and relies on its own GPU component. A display-only DRM/KMS plus separate KGSL design must be proven against the ROM HWC/SurfaceFlinger path before changing the production match tables or DT.
- Next gate: test a controlled single-owner design in CI, keeping DPU/DSI display support and KGSL UAPI ownership distinct, then validate secure SCM aperture availability, KGSL node/ioctl/mmap, firmware/GMU, devfreq and Android graphics userspace on device. Do not enable two owners or apply clock/voltage tweaks.

### BakaSU
- Latest full-build preflight [51321405777](https://github.com/synarwars/SynThink-6.12/actions/runs/51321405777), artifact [17657697425](https://github.com/synarwars/SynThink-6.12/actions/runs/51321405777/artifacts/17657697425), reports all nine required manual-hook markers PRESENT and automatic input-hook configuration PRESENT.
- The same build artifact's resolved .config contains CONFIG_KSU=y and CONFIG_KSU_MANUAL_HOOK=y. The kernel build passed; BakaSU source is pinned to v1.0.0 commit 5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac.
- Manager detection, actual su command, SELinux policy interaction, input hook behavior and reboot/runtime stability remain untested on the POCO F1. Do not claim root support runtime-complete yet.

### Boot gate
- Last full kernel build [51321405777](https://github.com/synarwars/SynThink-6.12/actions/runs/51321405777) passed Image/Image.gz, Tianma and EBBG DTB compilation, appended-DTB generation and artifact validation.
- The current build config still has no integrated beryllium NT36xxx/FT8719 driver and the current DTS has no active SE14 touchscreen node. The successful external touch probes do not close this integration gap.
- No physical 6.12 boot evidence exists. POCO logo, Android bootanimation and interactive homescreen are three separate acceptance stages; none may be marked passed from CI alone.


### Latest rerun correction (same source pin, final probe script revision)
- Novatek NT36xxx was rerun on final compatibility-script commit [6b070bf4](https://github.com/synarwars/SynThink-6.12/commit/6b070bf4bf6cfb753f7f82cc4df1f0bd4eb230c0): [CI 51340770395](https://github.com/synarwars/SynThink-6.12/actions/runs/51340770395) SUCCESS; artifact [17665762271](https://github.com/synarwars/SynThink-6.12/actions/runs/51340770395/artifacts/17665762271).
- FocalTech on the same commit: [CI 51340770175](https://github.com/synarwars/SynThink-6.12/actions/runs/51340770175) SUCCESS; artifact [17666322264](https://github.com/synarwars/SynThink-6.12/actions/runs/51340770175/artifacts/17666322264).


## 2026-12-25 — installer now stages the full built module tree

- Found a packaging defect: the build staged every `.ko` under `out/modules-root/lib/modules`, but the recovery ZIP copied only `msm_kgsl.ko`.
- Updated `scripts/package-beryllium-anykernel.sh` on `main` (latest installer commit `af5b561baf707aa90daea28dc640cd46f6cf2949`) to copy the complete `modules_install` tree into each Tianma/EBBG AnyKernel ZIP, preserving per-kernel-version directories and depmod metadata (`modules.dep`, `modules.alias`, etc.). The installer installs that tree under `/vendor/lib/modules/synthink-6.12`.
- Added fail-closed package checks: the ZIP's `.ko` count must equal the build's module inventory; depmod metadata and KGSL compatibility copy must exist. The build must produce more than one module or packaging fails instead of silently shipping a one-module ZIP.
- KGSL remains the only automatically loaded module for now. Other built modules are installed and available, but are not blindly loaded until their dependency order, ROM firmware availability, init triggers, and SELinux access are validated. This is deliberate boot-safety gating, not a claim that every module is active.
- CI run `51720122943` was superseded/cancelled while the installer script was being corrected. A fresh run for the latest commit is required; no package pass is claimed yet.
- No README changes. Physical boot, display-to-bootanimation, and homescreen remain unverified.


## 2026-12-25 — recovery installer loads the beryllium module set

- Inspected the actual CI artifact from run `51720165294`: `modules_install` produced **1,269 individual .ko files** (72 MB uncompressed, 18 MB compressed). The earlier installer defect was real: the ZIP stage copied only KGSL and omitted the rest.
- The installer now stages the full `modules_install` tree for both Tianma and EBBG, including the kernel-release directory, every built `.ko`, and depmod metadata. Packaging validates that the ZIP module count equals the build inventory.
- Added `scripts/generate-beryllium-module-loadlist.py`. It resolves `modules.dep` recursively and produces a dependency-ordered list. The current device roots cover KGSL, QRTR-SMD, IPA, RMNET, WCN3990 ath10k-SNOC Wi-Fi, Qualcomm Bluetooth, SDM845/QDSP6 audio, and Venus decode/encode. The observed build artifact resolves these roots to **46 modules including dependencies**.
- The AnyKernel installer writes all 1,269 modules under `/vendor/lib/modules/synthink-6.12/<kernel-release>/` and creates `/vendor/etc/init/init.synthink-modules.rc` to load the selected 66 in dependency order at `late-fs`. Unrelated architecture drivers are packaged but not blindly loaded. SELinux labels are restored recursively. Existing unowned module trees are protected from overwrite.
- Fixed the EBBG validator's line-wrap false failure: the D6 gamma bytes were present in the C array but split across source lines; the check now permits whitespace between byte values.
- The module packaging/load-list change is in CI; no ZIP pass or device runtime load is claimed until the current Actions run completes. Firmware availability, Wi-Fi/audio/BT/IPA/Venus probe and SELinux runtime still require device validation.
- No README changes.


## 2026-12-25 — installer packaging path validation correction

- Latest build run [51725393576](https://github.com/synarwars/SynThink-6.12/actions/runs/51725393576): kernel compilation, module installation (1,269 .ko), 66-entry beryllium dependency list, touchscreen/artifact checks, and both Tianma/EBBG appended-DTB checks passed.
- The run failed only in the AnyKernel packaging step. Root cause: its pre-ZIP check looked for `modules/lib/modules/kernel/...`, but `modules_install` preserves the kernel release directory, so the real path is `modules/lib/modules/<kernel-release>/kernel/...`.
- Corrected `scripts/package-beryllium-anykernel.sh` on main in commit `6c4348d8cca6ec3923e19141ec002a138875053f`: resolve the installed kernel-release directory and validate each selected module plus depmod metadata beneath it.
- A fresh CI run is required to verify both panel ZIPs. No installer pass, flash approval, or physical boot is claimed yet.
- README untouched.
