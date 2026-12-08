# Tango (heyadam/tango)

**Repo:** https://github.com/heyadam/tango
**License:** MIT, © 2026 Adam Presson; bundled elkjs is EPL-2.0 and other assets/dependencies retain their own terms.
**Reviewed:** 2026-12-08 (UTC)
**Revision:** `ebf0582569e7eac27b68c791cd7afc5ef7cb35f5` (main snapshot); package, app/player entry points, engine, host, editor/assistant, link, persistence, manifests, selected tests and workflows.
**Verification:** Static source inspection and anonymous GitHub metadata only. No builds, tests, installs, model calls, device pairing, application execution or security probes.
**Stack:** Swift 6.4 / Swift 6 mode, SwiftUI/AppKit, Core Animation, Metal, JavaScriptCore, Network.framework, Node.js assistant sidecar, Sparkle.
**What it is:** A native macOS interactive-interface prototyping editor: views and behavior share a patch graph, rendered live, with optional AI authoring and an iPhone player. This is not a terminal agent runner or workflow-documentation SaaS.

---

## Verdict

⚠️ **Interesting — a substantial prototype editor worth evaluating on a compatible Mac, not a verified production recommendation.** Its model/engine/host separation, shared editing path and explicit network/key boundaries are unusually thoughtful. The remaining tradeoffs are significant: a very new Apple toolchain baseline, custom rather than native iOS controls, broad local MCP authority, network-active documents, and no demonstrated crash-safe assistant continuation or whole-process resource budget.

## What It Is

The main interaction is visual wiring: connect gestures to state, springs and view properties, then try the result in a live Viewer. Canvas screens and transitions, media, shaders, 3D scenes, design-tool controls and an example gallery make it more than an AI screen generator. AI is an optional authoring surface over the same document model; external coding agents can connect through MCP. [E1–E3]

The scope is easy to overread. The iOS shelf imitates controls using the renderer; the status document explicitly says system components are not drawn by Apple's own code. It also lists missing Figma import, publishable libraries, WebSockets and some player/device capabilities. A SwiftUI/React Native sketch workflow is not evidence of general lossless production-code round-tripping. [E1, E3, E4]

## Stack

| Layer | Implementation |
|---|---|
| Document | PaperModel: Codable values, graph, layers, components and package files |
| Evaluation | PaperEngine: host-driven frame ticks, state, gestures, scripts and patch registry |
| Rendering | PaperRender: Core Animation and Metal; custom scene/shader/video rendering |
| Effects | PaperHost: network, pictures, video, assets and Apple Intelligence integration |
| Authoring | PaperEditor: SwiftUI/AppKit editor, DocumentStore, assistant transports and MCP |
| Device | PaperLink framing/TLS and PaperPlayer on iOS |
| Supporting tools | papertool CLI; JavaScriptCore elkjs layout; Node Claude SDK; Sparkle updater |

The Swift package has no remote package dependency declarations, but that does **not** make the application dependency-free: project.yml adds Sparkle from 2.10.1, the assistant pins Claude Agent SDK 0.3.330 and zod 4.6.7 with a lockfile, and elkjs is vendored. [E2, E12]

## Key Features

### One document, multiple editing surfaces

Outline, canvas, inspector and graph manipulate the same model. DocumentStore centralizes transactions, rollback and undo grouping. Runtime takes explicit frame time rather than owning a clock, and hosts perform I/O on its behalf. These are useful architectural choices for deterministic tests and reuse on desktop, phone and CLI. They do not prove identical rendering across devices. [E2, E5]

### Agent-assisted variations without immediate replacement

AssistantAgents gives workers private document copies; adopting a result changes the open document through the store and undo path. Multiple ordinary chats, however, share the open store. The Claude sidecar disables built-in tools, permits the app's MCP tool namespace, ignores external settings sources and uses dontAsk for those tools. That is scoped application automation, not unrestricted shell access—but neither is it a human approval prompt for each edit. External MCP clients have their own, separate authority. [E6]

