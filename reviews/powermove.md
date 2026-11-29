# Powermove (iterative-computer/powermove)

**Repo:** https://github.com/iterative-computer/powermove
**License:** AGPL-3.0-or-later; vendored components retain separate terms. Copyleft is not permissive embedding permission.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d, main; sampled native app/kernel/agents/MCP/extension runtime, engine manifests, cloud auth/billing, telemetry, tests, workflows and documentation.
**Verification:** Static review only. No installs, builds, source/test execution, account creation, model/media downloads, paid calls, hardware tests or live application probes.
**Stack:** Rust, GPUI, Metal/wgpu, V8, TypeScript/TSX; Hono/Cloudflare Workers, PostgreSQL/Drizzle, Better Auth, Stripe; SvelteKit sites.
**What it is:** An Apple-silicon macOS motion/video editor whose panels and effects can be extended by in-app coding agents—not a generic desktop automation product or a video-generation model.

---

## Verdict

⚠️ **Interesting — a serious extensible editor, best approached as a bounded pilot.** The shared transaction kernel, recoverable project journal and separate Store-extension process are substantive engineering, not just an AI chat overlay. But agent Computer access deliberately expands beyond editor undo, cloud inference is not local processing, and the reviewed head's secret-scan job failed. Validate recovery, media fidelity, extension permissions and your own performance workload before trusting irreplaceable projects.

## What It Is

Powermove targets motion designers and video editors on macOS 14+ with Apple silicon. Timeline editing, keyframes, GPU effects, captions, 3D scenes and out-of-process export coexist with an agent that can build panels and shaders. The native version replaces the older Electron architecture; describing the current product as Electron would be wrong. The README lists review links and cloud projects as “soon,” not shipped collaboration features. [S1]

The free editor can use separately subscribed Claude Code or Codex accounts. Aerolite is the integrated hosted offering: the README advertises US $9.99/month and 1,000 non-rollover credits. The inference documentation additionally describes an Aero tier, so documentation/API capacity should not be mistaken for a verified checkout offer. No current commercial entitlement was tested. [S1, S9]

## Stack

| Layer | Tech |
|---|---|
| Desktop shell | Rust, vendored GPUI, native macOS windows |
| Project state | Single-writer Rust kernel, typed transactions, shared undo, JSON journals/checkpoints |
| Rendering/media | Metal/wgpu engine, FFmpeg pinned LGPL build, VideoToolbox; separate export process |
| Extensions | TSX API v4, V8 152.2.0; isolated Store helper with macOS Seatbelt |
| Agents | Aerolite core plus Claude Code/Codex adapters; shared MCP tools |
| Hosted services | Hono Workers, PostgreSQL/Drizzle, Better Auth, Stripe; object/Store services |
| Build | Two Rust workspaces, Cargo locks, Bun 1.3.14/lockfile, native library and V8 archive prerequisites |

Sources: [S1–S4, S8].

## Key Features

### Editing and customization share a real mutation layer

The kernel serializes document changes from UI, extensions and agents. Transactions carry revisions and optional transaction IDs; a bounded 4,096-ack cache supports deduplication/lost-ack lookup. This is useful concurrency design, not a promise of unlimited durable exactly-once execution. Generation fencing and failed-realm handling are documented alongside the implementation. [S2]

### Extension isolation is differentiated, not universal

Store extensions have declared permissions including network, clipboard, assets, project write and full access. The permission model explicitly distinguishes a trusted realm from isolated capability grants. The helper applies Seatbelt after trusted V8 initialization and before extension input; its profile is deny-default with narrow system-library reads and dynamic code generation. A V8 isolate alone is not equivalent to an OS sandbox, and a full-access/local extension must not inherit the Store's safety reputation. [S4]

### Agent-built changes have useful preflight checks

The README describes file validation, credential scanning, TypeScript/shader compilation and throwaway-runtime smoke tests before hot reload. A dedicated MCP extension credential scanner is present. These checks help catch malformed or credential-bearing extensions; they do not prove generated behavior is benign, correct, or free of prompt injection. Shader/codec/native-runtime attack surfaces remain. [S1, S5]

## Architecture

The native app's shell hosts built-in panels and extension runtimes. Their typed writes flow through the kernel actor, which publishes project state and coordinates history, journals and the library. The engine owns evaluation, render/media/audio/3D and export; agent adapters connect to the same editing tools rather than editing a second hidden model. The cloud workspace is a separate service for accounts, Store, billing and Aerolite inference. [S1–S3, S8]

This is a large multi-runtime system despite the “tiny kernel” framing. Vendored UI/layout code, native codecs, V8 and bundled coding agents make reproducible packaging and upgrades materially harder than a single Rust binary. Pinned versions and locks are positives, not a dependency vulnerability audit. [S1, S3]

## Authority, Security, Privacy and Cost

