# tstt (spelabs-ai/tstt)

**Repo:** https://github.com/spelabs-ai/tstt
**License:** MIT engine (retain copyright/permission notice); NVIDIA models separately attributed as CC-BY-4.0.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c (main, v0.2.0-era). Scope: docs, src/, cli/, web/, tests/, tools/, Makefile, CI and licenses.
**Verification:** Static source inspection only. No builds, tests, inference, installers, model downloads, accounts, or live service probes.
**Stack:** C99, libc/libm, POSIX pthreads; SIMD CPU kernels; WebAssembly and browser JavaScript; Python conversion/testing tools.
**What it is:** SPE Labs' compact local English speech-to-text inference engine for NVIDIA NeMo Conformer/FastConformer checkpoints, with CLI, C API, browser inference and an optional loopback WebSocket server. It is not a text-to-speech system or a new trained speech model.

---

## Verdict

⚠️ **Interesting — credible lean inference engineering, not yet a production default.** The explicit model/session separation, runtime SIMD dispatch, model validation and substantial robustness harness are worth studying. However, the exact revision adds under-tested chunking with a concrete worker-state indexing problem, while benchmark documentation lags the implementation and the local server lacks an aggregate work-queue budget. Pilot short, trusted audio in an isolated integration; do not infer hard real-time, arbitrary-input safety or production accuracy from the headline numbers.

## What It Is

The engine implements an 80-bin log-mel frontend, Conformer/FastConformer encoder, and greedy CTC or token-and-duration (TDT) decoder. Tiny uses NVIDIA's roughly 13M-parameter English CTC model; Accurate uses the roughly 114M-parameter hybrid model with TDT preferred. Model files are approximately 14 MB and 117 MB at int8: the small executable is not the complete installation footprint. [S1, S2]

There are three distinct deployment boundaries: offline native inference; WebAssembly inference inside a browser worker; and a browser UI sending PCM to a native loopback server. Live partials repeatedly decode an utterance, rather than using a genuinely streaming acoustic model. The claim “no server / no network call” applies to the standalone inference path, not to initial web/model downloads or Local app mode. [S1, S6, S7]

## Stack

| Layer | Technology and scope |
|---|---|
| Inference | C99 frontend, custom SIMD kernels and greedy CTC/TDT |
| CPU dispatch | ARM NEON/dotprod/FP16, x86 baseline/AVX2/AVX-VNNI, scalar fallback |
| Model storage | Validated custom .tstt image; mmap on POSIX, memory-buffer loading API |
| Concurrency | Immutable weights plus mutable tstt_state; optional pthread pools |
| Browser | WASM SIMD/relaxed SIMD, Web Workers, optional shared memory, Cache Storage |
| Local service | Handwritten HTTP/WebSocket/JSON handling; one active client |
| Toolchain | make/C compiler; Python, NumPy, PyYAML and PyTorch for conversion; optional Playwright and evaluation packages |
| Persistence/auth | No transcript database or durable job system; loopback/Host/Origin boundary, not user authentication |

## Key Features

### Compact inference rather than a framework wrapper

The core owns the FFT/log-mel path, subsampling, attention, feed-forward/convolution blocks and decoding. Int8 per-channel weights and dynamically quantized activations reduce arithmetic and storage. Kernel tables are selected from CPU capabilities; optional f32/f16/int4 paths and compile-time feature gates support specialization. Integer-kernel equivalence does not imply whole-pipeline cross-CPU transcript identity: upstream explicitly documents float-rounding differences. [S2, S3]

### Shared weights, per-session state — newer than the README

At this SHA, tstt_state_new, fixed-arena attachment, arena sizing and tstt_transcribe_chunked already exist. The CLI recognizes --chunk and --chunk-s. README/architecture prose still says chunking is absent and one model is needed per caller. Use the header and implementation as the current contract: independent states can share weights, while the default state and its thread settings are not concurrently reusable. Debug-dump configuration also remains model-owned. [S1, S4, S5]

### Static findings in the new chunked path

