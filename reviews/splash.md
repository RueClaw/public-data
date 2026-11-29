# Splash (incoai/splash)

**Repo:** https://github.com/incoai/splash
**License:** Apache-2.0; preserve license/notices and mark modifications. Bundled third-party components have their own notices; model weights have separate licenses.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** `63603d4664ba5d77f448324db714bd9642095a08`, annotated tag 1.7.4 (released 2026-11-28). Scope: README, docs, runtime engine/cache/transport, Python server/security/schema handling, installer/client launchers, Swift app, manifests, tests and CI.
**Verification:** Static source and public metadata review only; no source execution, dependencies installed, models downloaded, app launched, API probed or benchmarks run. GitHub reports a successful push CI run for this SHA; that is upstream evidence, not a local test result.
**Stack:** C++/Objective-C++, Metal/Neural Engine, Python, Swift/SwiftUI, llguidance, Hugging Face Hub, Sparkle.
**What it is:** A model-specialized local inference engine and desktop app for Apple-silicon Macs, serving coding agents and chat clients through OpenAI and Anthropic-compatible APIs.

---

## Verdict

✅ **Deploy candidate for a controlled, single-user Mac pilot—not an audited multi-tenant service.** Splash has substantial serving, cache and recovery engineering, useful protocol compatibility, and unusually explicit operational contracts. Its hardware/model restrictions, sensitive on-disk state, evolving numerical behavior and unreplicated vendor performance claims still require workload-specific validation before relying on it.

## Update Notes

This refresh replaces the 2026-09-27 review of abbreviated ref `c64a578` with exact SHA `63603d4664ba5d77f448324db714bd9642095a08` / 1.7.4. The earlier review was read as historical evidence; its old test counts and conclusions are not evidence for this revision. No complete historical diff was performed from the shallow checkout.

Material changes: a native desktop app; six advertised model families plus Ternary Bonsai 2; optional persistent prefix caching; idle release and more explicit restart behavior; wider quantization support; no separate prepared-weight copy on disk; and major 1.7.4 cache/write-budget changes. Corrected two important old claims: matching Authorization and x-api-key headers are now both allowed, and **tool calls are not post-validated against their schemas**. Structured response validation must not be confused with permission enforcement. [1–6]

## What It Is

Splash specializes kernels and DFlash2 speculative drafts around supported model shapes rather than being a general model zoo. Its current README lists Qwen3.8-27B, Qwen3.6-35B-A3B, Ornith-1.5-122B, Qwen3.8-Flash-Next, Flint and Inkling-2-Mini, plus Ternary Bonsai 2. GGUF and multiple MLX/checkpoint quantization formats are supported; this is not arbitrary Hugging Face model compatibility. [1]

The CLI starts a Python HTTP service and a separate native engine; the Swift desktop app adds model management, chat and agent launch UX. It is an inference provider, not itself a sandbox for the shell, filesystem or network tools a coding agent chooses to execute. The client launcher's own module comment explicitly leaves tool inventories, prompts and permissions to the client. [7,8]

## Stack

| Layer | Tech |
|-------|------|
| Runtime | C++/Objective-C++ scheduler, memory governor, KV/state tiers, native FD transport |
| Compute | Specialized Metal kernels; optional Neural Engine contribution |
| Service | Python HTTP frontend/backend; OpenAI Chat, Responses and Completions; Anthropic Messages |
| Output | llguidance token constraints; jsonschema response validation; model-aware tool parsing |
| Acquisition | Hugging Face Hub, safetensors/tokenizers/transformers, GGUF handling |
| Desktop | Swift package; Sparkle 2.10.1 and SwiftTerm 1.20.0 pinned exactly |
| Storage | Model files/metadata, temporary or persistent SSD prefix cache, desktop JSON chats and attachments |

Sources: [1,3,5,7–10,23,24].

## Key Features

### Protocol compatibility without a separate proxy

OpenAI and Anthropic wire formats, streaming, vision/PDF input and tool parsing make Splash convenient for existing agents. Compatibility is endpoint-specific, not a promise that all vendor semantics are identical. The API document is the contract to check against the particular client. [1,5]

### Constraints are not an authorization system

Strict tools can constrain grammar, and structured response formats have schema-validation machinery. But the API explicitly states that tool calls are not validated against their schemas: the client reports what its tool accepted. The 1.7.4 release also filters undeclared tool names and incomplete calls, and rejects unenforceable strict response schemas before generation. These are useful correctness checks, not permission checks or a defense against prompt-injected tool use. Keep client-side validation, approval and sandboxing. [2,5,6,8]

### Prefix-aware serving and persistent cache

Continuous batching and cache-aware memory admission target long coding conversations. SSD caching is on automatically; persistence across restart is separately opt-in. Namespace identities include model/precision/layout information; directory locking prevents two engines sharing a namespace simultaneously. The implementation uses owner-only creation modes, no-follow opens and explicit synchronization operations. These are meaningful safeguards, not encryption or guaranteed recovery of all active work. [3,11]

