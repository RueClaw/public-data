# MFlashKV (MiniMax-AI/MFlashKV)

**Repo:** https://github.com/MiniMax-AI/MFlashKV
**License:** MIT for the repository; preserve copyright and permission notices. Kernel module declares Dual MIT/GPL; vendor SDKs and model rights are separate.
**Reviewed:** 2026-12-06 (UTC)
**Revision:** d9abc9d4d152347b2ddcc4bfca6352596f69c326; complete repository transport scope and bundled paper.
**Verification:** Static review only; no installation, builds, source execution, GPU/NPU tests, model downloads or benchmark reproduction. Anonymous public repository/API access verified.
**Stack:** C++17, CUDA/DOCA GPUNetIO, Ascend CANN/ACLSHMEM/UDMA, C Linux kernel module, NVMe/RDMA.
**What it is:** Accelerator-driven 4 KiB NVMe block I/O, accompanied by a paper describing a much larger model–storage co-design for sparse-attention serving.

---

## Verdict

📚 **Study — compelling transport work, not a complete deployable KV-cache system.** The released code makes GPU/NPU-owned storage queues concrete, with explicit completion, ordering and cleanup contracts. The paper's trained lookahead, index compression, global cache planner and serving results should not be mistaken for functionality reproducible from this checkout. Specialists with dedicated offline SSDs can evaluate the transport; ordinary inference deployments should start with an integrated cache layer.

## What It Is

The public implementation exports one NVMe queue pair per IoLink. Applications supply block IDs, registered accelerator payload addresses and device-side counts; submit issues a first wave, while finish drains it and subsequent waves. CUDA uses a GPU warp and RoCEv2 RC through DOCA; Ascend uses an AIV worker and UDMA against a local CPU URMA endpoint. A privileged target takes exclusive ownership of the SSD controller and exposes queues, staging slots and doorbells. This is a raw block transport, not a key/value database despite the name. [1] [2] [3] [4]

The paper by Weiqi Xu and collaborators describes MiniMax-M4 serving with trained two-layer lookahead, 4× index compression through Softmax Pool, page-aligned KV, prefill warm-up and an exact-LRU pool shared across layers and requests. The examined tree contains transport libraries, a kernel target, four block read/write examples and the paper—not that planner, training implementation, model weights, inference server, trace replay harness or vLLM/SGLang adapter. [1] [3] [9]

## Stack

| Layer | Technology and boundary |
|-------|-------------------------|
| CUDA initiator | Linux x86-64; Hopper/SM90+; CUDA, DOCA 3.4, libibverbs/libmlx5, GPUDirect RDMA peer-memory support |
| Ascend initiator | AArch64, Ascend 950 AIV, CANN/Bisheng, matching ACLSHMEM source/library, HCCP, libRA/liburma; documented build verification uses CANN 9.2.0 and hcomm 9.2.2 headers |
| Target | Running-kernel build tree plus OFED or UBCORE; optional CUDA HBM-backed queues/slots |
| API | C++ descriptors, native CUDA/ACL streams and graph replay; no Python serving connector in this revision |
| Storage | NSID 1, 4 KiB requests, selected controller vendor IDs, 4 KiB host page requirement; dedicated offline device |

Requirements are unusually specific. Build files enable experimental DOCA APIs, depend on external SDK paths and provide no reproducible dependency lock or packaged deployment. The Ascend build reaches into ACLSHMEM source internals, making revision alignment operationally important. [1] [7]

## Key Features

### Split submission and completion

Device-side miss lists can change between graph replays without a per-layer host round trip. Submit and finish must be ordered; the caller retains descriptors, counts, registrations and buffers until completion. One execution has exclusive use of each link. Independent compute can occupy the interval, but the CUDA first-wave timeout includes that interval: a long gap is not free. [2] [4]

### Defensive completion handling, with caller obligations

CUDA checks block bounds and transport queue room before a wave. CQ parsing validates phase, queue ID, queue head, command-ID range and duplicates; command IDs wrap modulo 65,535, excluding 0xffff. Results distinguish Pending, Success, NvmeError, TransportError and NotCompleted, preserving earlier successful waves. Count over capacity is rejected with bounded result writes. These are valuable static signals, not tested correctness guarantees. [4] [5]

