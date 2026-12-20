# Millie Runtime (llmsforall/millie-runtime)

**Repo:** https://github.com/llmsforall/millie-runtime
**License:** MIT runtime; model weights have separate terms.
**Reviewed:** 2026-12-20 (UTC)
**Revision:** 1f9d19dc30f0546886cd3ebe5e958c9e22e27246 (committed 2026-12-17 UTC). Scope: launcher, shared HTTP protocol, Apple Flash session/server, portable Flash backend delta, model-format and platform documentation, test/build definitions and public release metadata.
**Verification:** Static review only. No installation, builds, source tests, model downloads, inference or endpoint probes. Documentation artifacts were separately validated.
**Stack:** C/C++, Objective-C++/Metal, Vulkan, Python launcher, ggml/llama.cpp, cpp-httplib.
**What it is:** A specialized local inference runtime for Millie model releases, trading resident weights and attention state for storage traffic and model-specific routing.

## Verdict

⚠️ **Interesting — evaluate as a pinned, single-user model/runtime appliance, not a drop-in general inference service.** The code implements meaningful streaming and cache machinery rather than merely wrapping llama.cpp. However, platform modes differ, routing can change model behavior, persistent state contains sensitive tokens, and the inspected evidence does not establish production performance or broad hardware correctness.

## What It Is

The core decision is whether a particular Millie model, its router/projector/draft assets and a supported hardware profile solve a memory problem worth accepting extra storage I/O and integration complexity. The legacy hot-expert path and newer Millie 2/Flash engines are distinct; their restrictions must not be conflated. The ordinary llama APIs remain, but that is not proof that arbitrary GGUF models gain the new streaming behavior. [Overview](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/README.md), [integration guide](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/README.md).

## Architecture and actual upstream delta