1.7.4 copies persistent restore points based on progress rather than waiting for an idle tip. Full quotas or exhausted write budgets can prevent new durable copies, and old points may be evicted. The release's headline near-99% post-crash context reuse is a vendor measurement on specified runs, not a general durability SLA. [2,3]

### Desktop and operational visibility

The native app persists chat JSON and attachment files with atomic writes, offers a local server UI and integrates agent launchers. Sparkle checks the release appcast using the packaged update configuration; update availability is an external contact, not proof of inference-data upload. The backend exposes status, cache and admission information useful for diagnosing memory pressure. [3,9,12]

## Architecture

HTTP requests enter the Python server and frontend, which normalize dialects, templates, tokenization and output handling. The backend talks over native file descriptors to the C++/Objective-C++ engine. Shared scheduler/cache/memory machinery feeds model-specific operations and Metal kernels. The desktop app wraps the packaged server rather than implementing another inference backend. [7,10,13]

Supervision separates service availability from native-engine lifetime. It implements immediate initial restart, backoff after repeated early failures, and failure classification/quarantine; the service can report recovery while refusing generation. Graceful shutdown has a bounded drain (5 seconds by default, at most 15). Restart is not transparent exactly-once replay: interrupted clients still need error handling and bounded retries. Idle release defaults to ten minutes, trading resident memory for later reload latency. [2,3,13]

## Security, Authority and Privacy

- **Exposure:** Loopback with no authentication is the default. Set an API key before LAN exposure; add TLS and network policy at a trusted proxy if required. One shared key is not per-user identity, quotas or tenant isolation. [3,4]
- **HTTP boundaries:** Source checks Host and Origin, rejects duplicate credential headers and compares provided credentials with hmac.compare_digest. Both credential forms may be supplied if every value matches. Wildcard allowed origins broaden browser access; the security policy warns to pair that setting with authentication. [4,6]
- **Local does not mean ephemeral:** Native prefix/state caches, app transcripts and attachments can be sensitive. The desktop store writes ordinary JSON/files; reviewed paths do not provide application-level encryption for those chats. Persistent cache permissions limit OS-user access but are not encrypted storage. Protect the account, disk and backups; do not treat a cache as a transcript backup. [3,9,11]
- **Network and supply chain:** First-run model/draft retrieval and desktop updates cross the network. Pin model and draft revisions for reproducibility; fully local model/draft paths are documented. Installer dependencies and Swift packages are pinned, but Python requirements are not a complete hash-locked supply-chain attestation. Model licenses and trust must be checked separately. [1,2,8,12,14]
- **Agent authority:** A generated tool call gains whatever authority the external client grants it. Running a model locally does not remove prompt injection or make shell execution safe. Client launcher configuration is not a security sandbox. [8]
- **Diagnostics:** Crash traces are opt-in and may contain conversation data. Do not publish them unredacted. No comprehensive telemetry or dependency-vulnerability audit was performed. [4]

## Persistence, Recovery and Cost

Weights are converted to runtime layouts as loaded, without a second prepared-weight copy on disk; downloaded originals, drafts and caches still require substantial capacity. The default SSD cache can grow to 32 GiB, constrained by free-space policy. Daily write budgets are available; 1.7.4 notes that active KV spill can still write beyond the cache budget. Memory caps, context, lanes, SSD capacity and draft acceptance all affect usable throughput. [1–3]

Persistent caches are locked, namespaced and age-pruned (unused namespaces after 14 days at startup). Quota pressure may remove old namespaces or restore points, and incompatible precision/layout changes start cold. App chat persistence is separate from inference prefix persistence. Neither should be assumed to provide transactional recovery of a partially generated answer. [3,9,11]

No hosted inference subscription is required by the reviewed local serving design. Real costs are compatible Apple hardware, unified memory, storage/SSD writes, electricity, downloads and maintenance. Third-party clients or model distribution can have their own terms and costs. No prices or spend were validated.

## Claims, Evidence and Maturity

The README's 2.5–5.3× decode speedups against llama.cpp refer to specific models, quantization, hardware and selected prompts; cached TTFT ratios are especially workload-dependent. Next-token agreement is not proof of equal task accuracy or identical outputs. Precision options and adaptive verification can alter numerical behavior and reproducibility. Treat release benchmark tables as vendor evidence and run representative cold/warm, single/concurrent, tool-use and long-context workloads before choosing a backend. [1–3,15]

