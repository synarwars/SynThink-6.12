# SynThink 6.12 — Adreno 630 KGSL port work plan

## Acceptance target

The working POCO F1 / beryllium ROM uses Qualcomm's proprietary Adreno userspace. The 6.12 kernel must provide the KGSL UAPI expected by that userspace, not merely a GPU driver that can initialize the Adreno hardware. Runtime acceptance is:

- `/dev/kgsl-3d0` is created with the expected character-device interface.
- KGSL ioctl and mmap operations work with the ROM's EGL/Vulkan/HWC stack.
- Required sysfs and devfreq interfaces exist, including the device and frequency/busy information used by the ROM's GPU tooling.
- Firmware, GMU, IOMMU/SMMU, power/clock, bus bandwidth and thermal paths work without repeated GPU faults or resets.
- SurfaceFlinger starts, bootanimation renders, and the launcher reaches an interactive homescreen.

A successful compile or device-node creation alone is not sufficient.

## Known-good Linux 4.9 runtime reference

User-supplied live output from the working ROM confirms:

- `/dev/kgsl-3d0`: character device major 234, minor 0.
- Bound platform device: `5000000.qcom,kgsl-3d0` under driver `kgsl-3d`.
- Sysfs device: `/sys/class/kgsl/kgsl-3d0`.
- GPU model: `Adreno630v2`.
- Available GPU frequencies, in Hz: 844000000, 710000000, 596000000, 520000000, 414000000, 342000000, 257000000, 144000000.
- Current frequency at capture: 257000000 Hz.
- Devfreq governor: `msm-adreno-tz`.
- Raw `gpubusy` sample: `50020 1000597`; units/counter semantics have not been independently verified.
- The queried `version` sysfs attribute returned no content.

Treat the frequency list as a baseline, not an instruction to overclock. Do not force clocks or power rails during bring-up.

## Candidate sources reviewed

### Qualcomm-maintained KGSL

Repository: https://github.com/qualcomm-linux/kgsl

Reviewed branch: `gfx-kernel.le.0.0`

Immutable candidate commit: `9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473` (branch head observed 2026-12-23).

Positive findings:
- Source contains an Adreno A630 target declaration (`ADRENO_TARGET(a630, ADRENO_REV_A630)`).
- Includes A6xx/GMU code and KGSL core, ioctl, memory, devfreq and sysfs components.
- Kconfig exposes `QCOM_KGSL` and an explicit `QCOM_KGSL_UPSTREAM` mode intended to stub downstream-only dependencies.

Porting risks:
- Its Kbuild is written around Qualcomm kernel-platform integration and includes platform configuration fragments; it is not a drop-in in-tree Linux 6.12 driver.
- The Kbuild enumerates newer GPU generations and depends on headers/configuration outside the standalone repository. Linux 6.12 API compatibility has not yet been compiled or established.
- The candidate branch's A630 support declaration is necessary but does not prove the beryllium SDM845/Adreno630v2 firmware, GMU, SMMU, power and DT wiring matches this device.
- Do not import the full branch or enable `CONFIG_QCOM_KGSL` until a controlled 6.12 compile probe and DT/UAPI review pass.

### Existing Chimera Linux 4.9 implementation

Repository: https://github.com/xMikkkaa/chimera_kernel_beryllium

The known-good 4.9 tree contains a downstream KGSL implementation in `drivers/gpu/msm/`, including KGSL core/ioctl, Adreno A6xx, GMU, IOMMU and memory management. It is the closest behavioral reference for the user's ROM, but its Linux 4.9 APIs cannot be copied into 6.12 without a substantial port.

## Device-tree and driver-binding constraint

The working 4.9 FDT has `/soc/qcom,kgsl-3d0@5000000`, compatible `qcom,kgsl-3d0` / `qcom,kgsl-3d`, chip ID `0x06030001`, register base `0x05000000`, KGSL SMMU at `0x05040000`, PAS ID 13 and `a630_zap` firmware.

The current 6.12 tree instead uses the upstream DRM/MSM Adreno binding (`qcom,adreno-630.2`, `qcom,adreno`) and does not contain KGSL. Do not let KGSL and DRM/MSM compete for the same platform device. The final DT design must select one GPU driver binding deliberately and preserve the resources/firmware required by that driver.

