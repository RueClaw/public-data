# VioletOS (Immortal-Protocols/VioletOS)

**Repo:** https://github.com/Immortal-Protocols/VioletOS
**License:** MIT original code (copyright A-LIST); separate dependency, model and vendor-firmware terms.
**Reviewed:** 2026-12-21 (UTC)
**Revision:** `3ffe268ba0f926ec59af948f68453c7820e21d63`, default-branch snapshot, not release qualification.
**Verification:** Static review only. No upstream execution, builds, tests, installation, devices, firmware/model downloads, accounts or paid calls. Public CI metadata checked separately.
**Stack:** Modified seL4 17.0.0, Rust services/apps, C supervisor and low-level code, Python tooling, Swift/macOS companion.

## Verdict

📚 **Study — substantive systems work, not a daily-phone or whole-OS assurance recommendation.** The service decomposition, explicit kernel-delta accounting, permission rules and persistence state machines deserve study. Hardware claims remain project-reported, and the cellular documentation explicitly excludes native calling, SMS and emergency calls. Neither the seL4 name nor a Runtime proof badge verifies the whole product. [E1–E5, E17]

## Provenance and maturity

Anonymous GitHub/API access succeeded. At retrieval, repository metadata reported 153 stars, 15 forks, 89 open issues (the aggregate includes pull requests), and last push 2026-12-21T19:22:18Z. These are activity signals, not quality measures. The releases API returned no GitHub Releases; the tags endpoint included `os-v20` at `dd688db71d740a0b8c0c3d0963618c770d60ee13`, not the reviewed SHA. This does not establish whether separately distributed images exist. [Repository metadata](https://api.github.com/repos/Immortal-Protocols/VioletOS), [releases](https://api.github.com/repos/Immortal-Protocols/VioletOS/releases), [tags](https://api.github.com/repos/Immortal-Protocols/VioletOS/tags).

## Architecture: Linux applications, not a Linux kernel

The loader starts the modified seL4 kernel and Supervisor root task. Supervisor establishes processes, capabilities and device mappings. Runtime brokers built-in client requests; Open Runtime implements Linux system calls for open apps. The actual build selector defaults to AArch64 and lists unimplemented ABI calls: ordinary Linux programs is a compatibility goal, not universal Linux compatibility or Android APK support. [E1, E2, E25]

On AArch64, a process manager owns app memory management, and separate network/file bridges move responsibilities out of Open Runtime. Display owns scanout and the trusted UI. The process manager still documents that Open Runtime supplies program bytes, requests app-memory copies and holds app thread capabilities. Separate address spaces reduce direct authority but do not remove that broker from the trust boundary. [E1, E9]

## Five findings

### 1. Assurance is explicitly scoped

Both kernel documents say these are **not verified seL4 configurations**. Platform ports, build options, compiler and source changes matter. Manifest-based delta checks provide valuable change control, not a replacement proof. Runtime Kani work targets routing policy and selected lock-screen rules, assuming correct IPC identities, service behavior and atomic steps. C transport, weak-memory ordering and components outside Runtime are not covered by that proof. Do not translate the badge into a formally verified phone. [E3–E5, E20]

### 2. Permission checks are real; identity still comes from the broker

`decide.rs::ask` requires declared capabilities, denies privileged capabilities to installed apps, and asks for consent for the configured consent class. Image apps have broader privileges. `path_rule` confines normal `/data` access by owner name with explicit image-app sharing; ordinary non-dot `/tmp` names are shared. The file bridge repeats path checks in `server.rs::allowed`, providing defense against missed checks. Its owner/origin/manifest inputs still come from Open Runtime. Keep private persistent state in app-owned `/data`, not shared `/tmp`; do not claim the split protects against every broker failure. [E6–E9]

### 3. Hardware evidence is narrow and internally uneven

| Target | Public evidence | Review limit |
|---|---|---|
| Native Mac simulator | SDL/native host UI | Not evidence of seL4 boot or physical drivers. |
| QEMU AArch64 | CI builds/boots Home and Settings; virtual devices and host helpers | Exact-SHA CI reports success; no independent run here. |
| Moto G Pure XT2163DL | Board-specific code, exact factory inputs and bring-up records | Project-reported hardware results only. |
| Moto G Play 2024 XT2413-2 RETUS | Dedicated port; touch/WLAN/audio firmware dependencies | Target README reports speakers; camera remains a RAM fixture. |

The root README support table still calls G Play audio a RAM fixture while its handset section and target README describe physical speakers. Kernel sub-documents retain older default-architecture wording contradicted by the actual selector. These are documentation disagreements, not independent evidence that hardware works or fails. Qualify an exact candidate image on its exact model before relying on a feature. The cellular document explicitly excludes native calls, SMS and emergency calling; an iPhone data relay is not a phone replacement. [E1, E2, E4, E16, E17, E26]

### 4. The agent is a multi-device data flow

The paired phone agent streams microphone audio to the Mac, can listen behind other apps and starts behind Home after pairing. The companion documents local conversation/build choices and optional ChatGPT/Codex or external Bro routes, saved transcripts and a journal. `Onboarding.swift` models Local/ChatGPT/Both; `ModelSelection.swift` keeps an unavailable selected model rather than silently substituting another. These are useful disclosure/control signals, not an independent privacy audit. Generated apps remain software to review: successful build/install does not prove their permissions or behavior match the request. [E10–E13]

Before sensitive use, establish the selected conversation **and builder** route, companion retention, microphone state, relay involvement and unpair behavior. Local inference does not make repository searches, network tools or every app-building workflow offline. Provider traffic, retention and billing were not tested. [E10, E11]

### 5. Persistence and recovery require state-aware applications

The file bridge holds an in-memory view and writes back to Storage. The implementation sends whole-file replacements in pieces, commits before acknowledging sync and reports failed saves. A bridge restart reloads stored state: an unsaved write can be lost, and a waiting sync returns an error. `fsync` outside persistent `/data` can succeed without making `/tmp` persistent. [E8, E14]

**Illustrative trace:** a scorekeeper writes `/data/scorekeeper/state`, then awaits successful `fsync`. The bridge applies app path policy, sends the replacement to Storage and waits for the commit result. If the bridge faults before unsynced state is stored, recovery reloads the previous saved file. The app must not display “saved” solely because `write` returned. This is a static trace, not an executed experiment. [E6–E8, E14]

Component-catalog rollback and full-system A/B updates are separate mechanisms. The package-manager documentation describes a component health trial, while full-system updates stage the inactive slot, read back the image, activate a counted trial and mark success after health checks. The component trial is held in memory: power-off before it ends is not equivalent to a trial fault. Returning to another OS slot does not promise reversal of app-data changes. Acceptance needs interrupted-update, unhealthy-boot and data-compatibility checks for each actual target, not just a successful download. Only lifecycle design was assessed here, not cryptographic mechanisms. [E15, E16]

## Tests and limitations

[Build and test run 50878340984](https://github.com/Immortal-Protocols/VioletOS/actions/runs/50878340984) reports success at the reviewed SHA. Its [jobs metadata](https://api.github.com/repos/Immortal-Protocols/VioletOS/actions/runs/50878340984/jobs) reports successful Linux unit tests, companion Swift host tests and the AArch64 QEMU step. This is hosted status evidence, not reviewer-run tests or an exhaustive log audit.

The CI workflow builds 32-bit QEMU on Linux and runs host tests; macOS runs an AArch64 QEMU scenario with many apps excluded, including Agent and Ladybird. Heavy Kani verification is separate and path-filtered. The exact-SHA run query returned only normal build/test CI; no fresh proof run is claimed for this commit. [E19, E20]

Host integration tests include shipped modules but explicitly identify fake kernel/hardware edges and copied/stand-in glue. The clean-restart model is not a power-cut test. Root and integration READMEs give different approximate test counts, so no independent count is claimed. Handset tests need factory inputs and are not established by these CI jobs. [E1, E18, E19]

## Dependencies, licenses and operational fit

Original code is MIT; preserve its copyright/license notice. Builds acquire pinned seL4 and supporting libraries, while Python tooling separately acquires musl, CPython and zlib. Companion notices list mixed-license CLI tools, fonts and GPL-family emulator/runtime dependencies. Top-level MIT does not license the entire assembled product. No complete transitive inventory or legal-compliance certification was performed. [E21–E24]

Physical builds require exact vendor touch, WLAN, audio DSP and calibration inputs, outside a wholly source-reproducible OS tree. Firmware and model rights need separate review; neither was downloaded. Start with source study and, under separate authorization, QEMU rather than a primary phone. No firmware or installation procedure is provided here. [E1, E16, E26]

## Comparison

| Need | Starting point | Tradeoff |
|---|---|---|
| Study this Rust-service/Linux-ABI/agent design | VioletOS | Narrow hardware, evolving ABI, mixed evidence. |
| Android-compatible privacy-focused daily use | GrapheneOS on officially supported hardware | Different hardware/support requirements; not this seL4 research stack. |
| Component-based special-purpose OS construction | Genode and its seL4 integration | Framework-oriented, not the same handset/agent product. |

Fit comparisons only, not benchmarks or security certifications. Official alternative references: [GrapheneOS features](https://grapheneos.org/features), [supported-device FAQ](https://grapheneos.org/faq), [Genode overview](https://www.genode.org/about/index), [Genode seL4 integration](https://www.genode.org/documentation/articles/sel4_part_3).

## Verification record

Read the pinned build selector, kernel/proof documentation, permission/path functions, file-bridge checks, write-back implementation, process-manager authority, companion selection logic, target records, update lifecycle, dependency/license evidence and CI configuration. No upstream code executed or device interaction performed. No algorithm-level cryptographic analysis, passcode attacks, key recovery or cryptographic protection assessment. Documentation disagreements are preserved rather than silently converted to hardware facts.

## Evidence index

All E-number references below pin the reviewed revision.
- **E1:** [README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/README.md).
- **E2:** [image/packages/violet_arch.py](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/image/packages/violet_arch.py).
- **E3:** [kernel/sel4/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/kernel/sel4/README.md).
- **E4:** [kernel/sel4/aarch64/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/kernel/sel4/aarch64/README.md).
- **E5:** [runtime/verify/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/runtime/verify/README.md).
- **E6:** [system/sentinel/decide.rs](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/system/sentinel/decide.rs).
- **E7:** [services/files/server.rs](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/services/files/server.rs).
- **E8:** [services/files/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/services/files/README.md).
- **E9:** [system/procmgr/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/system/procmgr/README.md).
- **E10:** [apps/open/agent/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/apps/open/agent/README.md).
- **E11:** [companion/mac/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/companion/mac/README.md).
- **E12:** [companion/mac/VioletAgent/Onboarding.swift](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/companion/mac/VioletAgent/Onboarding.swift).
- **E13:** [companion/mac/VioletAgent/ModelSelection.swift](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/companion/mac/VioletAgent/ModelSelection.swift).
- **E14:** [services/storage/writeback.rs](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/services/storage/writeback.rs).
- **E15:** [system/package-manager/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/system/package-manager/README.md).
- **E16:** [targets/moto-g-play-2024/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/targets/moto-g-play-2024/README.md).
- **E17:** [docs/cellular.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/docs/cellular.md).
- **E18:** [tests/integration/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/tests/integration/README.md).
- **E19:** [.github/workflows/ci.yml](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/.github/workflows/ci.yml).
- **E20:** [.github/workflows/runtime-proofs.yml](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/.github/workflows/runtime-proofs.yml).
- **E21:** [LICENSE](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/LICENSE).
- **E22:** [companion/mac/THIRD_PARTY_NOTICES.txt](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/companion/mac/THIRD_PARTY_NOTICES.txt).
- **E23:** [kernel/sel4/build.py](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/kernel/sel4/build.py).
- **E24:** [tools/build_python.py](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/tools/build_python.py).
- **E25:** [apps/Cargo.toml](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/apps/Cargo.toml).
- **E26:** [targets/moto-g-pure/README.md](https://github.com/Immortal-Protocols/VioletOS/blob/3ffe268ba0f926ec59af948f68453c7820e21d63/targets/moto-g-pure/README.md).

**Attribution:** Immortal-Protocols/VioletOS; A-LIST original code, MIT, separate component terms. Independent static review, not a certification.