### A real companion protocol

The phone link exchanges revisioned documents and content-addressed assets, waits for an applied acknowledgment, and keeps the newest pending update rather than an unlimited update backlog. Pairing uses a 32-byte random key and TLS 1.2 PSK with AES-GCM; tickets/resumption are disabled. On Mac the key is stored in a user-only file, while a keychain implementation exists for device storage. Protect the pairing QR/key like access to prototype contents; this is not a per-phone identity/permission system. [E9]

## Architecture

The core chain is PaperModel → PaperEngine → PaperRender → PaperHost → PaperEditor / PaperPlayer, with PaperLink depending on the model and PaperGallery providing fixtures/examples. The engine schedules graph evaluation; back edges read previous-frame values. Rendering and effect execution sit above evaluation instead of being mixed into each patch. [E2, E5]

This supports a coherent set of surfaces: the native app, a headless CLI and device player can reuse implementation rather than reconstructing a browser preview. The cost is a large custom implementation of interface behavior, rendering, parsers, transport and tooling. Selected tests are substantive, but the module diagram alone cannot establish reliability.

## Security, Privacy and Authority

- **MCP is local, not authenticated per client.** The HTTP listener binds IPv4 loopback, validates a loopback Host and rejects requests with Origin. This is deliberate browser/DNS-rebinding defense, not bearer-token or user authentication. Another local process can send suitable headers and exercise exposed document tools. Keep it local and disable it when unwanted; do not reverse-proxy it as a shared service. [E4, E7]
- **Documents are network-capable.** PrototypeNetwork permits HTTP(S) URLs with a host, including local/private destinations; it is not a public-address allowlist. It strips sensitive connection/browser headers, uses an ephemeral cookie/credential-free session, rechecks redirects and adds Origin: null to recognized loopback requests so its own MCP server rejects them. Those protections do not stop a prototype from reaching other LAN/local services. Review untrusted documents before playing them. This is a static trust-boundary finding, not an exploit demonstration. [E8]
- **Extensions have a narrower network boundary.** ExtensionNetwork checks manifest hosts, requires HTTPS except local HTTP, refuses redirects, limits bodies and responses, and substitutes key placeholders only for approved destinations. KeyVault uses non-synchronizing device-only Keychain items and binds extension key metadata to approved hosts. Response scrubbing reduces accidental key echoes; it cannot make an allowed remote service trustworthy or prevent arbitrary transformations of a secret by that service. Extension signing/catalog distribution is explicitly not built. [E3, E10]
- **Local app does not mean local data processing.** Cloud assistants receive prompts, tool results and potentially prototype screenshots; fonts, photos and 3D assets also involve external services. Local-model support is an option, not proof of an offline default. Camera/audio/location entitlements exist, while the app entitlements do not enable the macOS App Sandbox. JavaScriptCore's restricted bridge is distinct from an OS process sandbox. [E6, E11]

## Resource Limits and Failure Behavior

There are meaningful local bounds: script execution is limited to 0.25 seconds per entry; MCP parsing caps headers at 64 KiB and bodies at 32 MiB, with defaults of 32 connections and a 30-second idle timeout. The asynchronous listener also applies pending-request backpressure. Prototype HTTP responses are limited to 10,000,000 bytes; extension requests have a 5,000,000-byte body limit, 10,000,000-byte response limit and at most 120 seconds waiting. [E7, E8, E10, E13]

The phone protocol caps inflated documents at 64 MiB, named files at 4,000 and prototype assets at roughly 1 GiB. These are safety ceilings, not modest operating requirements. The assistant has bounded turn loops and retry logic (the Claude sidecar allows 80 turns, or 200 when leading agents); no aggregate monetary budget was established. Multiple workers, images, GPU scenes and document assets still compound memory and cost. [E6, E9]