1. **Worker-state indexing mismatch:** chunking allocates states only for indices below min(number of chunks, configured threads), but submits jobs to the existing full thread pool. That pool passes physical worker IDs to chunk_worker, which indexes states[th]. With more pool threads than chunks, a higher-ID worker can receive a task and select a NULL slot with no allocated state. tstt_transcribe_state rejects NULL, so the visible outcome is a scheduling-dependent transcription failure, not an established memory-corruption exploit. Allocate states for every participating pool ID or constrain the pool. This is a static control-flow finding, not a reproduced failure. [S5, S8]
2. **Chunk size is not fully validated:** max_chunk_s is lower-clamped but lacks a finite/upper-bound check before float-to-int conversion and integer multiplication. CLI atof accepts exceptional/oversized values. Reject nonfinite and out-of-range settings before arithmetic. [S5, S9]
3. **Output completeness is not guaranteed:** token emission stops at buffer capacity and returns the stored length rather than an explicit truncation error. The parallel chunk path also gives each chunk a heuristic buffer of about 40 characters/second plus headroom; this can undermine claims of identical serial/parallel output for arbitrary vocabulary/output lengths. CLI output is a fixed 64 KiB buffer. Treat successful return as bounded text, not proof of complete transcription. [S5, S9]

## Architecture

Audio flows through per-utterance normalization and subsampling into full-context attention, then greedy decoding. Weights are validated and mostly read directly from the file mapping; int4 weights expand onto the heap. Work arenas grow to the longest input seen; a capped positional cache avoids repeated attention-position work. Separate state is a useful embedding API, but a supplied fixed arena is not a whole-process no-allocation guarantee: model loading, quantization scratch, positional caches, thread pools and chunk bookkeeping have other allocations. [S2, S4, S5]

Chunking chooses quiet 300 ms energy regions near the latter part of each window, defaults to 20 seconds, and concatenates results chronologically. That bounds attention context, but changes normalization/context and can cut words; no chunk-boundary WER evidence was found. It does not make audio ingestion streaming: CLI WAV reading still allocates the raw file payload and converted float samples before inference. [S5, S9, S10]

## Performance and Quality Evidence

Upstream reports Accurate int8 RTF 0.0068 on one Intel Core Ultra 7 265K core under WSL2: about 25 seconds per *equivalent* hour of short clips, not a measured uninterrupted one-hour recording. Speed uses 200 LibriSpeech utterances totaling 1,319.5 seconds, warm caches and median-of-three passes; model loading and WAV I/O are excluded. WER uses full test-clean/test-other with English text normalization: reported Accurate 2.40/5.30 and Tiny 3.49/7.89. These are author measurements, not independently reproduced here. [S3]

The methodology is unusually candid: ggml comparison measurements came from an earlier pass; 131 MiB is an older build and the documented final default is 138 MiB on a 35-second clip; M2 runs were noisy; third-party comparison drivers are not included. The 0.6 ms load figure excludes cold page faults. Noisy/conversational/telephone audio, other CPUs and device thermal behavior remain open. “Integer arithmetic is exact” must not be read as lossless quantization: the tables show an accuracy tradeoff. [S3]

Release v0.2.0 adds claimed 2.6–3.4× long-audio speedups, roughly 15× less arena RAM, smaller binaries and embedded configurations. Those release claims concern newer work than substantial README prose. We verified the relevant APIs/gates exist, not those numerical improvements, device support, emitted binaries or source-to-WASM equivalence. [S4, S5, S13]

## Security, Privacy and Authority

**Good boundaries:** loader checks magic/version, tensor dimensions/dtypes, ranges, byte counts, aligned offsets, vocabulary and model-specific shapes. Converter uses yaml.safe_load and torch.load(weights_only=True). Native serve binds loopback, validates Host and browser Origin, limits HTTP slots and frames, and uses session generations to discard stale results. The web CSP confines normal connections to self and loopback, and browser inference does not show an audio-upload path in the inspected implementation. These are useful controls, not a security certification. [S5, S6, S7, S11]

**Origin is not identity:** missing Origin is accepted for nonbrowser clients; there is no per-user token, TLS or tenant isolation. Default allowed origins include the hosted app and localhost development pages. A compromised allowed page or another local process can use the service. Keep it loopback-only; do not turn it into a public gateway without separate authentication, authorization, rate limits and isolation. Microphone permission governs capture, not whether later script revisions are trustworthy. [S6]

