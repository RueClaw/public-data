# Origami Studio (facebookincubator/origami-oss)

**Repo:** https://github.com/facebookincubator/origami-oss

**License:** Apache-2.0 first-party code; separate third-party terms.

**Reviewed:** 2026-12-18 (UTC)

**Revision:** `0a88a5f19cb017eef2fa201233d37f77322b09ae`, main; repository-wide orientation, targeted editor/MCP, Viewer, ZIP, credentials and build inspection.

**Verification:** Static only. No installation, source execution, builds/tests, app/device use, accounts or provider calls. Upstream CI observed separately.

**Stack:** C++20, Objective-C/Objective-C++, Swift, AppKit, SwiftUI, Core Animation, Hermes, FlatBuffers, Yoga.

## Verdict

⚠️ **Interesting — substantial native prototyping source, not a portable or hardened automation service.** The editor, engine, renderer and iOS Viewer are actually present, alongside capable document-level MCP tools. Evaluate for Apple-focused interaction design or study the graph/editor architecture; first constrain local automation authority, protect backups and assess dependency upkeep. Static evidence is not deployment certification. [overview] [tools]

## What It Is

Origami Studio connects canvas layout to a patch graph evaluated every frame. Viewer plays saved prototypes or mirrors Studio over USB. This is more than example patches: the repository includes the macOS editor, Core Animation renderer, C++ engine, file handling, tests and an iOS app. However, “cross-platform C++ engine” does **not** establish a supported Windows/Linux editor or Android Viewer. Android patch assets are not an Android app release. The documented build path is Apple silicon macOS plus Xcode, and arm64 iOS Simulator/device builds. [overview] [build]

The changelog says **1.0 — Initial release**, but anonymous GitHub releases returned an empty list and tag discovery returned no tags on the review date. This assessment anchors the exact SHA, not a downloadable 1.0 release asset. The separately distributed free app at origami.design was not downloaded or matched to this source. [changelog] [releases] [overview]

## Stack and Architecture

| Layer | Implementation and consequence |
|---|---|
| Editor/model | Apps/Diamond/Editor: native AppKit/Objective-C/Swift UI, document/model controllers and graph operations; not a browser service. [overview] |
| Execution/rendering | xplat/diamond: C++ engine, schemas, JavaScript/shader/media/network support; Apple Core Animation renderer. Portable core code does not make the UI/render stack portable. [overview] |
| Device playback | SwiftUI library and Objective-C++ player/mirroring adapter; peertalk USB transport with loopback listener. [mirroring] [loopback] |
| Automation | origami-mcp bridge, newline JSON-RPC over Unix-domain sockets; read/edit, runtime values, rendered images and existing-file save. [build] [server] [tools] |
| Build | Generated Xcode projects; CMake/Ninja/XcodeGen; pinned sources and archive SHA-256s; C++20/arm64/ad-hoc signing. Hermes, Folly, Yoga, Skia SkSL subset, Lottie and ZIP/UI libraries. [build] [pins] [licenses] |

### Key features: inspect, edit, observe

Illustrative trace: a designer changes a layer input; the engine evaluates the graph and Core Animation updates the preview. An agent can read the document, submit an edit batch, inspect runtime values or a viewer image, and save. Edit groups operations into one undo step and rolls back that group if an operation fails. This is useful editor transaction handling, not evidence that every external effect of executing a prototype is reversible. [overview] [tools] [edit]

An unsaved draft is a distinct boundary: MCP save rejects a draft or document without a file and asks the user to save in Origami first. Successful editing therefore does not imply durable storage. [save]

## Security, Privacy and Authority

- **MCP defaults on.** Its preference is YES. The socket is mode 0600 and the server checks the peer UID. That excludes other users, not other same-user programs. No separate per-client consent or per-tool capability check was found in the inspected server/tool-dispatch path. Trust connected clients to read and change documents; disable MCP when unused. This is not an unauthenticated internet listener. [default] [server] [tools]
- **Local work and cloud AI are separate.** The default installer registers no providers; user-supplied credentials use Keychain generic passwords with AfterFirstUnlock accessibility. The OpenAI-compatible adapter sends requests and bearer credentials to its configured base URL. Check destinations and data policies before enabling AI: local source/files do not make provider-bound prompts private. No credentials or providers were exercised. [aidefault] [credentials] [provider]
- **Native capability is not document isolation.** The checked entitlements request camera, microphone, location, photos, Apple events and relaxed executable-memory/library-validation capabilities; this plist does not declare App Sandbox. Entitlements do not prove OS consent was granted or capabilities exercised. JavaScript/media/network support makes unknown prototypes an active-content trust decision. No sandbox or malicious-file testing occurred. [entitlements] [overview]
- **Mirroring has a local/device boundary.** The peertalk peripheral binds loopback; its listener handles control frames and replies with device information. Do not present this as an authenticated remote collaboration service or tunnel it to untrusted networks. USB pairing and reconnect behavior were not live-tested. [loopback] [mirroring]
- SECURITY.md directs reports to Meta's bounty process; this is a reporting route, not an audit attestation. [security]

