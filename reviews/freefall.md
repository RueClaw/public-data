# Freefall (walidboulanouar/freefall)

**Repo:** https://github.com/walidboulanouar/freefall
**License:** MIT; retain copyright and permission notices when reusing substantial code. Optional models and dependencies have separate terms.
**Reviewed:** 2026-12-16 (UTC)
**Revision:** b015caacb838178b6cb7855e0b2e413e052725a5, default-branch snapshot; whole-repository survey with focused Python brain, macOS client, safety, privacy, storage, release and CI inspection. Rust preview clients were surveyed, not exhaustively audited.
**Release:** v0.2.0, published 2026-12-15T22:21:41Z; annotated tag resolves to e92774592e0f7502c630040acdf3fe2df6da1872, **not** the reviewed HEAD. Package version is also 0.2.0; findings below apply to HEAD, not an inspected binary.
**Verification:** Static source review and anonymous GitHub metadata retrieval only. No installation, source execution, local tests, model requests, account login, microphone, screen capture or input injection.
**Stack:** Python 3.11+, asyncio/httpx/WebSockets/MCP/SQLite; Swift/SwiftUI, ScreenCaptureKit and Accessibility; Rust Windows/Linux preview clients.
**What it is:** A voice-and-screen desktop agent, primarily for macOS 14+, that turns requests into gated mouse, keyboard and accessibility actions. This is not a skydiving application or a generic hosted agent service.

---

## Verdict

⚠️ **Interesting — supervised desktop experimentation, not unattended authority.** There is substantial engineering behind the streamed command loop, target-app capture, cancellation and deterministic safety floors. But the app is explicitly unsandboxed, local brain identity is not authenticated in the inspected connection path, model judgment remains part of authorization, and privacy requires configuring every model lane—not merely selecting a local planner. Keep sensitive accounts out of an initial evaluation.

## What It Is

Freefall combines a native menu-bar companion with a Python “brain.” It supports Dry-run, Background, Drive and Guide modes; the app defaults to Background, whereas the CLI defaults to dry-run. Background means acting through the target application's accessibility/input interfaces without moving the user's pointer, **not** a virtual machine or an isolated desktop. Guide refuses acting commands. Drive needs explicit opt-in and uses real input. The README's “#1” and “any model” language is positioning, not a measured ranking or universal compatibility guarantee. [S1](#evidence-s1)[S2](#evidence-s2)

The source contains real provider adapters, local instant-command parsing, a distinct realtime Live agent, and an MCP interface. Live mode is not the same thing as the CLI's `--live` flag: the former keeps an audiovisual model session open; the latter permits actual input. Documentation explicitly calls Live and the Windows/Linux builds previews and says OpenAI Realtime Live has not been exercised against its live API. [S1](#evidence-s1)[S3](#evidence-s3)

## Stack

| Layer | Implementation |
|---|---|
| Planning/control | Async Python brain; incremental line parser, provider adapters, safety gate, command acknowledgments and repeat detection |
| macOS UI/execution | Swift/SwiftUI app and headless client; ScreenCaptureKit, AX elements, CGEvents, input monitoring |
| Provider transport | httpx and WebSockets rather than vendor SDKs; optional Codex app-server subprocess |
| Agent integration | MCP stdio, or loopback HTTP with bearer authentication; local control socket bridges an app session |
| State | In-memory SQLite for server-session tasks; disk-backed task storage available to CLI; local JSON memory/notes and optional JSONL runs |
| Other desktops | Rust core/protocol plus Windows and Linux clients with OS-specific accessibility, capture and input backends |