**Supply chain:** the installer downloads binaries/models and SHA256SUMS from the same release channel, verifies before installation, then replaces files individually. Checksums detect mismatch, not publisher compromise; no independent signature verification was found. Latest-release defaults and upstream model URLs on mutable main weaken reproducibility. Workflows use version-tagged actions and unpinned Python packages; the Pages workflow copies checked-in WASM rather than rebuilding/verifying it. Retain a pinned source/model/binary manifest for serious deployments. [S11, S12]

## Resource Bounds, Persistence and Recovery

- The core accepts at most 57.6 million samples (one hour at 16 kHz), but unchunked attention remains quadratic in utterance length. Thread settings cap at 64; the browser defaults to at most four threads, query overrides at most 16, and threaded WASM declares a 1 GiB memory maximum. These do not bound total browser/process memory or execution time. [S4, S5, S7, S8]
- Native serve has 16 HTTP slots, a ten-second header timeout, 64 KiB text messages and a roughly 230 MB binary-message ceiling. Its linked job queue has no visible count/byte admission budget; repeated files or live final segments can accumulate faster than the single engine thread drains them. One active client is not aggregate backpressure. [S6]
- WAV parsing checks structural bounds but can allocate beyond the inference one-hour limit before that limit rejects the input. Retained state arenas/cache and multiple loaded models add high-water memory; use external process limits and smaller admission caps. [S5, S6, S10]
- Browser model chunks are cached separately and hash-checked on fresh downloads, so cancellation can reuse completed chunks. Cached chunks are not rehashed on that read path; Tiny has no configured SHA in MODELS. Manifest and hashes share the serving origin. Quota failures are tolerated and offline availability is therefore conditional. The shell service worker is network-first with cache fallback. [S7]
- This is not a durable transcription queue: no checkpoint/resume or transactional transcript storage was found in the inspected CLI/web paths. Disconnect invalidates pending session work; restart loses in-flight jobs. UI preferences persist in localStorage, models in Cache Storage, and transcript/activation outputs can be retained by explicit export/stdout/debug dumping. Installation stages all downloads but promotes files individually, without a whole-install rollback transaction. [S6, S7, S9, S12]

## Tests, CI and Maturity

The repository includes scalar-reference kernel tests, synthetic model generation, malformed loader mutations, WAV edge cases, sanitizer builds, thread-determinism checks, WebSocket/HTTP fuzzing, live protocol tests, segmenter parity, and browser/WASM tests. This is substantive engineering evidence, not merely a test badge. Some real-model checks skip when weights/data are absent; NumPy-dependent parity can skip; leak detection is disabled in the harness. [S14]

Only Pages and release workflows were present. Release jobs run make test on Linux/macOS and smoke-test artifacts, with some cross-architecture failures explicitly tolerated; there is no general pull-request/push test workflow or demonstrated required gate in the inspected tree. No direct test references to the new core chunked/state-arena APIs were found under tests/. Existing browser/segmenter chunk tests are not substitutes for those APIs. No tests were run for this review and CI run outcomes were not independently verified. [S11, S14]

Anonymous GitHub metadata on 2026-12-07 reported a public repository created 2026-12-05, last pushed 2026-12-07, 23 stars, one fork and zero open issues. The all-state issue query returned an empty list. Latest release was v0.2.0, published 2026-12-07. This is a very young public project; popularity, empty issue history and release existence do not establish field reliability. Shallow source acquisition did not establish full development history. [S13, S15]

## Comparison