Fused reads can overwrite destination pages before their final NVMe completion and reread pending spans. Pipelined reads fetch successful pages after CQ processing. Consumers must wait for finish's stream dependency and check per-request results, synchronization errors and whole-link fault state; enqueue success is not I/O success. The caller must prevent duplicate write blocks, overlapping unordered read destinations, changing counts mid-flight and stale registrations. Raw pointers and transport keys are not a safe interface for untrusted callers. [2] [4]

### Paper-level cache design is conditional, not verified code

The paper planner deduplicates selected blocks, resolves hits/misses and emits one read per distinct miss. History-generation counters invalidate freed histories; a three-table ring supports current attention plus two planned layers. Its pin-free treatment of in-flight reads relies on consumption-order planning and reserving two layers' worst-case working sets. Sink/local blocks, pending writebacks and warm-up loans leave the LRU chain. Violating those invariants could reuse live slots; the absent planner cannot be audited or stress-tested here. The transport itself does not enforce model identity, prefix ownership, KV layout compatibility or tenant-specific cache keys. [9, §6]

## Architecture

Application-owned block mapping → per-link device descriptors → submit kernel → remote SQ plus ordered doorbell → SSD DMA into staging → finish kernel reads CQ and payload → stream dependency → attention/application consumption. The target CPU performs setup/control, not per-I/O serving. CUDA submission chains SQ writes, a readback and fenced doorbell; this is an ordering mechanism, not merely asynchronous API naming. [3] [4]

Host endpoint import validates ABI, geometry, queue depth, region extents and block range. These library checks are not a hostile-peer sandbox: the peer holds keys to queue memory and doorbells, and can bypass library-generated commands. The URMA documentation explicitly warns that a four-byte logical doorbell grant covers a hardware page including adjacent doorbells. Isolate trusted queue owners and the fabric rather than treating QIDs as tenant security boundaries. [6] [8]

## Benchmark Evidence and Quality Tradeoffs

**All performance numbers below are author-reported, not independently reproduced.** The pinned PDF is the evidence; benchmark programs, production traces and full serving stack are absent from this release. [9]

- **Workload:** 429 recorded DeepSWE sessions, 51,225 requests, ten replicas, closed-loop replay with recorded think times and recorded output tokens. Mean prompt length is 114.4K tokens; outputs average 0.77K. A five-layer draft proposes seven tokens, with independently simulated 0.8 acceptance until first rejection (4.16 accepted/output-step tokens on average). This tests a serving schedule, not live agent task success or measured model-specific speculative acceptance.
- **Deployment:** Three pipelined prefill instances, a decode instance with 16 data-parallel attention ranks and expert-parallel MoE; 90% HBM budget for weights/KV; 32 SSDs across four nodes, depth 1,024, round-robin arbitration. The inspected evaluation does not provide a complete exact GPU/CPU/NIC/SSD SKU, firmware and software bill of materials; supported build hardware is not proof of benchmark hardware.
- **Comparators:** All baselines use the adapted model. “HiSparse” is actually MFlashKV (DRAM), retaining MFlashKV lookahead/cache with 1.4 TB pinned memory per decode node, not an unmodified upstream HiSparse run. Janus uses its two-pass speculative/corrective schedule. Capacity, node-local DRAM placement and routing imbalance affect the comparisons, not SSD speed alone.
- **Results:** At 768 sessions, SSD reaches 38.5K versus all-HBM 38.8K tokens/s (99.3%). Under a 25 ms median-TPOT target, the best measured rates are 53.8K for MFlashKV, 42.9K for its DRAM variant, 38.6K HiCache and 38.8K all-HBM; Janus has no qualifying measured load. These are conditional workload/capacity results, not universal “SSD equals HBM” bandwidth.
- **Microbenchmark caveats:** Small pre-read working sets isolate transport costs. A synthetic 500 μs submit/finish gap reduces measured finish duration but does not remove that gap from elapsed service. The estimated 2.7–4.4% decode-step saving extrapolates one measured layer across 66 offloaded layers. A separate bandwidth test uses 64 GiB initialized windows and reports 7.92× scaling from one to eight drives. Paced concurrency skips missed launch periods and times after admission; its 5.22 million error-free calls support post-admission stability, not overload guarantees or sustained linear throughput. [9, §§8.1–8.5]