Sources: [S2](#evidence-s2)[S3](#evidence-s3)[S4](#evidence-s4)[S5](#evidence-s5)[S9](#evidence-s9). Python dependencies are exactly pinned; Rust has a lockfile. Pins improve reproducibility, not proof of vulnerability freedom or binary/source correspondence.

## Key Features

### Streaming with feedback, rather than one blind macro

The planner emits one command per line and execution can start before the complete response arrives. Risk assessment can overlap generation, but final decisions are ordered and held-key state is checked again. Element-based actions reduce coordinate guessing, and the client rechecks element context before execution. Fresh frames, acknowledgments, repeat guards and “unverified” outcomes are useful distinctions from merely trusting a model's `done` claim. [S3](#evidence-s3)[S6](#evidence-s6)

### Meaningful safety layers, not a security sandbox

The gate denies selected dangerous typed shell strings, confirms known send/delete/close shortcuts, risk-checks mutations, and imposes a target-name floor for labels such as Send, Delete and Pay. A narrow fast path covers ordinary named text fields; malformed risk replies ask rather than silently allow. A failed or timed-out decider can fall back to an offline keyword heuristic, which is weaker than a visual decision. Disabling confirmations generally converts “confirm” into “allow,” although close/quit shortcuts still ask at this revision. Timeout on the native confirmation pill means **no**, not automatic approval. [S6](#evidence-s6)

These controls cannot prove that every app's button labels, keyboard shortcuts or screen content are honest. Untrusted app text is marked as such in prompts, but prompt injection and semantic misclassification remain relevant. Regex deny lists are not shell isolation. The macOS entitlement file explicitly sets App Sandbox to false; granted Accessibility/Screen Recording capabilities are powerful user-session privileges. [S6](#evidence-s6)[S7](#evidence-s7)

### Private capture is concrete; “local” still needs qualification

Private mode chooses one app, binds capture to its process instance, masks other windows and refuses capture rather than falling back to the display when the target is unavailable. AX traversal avoids secure-field values. This is worthwhile data minimization, **not** universal screenshot secret redaction: a visible API key, revealed password, document or message inside the shared app is still pixels. Whole-display capture remains the default. [S1](#evidence-s1)[S8](#evidence-s8)

A local planner alone does not make the system offline. Decision, speech recognition, Live, grounding and optional Dexter pointer models have their own routing. Defaults include cloud decision/STT/Live/grounding choices; selected keys and configuration affect fallback behavior. Audio-only local STT does not keep its resulting transcript local when the planner is remote. Strict loopback Whisper handling rejects non-loopback destinations, redirects and proxies; ordinary local provider HTTP clients bypass proxy settings. [S2](#evidence-s2)[S8](#evidence-s8)

## Architecture and Trust Boundaries

1. The native client streams frame/audio events and AX context to `/v1/session` over a local WebSocket by default.
2. Python maintains session state, selects planner/decider adapters, parses bounded commands and sends permitted commands back.
3. The native executor enforces mode/target constraints, posts input and acknowledges results. Stop/disconnect cleanup cancels work and releases resources; an action already delivered to another app cannot thereby be undone.
4. MCP uses a separate control channel to the current app session. No app means its local fallback is dry-run for actions, but observation still captures screen data. [S3](#evidence-s3)[S4](#evidence-s4)[S5](#evidence-s5)[S9](#evidence-s9)

### Local authentication is the most important deployment caveat

The WebSocket server restricts the path and uses `origins=[None]`, blocking ordinary browser-origin handshakes. **That is not client authentication:** no bearer token or peer identity check appears in the inspected session admission; modes and Drive consent arrive as client-supplied fields. The CLI also exposes `--host`, defaulting to loopback. Do not expose this brain to a network or assume a non-browser local program is rejected. This is a static boundary finding, not a demonstrated remote exploit or proof that an arbitrary connection controls an already-connected app. [S4](#evidence-s4)

Conversely, MCP HTTP explicitly requires 127.0.0.1 and a 32+-character bearer token with constant-time comparison. POSIX control lives in an owner-private directory; Windows uses a per-run token and endpoint file. These are real protections for **that** interface, not authentication for the separate WebSocket. [S4](#evidence-s4)[S5](#evidence-s5)

On the native side, `BrainProcess.ensure` treats a successful TCP connection to the configured local port as an already-running brain. It does not establish the listener's identity before using it. A malicious local listener could therefore be mistaken for a brain; source inspection alone does not establish a full attack chain. Keys are only read/passed when starting or owning the child, so this finding must not be misstated as automatic Keychain key forwarding to a stranger. Screens and command trust still deserve attention. [S10](#evidence-s10)

### Secrets and outbound traffic

The app stores supplied provider keys in the login Keychain and passes selected keys to its own child process environment. CLI keys come from environment variables. Provider-error redaction scrubs configured values and common token shapes, while untrusted working-directory config is forbidden from changing endpoints, key mappings, logging destinations or safety settings. These are strong practical controls, not a guarantee against every future logging path or compromised same-user process. [S2](#evidence-s2)[S10](#evidence-s10)

The Codex provider is more constrained than a general coding-agent invocation: trusted executable resolution, trimmed environment, read-only sandbox, no approvals, ephemeral threads, disabled extra tools/MCP servers and one command-return tool. That contains the **planner subprocess**, not Freefall's desktop executor. [S11](#evidence-s11)

No analytics sink was identified in the inspected paths. Nevertheless model requests, GitHub update/catalog-related traffic and optional model downloads are network activity. Do not equate “no telemetry” with “no network.” Remote custom base URLs are trusted destinations; TLS prevents cleartext transport, not an endpoint operator from reading supplied data. [S1](#evidence-s1)[S2](#evidence-s2)[S12](#evidence-s12)

## Resource Budgets, Persistence and Recovery

- **Useful local bounds:** default capture configuration is 1280-pixel max edge, 4 fps, an eight-frame ring and change gating. Regular tasks default to six planning turns (ten for Drive), 120 seconds and 600 output tokens per planner call. Risk calls have a 2.5-second timeout; WebSocket messages are capped at 8 MiB; push-to-talk buffers at 120 seconds. These are lane-specific defaults, not a measured resident-memory ceiling. [S2](#evidence-s2)[S3](#evidence-s3)[S4](#evidence-s4)[S6](#evidence-s6)
- **Not a financial quota:** multiple planner, decision, transcription, grounding and realtime requests can incur separate costs. No hard session-wide dollar cap was established in the inspected paths. The continuously connected Live lane must not be assumed to inherit the regular task's total 120-second budget. Model sizes and local inference needs vary; README lists roughly 250 MB–1.1 GB optional speech downloads plus an approximately 121 MB engine. [S1](#evidence-s1)[S2](#evidence-s2)[S3](#evidence-s3)
- **Local storage can contain content:** JSONL telemetry stores typed text, not screenshot images; new run files are 0600 and directories 0700, but existing directory permissions are preserved. Server session logging defaults off. Disk task databases, app notes and app memory may retain task text. App memory is bounded to 12 tasks and 12 preferences, with up to 1,500 characters sent as planner context. “Stored locally” does not mean “never included in prompts.” [S2](#evidence-s2)[S9](#evidence-s9)
- **Recovery is not transactional:** server tasks use an in-memory TaskStore and disappear with the session; CLI disk history is different. Cancellation, fresh-frame requirements and disconnect cleanup are present, but there is no general rollback of UI effects or durable exactly-once transaction across app/server crashes. A retry after an ambiguous send/payment needs human inspection, not blind replay. No automatic disk-retention quota was established for run logs/history. [S3](#evidence-s3)[S9](#evidence-s9)

## Maturity, Tests and Supply Chain

Anonymous GitHub metadata reported creation on 2026-12-15, last push 2026-12-16T04:05:30Z, 9,661 stars, 1,693 forks and 697 open issues/PRs at retrieval. These fast-moving counters establish neither longevity nor quality. Recent open items included local brain-port identity and cost-accounting work; pending proposals are not fixes in this pinned snapshot. [M1](#evidence-m1)[M2](#evidence-m2)

The exact reviewed SHA has an upstream **successful CI run**: Python on macOS/Ubuntu/Windows, Rust on all three, Swift, installation, Linux E2E, schema, lint, secret/leak scans, dependency audit, workflow checks and MSI all reported success; dependency-review was skipped on this push. CodeQL and Scorecard runs also reported success. Workflow actions are commit-pinned with read-only default permissions and checkout credential persistence disabled. This is observed upstream metadata, not a local rerun, audit attestation or confirmation that every optional API works. Mypy is explicitly report-only. [C1](#evidence-c1)[S13](#evidence-s13)

Tests include safety-floor regression scenarios, malformed decisions, privacy, refusal/retry, timeout and disconnect cleanup. The floor tests document earlier low-risk-score misclassifications and replay them with fakes: valuable regression evidence, not a proof that the entire semantic risk problem is solved. Published speed tables transparently use simulated STT/models/apps and injected delays; they measure pipeline changes, not independently measured production task success or universal latency. [S14](#evidence-s14)

Distribution deserves separate scrutiny. The README says macOS downloads are not Developer-ID signed/notarized and Windows MSI is unsigned. The one-line installer verifies SHA256SUMS from the **same release** and then clears quarantine: corruption detection is not independent publisher authentication. A more careful Ed25519 update verifier exists, but the reviewed `update_keys.json` contains an empty key list, so this source tree cannot establish trusted signed updates from a built-in key. Release binaries, signatures, manifests and build reproducibility were not independently verified. [S12](#evidence-s12)

## Comparison

| Need | Freefall | Alternative / tradeoff |
|---|---|---|
| Voice-driven cross-app exploration | Native companion, realtime/streamed planning, multiple model vendors | Apple Voice Control / Shortcuts for known commands: less open-ended planning, fewer model-routing concerns |
| Repeated browser workflow | Can operate the visible desktop | Playwright for a controlled browser: explicit locators/assertions and reproducible scripted steps instead of general desktop authority |
| Model-driven desktop research | Integrated voice, capture, safety and UI | Open Interpreter: another general computer/agent workflow to evaluate separately; not assumed safer or feature-equivalent |
| Learning reusable design | Ordered gating, AX fast path, per-app capture and cancellation | Study these patterns without granting a prototype broad production-account permissions |

This is a fit comparison, not a benchmark or an independent verification of the README's commercial competitor prices/rankings. Alternatives: [Apple Voice Control](https://support.apple.com/guide/mac-help/use-voice-control-mh40719/mac), [Playwright](https://github.com/microsoft/playwright), [Open Interpreter](https://github.com/OpenInterpreter/open-interpreter).

## Self-Hosting Notes

This is a local desktop application plus a local brain, not a conventional web service to deploy publicly. For a later authorized evaluation, prefer a separate low-value test user/session, Dry-run or Guide, Private capture of a disposable target, confirmations enabled, and an explicitly inventoried planner/decider/STT/Live/grounder/pointer route. Use provider-side spending limits and avoid enabling Live until its continuous data exposure is acceptable. Do not forward the unauthenticated brain port.

For Linux/Windows, treat preview status seriously. The Linux documentation distinguishes X11 fixture-backed tests from Wayland portals not yet run at runtime; Wayland private-window ownership is the user's portal selection, not a verified process identity. This review did not test a compositor, native permissions, packaged binaries or device access. [S15](#evidence-s15)

## Evidence and Verification Limits

All source links below are pinned to the reviewed commit. File-level citations cover implementation context; this is a targeted review, not a line-by-line audit of every provider or Rust backend. Only public metadata endpoints and repository files were accessed. No private source, user memory, live service probe or paid API call was used. No source tests were executed. Artifact validation checks documentation structure/citations, trusted-template integrity and publication bytes; it does not validate Freefall at runtime.

<a id="evidence-s1"></a>
- **S1:** [README](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/README.md).
<a id="evidence-s2"></a>
- **S2:** [package/dependencies](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/pyproject.toml), [configuration and defaults](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/config.py), [HTTP transport](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/providers/_http.py).
<a id="evidence-s3"></a>
- **S3:** [planner loop](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/brain/loop.py), [session orchestration](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/server/session.py), [Live agent](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/live/agent.py), [dispatch](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/server/dispatch.py).
<a id="evidence-s4"></a>
- **S4:** [WebSocket/control server](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/server/__init__.py), [CLI host selection](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/cli.py).
<a id="evidence-s5"></a>
- **S5:** [MCP authentication and tools](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/mcp/__init__.py).
<a id="evidence-s6"></a>
- **S6:** [safety gate](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/safety/gate.py), [client confirmation policy](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallClient/ClientSession.swift), [confirmation timeout](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallClient/UI/BuddyModel.swift), [executor](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallClient/Executor.swift).
<a id="evidence-s7"></a>
- **S7:** [entitlements](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Resources/Freefall.entitlements), [planner prompt](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/brain/prompt.py).
<a id="evidence-s8"></a>
- **S8:** [capture](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallClient/Capture.swift), [AX secure fields](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallClient/AX.swift), [element traversal](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallClient/Elements.swift), [local STT](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/audio/stt.py).
<a id="evidence-s9"></a>
- **S9:** [task store](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/tasks/__init__.py), [JSONL logging](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/telemetry.py), [app memory](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallCore/Memory.swift), [app notes](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/app_notes.py).
<a id="evidence-s10"></a>
- **S10:** [brain process and port detection](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallClient/BrainProcess.swift), [child environment](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/app/Sources/FreefallCore/BrainLaunch.swift), [redaction](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/redact.py).
<a id="evidence-s11"></a>
- **S11:** [Codex provider restrictions](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/providers/chatgpt.py).
<a id="evidence-s12"></a>
- **S12:** [update verifier](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/update.py), [empty trusted-key list](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/src/freefall/update_keys.json), [first-install checksum/quarantine behavior](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/docs/install.sh), [license](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/LICENSE).
<a id="evidence-s13"></a>
- **S13:** [CI workflow](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/.github/workflows/ci.yml).
<a id="evidence-s14"></a>
- **S14:** [benchmarks and methodology](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/BENCHMARKS.md), [safety-floor tests](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/tests/test_gate_floor.py), [disconnect cleanup tests](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/tests/test_disconnect_cleanup.py).
<a id="evidence-s15"></a>
- **S15:** [Rust preview client documentation](https://github.com/walidboulanouar/freefall/blob/b015caacb838178b6cb7855e0b2e413e052725a5/clients/README.md).
<a id="evidence-m1"></a>
- **M1:** [anonymous repository metadata](https://api.github.com/repos/walidboulanouar/freefall), [v0.2.0 release](https://github.com/walidboulanouar/freefall/releases/tag/v0.2.0).
<a id="evidence-m2"></a>
- **M2:** [brain identity proposal #882](https://github.com/walidboulanouar/freefall/pull/882), [cost accounting proposal #881](https://github.com/walidboulanouar/freefall/pull/881). Observed open, not credited as merged behavior.
<a id="evidence-c1"></a>
- **C1:** [CI for reviewed SHA](https://github.com/walidboulanouar/freefall/actions/runs/49715359499), [CodeQL](https://github.com/walidboulanouar/freefall/actions/runs/49715359229), [Scorecard](https://github.com/walidboulanouar/freefall/actions/runs/49715359251).

**Attribution:** walidboulanouar/freefall; copyright 2026 Freefall contributors, MIT. Optional NVIDIA speech weights are described upstream as CC BY 4.0; optional Dexter model/server as Apache-2.0. Verify exact model/dependency terms before redistribution; the application's MIT license does not relicense them. No upstream source code or model weights are redistributed in this review.