| Option | Prefer it when | Tradeoff versus tstt |
|---|---|---|
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | Multilingual Whisper workflows and its broader integration ecosystem matter | Different models/compute profile; tstt's same-checkpoint speed table is not a Whisper comparison |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | You need a wider speech-model/runtime ecosystem, including streaming choices | Larger dependency/runtime surface; tstt is intentionally narrower and leaner |
| [transcribe.cpp](https://github.com/handy-computer/transcribe.cpp) / [parakeet.cpp](https://github.com/mudler/parakeet.cpp) | You want alternative Parakeet integrations and ggml infrastructure | Closest author-benchmarked family; retest current versions with identical models, preprocessing, hardware and quality criteria |

These are fit comparisons, not fresh alternative audits. First test domain-specific WER and failure behavior; then benchmark startup, resident memory, end-to-end latency and sustained throughput on the actual device.

## Self-Hosting Notes

For evaluation, prefer pinned source and trusted model inputs over piping a moving installer into a shell. Start with short English 16 kHz PCM16/float32 WAVs and one caller; budget model downloads and working memory separately. Build/convert tooling has more dependencies than the runtime. For sensitive audio, self-host pinned web assets or use the native CLI rather than treating a mutable hosted page as a permanent privacy guarantee. Do not expose serve beyond its intended local desktop boundary. [S1, S4, S6, S11, S12]

Before deployment: fix and regression-test chunk worker indexing and numeric validation; add explicit output-truncation reporting; test independent state concurrency/fixed arenas; impose queue/byte/deadline budgets; pin build and model inputs; refresh docs; and publish reproducible exact-revision performance/quality results. No code or weights were extracted for redistribution.

## Evidence

All S1–S12/S14 repository links are pinned to the reviewed commit; metadata/release links are time-varying observations.

S1. [README and product/limitations](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/README.md)
S2. [Architecture documentation](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/docs/ARCHITECTURE.md), [frontend](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/frontend.c), [dispatch](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/dispatch.c), [kernels](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/kernels.c)
S3. [Benchmark methodology and caveats](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/docs/BENCHMARKS.md), [benchmark tooling](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/tools/bench.py)
S4. [Public API/state/chunk contract](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/tstt.h#L50-L99)
S5. [Loader validation](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/model.c#L183-L227), [state management](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/model.c#L637-L694), [inference validation](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/model.c#L1325-L1349), [chunk implementation](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/model.c#L1486-L1618), [bounded token output](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/model.c#L1131-L1148)
S6. [Server limits/origins](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/cli/serve.c#L48-L56), [queue](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/cli/serve.c#L112-L140), [admission](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/cli/serve.c#L530-L615), [Host/Origin](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/cli/serve.c#L700-L719), [connection/session handling](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/cli/serve.c#L761-L815)
S7. [Browser engine](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/engine.js), [model download/cache worker](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/engine-worker.js#L101-L189), [service worker](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/sw.js), [WASM memory](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/tstt-wasm.js#L20-L28), [CSP](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/index.html#L10), [UI persistence](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/app.js)
S8. [Pool physical worker IDs and scheduling](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/threads.c#L77-L111), [pool dispatch](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/threads.c#L149-L165)
S9. [CLI buffers and chunk options](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/cli/main.c#L46-L88)
S10. [WAV ingestion and allocations](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/src/wav.c#L12-L75)
S11. [Release workflow](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/.github/workflows/release.yml), [Pages workflow](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/.github/workflows/pages.yml), [converter](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/tools/convert.py#L32-L53)
S12. [Installer](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/install.sh), [MIT license](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/LICENSE), [model attribution/terms](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/docs/MODELS.md), [vendored Three.js license](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/vendor/three.LICENSE)
S13. [v0.2.0 release and newer claims](https://github.com/spelabs-ai/tstt/releases/tag/v0.2.0)
S14. [Makefile test targets](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/Makefile), [robustness/determinism harness](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/tests/run_tests.sh), [loader tests](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/tests/test_loader.c), [browser tests](https://github.com/spelabs-ai/tstt/blob/db11cbe26a9dab8fa2aa15af8bd40fcccc312a0c/web/tests/test_web.py)
S15. [Anonymous repository metadata](https://api.github.com/repos/spelabs-ai/tstt), [all-state issues](https://api.github.com/repos/spelabs-ai/tstt/issues?state=all)

**License note:** MIT permits commercial reuse with notices; it does not automatically license model weights. Upstream attributes both NVIDIA checkpoints to CC-BY-4.0 and packages attribution/change notices. Model cards and weight artifacts were not independently downloaded or legally audited. Vendored Three.js has its own MIT notice. Preserve applicable notices and review all shipped dependencies, not just the top-level license.

**Attribution:** SPE Labs / spelabs-ai/tstt; MIT engine; NVIDIA NeMo models separately licensed. Analysis is based solely on public sources.