## Resource Limits

| Boundary | Observed control | Residual concern |
|---|---|---|
| MCP framing | Newline framing; bridge socket receive timeout is 120 seconds. | Server appends until newline without a visible message-size cap; no explicit active-connection cap in inspected server. Same-UID malformed clients can pressure memory/UI work. Receive timeout is not an end-to-end execution deadline. [buffer] [server] [timeout] |
| Edit diagnostics | 60-second resource wait and up to 20 distinct messages per category in diagnostics helper. | Not a global CPU/memory/spend budget or prototype sandbox. [edit] |
| ZIP import | Lexically normalized destination-prefix check; 500 MiB **per-entry uncompressed** limit; CRC and encrypted/unsupported-format checks. | Not a total archive budget. fromFile reads the whole archive into memory; extraction lacks an aggregate expanded-byte budget. No comprehensive symlink/path or hostile-archive safety claim. [zip] [zipreader] |
| Build | Authors estimate about 1 GB dependency download and around 15 minutes for first full build on an M-series Mac. | Author estimates, not measurements. Total disk, peak RAM, frame/graph budgets and battery cost remain unmeasured. [overview] |

A many-entry archive can exceed a per-entry limit in aggregate. The MCP finding is a local resource-exhaustion exposure, not demonstrated remote exploitability. Neither was probed.

## Persistence and Recovery

Studio implements autosave-in-place but returns NO from preservesVersions; its save code discusses NSDocument atomic writes. Keep independent backups rather than assuming version history. MCP has failed-edit undo rollback and save completion callbacks, not demonstrated crash consistency across every resource or exactly-once execution after disconnect. [document] [edit] [save]

Viewer stores files in Documents with last-viewed/sort metadata in UserDefaults, not a database. Same-name import removes the destination **before** copy/move. Archive import also removes destinations before moving and processes items sequentially. A failing replacement can lose the previous file; a batch can be partial, with no rollback visible in these paths. Back up or rename incoming prototypes. This is a static failure-path inference, not a reproduced incident. [library] [import]

Mirroring disconnect clears player/bridge state; it does not establish durable preservation of unsaved prototype state. [mirroring]

## Maturity, Tests and Licensing

The anonymous repository snapshot showed 239 stars, 18 forks, zero in GitHub's aggregate open-issue/PR count, not archived, and last push 2026-12-16. These time-sensitive facts are not quality evidence. Product history should not be substituted for demonstrated OSS maintenance history. [metadata]

CI defines Studio build/tests, Viewer simulator build/tests and changed-file formatting on macos-26; build job limits are 240/180 minutes. Anonymous Actions metadata reported **success at the reviewed SHA** in [run 49906931262]. This review did not rerun CI or audit full logs. Tests cover Viewer import/replace/rename/sort and MCP saves; the Viewer archive test injects an extractor, so it does not by itself prove real ZIP safety. Physical-device performance, fuzzing and hostile-content safety remain unverified. libc++ hardening is off by default, opt-in for Debug strict checks; the inspected workflow does not enable the option. [ci] [tests] [mcptests] [build]

Apache-2.0 permits reuse with license/notice/change-marking obligations and does not grant trademark rights. This is not an Apache-only distribution: elkjs is used under EPL-2.0, pop includes BSD terms plus PATENTS, and other vendored/downloaded packages retain their licenses. Pinning is a reproducibility strength, not vulnerability clearance: the inventory includes historical peertalk/Skia and older bundled React/lodash. No CVE applicability or exhaustive transitive-license audit was performed. Preserve notices when forking. [license] [licenses] [pins]

## Comparison

