# Project Malum (Cam396/ProjectMalum)

**Repo:** https://github.com/Cam396/ProjectMalum
**License:** MIT for original tooling/documentation; upstream-derived patches retain APSL-2.0, GPL and other component terms. Apple media is separate.
**Reviewed:** 2026-12-08 (UTC)
**Revision:** ea9783ef3e4aac65e9011cf3f5d63fa19f42827c; repository-wide static survey, with focused inspection of translation, EL2 relay, GPU service/HAL, Metal library loading, compiler API, flashing, tests and CI.
**Source commit date:** 2026-12-08T03:56:51Z.
**Verification:** Static only. No source execution, builds, tests, installation, Apple downloads, accounts, hardware access or live service probes. Public GitHub metadata and CI receipts inspected anonymously.
**Stack:** Python 3.10+, freestanding C/C++20 and AArch64 assembly, Objective-C/Metal, LLVM, Mesa NIR/V3D, CMake/Meson.
**What it is:** An experimental macOS-on-Raspberry-Pi hardware-enablement research repository—not malware tooling despite its name.

## Verdict

📚 **Study — substantial systems work, not a trustworthy daily-driver macOS port yet.** The tree contains concrete instruction rewriting, IOKit driver glue, GPU command submission and shader-compiler integration. But generalized Metal support is unfinished, kernel/user boundaries are explicitly unhardened, and desktop/performance claims remain maintainer-reported hardware evidence rather than independently reproduced results. Study the compatibility architecture; do not treat it as stock macOS security or production support.

## What It Is

Cam396 describes an Apple Silicon macOS 27.2.1 “Golden Gate” port targeting an 8 GB Raspberry Pi 5. Those OS version/build names and physical-boot claims are upstream assertions; this review did not independently authenticate Apple release metadata or the captures. The actual repository is a combination of active Malum modules, boot/image tooling, an RP2040 bench controller, and historical ravynOS/Darwin research patches. It is not a turnkey OS distribution. [E1, E2]

The intended audience is low-level ARM, graphics and OS bring-up researchers willing to manage their own legally obtained proprietary inputs and disposable test hardware. The public release is marked early-access WIP; the README itself excludes daily-driver readiness and lists missing Wi-Fi, NVMe boot, HDMI audio, clock synchronization and arbitrary on-device shader compilation. [E1, E2]

## Stack

| Layer | Technology and role |
|---|---|
| Image tooling | Python translator, kernelcache patching/packing and KPI extraction |
| CPU adaptation | AArch64 assembly/C boot path, EL1 shim and retained EL2 interrupt/idle relay |
| Devices | Freestanding C++20 IOKit-facing SDHCI, Ethernet, USB, framebuffer, mailbox and V3D modules |
| Graphics | Objective-C Metal plugin; precompiled shader paths; separate LLVM AIR → Mesa NIR → V3D compiler |
| Persistence | External APFS system/root media and generated boot artifacts; not an application database |
| Development | Linux cross-toolchains, CMake/Meson, Python unit tests and GitHub Actions |

## Key Features and Claim Checks

### 1. No Stage-2 translation is not no EL2 involvement

The source deliberately leaves the Stage-2 enable bit clear, but configures WFI/WFE traps and an EL2 IRQ relay. Its timed idle handling is real implementation, not just an architecture diagram. Thus “no Stage-2” is a narrower, defensible description than reading the README’s “no hypervisor” or “no trap-and-emulate slowdown” as absence of privileged interception. The kernel is translated and patched: “stock/unmodified XNU” language also needs that qualification. [E1, E3, E4]

### 2. Metal-shaped API does not establish general Metal compatibility

The runtime’s source/data library constructors discard their input and return a default library; file/URL variants do the same. This is a concrete limitation beyond a missing benchmark: successful library construction does not mean the supplied shader was compiled. The separate compiler API really parses AIR, selects an entry, lowers to NIR and invokes the V3D backend, but runtime integration is still a backlog item. Maintainer claims of 33/33 SkyLight shaders and selected desktop/compute demos do not establish arbitrary third-party app support. [E5, E6, E2]

There is also an internal target-description inconsistency: the README repeatedly advertises 16 QPUs while the compiler’s default Pi 5 target sets 12. This is evidence of configuration/documentation drift, not proof that the measured hardware has either count or that compiler output is wrong. Hardware identification and benchmark configuration need independent reconciliation. [E1, E6]

### 3. Useful proprietary-free engineering checks

