# Virtax (boxd-sh/virtax)

**Repo:** https://github.com/boxd-sh/virtax
**License:** Mixed: PolyForm Noncommercial 1.0.0 + Virtax Small Company Exception (core); Apache-2.0 (edge); GPL-2.0-only (kernel/eBPF), with selected dual-licensed interfaces. Source-available, not entirely open source.
**Reviewed:** 2026-12-17 (UTC)
**Revision:** `e93d53758f950c0e0ad39a2672812301f3f0b8a1`, main snapshot; commit dated 2026-12-17. Scope: README, licensing, workspace manifests, control/auth, cluster, worker/VMM launch, storage flush path, image unpacking, eBPF egress, installer units, nightly measurement scripts and release workflow.
**Verification:** Static inspection only; no source code, tests, builds, installers, VMs or benchmarks executed. Public documentation retrieved 2026-12-17.
**Stack:** Rust 2024, Linux KVM, custom kernel modules, eBPF/Aya, OpenRaft, Fjall, Tokio/Tonic, NVMe/TCP, React/TypeScript, Go image tooling and Zig/C kernel code.
**What it is:** A self-hosted virtualization platform with its own VMM, cluster orchestration, shared storage and networking—not a Firecracker wrapper or a ready-made tenant-facing agent sandbox service.

---

## Verdict

⚠️ **Interesting architecture; evaluate on disposable infrastructure, not as a hostile multi-tenant production boundary yet.** Copy-on-write memory plus storage and integrated migration are substantial ideas backed by source. But per-VMM sandboxing and RBAC remain roadmap work, the supplied worker runs with root authority, and guest flushes do not guarantee durable storage. The latter is a decisive mismatch for databases that assume acknowledged fsync survives power loss.

## What It Is

Boxd's platform presents four primitives: machines, disks, networks and points (memory/device/disk snapshots). An OCI image becomes a VM disk booted with Virtax's guest kernel/init; EFI guests can boot their own OS. A point can seed already-running clones; hibernation and live movement decouple a machine from a worker. Applications must still provide their own tenant model and billing. These are the project's positioning and documented capabilities, not independently reproduced capacity guarantees. [README](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/README.md)

