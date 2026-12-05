# XNU Metal Unkernel (lucasgelfond/xnu-metal-unkernel)

**Repo:** https://github.com/lucasgelfond/xnu-metal-unkernel
**License:** MIT for original glue; APSL-2.0, GPL-2.0-or-later, AGPL-3.0-only and other component terms apply. Not an MIT-licensed macOS distribution.
**Reviewed:** 2026-12-05 (UTC)
**Revision:** `723ca40028c8b9d89792642bbab8c4df2557c586`, main; repository-wide architecture review with targeted implementation inspection of port/, host/, web/, scripts/, gpu/, tests/, CI and licensing.
**Verification:** Static only. No installation, source execution, builds, guest boot, hardware access, firmware downloads or live service probes. Public GitHub source, metadata and CI job status inspected anonymously.
**Stack:** C/C++ XNU port, Zig-based kwemu dependency, WebAssembly, JavaScript workers, Rust AirWgsl, WebGPU, Svelte/Vite, Node.
**What it is:** An experimental hosted XNU kernel with emulated ARM64 macOS user programs and a Metal-to-WebGPU graphics bridge, aimed at systems and browser-runtime researchers.

---

## Verdict

📚 **Study — substantial systems engineering, not a secure or practical macOS replacement.** This is more than a desktop-shaped mock-up: the source connects a compiled XNU kernel, CPU emulation, disk I/O and guest graphics. But macOS security policies are deliberately weakened, desktop performance remains experimental, Apple software must be supplied separately under its own terms, and the pinned commit's public CI failed before browser tests. Study the boundary design and measurement discipline; do not use it for sensitive work or expose its development server.

## What It Is

The README claims macOS 26.6 running in a browser and explicitly labels the demonstration as sped up 7×. That is an upstream demonstration claim, not an independently reproduced result. The implementation is neither remote desktop streaming nor hardware virtualization: XNU is compiled to Wasm, while kwemu interprets/JIT-compiles ARM64 user instructions. Existing Apple user-space software comes from a separately prepared disk, not a complete open-source reimplementation. [1–3]

Source supports browser and Node hosts, static test guests, shell boots and a desktop graphics path. The image builder specifically requires an Apple-silicon Mac; “a working installation of macOS” in the short README is less precise. Technical browser portability does not grant permission to run copied Apple software on arbitrary hardware. [1,4,5]

## Stack

| Layer | Technology and role |
|---|---|
| Guest kernel | Patched open-source XNU, HFS+, pthread/HID components; replacement machine and IOKit layers |
| User CPU | Separate kwemu Wasm module and generated Wasm hot blocks over kernel memory |
| Host | JavaScript imports for time, disks, input, network and graphics; Asyncify fibers |
| Parallelism | Optional worker-per-CPU shared memory, kernel lock, RPC and coordinated snapshot state |
| Graphics | Guest XnuCpuMetal plugin and command arena → AirWgsl AIR-to-WGSL → WebGPU replay |
| UI/storage | Svelte/Vite, xterm, File API, OPFS disk overlays, IndexedDB graphics cache |

## Key Features

### A real kernel/emulator split, not native execution

In `host/kernel.mjs`, kernel instantiation imports host services and kwemu calls; the emulator executes against the same linear memory. Current runtime uses Asyncify fibers. The older machine-layer design mentions JSPI and a single CPU, but current SMP code supplies additional worker instances, shared memory and serialized kernel-entry machinery. Treat dated design documents as historical, not an authoritative description of every current mode. Guest user-space translation/page permissions are an emulation responsibility; Wasm's outer sandbox is not a separate hardware protection domain for every guest component. [2,3]

### Metal is translated and replayed, not passed through unchanged

A guest plugin records commands through a custom IOKit user client and per-process arena. The host translates AIR shaders with AirWgsl, creates WebGPU resources/pipelines, replays batches and presents IOSurface-backed output. This can avoid costly CPU readbacks, but is a compatibility implementation, not complete Metal API equivalence. The executor has arena ownership/range checks, command-length checks, object tracking and refusal counters—useful defenses, not an isolation audit. Shader coverage, unsupported operations, format handling and synchronization remain important correctness boundaries. [6]

### Honest experiments, limited generalization

The quick benchmark documents warm-up, alternating AB/BA order, three samples per arm, medians, spread and a fixed workload. Its reported 64.45-second four-CPU versus 159.97-second one-CPU workload is a 2.48× throughput result for that setup, not general desktop acceleration. The authors put the smallest credible total effect around 3% and acknowledge host-load noise. [7]

Graphics notes report sub-millisecond warm textured-quad frames and much larger shader compilation costs. Those do not establish interactive desktop latency. Desktop smoke documentation describes roughly 30 minutes for a fresh disk to reach the Dock and 2.5–5 minutes for a used disk; it also says parts of its text-verification procedure were written without a boot. Neither numbers nor test presence are proof of a current successful end-to-end run. [6,8]

