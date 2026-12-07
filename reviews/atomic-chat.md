# Atomic Chat (AtomicBot-ai/Atomic-Chat)

**Repo:** https://github.com/AtomicBot-ai/Atomic-Chat
**License:** Apache-2.0 declaration, attributed to Atomic Chat and Menlo Research. Preserve required notices. Engines, tools and model weights have separate terms.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** `2c4f6d2dedec3350e7986501239a02796ba1697d` (main); README/license/manifests, desktop shell, telemetry, account, tools, storage, extensions and release workflows. Dependency follow-through: public `AtomicBot-ai/atomic-chat-core` tag `v0.24.16`, peeled commit `5bcb5093293e4855f6adbb44f1a8aae84eede1b6`; selected runtime, downloads, credentials and API modules.
**Verification:** Static review only. No source execution, installations, builds, tests, model downloads, inference, accounts or live endpoint probes.
**Stack:** Tauri 2/Rust, React/TypeScript/Vite, separately packaged TypeScript inference core, native/containerized engines.
**What it is:** A Jan-derived local AI desktop/mobile application expanding into a multi-engine inference service, multimodal workbench and coding-agent host.

## Verdict

⚠️ **Interesting — capable local-first workbench, not a zero-egress or hardened public service by default.** The desktop/core split, credential separation, download verification and explicit recovery state are substantial engineering. Default-on analytics, automatic MCP approval, optional public API authentication and broad installer/tool authority need deliberate configuration. Evaluate on a non-sensitive workstation before trusting production workloads or private repositories to it.

## Update Notes