Anonymous GitHub metadata on 2026-11-29 reported 3,047 stars, 291 forks, 217 open items (GitHub's count can include pull requests), creation 2026-09-18 and last push 2026-11-28. These describe activity, not safety. Latest release 1.7.4 resolves to the reviewed SHA. [16,17]

The tree contains 108 Python test_*.py files, plus native and Swift test coverage. CI declares production/native builds, desktop tests, sanitizers and Python 3.12/3.13/3.14 checks. Actions are pinned by SHA and workflow permissions are contents:read. The real-model hardware matrix is explicitly opt-in, so an ordinary green push run does not establish that matrix ran. Public run 46147663288 reports success for the exact reviewed SHA; individual hardware/quality claims were not reproduced. [18,19]

## Comparison

| Aspect | Splash | llama.cpp / llama-server | Ollama | MLX-LM |
|--------|--------|--------------------------|--------|--------|
| Main fit | Specialized Apple-silicon agent serving | Broad hardware/model portability | Packaged local-model lifecycle | Apple-native inference experimentation |
| Differentiator | Model-specific drafts/kernels, dual API dialects, deep cache controls | General-purpose runtime and broad backend choices | Convenient model management and local API | MLX ecosystem and Python-oriented workflows |
| Tradeoff | M3+ / macOS 26.4+, explicit supported families | More backend/configuration choices to evaluate | Serving semantics and model support must be checked | API and scheduler fit must be checked separately |

These are design-level alternatives, not a newly measured ranking or exhaustive feature matrix. Start with llama.cpp if portability/model breadth matters, Ollama if workflow simplicity dominates, and MLX-LM if you want to customize within MLX. Choose Splash when its supported models and agent protocols match the workload and its cache benefits survive your own benchmark. [20–22]

## Self-Hosting Notes

- Requires Apple M3 or newer and macOS 26.4 or later; choose RAM for the actual model/quantization/context, not a universal minimum. Some smaller variants target 24 GB Macs. [1]
- Use the desktop release or documented Homebrew route; source builds need additional toolchains. This review installed neither. [1]
- Start loopback-only, cap memory/context and consider a write budget. Add authentication, TLS and explicit origins before wider access. [3,4]
- Pin target and draft commits. Validate output/task quality as well as tokens/second, especially across precision changes and upgrades. [2,15]
- Decide deliberately whether persistent inference caches and durable chat attachments are appropriate for the data. Test crash/restart and backup/deletion behavior on non-sensitive fixtures first. [3,9]

## Verification and Limitations

Anonymous repository metadata, release metadata, tag-to-commit mapping and public CI status were checked. Source inspection substantiated the implementation findings above; it is not a full audit. No tests from this repository were executed during this refresh, no Apple hardware was exercised, and release binaries/signatures were not independently verified. The previous review's reported 172-pass test subset is intentionally not carried forward as current validation.

## Evidence

All source links below are pinned to the reviewed commit; mutable metadata/alternative links were checked or cited as identified above.

1. [README.md](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/README.md)
2. [docs/release-notes/1.7.4.md](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/docs/release-notes/1.7.4.md)
3. [docs/server.md](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/docs/server.md)
4. [SECURITY.md](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/SECURITY.md)
5. [docs/api.md](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/docs/api.md)
6. [server/http_security.py](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/server/http_security.py)
7. [docs/internals.md](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/docs/internals.md)
8. [install/clients.py](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/install/clients.py)
9. [app/Sources/Splash/Chats.swift](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/app/Sources/Splash/Chats.swift)
10. [runtime/engine/FdTransport.cpp](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/runtime/engine/FdTransport.cpp)
11. [runtime/engine/CacheDirectory.cpp](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/runtime/engine/CacheDirectory.cpp)
12. [app/Sources/Splash/Updates.swift](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/app/Sources/Splash/Updates.swift)
13. [server/supervision.py](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/server/supervision.py)
14. [install/requirements.txt](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/install/requirements.txt)
15. [docs/performance.md](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/docs/performance.md)
16. [https://api.github.com/repos/incoai/splash](https://api.github.com/repos/incoai/splash)
17. [https://github.com/incoai/splash/releases/tag/1.7.4](https://github.com/incoai/splash/releases/tag/1.7.4)
18. [.github/workflows/ci.yml](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/.github/workflows/ci.yml)
19. [https://github.com/incoai/splash/actions/runs/46147663288](https://github.com/incoai/splash/actions/runs/46147663288)
20. [https://github.com/ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp)
21. [https://github.com/ollama/ollama](https://github.com/ollama/ollama)
22. [https://github.com/ml-explore/mlx-lm](https://github.com/ml-explore/mlx-lm)
23. [app/Package.swift](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/app/Package.swift)
24. [server/schema_validation.py](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/server/schema_validation.py)
25. [THIRD_PARTY_NOTICES](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/THIRD_PARTY_NOTICES)
26. [LICENSE](https://github.com/incoai/splash/blob/63603d4664ba5d77f448324db714bd9642095a08/LICENSE)

**Attribution:** incoai/splash contributors, Apache-2.0; see LICENSE and THIRD_PARTY_NOTICES for llama.cpp/SemIf MIT, oMLX Apache-2.0, browser dependencies and other bundled notices. Model weights retain their own licenses. [25,26]