## Architecture

### Authority and isolation: the most important caveat

The guest Sandbox policy records profiles but does not enforce file, Mach or IOKit restrictions; Quarantine is a success-returning stand-in. AMFI deliberately omits certificate/CMS verification for non-platform signatures, library validation and hard/kill policy, and broadly grants entitlements except a deny list. These are documented developer-VM choices, not unnoticed production-equivalent macOS defenses. Do not place credentials or mutually untrusted workloads inside this guest. [9]

The browser still supplies its own Wasm/worker/origin/GPU boundaries, while host JavaScript controls the guest's memory and I/O. A trusted page origin is therefore central: picking a disk gives that page access to its contents. A native Node host has its process's ordinary file/socket authority, rather than the browser's restricted API surface. No full host-escape audit was performed. [2,10]

**Concrete development-server risk:** `web/serve.mjs` defaults to all interfaces and always attaches a Wisp WebSocket endpoint. Its upgrade path checks the URL, not authentication or Origin. `web/wisp-server.mjs` opens requested TCP/UDP destinations without a destination allowlist. An accessible instance is an unauthenticated network relay into whatever that server can reach; this conclusion is static, not exploit-tested. Bind explicitly to loopback and disable or protect the relay; loopback alone does not replace Origin/auth checks against browser-origin access. COOP/COEP supports shared memory, not network-proxy authorization. Do not deploy this dev server publicly. [10]

### Data and privacy

The selected-file path uses local FileReaderSync reads and an overlay rather than uploading the entire disk. Networking is optional via `net`/`wisp` configuration; URL-backed disks generate range requests. Consequently, “the image never leaves the computer” describes the intended local-file flow, not a guarantee against malicious replacement page code, guest network traffic, or explicitly serving images with `--disks`. A Wisp operator sits on the guest's network path. OPFS overlays and snapshots contain guest data; graphics caches/captures can retain derived shaders or guest material. No hosted deployment or traffic capture was inspected. [4,6,10,11]

The disk builder copies system directories including `/private/etc`, so inspect the resulting image before sharing it: system configuration may be machine-specific even without copying a home directory. It creates a known-default auto-login admin in the full profile. It also has remote helper/dylib fallback downloads; the GPU bundle and its SHA-256 file come from the same origin, which detects mismatch but does not independently authenticate a compromised publisher. One downloaded helper is executed by the host shell. Review and pin these inputs before any experiment; no builder was run here. [5]

### Persistence and recovery

Lazy disks keep the base image separate from 4 KiB write overlays, using OPFS where available and RAM otherwise. Snapshot code stamps kernel/emulator/host-code/options/GPU identity and ties recovery to a sealed disk overlay; restoring intentionally discards post-save overlay changes. This is a useful consistency design. [11]

It is not a backup guarantee: clearing origin storage loses state; RAM overlays are ephemeral; build changes can invalidate snapshots. In `saveMachine`, the old snapshot is removed before the temporary file is moved into its place. A failure between these operations can lose the previous snapshot despite the temporary-write strategy. That is a source-level crash/failure window, not a reproduced fault. Keep external disk backups and test restore before relying on persistence. [11]

### Maturity, tests and CI

There are guest transcript checks, browser boot tests, GPU protocol/resource tests, disk-cache tests, snapshot-related tests and a desktop smoke harness. They are meaningful test assets, but this review ran none of them. The workflow builds on Linux and defines browser runs on Linux/Windows; proprietary macOS-image tests are outside ordinary CI coverage. [8,12]

At review time, the exact pinned commit's workflow [47528765477](https://github.com/lucasgelfond/xnu-metal-unkernel/actions/runs/47528765477) was **completed/failure**: the job API identified the 32-bit-memory kernel lowering step as failed, and the browser job was skipped. The root cause was not established. Do not interpret the cross-browser matrix as green support for this revision.

Anonymous GitHub metadata on 2026-12-05 showed 93 stars, 7 forks, 0 open issues, last push 2026-12-05T14:07:51Z, and no releases. These are a time-specific activity snapshot, not reliability evidence. [13]

## Comparison

| Option | Best fit | Tradeoff against this project |
|---|---|---|
| Apple Virtualization framework on supported Macs | Ordinary macOS virtual machines | Hardware-assisted execution and an intact guest OS are a better starting point for practical work; not browser-portable. Check applicable Apple terms. |
| QEMU | Established CPU/system-emulation research | Broader machine/device ecosystem; does not provide this project's ready-made XNU-in-Wasm and Metal/WebGPU integration. |
| pithings/unkernel | Studying the underlying hosted-kernel/emulator model | Direct upstream for CPU/network machinery; not this macOS desktop integration. |
| AFK-surf/xnulinux | Studying hosted XNU and Metal-device prior art | Important upstream design/plugin source, with a different host integration boundary. |