## Work order

1. Freeze the Qualcomm candidate to the immutable SHA above and compare its A630/SDM845 path with Chimera's 4.9 implementation.
2. Build an isolated Linux 6.12 compatibility probe; keep the shipping kernel config and DTS unchanged until the probe has a clean result.
3. Resolve compile failures and missing Qualcomm dependencies one by one; do not paper over API errors with broad compatibility macros.
4. Integrate KGSL in a dedicated build configuration, disable competing DRM/MSM binding for the same GPU node if required, and validate the compiled DTB.
5. Verify device node, ioctl/mmap, firmware/GMU, devfreq/sysfs, GL/Vulkan and SurfaceFlinger on hardware.
6. Only then treat bootanimation and homescreen as viable. Retain recovery/rollback and pstore evidence for every test.

## Current status

- Known-good 4.9 KGSL runtime baseline: captured and recorded.
- Qualcomm-maintained A630-capable candidate: source-reviewed and pinned.
- Linux 6.12 source compile/link probe: initial attempt reached KGSL composite link; the previous probe's MODPOST stage was invalid because the isolated header-prepared tree had no kernel `Module.symvers`.
- KGSL integration in SynThink-6.12: NOT DONE.
- 6.12 device-node/UAPI/GL/Vulkan/SurfaceFlinger tests: NOT DONE.
- Bootanimation and interactive homescreen: NOT VERIFIED.


## 2026-12-23 — Linux 6.12 compatibility probe result