- **Computer access is a consequential escalation.** Run-scoped authority rejects Computer access without fresh consent. Codex's fallback explicitly adds its approvals-and-sandbox bypass flag only when that authority is granted; the App Server also has a full-access branch. Project-mode policies and automatic reviewers are separate from a human approving every effect. Prefer Editor access and supervised escalation for unfamiliar input. [S6]
- **Undo is not an external-effects rollback.** Project history and extension rollback cannot unsend provider requests, refund inference charges or necessarily undo a shell/network action performed by a broad-access coding agent. Treat the README's “every change is reversible” as an editor-workflow claim, not a whole-machine safety guarantee. [S1, S6]
- **Local MCP has a real authentication boundary.** Transport generates a token, uses a private descriptor directory, verifies the connect token and binds TCP to localhost (or uses a Unix socket). It is not an unauthenticated public HTTP endpoint. Same-user processes and credential theft still belong in the threat model. [S7]
- **Cloud auth is substantive but unaudited.** The server resolves bearer sessions without allowing a cookie to replace an invalid bearer; auth includes hashed OTPs, short-lived handoff tokens and OAuth PKCE. Production misconfiguration gates and bounded, verified/idempotent Stripe webhook handling are present. No deployed CORS, origin, rate-limit or tenant-isolation behavior was probed; source presence is not a security certification. [S8]
- **Native does not mean offline AI.** Aerolite sends inference through Powermove's backend; Claude Code/Codex use their own sign-ins. Context and rendered frames supplied to agents can leave the machine. Telemetry opt-out does not disable provider traffic. Credits depend on tokens/model and do not roll over; separate provider subscriptions and cloud hosting/compute are additional cost boundaries. [S1, S9]
- **“Anonymous” telemetry is still linkable.** Documentation describes a random install ID linked to an account's anonymous ID, platform metadata, usage/performance/crash summaries and US PostHog transport. It excludes prompts/project names from telemetry, and documents an offline outbox capped at 200 files/8 MB plus deletion when disabled. These are scoped diagnostics claims, not a claim that all application data is never transmitted. Retention and deployed server behavior were not independently verified. [S10]

## Persistence and Recovery

The journal records checksummed operations against a base-document hash, with checkpoints and recovery that stops at a torn tail. A mismatched base becomes a recovery copy instead of silently merging into another document. Save points are made durable before replacing the saved file. These are particularly valuable patterns for agent-mediated editing. [S2]

Crucially, normal edit acknowledgement is not identical to completed physical-disk synchronization: flush happens in a background durability loop. The kernel's actual error path can leave an edit applied but attach a `NotDurable` notice if append/sync fails. Therefore “no acknowledged loss” needs healthy journal/storage assumptions; power-loss latency claims require hardware testing. Undo history is bounded, and external history closures associated with dead runtimes can become barriers. No crash, disk-full, migration or power-loss scenario was executed in this review. Keep independent backups of projects and source media; journals are recovery machinery, not an off-device backup. [S2]

## Evidence, Maturity and CI

Anonymous GitHub metadata on 2026-11-29 reported 519 stars, 31 forks, 7 open issues/PRs combined, and last push 2026-11-29T01:30:35Z. These are mutable discovery signals, not quality measurements. Latest non-prerelease metadata was **v2.0.5**, published 2026-11-29T01:09:46Z; its public Git tag resolved to **9763684ebee1cdf6e857093336e39ea2d62d9942**, distinct from the reviewed main SHA. No release assets were downloaded or signatures/notarization independently verified. [M1, M2]

Tests exist for transactions, recovery/save behavior, undo races, agent protocol fixtures and cloud authentication. CI includes path-filtered native/Wasm identity checks, a manual native release pipeline with packaging checks/signing/notarization/feed steps, and a manual v1-to-v2 update rehearsal. This is stronger than having no validation, but not evidence that every native path is continuously gated. [S11]

**Observed failure:** the secret-scan run for the exact reviewed head completed with failure; job details show scanner installation succeeded and “Scan complete Git history” failed. No logs or alleged secret material were reproduced. This establishes a failed scan gate, not that any particular credential is real or exploitable, and not that the native editor's tests failed. [M3]

The README's After Effects comparisons—660 MB versus 4.10 GB, 65 versus 18 fps, and 2.8 versus 10.2 seconds export—are upstream claims, not reproduced findings. The inspected paired performance harness targets an older Powermove Electron reference and explicitly records missing evidence/conditions; it does not itself validate the After Effects headline. Benchmark workload, hardware, visual equivalence and independent repeats matter more than these ratios. [S1, S12]

## Comparison

| Aspect | Powermove | Kdenlive | Blender | DaVinci Resolve |
|---|---|---|---|---|
| Main fit | Native Mac motion/video plus in-app agent authoring | Conventional open-source nonlinear editing | 3D, compositing and scripted pipelines | Established editing/color/audio pipeline |
| Extensibility tradeoff | Live TSX/shaders, common agent/UI writes | Editing-focused workflow rather than this agent model | Powerful Python/add-on surface with its own trust risks | Proprietary ecosystem and product-specific automation |
| Operating fit | Apple silicon/macOS 14+ | Cross-platform choice | Cross-platform choice | Check supported hardware/edition |
| Recommendation | Pilot on duplicate projects for customization value | Prefer for a conventional open-source timeline need | Prefer for deep 3D/compositing needs | Prefer when workflow compatibility/maturity outweigh openness |