These are architectural comparisons, not benchmarks performed here. Relevant public sources: [Apple Virtualization](https://developer.apple.com/documentation/virtualization), [QEMU](https://www.qemu.org/), [unkernel](https://github.com/pithings/unkernel), [xnulinux](https://github.com/AFK-surf/xnulinux).

## Self-Hosting Notes

Use only a disposable research environment, a lawful independently prepared Apple image and a browser/device meeting the feature probes. Desktop mode requires a hardware WebGPU path; shell fallback is not desktop compatibility. Memory64 versus lowered memory32, SharedArrayBuffer/cross-origin isolation, substantial RAM/address-space needs and OPFS availability all affect behavior. Documentation targets Chrome while retaining other-engine fallbacks; it does not prove broad phone/tablet desktop support. [4]

Do not expose the development server, use personal Apple accounts, or treat snapshots as portable backups. Pin the source and fetched dependencies, inspect download/build helpers, and validate boot, graphics correctness, shutdown and recovery on the exact intended hardware. This review intentionally provides no run recipe or claim of deployability.

## Licensing and Apple components

Original glue is MIT, but Apple's open-source XNU/HFS+/pthread/HID code and patches are APSL-2.0; kwemu and the Metal plugin are GPL-2.0-or-later; the vendored AirWgsl translator is AGPL-3.0-only. Apache-2.0, BSD-2-Clause-Patent and other notices also apply. The project's separate-module packaging does not by itself resolve every combined-work or service-distribution obligation. Preserve notices, track corresponding source and assess the actual assembled distribution rather than advertising the whole stack as MIT. [14]

The notices list pinned upstream revisions and explain that the user supplies closed-source Apple binaries. A small inconsistency remains: the final “Not part of what is served” paragraph says no xnulinux code is compiled, while the earlier Metal-bundle table explicitly names its plugin. The component-specific bundle description is more precise. This review did not audit every binary or establish legal compliance of the deployed site. Apple macOS license restrictions are independent of these open-source licenses; the README itself warns against virtualization on non-Mac hardware. No proprietary Apple software was downloaded or redistributed. [1,14]

## Evidence and limitations

All source links below are pinned to the reviewed commit. Inspection establishes code paths and documentation, not successful execution, vulnerability exploitability, security certification, complete Apple compatibility or legal advice.

1. [README.md](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/README.md)
2. [host/kernel.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/host/kernel.mjs); [web/worker.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/web/worker.mjs)
3. [docs/machine-layer.md](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/docs/machine-layer.md); [host/smp/smp.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/host/smp/smp.mjs); [port/smp/xnu_smp.c](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/port/smp/xnu_smp.c)
4. [docs/any-host.md](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/docs/any-host.md); [web/compat.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/web/compat.mjs)
5. [scripts/make-disk.sh](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/scripts/make-disk.sh)
6. [docs/metal2webgpu.md](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/docs/metal2webgpu.md); [host/gpu.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/host/gpu.mjs); [port/iokit-wasm/XNUWasmGPU.cpp](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/port/iokit-wasm/XNUWasmGPU.cpp)
7. [docs/quick-bench.md](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/docs/quick-bench.md)
8. [tests/desktop/README.md](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/tests/desktop/README.md)
9. [port/bsd-wasm/wasm_sandbox.c](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/port/bsd-wasm/wasm_sandbox.c); [port/bsd-wasm/wasm_amfi.c](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/port/bsd-wasm/wasm_amfi.c); [docs/code-signing.md](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/docs/code-signing.md)
10. [web/serve.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/web/serve.mjs); [web/wisp-server.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/web/wisp-server.mjs); [web/main.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/web/main.mjs)
11. [web/lazydisk.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/web/lazydisk.mjs); [web/snapshot.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/web/snapshot.mjs); [host/snapfile.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/host/snapfile.mjs)
12. [.github/workflows/browser.yml](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/.github/workflows/browser.yml); [tests/browser/boot.spec.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/tests/browser/boot.spec.mjs); [tests/gpu/robust.test.mjs](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/tests/gpu/robust.test.mjs)
13. [Repository metadata](https://api.github.com/repos/lucasgelfond/xnu-metal-unkernel), [releases](https://api.github.com/repos/lucasgelfond/xnu-metal-unkernel/releases), [CI jobs](https://api.github.com/repos/lucasgelfond/xnu-metal-unkernel/actions/runs/47528765477/jobs).
14. [LICENSE](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/LICENSE); [THIRD_PARTY_NOTICES.md](https://github.com/lucasgelfond/xnu-metal-unkernel/blob/723ca40028c8b9d89792642bbab8c4df2557c586/THIRD_PARTY_NOTICES.md)

---

**Attribution:** Lucas Gelfond and contributors, lucasgelfond/xnu-metal-unkernel. Original code MIT; third-party terms as detailed above. No source code extracted.