The launcher dispatches to platform-specific native engines. Apple Flash owns a serialized session, disk prefixes and Metal execution; portable Flash uses a separately vendored llama/ggml backend. A direct Git tree comparison against the documented portable base, **59b716523f1ba73be12a9f0f51eb4c072b7fa523**, found three changed files in its src tree (69 insertions, 16 deletions): CMakeLists.txt, models/models.h and models/qwen4exp.cpp. The model delta adds lookahead routing masks, packed per-layer embedding handling and graph changes. Its ggml tree is heavily pruned, with retained changes in CMake and CPU registration; the deletion count is packaging scope, not a meaningful innovation metric. This is a scoped subtree comparison, **not a verified merge base or complete fork-wide patch audit**. [Portable build](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/flash/CMakeLists.txt), [model implementation](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/flash/backend/src/models/qwen4exp.cpp), [upstream revision](https://github.com/ggml-org/llama.cpp/tree/59b716523f1ba73be12a9f0f51eb4c072b7fa523).

| Layer | Evidence and consequence |
|---|---|
| Model loading | Custom tensor IDs map through canonical names; an unknown used type fails rather than silently becoming a standard type. Match the runtime to the model export. |
| Expert routing | Legacy hot mode biases resident experts; the guide explicitly says selection changes. Flash has its own trained router and residency policy. Quality cannot be inferred from ordinary upstream inference. |
| Storage | Cold experts remain on disk; Apple Flash persists prefix tokens and Q8 state. Fast storage, free capacity and cache privacy are operational requirements. |
| Serving | Shared HTTP helpers expose compatible chat/responses shapes; Apple Flash serializes inference. API resemblance is not concurrency or compatibility certification. |

Sources: [tensor conventions](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/docs/tensor-types.md), [hot-expert constraints](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/docs/hot-experts.md), [HTTP helpers](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/ChatHTTP.hpp), [Apple session](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/apple/flash/Session.mm).

## Compatibility, memory and platform boundaries

- **Legacy hot experts:** documented for Qwen3.5 MoE, 256 experts/eight selected, one Metal device, one sequence and one live context; no LoRA or custom tensor placement. The resident-expert count is explicitly not a total-memory cap. [Constraints](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/docs/hot-experts.md).
- **Millie-Qwen4:** launcher verifies the eight shards/router against a pinned manifest on first use, caches a receipt keyed by file metadata and manifest identity, and checks the matching draft. The pinned model snapshot is c429d2c0cffa1bc47aa49f2d749cb12ca8ad6308. This is stronger than a floating download command, but does not certify arbitrary replacement assets or other model families. [Launcher](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/chat.py), [manifest](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/flash/qwen4-release.json).
- **Flash Apple versus Linux/Windows:** Apple streams older attention blocks; portable Flash uses native Q8 KV, so longer contexts increase memory requirements. The GPU allocation target is calibrated for short contexts, not a hard process-memory ceiling. Lower context/output limits are necessary planning controls. [Platform guide](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/README.md).
- **Disk budget:** the guide lists Q3 at 56,341,281,376 bytes and Ternary at 36,892,250,112 bytes before other assets/caches. Apple Flash defaults to 32 GiB of evictable prefix storage; setting MILLIE_FLASH_CACHE_GIB=0 disables eviction, **not caching**. Working data, weights and other caches still need space. [Guide](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/README.md), [cache implementation](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/apple/flash/Session.mm).
- iOS framework/tutorial and Android/Vulkan source plus release packages are implementation/distribution evidence, not results from devices tested here. In particular, the v0.4.0 release includes an Android archive still named 0.3.0. [Release](https://github.com/llmsforall/millie-runtime/releases/tag/v0.4.0).

## Security, privacy and failure boundaries

**Keep the supplied server local.** Apple Flash binds explicitly to 127.0.0.1. Shared helpers opt into one CORS origin and impose a 32 MiB request-body limit; the inspected route registration does not enforce an API credential. An allowed Authorization header is not authentication. Loopback is useful exposure reduction, not isolation from other local processes or users; do not forward this endpoint as a multi-tenant service without a separate authenticated boundary. [Server](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/apple/flash/ChatRunner.mm), [HTTP helpers](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/ChatHTTP.hpp).

**Persistent cache is conversation data.** Session code writes raw token IDs into a tokens file, alongside reusable state, and publishes working directories with rename/swap operations. This is not encrypted application storage. Protect the OS account/cache directory and backups. Conversation deletion is exposed, but it is not evidence of secure erasure or deletion of shared system prefixes, backups and every working artifact. Cache identities and conversation IDs are not tenant authorization. [Session](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/apple/flash/Session.mm).

**Cancellation is cooperative.** The server takes an inference mutex, checks disconnection after acquiring it, and passes a stop callback into the session. The HTTP helper probes at most every 250 ms when called; backend batch boundaries determine actual stop latency. That is not a hard 250 ms cancellation SLA, nor a demonstrated bounded queue policy. Omitting max_tokens can consume the rest of the million-token context. Set explicit input/output/concurrency limits in the client or host integration. [Server](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/apple/flash/ChatRunner.mm), [helpers](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/ChatHTTP.hpp).

**Recovery is designed, not proven.** Staged prefix writes and directory swaps reduce partial-publication risk; destructor cleanup removes working directories during normal unwinding. Power loss, full disk, process termination, invalid saved states and cross-version restoration were not tested. Treat persistent state as rebuildable, retain the pinned model/profile, and verify failure handling before depending on long-lived caches. [Implementation](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/apple/flash/Session.mm).

**Data egress scope:** the inspected Flash image path requires base64 image data URLs rather than downloading arbitrary image URLs. Launcher/model assets are local after explicit acquisition. No inference telemetry was identified in the reviewed launcher/server/session paths; this is not a whole-repository no-network guarantee. Downloads contact GitHub/Hugging Face, and a separate client or tool executor has its own egress policy. Tool-call output is not itself authorization to execute tools. [Image validation](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/apple/flash/Session.mm), [launcher](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/chat.py).

## Provenance, license and maturity

Latest published release observed on 2026-12-20: **v0.4.0**, published 2026-12-14, tag ref **8e3bdf7ed44ca02ae930cac7681f39efb97ee71b**. The reviewed source SHA is newer; do not assume these findings exactly describe the packaged binaries. GitHub release metadata provides asset digests and SHA256SUMS. No binary downloads, signature/attestation verification or source-to-binary reproducibility check were performed. [Release](https://github.com/llmsforall/millie-runtime/releases/tag/v0.4.0), [metadata](https://api.github.com/repos/llmsforall/millie-runtime/releases).

The runtime's MIT notice credits both ggml authors and LLMs For All. Model rights are separate: the Q3 card/license uses **Qwen Community License 1.0**, whose text includes separate-license conditions for specified commercial Model-as-a-Service/AI Work Assistant businesses; do not treat it as MIT permission. The pinned Millie-Qwen4 model card declares Apache-2.0. Check each weight, draft, projector and bundled dependency before redistribution. This is a license distinction, not legal clearance. [Runtime license](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/LICENSE), [Q3 license](https://huggingface.co/llmsforall/Millie-2-Q3/blob/main/LICENSE), [Qwen4 card](https://huggingface.co/llmsforall/Millie-Qwen4-35B-A3B-Q4/blob/c429d2c0cffa1bc47aa49f2d749cb12ca8ad6308/README.md).

There are launcher-dispatch tests, a Millie validation target and many targeted Vulkan tests, including graph cancellation and state I/O. Their presence is useful; **none were run here**. The main CI workflow is manually triggered. The sampled latest five public Actions runs were formatting/requirements checks, including a successful EditorConfig run at the reviewed SHA—not evidence that all engines passed hardware inference tests. Observed repository metadata: 106 stars, 15 forks, one open item (a PR concerning 12 GB iPad Flash contexts), last push 2026-12-17. Counts are a dated snapshot, not quality scores. [Launcher tests](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/test_chat.py), [Vulkan tests](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/tools/millie2/vulkan), [CI](https://github.com/llmsforall/millie-runtime/blob/1f9d19dc30f0546886cd3ebe5e958c9e22e27246/.github/workflows/build.yml), [Actions](https://github.com/llmsforall/millie-runtime/actions), [open PR](https://github.com/llmsforall/millie-runtime/pull/21).

## Benchmark evidence

The Qwen4 model card reports **51.1 tokens/s** on an iPhone 18 Pro, pooled across seven short prompts and two seeds, with DFlash up to four proposals; generation timing starts **after the first token**. That is an author-reported decode result, not end-to-end latency, cold-start performance, long-context throughput or a sustained thermal/storage benchmark. Its quality table specifies the 64-resident-expert policy, +0.5 bias, rank-8 router and zero exceptions; it also distinguishes the SWE-bench agent harness. Those details help interpretation, but do not substitute for raw runs, reproducible harness/version pins and matched-device comparisons. No performance or quality claim was independently reproduced, and the linked paper was not audited in this review. [Model card](https://huggingface.co/llmsforall/Millie-Qwen4-35B-A3B-Q4/blob/main/README.md).

Before adoption, measure cold and warm time-to-first-token separately from decode; record exact assets, prompt/output lengths, routing/precision settings, peak RAM/VRAM, allocated cache space, storage traffic, power/thermal behavior and answer quality. Repeat under low disk space and cancellation. These are proposed evaluation criteria, not results obtained here.

## Comparison and operational fit

| Choice | Prefer when | Caveat |
|---|---|---|
| Millie Runtime | A supported Millie release needs its custom routing/streaming and pinned assets | Validate device/profile and disk/privacy tradeoffs; not generic compatibility |
| Upstream llama.cpp | General supported GGUF inference and a broad upstream integration surface | Do not assume Millie's custom format/router behavior is interchangeable |
| MLX LM | Apple-oriented experimentation in the MLX model ecosystem | Different formats/backend; not a drop-in replacement for this streaming stack |

Sources: [llama.cpp](https://github.com/ggml-org/llama.cpp), [MLX LM](https://github.com/ml-explore/mlx-lm).

**Practical recommendation:** start with one local user, one pinned model/runtime pair, explicit completion/context limits and a monitored private cache. Advance to deployment only after hardware-specific correctness, quality, storage, cancellation and recovery checks. Avoid adoption solely on a tokens/s headline or the runtime's MIT label.

---
**Attribution:** llmsforall/millie-runtime, LLMs For All and ggml authors; MIT runtime. Analysis is independent; no source code extracted.