This is a workflow comparison, not a measured bake-off. Consult [Kdenlive](https://kdenlive.org/), [Blender](https://www.blender.org/) and [Resolve](https://www.blackmagicdesign.com/products/davinciresolve) for current capabilities and terms. No alternative was installed or tested.

## Self-Hosting Notes

The desktop is local software, not a web service you deploy in Docker. A source build requires Apple-silicon macOS, Xcode tools, pinned Rust/Bun, media-library builds, V8 archive/bindings and app helper packaging; it is not a Linux desktop candidate merely because some test confinement code exists for Linux. Development builds require a separate profile. [S1, S4]

The optional cloud stack is a distinct operational undertaking: Workers, database/object storage, auth/email configuration, billing and provider inference credentials. Local stand-ins exist for development; running them is not proof of production billing or account security. Do not assume a self-hosted cloud automatically preserves the hosted service's plans or provider terms. [S8, S9]

## Licensing and Reuse

The root license contains AGPLv3, while README/manifests grant AGPL-3.0-or-later. Distribution of modified covered code and remote network use of modified server code bring corresponding-source obligations. Vendored GPUI, codecs, V8 and other dependencies retain their own notices/terms; the claimed LGPL-only FFmpeg build does not make the whole application LGPL. No component code was extracted. This review is analysis, not legal advice or a complete license-compliance audit. [S1, S3, S13]

## Verification Limits

Anonymous source/release/CI metadata retrieval, exact Git revisions, static file inspection and review-artifact checks only. No native launch, benchmark reproduction, test execution, malware/secret audit, provider billing exercise, cloud penetration test, restore drill or proof of released binary/source equivalence. Documentation can lag code; scope is sampled rather than exhaustive.

## Sources

All source citations below are pinned to the reviewed commit; metadata links are mutable observations unless they identify a particular run.

- **S1** [README.md](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/README.md)
- **S2** [apps/native/crates/kernel/src/kernel.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/kernel/src/kernel.rs) · [apps/native/crates/kernel/src/journal.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/kernel/src/journal.rs) · [apps/native/crates/kernel/src/tx.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/kernel/src/tx.rs) · [docs/native/kernel.md](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/docs/native/kernel.md)
- **S3** [apps/native/Cargo.toml](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/Cargo.toml) · [engine/Cargo.toml](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/engine/Cargo.toml) · [package.json](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/package.json)
- **S4** [apps/native/crates/store-host/src/permission.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/store-host/src/permission.rs) · [apps/native/crates/runtime-v8/src/store_sandbox.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/runtime-v8/src/store_sandbox.rs) · [apps/native/crates/runtime-v8/store.sb](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/runtime-v8/store.sb) · [apps/native/crates/runtime-v8/Cargo.toml](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/runtime-v8/Cargo.toml)
- **S5** [apps/native/crates/mcp/src/extensions/scan.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/mcp/src/extensions/scan.rs)
- **S6** [apps/native/crates/agents/src/approvals.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/agents/src/approvals.rs) · [apps/native/crates/agents/src/codex_exec.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/agents/src/codex_exec.rs) · [apps/native/crates/agents/src/codex.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/agents/src/codex.rs)
- **S7** [apps/native/crates/mcp/src/transport.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/mcp/src/transport.rs)
- **S8** [apps/cloud/src/app.ts](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/cloud/src/app.ts) · [apps/cloud/src/auth.ts](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/cloud/src/auth.ts) · [apps/cloud/src/routes/stripe-webhook.ts](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/cloud/src/routes/stripe-webhook.ts) · [apps/cloud/package.json](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/cloud/package.json) · [apps/cloud/README.md](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/cloud/README.md)
- **S9** [docs/native/aero-inference.md](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/docs/native/aero-inference.md)
- **S10** [docs/telemetry.md](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/docs/telemetry.md) · [apps/native/crates/telemetry/src/lib.rs](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/apps/native/crates/telemetry/src/lib.rs)
- **S11** [.github/workflows/engine-wasm-identity.yml](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/.github/workflows/engine-wasm-identity.yml) · [.github/workflows/release-v2.yml](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/.github/workflows/release-v2.yml) · [.github/workflows/update-rehearsal.yml](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/.github/workflows/update-rehearsal.yml) · [.github/workflows/secret-scan.yml](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/.github/workflows/secret-scan.yml)
- **S12** [tools/perf-gate/README.md](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/tools/perf-gate/README.md)
- **S13** [LICENSE](https://github.com/iterative-computer/powermove/blob/ec0ba530e3c5ea19fca60d23f8b1e2a16de8322d/LICENSE)
- **M1** [Repository metadata](https://api.github.com/repos/iterative-computer/powermove).
- **M2** [v2.0.5 release](https://github.com/iterative-computer/powermove/releases/tag/v2.0.5); tag separately resolved with anonymous Git transport.
- **M3** [Exact-head secret-scan run](https://github.com/iterative-computer/powermove/actions/runs/46211507096).

---

**Attribution:** Iterative Computer, iterative-computer/powermove; AGPL-3.0-or-later, with component-specific terms.