**Quality is not lossless model equivalence.** Two-layer selection is the actual selection of a *trained adapted model*, eliminating prediction correction—not proving identical outputs to the original model. On the unadapted early checkpoint, combined lookahead and Softmax Pool reduces RULER-32K multi-key retrieval from 81.8% to 32.8%. Later staged adaptation reportedly recovers long-context performance after roughly 420B tokens for the compression transition. Post-SFT MFlashKV scores are 88.52 versus 87.39 AIME, 73.37 versus 73.86 MMMU-Pro, and 43.48 versus 40.22 DeepSWE. These selected results are encouraging but cannot establish universal quality preservation, and the adaptation cost is substantial. [9, Tables 4–6]

## Security, Privacy, Persistence and Recovery

- **Destructive storage boundary:** Setup requires unbinding the native NVMe driver; the target then owns an offline controller. Startup does not itself format the media, but raw writes can overwrite partition tables or filesystem metadata. Never trial this on a mounted or valuable SSD. Matching BDF/serial, stopping all namespace users and verifying page size are prerequisites. [1] [6]
- **Privileges and capabilities:** The control device is mode 0600 and ioctls require CAP_SYS_RAWIO. Endpoint files are created exclusively with mode 0600 and contain addresses/access keys; transfer and retain them privately. No HTTP server means web auth/CORS is inapplicable. No application-layer encryption, tenant authorization, audit service or secure-erasure workflow is supplied; sensitive KV and residual SSD contents need deployment-level controls. [6] [8]
- **Durability is narrower than recovery:** Shared NVMe command construction sets FUA for writes and completion reports device status. That is a meaningful per-write durability request, not atomic multi-block transactions, replicated storage, persistent KV indexes or crash-consistent session restoration. No WAL, cache metadata recovery or end-to-end payload checksum layer was found in the reviewed implementation. SSD bytes surviving restart do not reconstruct a usable model cache. [5]
- **Failure cleanup is explicit:** CUDA faults stop further link I/O; buffers must stay alive until queue isolation and cleanup succeed. EOWNERDEAD requires process restart. Ascend reconnect starts at initial queue state and needs target reinitialization/fresh endpoints. STOP revokes URMA registrations before freeing mappings; failed revocation intentionally retains them. If STOP fails, keep module/memory alive and resolve/retry rather than unloading. These are resource-safety procedures, not transparent failover or request replay. [2] [6]

## Maturity and Verification

The pinned tree has read/write examples and compile-time layout assertions, but no tracked tests directory, CI workflow, benchmark harness or automated fault-injection suite. GitHub's anonymous API on the review date reported 248 stars, 18 forks, one open issue (ROCm support request), no releases, and last push 2026-12-06T15:36:13Z. These mutable metadata snapshots indicate visibility/activity, not reliability. A shallow checkout cannot establish a complete development history. [10]

Reviewed scope: root docs/license/Makefile, public headers, CUDA batch/completion and host setup, Ascend queue/lifecycle paths, kernel target/control/transport boundaries, example setup and bundled PDF. No source code was executed; hardware ordering, power-loss behavior, throughput, leak-free cleanup and model-quality results remain unverified. Artifact-only checks validate this review's links/markup, template preservation and publication, not MFlashKV behavior.

## Comparison

| Option | Best fit | Important distinction |
|--------|----------|-----------------------|
| MFlashKV public transport | GPU storage researchers with controlled hardware | Fine-grained device-driven NVMe queues; application must supply cache/model/serving layers |
| LMCache | Integrating tiered KV reuse with an existing serving system | Its pinned README documents a standalone cache process, local/remote storage backends and observability; different abstraction, no implied equivalent sparse-attention speedup |
| SGLang / HiCache | Full serving framework and integrated hierarchical caching | SGLang offers model/hardware serving integration; the paper uses HiCache as a session-cache baseline, not a demonstration that upstream SGLang includes MFlashKV |
| Janus / HiSparse | Research comparison of speculative SSD reads or host-memory offload | Comparisons here are from the MFlashKV paper and its adaptations, not independent upstream implementation audits |