The reviewed source is newer than the latest observed public release, [v0.1.12](https://github.com/boxd-sh/virtax/releases/tag/v0.1.12), published December 16, 2026. Anonymous GitHub metadata reported 296 stars, 13 forks and 15 open issue/PR items, with last push December 17. The repository was created November 24, 2026; that is public-repository age, not proof the underlying implementation is only weeks old. Recent open items sampled were pull requests about installer and single-node behavior. These activity signals are not reliability evidence. [Metadata](https://api.github.com/repos/boxd-sh/virtax)

## Stack

| Layer | Technology and responsibility |
|---|---|
| Guest execution | Own Rust KVM VMM; OCI guest init/kernel or EFI boot |
| Memory | Custom host kernel module for copy-on-write memory |
| Control/state | Rust, Tonic/protobuf API, OpenRaft and Fjall-backed state machinery |
| Disk | Per-worker storage service, layered copy-on-write blocks, shared NVMe/TCP pool |
| Network | eBPF programs, Aya, routed fabric and ingress services |
| Interfaces | Rust CLI/SDK, TypeScript SDK, React/Vite console; SSH-based installer |

Sources: [workspace dependencies](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/Cargo.toml), [console manifest](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/console/spa/package.json), [Raft persistence code](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/cluster/src/raft/log.rs).

## Key Features

### One lifecycle across memory, disks and placement

The integrated point/clone/hibernate/move model is the main attraction: snapshots include running state rather than merely an image. A worker runs a VMM per machine and separate storage; control nodes agree state changes before workers reconcile them. This is broader than a standalone hypervisor, but also introduces a larger trusted computing base: kernel extension, VMM/device handling, storage, control and network enforcement. [program layout and primitives](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/README.md), [worker reconciliation](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/bin/src/real.rs).

### Networking has explicit policy, but a rule list is not an allowlist

The eBPF egress code rejects traffic while no verdict is installed. Once configured, EVERYTHING allows traffic; RULES takes the first matching rule, and **unmatched traffic is allowed**. Therefore a list of allow rules without a final deny is not default-deny. The README example explicitly shows “out: everything.” Network isolation claims should be tested alongside metadata/private-service reachability, ingress and cross-network traffic before hostile guest use. This review did not probe those paths. [egress decision implementation](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/ebpf/src/egress.rs), [packet connection handling](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/ebpf/src/connected.rs).

### Lifecycle persistence is not database durability

Disks are shared chains of frozen layers plus a writable layer. The documentation says writes are pushed asynchronously, with at most 2 GiB per live disk pending in the pool; backpressure waits rather than discarding data. Local storage reserve/eviction rules avoid dropping unpushed layers. An orderly shutdown attempts to drain writes, and reopening on the same worker can recover local leftovers. An interrupted move can leave copies refused until the original worker makes the layer whole. [Storage documentation](https://docs.virtax.dev/internals/storage)

The critical distinction: a guest flush waits for **neither local-disk durability nor the shared pool**. The reviewed engine's flush method returns success immediately, corroborating the documentation. Power loss can lose acknowledged writes; the documentation bounds unpushed exposure at 2 GiB per disk. Fast fsync and successful live migration do not establish crash-safe commits. Points are rollback primitives, not proof of independent, tested backups. [flush implementation](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/storage/src/engine/disk.rs#L394-L396), [virtio flush dispatch](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/storage/src/vhost/request.rs#L257).

## Architecture and Authority Boundaries

### Guest isolation versus host-process isolation

KVM supplies a VM boundary, but that does not make the surrounding VMM least-privileged. The supplied worker systemd unit has no User setting, loads the custom host module, has unlimited locked-memory allowance and a large file-descriptor limit. It thus runs as root under normal systemd defaults. Its VMM launcher starts a child with setsid, without a visible UID drop, chroot, seccomp filter or environment clearing in that path. The child inherits worker authority and environment; that does not mean the guest directly receives that environment, but it enlarges the consequences of a VMM compromise. The README explicitly lists per-VMM sandboxing as future hardening. [worker unit](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/installer/node/systemd/virtax-worker.service), [VMM spawn](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/bin/src/vmm.rs#L143-L177), [roadmap](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/README.md#what-we-are-working-on-next).

Guests see VM block devices rather than a documented default host-directory mount in the reviewed path. Host exposure nevertheless includes VMM control/storage sockets, image extraction, configured asset paths, local layers and privileged kernel/device handling. Image unpacking uses tar unpack_in, restricts entry types and disables preservation of ownership, privileged modes and xattrs: useful defensive intent and implementation, not an audited proof against every malicious image. [image filesystem handling](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/images/src/files.rs).

### Authentication exists; tenant authorization is not solved

The API gate hashes bearer proofs and checks session/key expiration, with a small set of unauthenticated sign-in/discovery endpoints. Pairing has expiry and a bound on unknown-pair waits. These are meaningful controls; “no authentication” would be inaccurate. They do not establish per-tenant authorization. RBAC/identity management is roadmap work, and secret-store operations in the examined service are not scoped to a tenant owner. Do not give tenant applications direct general cluster credentials. [API gate](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/control/bin/src/gate.rs), [pairing](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/control/bin/src/access.rs), [secret service](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/control/bin/src/secret.rs).

Internal node proof is a shared optional bearer key: the interceptor checks equality when a key exists and permits requests when none is configured. This is not independent identity per node; it is configuration-sensitive shared authority. Transport confidentiality across every internal path was not established by this bounded review. Keep management/storage networks private and verify encryption/authentication at deployment, rather than treating a node key as mTLS. [node proof](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/cluster/src/proof.rs), [optional node key](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/cluster/src/configuration.rs).

Secret values are sealed with AES-256-GCM under a configured KEK; the API refuses seal/open without it. Workers can decrypt the secrets needed by workloads and registry pulls. Protect node configuration, worker access and snapshots accordingly: encryption at rest does not protect secrets from a privileged node or from a guest intentionally receiving them. Running-memory snapshots should be treated as credential-bearing data. [sealing](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/cluster/src/kek.rs), [API KEK requirement](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/control/bin/src/api.rs), [worker secret use](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/bin/src/real.rs).

### Resource limits and recovery

Machine CPU/memory settings, capacity-aware placement and configurable overcommit exist; the worker's tests document a default overcommit ratio of two. Those controls are not proof of per-tenant CPU time, I/O, network or spending quotas. No per-VMM cpu.max/memory.max enforcement was found in the inspected launch/unit paths. The unit's LimitNOFILE and LimitMEMLOCK are host-process allowances, not tenant budgets. Overcommit should be conservatively tuned and OOM/noisy-neighbor behavior tested. [overcommit reporting/tests](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/bin/src/real.rs), [machine model](https://github.com/boxd-sh/virtax/tree/e93d53758f950c0e0ad39a2672812301f3f0b8a1/machine/), [worker unit](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/installer/node/systemd/virtax-worker.service).

Control has Raft log/state replay machinery, and the worker preserves runtime/state directories and uses KillMode=process so VMM children are not simply killed with the worker. These mechanisms indicate recovery design, not independently established failover correctness. Validate quorum loss, fencing, worker crashes, migration interruption, pool loss and restore in a dedicated lab. [Raft log](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/cluster/src/raft/log.rs), [state replay tests](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/cluster/src/raft/machine/replay_tests.rs).

## Performance Claims and Evidence

The [performance page](https://docs.virtax.dev/internals/performance), retrieved December 17, identifies build e446862e, not this review's SHA. It reports two EPYC 9354 workers (755 GiB each, dual 100 GbE), one control/ingress host and NVMe/TCP storage. Its explicit methodology is a strength:

- OCI cold boot: 0.685 s median over five runs, from an already-ready Alpine disk until exec answers; **not image download plus provisioning**. Polling adds up to 20 ms.
- Point start roughly 0.09 s in quiet single-action measurements. The README elsewhere still says 0.27 s; do not combine different summaries into one guaranteed number.
- Live-move pause: 31.3 ms p50 and 55.0 ms p99 over 390 moves of three machines. This is the worker-reported stopped interval, not full migration duration or arbitrary application latency.
- Stress: 29,965 timed calls in an hour, up to six concurrent calls and a phase with 20 small machines per worker; the SSH timing path adds about 0.15 s. This does not validate the “thousands of machines” positioning at that scale.
- Disk fsync: 0.083 ms median measures worker acceptance, **not durable media/pool commit**. Network figures choose the best of 1, 8 and 64 connections; they are not a universal per-flow guarantee.

The page discloses excluding samples above three times the median, with two exclusions, and that single-action output retains median/slowest rather than all samples. Small samples, outlier handling and one control node weaken generalization to tails and production HA. The checked-in figures script describes its inputs and percentile calculation; no matching raw result.json/operations.tsv/moves.tsv data was found among tracked files. We did not reproduce the results or independently compare hardware-equivalent competitors. “Zero compromise” is a positioning claim, not a conclusion supported by this review. [figure aggregation](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/try/nightly/figures), [measurement stages](https://github.com/boxd-sh/virtax/tree/e93d53758f950c0e0ad39a2672812301f3f0b8a1/worker/try/nightly/).

## Maturity, CI and Verification

There is substantial test source: state/replay, networking, storage, image handling, installer and lifecycle cases. The check script runs formatting, Clippy, workspace tests, TypeScript checks, root-dependent tests and VM-based checks, and explicitly reports skipped installer cases. The release workflow pins actions and separates publishing permissions. Those are positive engineering signals. [check script](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/check), [release workflow](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/.github/workflows/release.yml).

However, the sole checked-in workflow is manually dispatched release automation, not evidence that every main commit passed the entire check script. The public Actions query for this exact SHA returned **zero runs** at review time. A recent successful [release workflow run](https://github.com/boxd-sh/virtax/actions/runs/49800344206) was for another SHA/branch, not this revision. Release build/provenance success must not be presented as full runtime-test success. No tests were run here, no dependency vulnerability audit was performed, and no kernel/VMM exploit resistance, crash durability, TLS deployment or benchmark result was live-verified.

## License and Reuse

The actual license map distinguishes Apache-2.0 SDKs/CLI/API/model interfaces from the source-available core and GPL-2.0-only kernel/eBPF. Selected interfaces are GPL-2.0-only OR MIT. The small-company exception requires **both fewer than 25 employees/contractors and less than USD 10 million prior-tax-year revenue**, counting the company group. Larger-company evaluation is limited to 30 non-production days; growing users get a six-month transition. Other commercial uses require a separate license. [license map](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/LICENSE), [exception text](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/LICENSES/LicenseRef-Virtax-Small-Company-Exception.md), [path mapping](https://github.com/boxd-sh/virtax/blob/e93d53758f950c0e0ad39a2672812301f3f0b8a1/REUSE.toml).

The discontinuation clause says no new release **or no license offered** for nine consecutive months triggers Apache-2.0 availability for the last release's core. That is narrower/more precise than the README's “sells no commercial license” wording. Kernel licenses do not change. Use the legal text, not marketing shorthand. No source components were extracted or redistributed in this review.

## Comparison

| Alternative | Why choose it instead / tradeoff |
|---|---|
| [Firecracker](https://github.com/firecracker-microvm/firecracker) | Focused microVM VMM with a jailer model; orchestration/storage/network integration remains separate work. A better comparison for isolation hardening than platform feature count. |
| [Cloud Hypervisor](https://github.com/cloud-hypervisor/cloud-hypervisor) | General-purpose modern VMM with a different device/guest scope; not a complete substitute for cluster services. |
| [Proxmox VE](https://www.proxmox.com/en/proxmox-virtual-environment/overview) | Established operational platform for conventional VM management; evaluate if administration, backup and existing ecosystem matter more than fast running-state forks. |
| [OpenStack](https://www.openstack.org/) | Larger cloud control-plane ecosystem and tenancy machinery, with much greater operational complexity. |

These are architectural alternatives, not independently benchmarked winners. Virtax's differentiator is integrating fast memory/disk forks and movement with the platform; its costs include custom kernel/storage semantics, hardening work and commercial-use restrictions.

## Self-Hosting Notes

Use a dedicated evaluation cluster and disposable workloads. The documented target is Linux x86-64 with KVM, a supported host kernel/module, shared block storage, separate control/worker/ingress responsibilities and an SSH installer. ARM64, GPU virtualization, stronger sandboxing/RBAC and simpler evaluation flows are roadmap areas; do not infer turnkey portability from an install command. No installation was attempted.

Before production: establish license eligibility; protect management paths and shared keys/KEK; implement external tenant authorization; use explicit final-deny egress rules; check metadata and private-network access; inventory worker privileges and secret-bearing snapshots; set conservative resource allocations; exercise quorum/worker/pool failures and restore. For data requiring durable fsync, resolve the flush contract first—ordinary guest database settings cannot manufacture a storage durability guarantee the platform does not provide.

---

**Attribution:** boxd-sh/virtax, built by Boxd; required core notice identifies Copyright (c) 2026 Azin Tech Operating Company B.V. Mixed licenses described above. This is independent public-source analysis, not an endorsement or security certification.