The first isolated compile against the pinned Qualcomm candidate ran as Actions workflow [51227445946](https://github.com/synarwars/SynThink-6.12/actions/runs/51227445946). Source pin verification and Linux 6.12 header preparation passed; module compilation stopped in `kgsl_iommu.o` because the candidate calls two SCM functions absent from the standard Linux 6.12 SCM header:

- `qcom_scm_set_gpu_smmu_aperture()`
- `qcom_scm_set_gpu_smmu_aperture_is_available()`

The candidate's source has a conditional path: the standard SCM aperture API is selected for Linux >= 6.13 or when `CONFIG_QCOM_SCM_ADDON` is not defined; otherwise it calls the Qualcomm add-on API `qcom_scm_kgsl_set_smmu_aperture()`. The present 6.12 tree does not supply the first pair, and the isolated build has not yet supplied/validated the add-on implementation.

This failure identifies a concrete integration dependency. It is not acceptable to add dummy prototypes, return success without programming the secure SMMU aperture, or enable the add-on branch without its actual SCM implementation. The next port step is to inspect and validate the matching SCM add-on source/API, or backport the real upstream SCM aperture support with its availability check. Only then rerun the compile probe.

Current state: Qualcomm KGSL candidate pinned; initial 6.12 compile probe FAILED at SCM interface; KGSL integration remains NOT DONE; GPU hardware and proprietary userspace validation remain NOT DONE; bootanimation and homescreen remain NOT VERIFIED.


## SCM API backport investigation (2026-12-23)

The first 6.12 probe failure is now traced to an API that exists in newer upstream Linux but is absent from this 6.12 base:

- Current upstream `drivers/firmware/qcom/qcom_scm.c` implements `qcom_scm_set_gpu_smmu_aperture_is_available()` and `qcom_scm_set_gpu_smmu_aperture()`, using SCM MP service command `QCOM_SCM_MP_CP_SMMU_APERTURE_ID` (`0x1b`). The implementation checks secure-call availability before issuing the aperture command.
- The 6.12 base has the generic SCM call machinery (`__qcom_scm_is_call_available`, `qcom_scm_call`) but lacks these exported declarations/definitions and the command ID.
- This makes a narrowly scoped backport from upstream SCM a viable next compile step. It is materially safer than inventing local KGSL stubs because it adds the real secure monitor call and its availability query.
- Before enabling KGSL at runtime, still verify the beryllium secure firmware actually advertises the SCM call. KGSL's call path must honor the availability check and fail safely when the call is unavailable.
- Related upstream discussion explains that the GPU command processor needs the SMMU aperture programmed to reach context-bank registers; absent secure-world support requires a separate, GPU-specific fallback, not a generic success return. Do not apply an Adreno DRM fallback to KGSL without auditing KGSL's A630 register mapping and DT aperture resources.
- Source references: current upstream SCM implementation at https://github.com/torvalds/linux/blob/master/drivers/firmware/qcom/qcom_scm.c and upstream discussion https://kernelthread.org/t/20261118-adreno-scm-fallback-v1-0-e99cdbf3121d%40oss.qualcomm.com.


## 2026-12-23 — SCM GPU aperture API backport applied

The Linux 6.12 tree now has the real Qualcomm SCM GPU SMMU aperture API required by the pinned KGSL candidate:

- Added internal SCM command ID `QCOM_SCM_MP_CP_SMMU_APERTURE_ID = 0x1b`.
- Added `qcom_scm_set_gpu_smmu_aperture_is_available()`, which queries secure-world call availability.
- Added `qcom_scm_set_gpu_smmu_aperture()`, which issues the MP service call using the upstream four-argument descriptor.
- Exported both functions and declared them in the public SCM header.

The implementation follows the current upstream Linux SCM implementation (https://github.com/torvalds/linux/blob/master/drivers/firmware/qcom/qcom_scm.c), not a dummy prototype or success stub. This should resolve the two missing-symbol compile errors from KGSL probe run 51227445946, but the new probe must confirm that. Runtime use still depends on the beryllium secure firmware advertising the SCM command; do not assume availability or enable KGSL production until this and the rest of the GPU stack are validated.

Commits: `5b9ad2c9456e926f0b48978418c72103b3ce913e`, `1c8709419f5dc5caffb596f8a31822fbfb506eb1`, `d8f2b0c9d23d8cd383c76609442ef791ab367ff0`.


## 2026-12-23 — isolated KGSL probe correction

Actions run [51228462195](https://github.com/synarwars/SynThink-6.12/actions/runs/51228462195) compiled the pinned KGSL source files and linked the composite `msm_kgsl.o` successfully. It then failed only at MODPOST because the probe used `modules_prepare` without a full kernel build and therefore had no kernel `Module.symvers`; the unresolved-symbol list includes ordinary kernel exports and is not evidence of KGSL-specific missing APIs. Linux Kbuild documentation explicitly states that `modules_prepare` does not generate `Module.symvers`, and MODPOST reads that file to resolve exported kernel symbols.

Corrected `.github/workflows/kgsl-compat-probe.yml` (commit `ab26809f0569f985bc3d5f9449a4edcec55ee3b0`) to target `msm_kgsl.o` directly. This validates source compilation and composite-object linking without pretending that external-module MODPOST is meaningful in a header-only prepared tree. A future full `.ko`/MODPOST test must use a completed kernel build and its matching `Module.symvers`.

Current state: KGSL compile/link object succeeded in the previous run; corrected compile-only probe is queued by the workflow change. Final module linkage, integration into the kernel tree, GPU DT binding, secure firmware capability, runtime KGSL/UAPI, EGL/Vulkan, SurfaceFlinger, bootanimation and homescreen are still NOT VERIFIED.


## 2026-12-23 — KGSL composite compile/link probe passed

The corrected compatibility probe [51229865190](https://github.com/synarwars/SynThink-6.12/actions/runs/51229865190) completed SUCCESS. It prepared the Linux 6.12 headers, compiled the pinned Qualcomm KGSL candidate source files, and linked `msm_kgsl.o` as an AArch64 ELF relocatable object. The log reports one non-fatal unused-function warning in `kgsl_pwrctrl.h`; no source compile or composite-link error occurred. Artifact: [17620061010](https://github.com/synarwars/SynThink-6.12/actions/runs/51229865190/artifacts/17620061010).

This is a meaningful source-compatibility milestone after the SCM aperture API backport, but it is not a completed module build: the probe deliberately stops before MODPOST because its `modules_prepare`-only tree has no `Module.symvers`. The Linux 6.12 Kbuild documentation states that `modules_prepare` does not generate this file and MODPOST reads it to resolve kernel exports (https://docs.kernel.org/6.12/kbuild/modules.html).

Next KGSL gate: run a full beryllium kernel build, retain its matching `Module.symvers`, then validate KGSL through a real MODPOST/final module link or move it into the kernel tree for an integrated build. After that, audit KGSL A630 DT resources, secure firmware command availability, and ensure the DRM/MSM driver cannot bind the same GPU node concurrently. No runtime or userspace validation has occurred.


## 2026-12-23 — Full external-module validation gate

The isolated CI probe previously stopped after producing the composite `msm_kgsl.o`; it did not prove external module MODPOST or final `.ko` linkage. Workflow commit `a3b1c18c15bf89db2a039791216ce8038dd16600` now builds the full Linux 6.12 kernel to produce `Module.symvers`, then runs the KGSL external-module `modules` target and checks the final `msm_kgsl.ko`. Awaiting CI result. This remains a compile validation only: it does not enable KGSL in the production defconfig/DT or validate the Adreno userspace stack on hardware.


CI note: the first attempt to strengthen this gate contained malformed YAML due to an automated partial replacement and produced no executable jobs (runs 51240441638, 51240460905, 51240467493). The workflow was replaced in full in commit `e0c4b74c3874fe7a7493f47314c86c8b37d3e003`. The next valid run is required before claiming MODPOST or final `.ko` success.


## 2026-12-23 — cancelled full-build attempt and retry

The corrected strict validation workflow run [51240508286](https://github.com/synarwars/SynThink-6.12/actions/runs/51240508286) passed checkout, toolchain/dependency installation, pinned KGSL source verification, and SynThink 6.12 header preparation. GitHub cancelled the job during the full `Image modules` kernel build while compiler jobs were still active. No compiler error was reported before cancellation. Therefore the external KGSL MODPOST and final `msm_kgsl.ko` checks were skipped; this run is inconclusive, not a KGSL compile failure or pass.

The cancelled job was re-run as a new attempt. Current retry job ID: `158307239960`, status at documentation time: in progress. Its terminal logs must be inspected before changing the compatibility verdict. The previous composite-object success remains the only confirmed KGSL compile/link milestone; external-module MODPOST, final `.ko`, production integration, secure firmware availability, GPU binding and runtime remain open.


## 2026-12-23 — full kernel and external KGSL module validation passed

Strict CI run [51250191909](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909) completed successfully. The workflow built the full SynThink 6.12 `Image modules` target, generated a non-empty kernel `Module.symvers`, compiled the pinned Qualcomm KGSL candidate (`9ae39989ab1fe8e2bbcbd5245a0dc1e353e72473`) as an external module, passed MODPOST, and linked `msm_kgsl.ko`. The verification step identified both composite object and module as AArch64 ELF relocatable files. Artifact: [17629808526](https://github.com/synarwars/SynThink-6.12/actions/runs/51250191909/artifacts/17629808526). The cancelled-run retry [51240508286](https://github.com/synarwars/SynThink-6.12/actions/runs/51240508286) also completed successfully.

One non-fatal unused-function warning remains in `kgsl_pwrctrl.h`. This proves compile/MODPOST/final module linkage only. It does not prove module loading, SCM secure-firmware capability, GPU resource correctness, production DT binding, KGSL UAPI behavior, EGL/Vulkan, or SurfaceFlinger. The next gate is a hardware-resource audit of the exact beryllium GPU node and KGSL platform requirements, including regulators, clocks, interconnects, IOMMU/context banks, GMU/ZAP firmware, secure aperture, and conflict avoidance with DRM/MSM. Keep production KGSL disabled until this is resolved.


## 2026-12-23 — SCM aperture safety gate added to CI

- KGSL probe workflow now has a dedicated pre-build audit for the Linux 6.12 SCM MP GPU-aperture command ID, both public declarations, both GPL exports, and the Qualcomm KGSL candidate's secure-firmware availability check and non-SCM fallback.
- This is important because compiling the external KGSL module alone would not prove the secure aperture path is guarded correctly. The workflow fails closed if the candidate drops the qcom_scm_is_available() / qcom_scm_set_gpu_smmu_aperture_is_available() gate or if the 6.12 kernel API/export is absent.
- CI run [51317955671](https://github.com/synarwars/SynThink-6.12/actions/runs/51317955671) is executing this gate followed by full kernel Module.symvers generation and external KGSL MODPOST/link. Result pending; do not count it as passed yet.
- This does not test whether the POCO F1 secure firmware advertises the SCM call. Hardware/firmware capability, GPU node ownership, KGSL probe/UAPI and EGL/Vulkan/SurfaceFlinger remain open.


## 2026-12-25 — Beryllium downstream KGSL reference comparison

The two user-requested reference trees were inspected directly:

- Akedore-NEO: `umrsrn1318/akedore-neo`, source snapshot `7cfa731cf96c72ccd5310c4cf476ab4147db987b`.
- NGK: `Pierre2324/NGK_android_kernel_xiaomi_sdm845`, branch `s-caf`.

Both contain the downstream `drivers/gpu/msm` KGSL/Adreno architecture. Akedore's `drivers/gpu/msm/Kconfig` exposes `QCOM_KGSL`, Adreno TZ and GPU bandwidth governors; its Makefile links KGSL core, Adreno A6xx, GMU, IOMMU, ioctl, memory and devfreq code. NGK builds separate `msm_kgsl_core` and `msm_adreno` objects. These sources are valuable behavioral references for the Beryllium ROM but are not drop-in Linux 6.12 code.

### Beryllium GPU DT differences that must be ported

Akedore's `arch/arm64/boot/dts/qcom/sdm845-gpu.dtsi` describes:
- GPU platform node `qcom,kgsl-3d0@5000000`, compatible `qcom,kgsl-3d0` / `qcom,kgsl-3d`.
- Three register windows, interrupt name `kgsl_3d0_irq`, Adreno chip ID `0x06030000`, power-level and bus-vote tables, and explicit GPU regulator/clock names.
- KGSL SMMU node compatible `qcom,kgsl-smmu-v2` with user and secure context-bank children.
- GMU node compatible `qcom,gpu-gmu` and PAS ID 13 ZAP firmware handoff `a630_zap`.

Current SynThink 6.12 instead describes:
- `gpu@5000000` as `qcom,adreno-630.2` / `qcom,adreno`.
- GMU as `qcom,adreno-gmu-630.2` / `qcom,adreno-gmu`.
- SMMU as `qcom,sdm845-smmu-v2` / `qcom,adreno-smmu` / `qcom,smmu-v2`, using the upstream binding and context IDs.

The pinned Qualcomm candidate's KGSL platform match table accepts `qcom,kgsl-3d0`; its GMU driver accepts `qcom,gpu-gmu`; its KGSL MMU driver accepts `qcom,kgsl-smmu-v2` and `qcom,smmu-kgsl-cb`. This confirms that the present upstream GPU/GMU/SMMU nodes cannot simply be relabelled or enabled alongside KGSL. A separate mutually exclusive KGSL DT/config profile and display-only DRM/DPU behavior are required.

### Current implementation boundary

- The Qualcomm KGSL source can be compiled and linked as an external module against the SynThink 6.12 kernel's generated `Module.symvers` in the isolated probe.
- The module is not yet built into the normal kernel, installed/loaded by the recovery ZIP, or bound by the current DTB.
- Do not copy the older downstream `sdm845-gpu.dtsi` wholesale: it references legacy labels, power tables, clocks, regulators and SMMU context-bank properties that must be mapped to this tree's SDM845 providers and validated.
- Do not set both `qcom,adreno` and `qcom,kgsl-3d0` on the same GPU node or let both drivers claim the same registers.
- Required next steps: create a separate KGSL-enabled config/DTB build target; port the node and context-bank resources to the current provider labels; gate DRM's Adreno component while retaining DPU/KMS; build the KGSL module in the same kernel build; verify module load and `/dev/kgsl-3d0`; then test Android KGSL ioctl/mmap, EGL/Vulkan and SurfaceFlinger on hardware.