A concrete residual gap: DocumentPackage reads ordinary asset contents into memory without an aggregate asset-byte gate in that loader; carried extensions receive separate size/file checks. A JavaScript time limit also is not a process-memory quota or an aggregate frame-time bound. Do not treat this as a hostile-content sandbox. [E13, E14]

## Persistence and Recovery

A .tango package contains document.json, assets and optional carried extension copies. Carried extensions are offered for installation, not automatically executed from the package. Package writes use atomic FileWrapper replacement; the SwiftUI document wrapper snapshots the latest model, and DocumentStore provides undo/transaction handling. SettingsFile preserves unreadable settings under a separate name or refuses overwriting when preservation fails. These are good recovery primitives. [E5, E14]

They are not a durable assistant job journal. Inspected chat/agent state is session-oriented; interrupted provider calls, worker coordination and live runtime state have no demonstrated crash-resume guarantee. Atomic files are also not a backup strategy. Retain versioned document backups and test recovery separately before trusting long authoring sessions. [E6, E14]

## Maturity, Tests and Evidence Quality

Anonymous GitHub metadata retrieved 2026-12-08 showed 313 stars, 22 forks and 4 open issues/PRs combined; the repository last-push field was 2026-12-08. The reviewed commit is dated 2026-12-08; recent published releases are v0.3 and v0.2, both dated 2026-12-04. These are activity signals, not quality scores. [M1–M3]

Seven Swift test targets cover model, engine, rendering, host, link, player and editor. Selected source tests include mock-network scheme/header/response defenses, pathological numeric/loop cases, settings failure paths, link behavior and assistant editing. CI defines serial swift test plus an unsigned iOS Simulator build, with path-sensitive jobs, 30-minute timeouts and an xcode-27 runner label. CI runs on pull requests/manual dispatch, not all main pushes. [E2, E15]

The five latest workflow records observed contained an unfinished CI run, a cancelled CI run and successful Claude review workflows on other SHAs. That is **not** a passing CI result for this reviewed revision. No test suite, notarization, release signature, performance claim, platform availability or application behavior was independently validated here. The README's signed/notarized release statement remains a source claim. [E1, E12, M3]

## Comparison