This refresh replaces the 2026-09-27 review of abbreviated revision `e417ac1` (then release v2.0.44). Material changes include a pinned separate inference core, many more hardware runtimes, account-linked remote access, integrated agent tooling and bounded resumable responses. Latest public release observed: [v2.6.6](https://github.com/AtomicBot-ai/Atomic-Chat/releases/tag/v2.6.6), published 2026-12-07. Old test results do **not** validate this revision. The earlier plain-string API-key comparison finding is superseded: the reviewed core uses timing-safe comparison. The current README privacy language is narrower than the old review’s quoted website slogan; that slogan was not reverified and is not current evidence.

## What It Is

Atomic Chat combines downloadable local models, optional cloud providers, chat/projects, images/video/audio, MCP and agent integrations. Its desktop app is now a client of a separately running inference core, not merely a webview around one llama.cpp executable. The README lists upstream/TurboQuant llama.cpp, PrismML, MLX, Apple Foundation Models, Foundry Local, LiteRT-LM, GenieX, FastFlowLM, TensorRT-LLM, vLLM and SGLang. These are project-supported paths, not a cross-platform certification from this review. Containerized runtimes and Windows WSL paths add operational surface. The natural audience is an individual developer willing to manage hardware compatibility, model files and permissions. [A1](#evidence-immutable-source-links)[A2](#evidence-immutable-source-links)

## Stack

| Layer | Implementation and boundary |
|---|---|
| UI | React/TypeScript, Vite, Zustand state, Tauri IPC |
| Shell | Rust/Tauri; account, filesystem, MCP, agent processes, core supervision |
| Inference | Pinned atomic-chat-core / atomic-chat-app-core binary pair, version 0.24.16 |
| Engines | Native local engines plus managed GPU-server/container paths |
| Storage | Desktop JSON/JSONL conversations; separate core settings/credentials and account session files |
| Telemetry | PostHog and Sentry; gated by app preference that defaults on |

Sources: [A2](#evidence-immutable-source-links)[A3](#evidence-immutable-source-links)[A4](#evidence-immutable-source-links)[A5](#evidence-immutable-source-links)[A9](#evidence-immutable-source-links)[C1](#evidence-immutable-source-links).

## Key Features

### One API, distinct local and cloud paths

Clients use the OpenAI-compatible API, documented at loopback port 1337. The Rust shell connects to a separate loopback control API, attaching its bearer credential outside the webview. The core owns loaded models and the public inference listener; closing the UI detaches rather than universally killing the service. Cloud registrations are mirrored into the core, which keeps provider credentials separately and forwards requests remotely. A **local API entry point does not guarantee a local model**. [A1](#evidence-immutable-source-links)[A3](#evidence-immutable-source-links)[A6](#evidence-immutable-source-links)[C2](#evidence-immutable-source-links)

### Model acquisition and licensing

The app pins the core version and checks binaries against release SHA256SUMS, then checks their reported version during normal builds. This detects corruption/mismatch, not independent provenance when checksums and binaries share one release authority. No binaries were downloaded or executed here. The embedded Pi agent has per-platform hashes in the manifest. [A2](#evidence-immutable-source-links)[A7](#evidence-immutable-source-links)

The core resolves Hugging Face metadata into revision-specific URLs, checks requested commit identity and retains LFS SHA-256 where supplied. Its downloader validates resumed ranges, keeps URL-matched partials, bounds retry ladders, checks disk space with 512 MiB headroom where available and verifies supplied size/hash. Hash fields are optional in the generic interface: not every arbitrary import is cryptographically pinned. [C3](#evidence-immutable-source-links)[C4](#evidence-immutable-source-links)

App licensing does not confer rights to model weights or third-party runtime distributions. Check each exact model card, variant and upstream license before commercial use or redistribution. The pinned core manifest declares MIT, but no LICENSE file was present in that checkout; obtain its actual notice/terms before redistributing that component. No third-party code is extracted by this review. [A8](#evidence-immutable-source-links)[C1](#evidence-immutable-source-links)

### Recovery with explicit boundaries

The supervisor uses attachment generations to invalidate stale state and restart delays of 1, 5 and 15 seconds within a five-minute window. Streaming runs retain up to 4 MiB each, 16 runs total (64 MiB event payload), ten minutes after completion, and at most one hour without a follower before cancellation. Buffers are memory-only; expired cursors can return 410. Useful reconnect support is not durable job recovery after process death. [A4](#evidence-immutable-source-links)[C5](#evidence-immutable-source-links)

Desktop message writes are serialized per thread, but rewrites use File::create followed by writes, and metadata uses direct writes. Locks prevent concurrent writers, not power-loss truncation. Back up conversations instead of accepting the module comment’s “never corrupted” claim as crash-consistency proof. Malformed account data becomes signed-out; malformed core credential JSON is refused rather than silently overwritten. [A9](#evidence-immutable-source-links)[A10](#evidence-immutable-source-links)[C6](#evidence-immutable-source-links)

## Architecture

```text
React UI -> Tauri IPC -> Rust desktop shell
                         |-- account / MCP / files / agent processes
                         |-- supervisor -> loopback bearer control API
                                            |
                               separate inference core
                               |-- model/engine acquisition and lifecycle
                               |-- public API -> local runtime
                               |              -> selected cloud provider
                               |-- tunnel / remote-access integration
```

Token-out-of-JavaScript is a useful boundary, not a sandbox for the whole application: IPC intentionally exposes powerful filesystem/process operations. Desktop architecture must not be assumed identical on mobile. Provider-specific capability checks reject unsupported tool/structured-output requests instead of silently pretending every engine is equivalent. [A3](#evidence-immutable-source-links)[C7](#evidence-immutable-source-links)

## Security and Privacy

- **Analytics is opt-out in app state:** productAnalytic defaults true and its prompt false. PostHog initializes when enabled; consent also propagates into Sentry. Autocapture/session recording are disabled and properties sanitized, but hardware/backend/usage metadata is still data. Actual release configuration and wire payloads were not observed. [A5](#evidence-immutable-source-links)
- **External paths:** cloud models send prompt/context to their configured provider. Downloads, updates, telemetry, accounts, remote devices, web tools and remote MCP introduce other external paths. The README’s “conversations and keys stay on your machine” cannot be a universal guarantee for every enabled feature. Local storage and local inference are different properties. [A1](#evidence-immutable-source-links)[A6](#evidence-immutable-source-links)[A11](#evidence-immutable-source-links)[C2](#evidence-immutable-source-links)
- **Optional public API authentication:** defaults have an empty key. Host validation and trusted-origin CORS are present; wildcard trust widens access, and documentation paths bypass Host/key checks. Configured keys use timing-safe comparison. Host/CORS defenses are not authentication against arbitrary clients. [C8](#evidence-immutable-source-links)[C9](#evidence-immutable-source-links)
- **Quick tunnels still permit no key:** the manager explicitly leaves this choice to the user. Set a strong key before LAN/tunnel exposure. Reachable inference can consume resources and potentially spend configured cloud-provider credit; a bearer key is not proof of tenant isolation or quotas. [C10](#evidence-immutable-source-links)[C2](#evidence-immutable-source-links)
- **Account remote access is separate:** the app contains device-key/HPKE and sealed endpoint protocol code. That is evidence of client-side design, not verification of the hosted backend, endpoint transport or independently audited end-to-end security. No account/backend was tested. [A11](#evidence-immutable-source-links)
- **Credentials are files, not a verified OS vault:** core keys use owner-only Unix modes, inherited per-user Windows ACL and temporary-file/rename writes. Account tokens persist in mode-0600 JSON. These protect against other users under expected permissions, not same-user malware or plaintext backups. [A10](#evidence-immutable-source-links)[C6](#evidence-immutable-source-links)
- **MCP approval is permissive by default:** untouched threads inherit allowAllMCPPermissions=true; explicit manual mode overrides it. Built-in shell/script auto-approval instead needs explicit skip/full-access mode. Configure manual approval before connecting sensitive tools; prompt injection remains consequential when tools can act. [A12](#evidence-immutable-source-links)
- **Integration installation executes vendor code:** launcher paths include unpinned remote shell/PowerShell install pipelines. The hashed Pi bundle does not make all third-party installers pinned or sandboxed. Treat each installation as code execution under your account. [A13](#evidence-immutable-source-links)

## Resource Limits and Performance Evidence

Weights, KV cache, context, draft models, media jobs and simultaneous engines compete for RAM/VRAM and disk. Download headroom and request/run limits help but are not a global hardware budget. Shared JSON helpers default to an 8 MiB body limit with route overrides. No comprehensive per-user rate limit, cloud-spend quota or public-service admission policy was established by this bounded inspection. [C4](#evidence-immutable-source-links)[C5](#evidence-immutable-source-links)[C11](#evidence-immutable-source-links)

The README claims 30–70% MTP throughput gains (up to 3×), up to 6× DFlash and about 4.3× smaller TurboQuant KV cache. These are **project claims**, not reproduced measurements. Smaller KV cache does not mean 4.3× lower total application RAM. Benchmark the exact model, quantization, context, hardware, concurrency and output quality before choosing an engine. This review validates no speed/quality multiplier. [A1](#evidence-immutable-source-links)

## Tests, CI and Maturity

Anonymous GitHub metadata on 2026-12-07 reported 2,341 stars, 285 forks and 116 open issues (the API count can include pull requests), with last push at 18:11:13 UTC. These measure attention, not reliability. Release v2.6.6 and README downloads agree; the Rust manifest still carries 2.4.7 and packaging automation stamps its version. [A14](#evidence-immutable-source-links)[A15](#evidence-immutable-source-links)

Static enumeration found 802 frontend *.test.* files and 720 core source *.test.ts files: file counts, **not passing test totals**. Tests cover auth gates, download faults/races, credentials, IPC and lifecycle behavior, often with fakes/stubs. Four app workflows exist (release, warm cache, store and Linux repository). Release gates select platform-specific Rust suites and a small Windows Vitest set; this is not evidence that every suite passed at this SHA. [A15](#evidence-immutable-source-links)[C8](#evidence-immutable-source-links)[C4](#evidence-immutable-source-links)[C6](#evidence-immutable-source-links)

**Limitations:** no source execution, installation, test run, build, inference, mobile validation, exploit attempt, endpoint probe, release signature audit or packet capture. Source inspection cannot certify distributed binaries match source. The hosted account backend and full third-party engines are outside scope. Public metadata and source were acquired anonymously; no private repository evidence is used.

## Comparison

| Option | Prefer it when | Tradeoff |
|---|---|---|
| Atomic Chat | One UI for varied hardware, multimodal work and agents | Broad trust/operational surface |
| [Jan](https://github.com/janhq/jan) | Evaluating the upstream desktop lineage | Compare current defaults/features directly; not audited here |
| [Ollama](https://github.com/ollama/ollama) | Mainly model lifecycle and a developer API | Less integrated desktop/tool workbench |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Direct engine/server control, smaller app layer | More manual model/runtime/UX work |
| [LM Studio](https://lmstudio.ai/) | Packaged desktop model workflow | Assess proprietary application terms/privacy separately |

These are fit comparisons, not synchronized benchmarks or security endorsements.

## Self-Hosting Notes

Choose one supported engine and a small licensed model. Disable analytics if required; keep the API on loopback and set a key before exposure. Use manual MCP approval and avoid full-access agent mode on sensitive workspaces. Inventory external services separately rather than equating a local entry point with offline operation. Prefer pinned/manual agent installation, back up conversations and protect credential backups. Explicitly stop/unload the core when resources must be released. A shared production endpoint needs additional network, resource and spend controls.

## Evidence (immutable source links)

- A1: [README.md](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/README.md)
- A2: [package.json](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/package.json), [src-tauri/Cargo.toml](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/Cargo.toml)
- A3: [src-tauri/src/core/atomic_core/mod.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/atomic_core/mod.rs), [src-tauri/src/core/atomic_core/client.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/atomic_core/client.rs)
- A4: [src-tauri/src/core/atomic_core/supervisor.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/atomic_core/supervisor.rs)
- A5: [web-app/src/hooks/useAnalytic.ts](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/web-app/src/hooks/useAnalytic.ts), [web-app/src/providers/AnalyticProvider.tsx](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/web-app/src/providers/AnalyticProvider.tsx)
- A6: [src-tauri/src/core/atomic_core/cloud.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/atomic_core/cloud.rs)
- A7: [scripts/download-core.mjs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/scripts/download-core.mjs)
- A8: [LICENSE](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/LICENSE)
- A9: [src-tauri/src/core/threads/helpers.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/threads/helpers.rs), [src-tauri/src/core/threads/file_store.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/threads/file_store.rs)
- A10: [src-tauri/src/core/account/store.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/account/store.rs)
- A11: [src-tauri/src/core/account/remote/mod.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/account/remote/mod.rs), [src-tauri/src/core/account/remote/protocol.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/account/remote/protocol.rs)
- A12: [web-app/src/lib/mcp-approval.ts](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/web-app/src/lib/mcp-approval.ts), [web-app/src/hooks/useToolApproval.ts](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/web-app/src/hooks/useToolApproval.ts)
- A13: [src-tauri/src/core/system/commands.rs](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/src-tauri/src/core/system/commands.rs)
- A15: [.github/workflows/release.yml](https://github.com/AtomicBot-ai/Atomic-Chat/blob/2c4f6d2dedec3350e7986501239a02796ba1697d/.github/workflows/release.yml)
- C1: [package.json](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/package.json)
- C2: [src/cloud/registry.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/cloud/registry.ts)
- C3: [src/models/hf.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/models/hf.ts)
- C4: [src/downloads/downloader.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/downloads/downloader.ts)
- C5: [src/server/public/run-registry.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/server/public/run-registry.ts)
- C6: [src/credentials/api-keys.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/credentials/api-keys.ts)
- C7: [src/server/public/policy.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/server/public/policy.ts)
- C8: [src/server/public/gates.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/server/public/gates.ts)
- C9: [src/contracts/settings.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/contracts/settings.ts)
- C10: [src/remote-access/manager.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/remote-access/manager.ts)
- C11: [src/server/http.ts](https://github.com/AtomicBot-ai/atomic-chat-core/blob/5bcb5093293e4855f6adbb44f1a8aae84eede1b6/src/server/http.ts)
- A14: [Anonymous repository metadata](https://api.github.com/repos/AtomicBot-ai/Atomic-Chat) and [latest release](https://api.github.com/repos/AtomicBot-ai/Atomic-Chat/releases/latest), observed 2026-12-07; mutable endpoints.

---

**Attribution:** AtomicBot-ai/Atomic-Chat, Apache-2.0 declaration, derived from Jan / Menlo Research; separately reviewed AtomicBot-ai/atomic-chat-core declares MIT in its manifest.