Prefer LMCache or a serving engine's cache facilities for conventional deployment; use MFlashKV when accelerator-controlled storage is itself the experiment. No apples-to-apples alternative benchmark was performed. [9] [11] [12]

## Self-Hosting Notes

This is a hardware lab integration, not a container quickstart. Budget a dedicated erasable offline SSD, supported accelerator/NIC topology, matching kernel/SDK versions, controlled endpoint exchange and a recovery runbook. Validate ABI/depth agreement, buffer lifetimes, graph ordering, bounded load, data correctness across wraparound and faults, plus failed STOP/restart behavior before any production consideration. A full model deployment additionally needs missing cache/allocator, durable metadata, serving adapters, model access and adaptation work. No installation or device takeover was attempted for this review.

## License and Reuse

The root MIT license permits reuse with notices and disclaims warranty. The kernel source declares Dual MIT/GPL; verify kernel and vendor redistribution obligations for a combined distribution. CUDA/DOCA, CANN and related SDK terms are not relicensed by this repository. The bundled paper carries an “all rights reserved” footer despite the broad repository license; this review summarizes/cites it without redistributing figures or text. MiniMax-M4 weights and a model license are not supplied in this tree: MIT code permission does not establish rights to obtain, adapt or serve the production model. [1] [7] [8] [9]

## Evidence

All MFlashKV links below are pinned to the reviewed commit; PDF references use its printed sections/pages.

[1]: https://github.com/MiniMax-AI/MFlashKV/blob/d9abc9d4d152347b2ddcc4bfca6352596f69c326/README.md
[2]: https://github.com/MiniMax-AI/MFlashKV/blob/d9abc9d4d152347b2ddcc4bfca6352596f69c326/API_IOLINK.md
[3]: https://github.com/MiniMax-AI/MFlashKV/blob/d9abc9d4d152347b2ddcc4bfca6352596f69c326/DESIGN.md
[4]: https://github.com/MiniMax-AI/MFlashKV/blob/d9abc9d4d152347b2ddcc4bfca6352596f69c326/src/cuda/batch.cuh
[5]: https://github.com/MiniMax-AI/MFlashKV/blob/d9abc9d4d152347b2ddcc4bfca6352596f69c326/include/mflashkv/nvme.hpp
[6]: https://github.com/MiniMax-AI/MFlashKV/blob/d9abc9d4d152347b2ddcc4bfca6352596f69c326/target/README.md
[7]: https://github.com/MiniMax-AI/MFlashKV/tree/d9abc9d4d152347b2ddcc4bfca6352596f69c326/src
[8]: https://github.com/MiniMax-AI/MFlashKV/tree/d9abc9d4d152347b2ddcc4bfca6352596f69c326/target
[9]: https://github.com/MiniMax-AI/MFlashKV/blob/d9abc9d4d152347b2ddcc4bfca6352596f69c326/docs/MFlashKV-MiniMax.pdf
[10]: https://github.com/MiniMax-AI/MFlashKV
[11]: https://github.com/LMCache/LMCache/blob/980aeedae9aa8cd95c15b7ec981a19c3ace43ad8/README.md
[12]: https://github.com/sgl-project/sglang/blob/22a889b3015e5f8399580ed61485b3995e2d90ad/README.md

- [Source README][1] · [API contracts][2] · [Design][3] · [CUDA completion][4] · [NVMe/FUA][5] · [Target restrictions][6] · [Build/backend sources][7] · [Target/control sources][8] · [Paper][9] · [Repository metadata][10] · [LMCache][11] · [SGLang][12]
- [MIT license](https://github.com/MiniMax-AI/MFlashKV/blob/d9abc9d4d152347b2ddcc4bfca6352596f69c326/LICENSE)
- PDF retrieved 2026-12-06 UTC; SHA-256: 294c3d5abba986c48e8318b8e4dc74e76677ad5f91efaff486263e66b1cf7359.

---

**Attribution:** MiniMax-AI/MFlashKV, MIT; paper by Weiqi Xu et al., MiniMax with Peking University and University of Chinese Academy of Sciences collaborators. Independent static analysis; no affiliation implied.