| Alternative | Choose it when | Tango's differentiator / tradeoff |
|---|---|---|
| [Origami Studio](https://origami.design/) | Patch-driven interaction design is the primary need | Tango adds an inspectable Swift implementation and app-native agent tools; maturity is not established by feature resemblance |
| [Penpot](https://github.com/penpot/penpot) | Browser-based collaborative design and an open-source deployable design platform matter most | Tango focuses on native motion, runtime behavior and local device playback, not a self-hosted collaboration server |
| [Rive](https://rive.app/) | Runtime animation/state machines and shipping animations into apps are central | Tango targets whole interface prototypes and native authoring; do not assume equivalent production runtime integration |

These are category-level alternatives, not hands-on benchmark comparisons. Check their current licensing, platform support and service terms separately. No purchase or migration is recommended on this static evidence alone.

## Self-Hosting Notes

This is a desktop application, not a containerized web service. The source declares macOS/iOS 27, Swift tools 6.4 and Xcode 27 plus Metal Toolchain/XcodeGen; the Claude sign-in sidecar additionally needs Node.js 18+. Platform requirements are quoted from this revision, not independently certified. The README warns that its iPhone simulator workflow requires iOS 27.2 rather than older 27.0 simulators. [E1, E2]

Evaluate first with disposable documents, MCP disabled unless needed, no sensitive content sent to providers, and separately reviewed extensions. Verify the release signature/notarization and update feed before installation. A build from source must account for Sparkle, the Node dependency install, bundled JavaScript and asset licenses—not just the apparently dependency-light Swift package. [E12]

## License and Reuse

The main MIT license permits modification/redistribution with its copyright and permission notice. elkjs has a bundled EPL-2.0 license, so retaining its notices and checking applicable distribution/source obligations matters. Lucide carries a bundled license; fonts, other icon collections, fetched media, the SDK and Sparkle require their own license/terms review. The repository's MIT badge does not relicense those materials. This review copies no implementation components. [E12, E16]

## Evidence

All E-links below are pinned to the reviewed revision; directory links identify the inspected subsystem rather than claiming every file was audited.

- **E1:** [README.md](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/README.md)
- **E2:** [Package.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Package.swift)
- **E3:** [docs/spec-status.md](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/docs/spec-status.md)
- **E4:** [Sources/PaperEditor/AgentServer.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/AgentServer.swift)
- **E5:** [Sources/PaperEngine/Runtime.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEngine/Runtime.swift), [Sources/PaperEditor/DocumentStore.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/DocumentStore.swift)
- **E6:** [Sources/PaperEditor/AssistantAgents.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/AssistantAgents.swift), [Sources/PaperEditor/AssistantChats.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/AssistantChats.swift), [Sources/PaperEditor/Assistant/sidecar.mjs](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/Assistant/sidecar.mjs), [Sources/PaperEditor/ChatTransport.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/ChatTransport.swift)
- **E7:** [Sources/PaperEditor/AgentListener.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/AgentListener.swift)
- **E8:** [Sources/PaperHost/PrototypeNetwork.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperHost/PrototypeNetwork.swift)
- **E9:** [Sources/PaperLink/LinkKey.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperLink/LinkKey.swift), [Sources/PaperLink/LinkTransport.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperLink/LinkTransport.swift), [Sources/PaperLink/LinkMessage.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperLink/LinkMessage.swift), [Sources/PaperLink/LinkOutbox.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperLink/LinkOutbox.swift), [Sources/PaperEditor/DeviceLink.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/DeviceLink.swift)
- **E10:** [Sources/PaperEditor/ExtensionNetwork.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/ExtensionNetwork.swift), [Sources/PaperEditor/KeyVault.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/KeyVault.swift)
- **E11:** [App/Tango.entitlements](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/App/Tango.entitlements)
- **E12:** [project.yml](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/project.yml), [Sources/PaperEditor/Assistant/package.json](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/Assistant/package.json), [Sources/PaperEditor/Assistant/package-lock.json](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/Assistant/package-lock.json), [Sources/PaperEditor/AssistantTransport.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/AssistantTransport.swift), [App/Updates.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/App/Updates.swift)
- **E13:** [Sources/PaperEngine/Script.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEngine/Script.swift)
- **E14:** [Sources/PaperModel/DocumentPackage.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperModel/DocumentPackage.swift), [Sources/PaperEditor/PaperDocument.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/PaperDocument.swift), [Sources/PaperEditor/SettingsFile.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/SettingsFile.swift)
- **E15:** [.github/workflows/ci.yml](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/.github/workflows/ci.yml), [Tests/PaperHostTests/NetworkSecurityTests.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Tests/PaperHostTests/NetworkSecurityTests.swift), [Tests/PaperEngineTests/HardeningTests.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Tests/PaperEngineTests/HardeningTests.swift), [Tests/PaperEditorTests/SettingsFileTests.swift](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Tests/PaperEditorTests/SettingsFileTests.swift)
- **E16:** [LICENSE](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/LICENSE), [Sources/PaperEditor/Elk/LICENSE-elkjs.md](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEditor/Elk/LICENSE-elkjs.md), [Sources/PaperEngine/Catalogs/LICENSE-lucide.txt](https://github.com/heyadam/tango/blob/ebf0582569e7eac27b68c791cd7afc5ef7cb35f5/Sources/PaperEngine/Catalogs/LICENSE-lucide.txt)
- **M1:** [Anonymous repository metadata](https://api.github.com/repos/heyadam/tango).
- **M2:** [Published releases](https://github.com/heyadam/tango/releases).
- **M3:** [Workflow runs](https://github.com/heyadam/tango/actions). Dynamic metadata is a retrieval-time observation, not pinned source evidence.

---

**Attribution:** Adam Presson / heyadam/tango, MIT; component exceptions noted above.