| Need | Starting point | Tradeoff |
|---|---|---|
| Native patch-driven interaction prototypes and inspectable editor internals | Origami OSS | Real editor + engine + Viewer, but Apple-specific supported builds and broad local automation authority. [overview] [tools] |
| Open-source team-oriented design platform | [Penpot](https://penpot.app/) | Different center of gravity: team design, not a drop-in native patch engine/device workflow. |
| Ship interactive animations in apps, games or websites | [Rive runtimes](https://rive.app/docs/runtimes) | Explicit Web/Apple/Android/Flutter/game integrations, with platform-dependent feature support. Not an equivalent whole-interface editor; runtime openness does not imply an open-source editor. |

Category comparisons from public documentation, not hands-on benchmarks or feature-parity claims.

## Self-Hosting / Adoption Notes

This is a desktop build, not a service to place behind a reverse proxy. Evaluate on a dedicated Apple development setup with trusted prototypes. Device Viewer signing needs a developer team (README says a free personal team works); desktop and simulator builds require no signing account. Do not extrapolate support to Linux, Windows, x86 Macs or Android. [overview] [build]

Before adoption, verify reproducible builds, real-device mirroring, import-failure recovery, graph performance, dependency health and whether default-on MCP fits the workstation trust model. This bounded review intentionally did no live checks.

---

**Attribution:** Meta Platforms, Inc. and affiliates; facebookincubator/origami-oss. Apache-2.0 first-party source; separate third-party terms. No implementation code extracted.

## Review Artifact Checks

The standalone guide and sanitized reader output passed 24 offline Chromium combinations covering Paper/Catppuccin, 390/1440-pixel widths, normal/reduced motion, scriptless reading and trusted standalone scripting. Native details controls were exercised by keyboard; no horizontal overflow or hidden Key points was detected. Representative standalone and sanitized screenshots were inspected. Trusted template CSS/JavaScript were preserved unchanged. Citation paths, public links, redaction and the single index row were checked. These are review-artifact checks, not Origami runtime tests.

## Sources

[overview]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/README.md

[changelog]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/CHANGELOG.md

[build]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/scripts/README.md

[pins]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/scripts/deps.lock.json

[licenses]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/ThirdParty/README.md

[license]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/LICENSE

[ci]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/.github/workflows/build.yml

[default]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Preferences/config/enableMCPServer.json

[server]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/MCPServer/MCPServer/DEMCPServer.mm

[buffer]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/MCPServer/MCPServer/DEMCPServerConnection.mm

[tools]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/EditorMCP/EditorMCP/DEMCPServerController.mm

[edit]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/EditorMCP/EditorMCP/DEMCPEditTool.mm

[save]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/EditorMCP/EditorMCP/DEMCPSaveTool.mm

[timeout]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/MCPBridge/MCPBridgeCore/DEMCPBridgeSocketInstance.mm

[library]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/OrigamiViewer/Core/PrototypeLibrary.swift

[import]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/OrigamiViewer/Player/DVPrototypeFiles.mm

[zip]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/xplat/diamond/zip/zip/unzip_utils.cpp

[zipreader]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/xplat/diamond/zip/zip/ZipReader.cpp

[document]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/EditorLib/Document/DEDocument.mm

[tests]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/OrigamiViewer/Tests/PrototypeLibraryTests.swift

[mcptests]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/EditorMCP/EditorMCPTests/DEMCPSaveToolTests.mm

[mirroring]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/OrigamiViewer/Player/DVMirroringListener.mm

[loopback]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Devices/Devices-iOS/FBAHPeertalkPeripheral.m

[credentials]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/AIGenerationProviderLib/AIGenerationProviderLib/DEAIGenerationCredentialStore.mm

[provider]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/AIGenerationProviderLib/AIGenerationProviderLib/DEOpenAICompatibleAIGenerationProvider.mm

[aidefault]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/AIGenerationInstallerDefault/AIGenerationInstallerDefault/DEAIGenerationProviderInstaller.mm

[entitlements]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/Apps/Diamond/Editor/Entitlements/Entitlements.plist

[security]: https://github.com/facebookincubator/origami-oss/blob/0a88a5f19cb017eef2fa201233d37f77322b09ae/SECURITY.md

[releases]: https://api.github.com/repos/facebookincubator/origami-oss/releases
[metadata]: https://api.github.com/repos/facebookincubator/origami-oss
[run 49906931262]: https://github.com/facebookincubator/origami-oss/actions/runs/49906931262