The check script includes translation/range tests, KPI-generation tests, repository hygiene, freestanding EL2 size/RWX checks and synthetic-KPI driver compilation. Synthetic mode is guarded against producing deployable images, a useful separation between open CI and proprietary integration. GitHub reported successful CI for this exact SHA in run [47983036549](https://github.com/Cam396/ProjectMalum/actions/runs/47983036549). That is observed upstream CI status, not tests run by this reviewer or proof of physical boot. [E7, E8]

## Architecture

The intended flow is user-supplied Apple media → kernelcache translation/patching → KPI address/vtable extraction → packed boot image plus injected driver/shim → EL1 XNU and EL0 userspace, with EL2 retained for limited CPU/interrupt mediation. Graphics flows through the Metal plugin into an IOKit user client and a V3D hardware layer implementing buffer allocation, GPU virtual mappings and command-list/compute submissions. The offline compiler is a parallel build-time path, not yet a general runtime replacement for Apple’s shader pipeline. [E2–E6]

There is real modular separation across translator, hardware drivers, user-facing graphics and compiler. Within modules, maintainability is uneven: the Metal implementation is 4,646 lines and several drivers exceed 1,000 lines. The execution ledger acknowledges decomposition work. Kernel KPI/vtable extraction and fixed build-specific patch locations create tight coupling to the claimed OS build; compiling against synthetic addresses does not verify those runtime contracts. [E2, E4, E5, E8]

## Security, Privacy and Authority

- **Compatibility removes security properties.** The translator neutralizes pointer-authentication operations and patches integrity-related checks. The security policy explicitly says this is architectural compatibility, not cryptographic pointer integrity. It is inappropriate to inherit Apple-platform security assurances merely because userspace boots. [E4, E9]
- **GPU authority is not per-client isolation.** The service validates argument presence/counts, but memory mapping and BO freeing resolve global handles without a per-client ownership check in the inspected paths. The HAL’s BO records have no owner field. Clock/framebuffer selectors lack explicit privilege gates in these handlers. Command submission accepts address/range fields without establishing caller-owned allocation bounds before register programming. The project already tracks these as P0 hardening work; no exploit or runtime reachability test was performed. [E10, E11, E2]
- **Bench control is privileged, unauthenticated infrastructure.** The project documents HTTP/USB and TFTP/DHCP tools as isolated-bench only. The flashing helper sends shell commands over a plain control socket and writes a fixed block target. Its backup-report gate is not live identity verification of the current destination. Never expose this harness to an untrusted network or use valuable storage. [E9, E12]
- **Local execution is not a blanket privacy guarantee.** The reviewed core is not a hosted service and needs no model API. However, framebuffer sharing, hardware authority and diagnostic logging remain trust boundaries; local kernel logs and display contents can be sensitive. This was not a complete telemetry/egress audit of every historical utility. [E9, E10]

## Resource Bounds, Persistence and Recovery

The V3D allocator has concrete caps: 2,048 BO slots, 512 tracked free spans and a 256 MiB maximum individual allocation. It maintains a shared GPU address space and a lock, not per-client memory budgets. The command-list paths use bounded 500,000-iteration polling with microsecond delays and limited OOM additions. These are useful termination mechanisms but not fairness, cancellation or a proven recovery SLA; repeated submissions can still monopolize shared work. Timeout paths log/return failure, and this inspection did not establish a comprehensive reset-and-replay strategy. [E11]

The translator loads the input into memory, validates the translation range, writes a temporary output and replaces the destination. That limits partial final-file exposure, but the temporary name is fixed and there is no explicit fsync of the file/directory: it is not demonstrated crash-durable or concurrent-writer-safe storage. The kernel BO lifecycle likewise lacks the per-client accounting needed to prove reliable cleanup on client death. [E4, E10]

Flashing streams bounded-size chunks, waits for a reported writer completion and hashes sampled slices. It does not verify the entire flashed image, provide transactional rollback or establish resumable recovery after power loss. Backup verification is a useful prerequisite, not a substitute for explicit target identity, full restore validation or independent recovery media. APFS appearing in the design does not prove filesystem integrity under this experimental driver stack. [E12]

## Evidence, Maturity and Dependencies

At retrieval, anonymous repository metadata reported creation on 2026-11-16, last push 2026-12-08T04:13:53Z, 131 stars, one fork and zero open issues. The all-issues endpoint returned an empty list. Two public prereleases were listed, most recently v0.2.0-malum-v3d-hw-wip on 2026-12-07, with no attached binary assets. These are a dated activity snapshot, not adoption or safety evidence. [E13]

README screenshots, milestone tables and the execution ledger describe physical hardware and impressive throughput. They are first-party evidence, not independent replication. This review did not measure frame correctness, boot stability, sustained workloads, thermal behavior, power-loss recovery, app compatibility or the claimed 33-shader corpus. “Zero crashes” in a capture run cannot become a reliability guarantee. [E1, E2]

CI has two substantive jobs: host verification and LLVM/Mesa compiler CTest. Mesa is pinned to a commit; ruff and Meson have explicit versions. Conversely, Ubuntu apt toolchains are not exact-version pinned despite the step label, Actions use major tags rather than immutable commit pins, and an arbitrary local Mesa build directory is accepted. The root Python manifest is tooling configuration, not a complete lockfile for the cross-platform build graph. These choices limit bit-for-bit reproducibility. CI does not include physical Pi boot or proprietary Apple inputs. [E7, E8, E14]

## Licensing and Reuse

Read the actual LICENSE rather than GitHub’s “Other” badge: original lab tooling and documentation are MIT, with the notice-preservation condition. THIRD_PARTY_NOTICES separately identifies APSL-derived Darwin/ravynOS material, GPL QEMU patches, BSD-2-Clause-Patent EFI/EDK2 material and MIT Mesa components. Do not relabel the whole repository MIT when redistributing patches or combined products. Apple OS/media licensing remains separate; obtaining an IPSW does not itself settle permission to run or redistribute it on non-Apple hardware. This is a licensing caution, not legal advice. Clean-room provenance is the author’s claim, not independently established here. No source code was extracted into this review library. [E15]

## Comparison

| Goal | Better starting point | Tradeoff relative to Malum |
|---|---|---|
| Reliable macOS application use | Apple-supported Mac hardware | Does not achieve the Pi experiment, but avoids this custom CPU/driver/security compatibility boundary |
| Usable Pi desktop with GPU support | [Raspberry Pi OS](https://www.raspberrypi.com/software/operating-systems/) | Linux applications rather than native macOS; a practical baseline for Pi workloads |
| ARM machine/emulation research | [QEMU](https://www.qemu.org/) | Explicit machine models and virtualization/emulation tradeoffs, not a promise of equivalent macOS/Pi support |
| Darwin-oriented OS study | [ravynOS](https://github.com/ravynsoft/ravynos) | A related open OS research direction, not a drop-in replacement for proprietary macOS |

These are goal-based alternatives, not benchmarks or claims of feature parity. The distinctive Malum idea is the combination of build-specific CPU adaptation and a V3D-backed macOS graphics interface; that novelty does not remove the need for correctness and isolation evidence.

## Self-Hosting Notes

This is hardware bring-up, not server self-hosting. Limit any future evaluation to isolated disposable hardware, replaceable storage and legally reviewed input media. No deployment commands are provided here. Before broader use, require reproducible provenance for the claimed boot, shader-loader correctness, per-client GPU ownership and validation, authenticated bench control, explicit flashing target checks, durable recovery tests and an audited OS-version compatibility matrix. Until then: study, not deploy.

## Evidence Map

All source links below are pinned to the reviewed SHA; GitHub metadata/CI links are dated observations.

- **E1:** [README](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/README.md).
- **E2:** [Execution ledger and backlog](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/docs/EXECUTION-LEDGER.md).
- **E3:** [EL2 setup/idle relay](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-xlate/malum_el2.c#L130-L180).
- **E4:** [Translator and output handling](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-xlate/malum_xlate.py#L1-L142).
- **E5:** [Metal source/data loaders](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-metal/MalumV3DMetal.m#L4335-L4346), [file/URL loaders](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-metal/MalumV3DMetal.m#L4486-L4497).
- **E6:** [Compiler target and compile API](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-air2v3d/src/air2v3d_api.cpp#L32-L119).
- **E7:** [CI workflow](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/.github/workflows/ci.yml).
- **E8:** [Check script](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/scripts/check.sh), [translator tests](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/tests/test_xlate.py), [KPI tests](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/tests/test_kpi_gen.py).
- **E9:** [Security policy](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/SECURITY.md).
- **E10:** [GPU client lifetime/mapping/dispatch](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-kext/malum_v3d_service.cpp#L41-L240).
- **E11:** [BO state/caps](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-kext/v3d71_hw.cpp#L125-L191), [allocation](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-kext/v3d71_hw.cpp#L295-L365), [submission and timeout handling](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-kext/v3d71_hw.cpp#L570-L700).
- **E12:** [Flashing, safety gate and sampled verification](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-bmc/host/pi5_flash_apfs_to_sd.py).
- **E13:** [Public repository metadata](https://api.github.com/repos/Cam396/ProjectMalum), [releases](https://github.com/Cam396/ProjectMalum/releases), [issues](https://api.github.com/repos/Cam396/ProjectMalum/issues?state=all).
- **E14:** [Compiler build dependencies](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/malum-air2v3d/CMakeLists.txt), [Python project configuration](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/pyproject.toml).
- **E15:** [License](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/LICENSE), [third-party notices](https://github.com/Cam396/ProjectMalum/blob/ea9783ef3e4aac65e9011cf3f5d63fa19f42827c/THIRD_PARTY_NOTICES.md).

**Attribution:** Cam396/ProjectMalum; original material MIT with component-specific exceptions. Analysis is independent of the project’s maintainers.
