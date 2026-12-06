# Native Shell (longbridge/nsh)

**Repo:** https://github.com/longbridge/nsh
**License:** Apache-2.0; permissive reuse with license/notice and modification obligations, including a patent grant. Dependencies retain their own terms.
**Reviewed:** 2026-12-06 (UTC)
**Revision:** 532920ed104e9f724b3dbe36cdeab54828df9263 (main, dated 2026-12-06). Scope: workspace, bundler/core/engine, sandbox, process/capability paths, storage, package/updater, CLI/dev server and representative tests/CI—not every backend.
**Release context:** latest public release observed: [v0.8.1](https://github.com/longbridge/nsh/releases/tag/v0.8.1), published 2026-12-04, peeled commit 98b97b1cca7ee1a316e22747458d11c112b44c47. Reviewed main is newer and still declares workspace version 0.8.0.
**Verification:** static only; no installation, source execution, builds, tests, accounts, paid calls or live application/security probes.
**Stack:** Rust, TSX, QuickJS JIT bindings, Oxc/Rolldown, Taffy, native backends and HTML/WebAssembly.
**What it is:** a cross-platform native UI framework, not an AI command-line shell or autonomous coding agent.

---

## Verdict

⚠️ **Interesting — credible native UI architecture, conditional plugin isolation.** NSH combines Rust/TSX development with native rendering and explicit signed-package recovery. Pilot it on your target platforms; its JS capability checks are not an OS sandbox for native extensions or subprocesses. Platform parity and production reliability remain unverified here.

## What It Is

Longbridge's Native Shell shares reactive components, layout and APIs across mobile, desktop, web, GPUI and terminal hosts. Apps own their visual design: native rendering does not mean stock OS styling for every control. TSX, Rust extensions and fully Rust apps are supported authoring modes. Runtime-loaded signed UI packages are a substantive feature, not proof that generated code is safe. [1–5]

Anonymous GitHub metadata on 2026-12-06 showed 3,943 stars, 318 forks, 110 open issues/PRs combined, an unarchived repository and last push at 07:15:03 UTC. Popularity is not assurance. Open issue [#4616](https://github.com/longbridge/nsh/issues/4616) reports a Tree owner-disposal panic; [#4556](https://github.com/longbridge/nsh/issues/4556) requests web Rust threads. Neither was reproduced; issue state can change.

## Stack

| Layer | Technology |
|---|---|
| Authoring | TSX or Rust, generated TypeScript declarations, nshm extensions |
| Build | Rust CLI, Oxc TSX transform, Rolldown; Rust 2024, declared minimum 1.97 |
| Runtime | Per-surface engine; QuickJS for TSX, optional pure Rust roots |
| Layout | Shadow tree, Taffy flex/grid, MountBatch platform messages |
| Rendering | UIKit, Android views, AppKit, Win32/Direct2D, GTK4, GPUI, ratatui, HTML |
| Persistence | Native JSON / web localStorage; package trust and update files |

The lockfile and exact QuickJS/compiler pins help repeatability, not dependency security assurance. Native APIs, C and FFI remain part of the trusted computing base. [2]

## Key Features

### Shared UI engine without a mandatory webview

The Rust bundler strips TypeScript and compiles JSX to native runtime imports. The core maintains a shadow tree, calculates Taffy layout and emits mount batches. On native targets the engine runs app code on its own thread and sends batches to the platform thread. Browser execution has different threading constraints. Rust roots bypass the JS VM while reusing the component/layout engine. [3–5]

### Capabilities are real; defaults matter

The implementation intersects app declarations and optional host grants. Exact process commands, filesystem roots and host functions require explicit opt-in. But an app **without a capabilities declaration** retains broad network, webview, clipboard and other access through Capabilities::all(). Narrow declarations plus host ceilings are essential for untrusted modules. Embedded defaults include heap/time/node budgets; standalone apps remove most budgets. Development disables language hardening. These are policy choices, not reproduced escapes. [6,8,9]

### Process grants are not interactive approval or confinement

The runtime checks the executable name, launches directly with an argument array (no implicit shell), clears the environment and restores a baseline plus explicitly granted names. The run API defaults to 30 seconds and 8 MiB per output stream; spawn has no default deadline. Process groups/Windows jobs and teardown logic manage children. [7,18]

There is no human approval prompt in this launch path: manifest/host grants authorize execution. Granting a shell, interpreter or powerful CLI allows its arguments to exercise that program's powers. The child is not subject to JS filesystem/network capability checks; restricting its working directory does not confine other file access. Baseline HOME/PATH and a program's own credential files remain relevant despite environment filtering. Native Rust extensions are trusted host code too. Use external OS isolation for adversarial commands. This is a trust-boundary finding, not a demonstrated exploit. [7,9]

### Signed updates have recovery, not full health validation

Package trust checks certified release keys, app scope, signatures, file hashes, revocations and accepted builds. The engine stages next, tries trying, and promotes accepted packages to current; interrupted trials are discarded with fallback paths to shipped code. Updated capabilities cannot exceed the shipped app's declaration. [13,14]

Health is narrow: ten seconds after the first frame, or intentional engine shutdown, can accept a trial. It does not prove data migrations or later correctness. Binary updates are separate: configured URL/channel feeds require a public key, while GitHub feeds can omit one. Require signing explicitly rather than assuming every updater mode enforces it. Installer swaps attempt restoration on rename failure; power-loss/device recovery was not tested. [4,15,16]

## Architecture

CLI → TSX bundle / signed package → per-surface engine + core → MountBatch → platform UI.

The nsh/base layer provides behavior and accessible structure; platform modules expose OS-specific capabilities. Hot TSX updates aim to preserve state; Rust changes restart. This is attractive for embedding dynamic screens, but every native extension expands host trust. [1–5]

### Credentials, privacy and provider costs

This toolkit is not an LLM provider client. The reviewed core workflow needs no model account, subscription or token bill. AI UI generation and agent skills are development integrations, not bundled free inference. Application-added APIs, hosting and signing/distribution can have separate costs; no provider pricing was tested. [1,2]

Fetch redirect checks strip Authorization, Cookie and Proxy-Authorization across origins. They do not redact data deliberately sent to a permitted endpoint. Native Storage is plaintext JSON; browser localStorage namespaces are not a secret vault or separate security origin. Put tokens in an appropriate OS/backend secret facility, not bundles or ordinary storage. Source guidance says to protect root signing keys offline and keep release keys in secured build environments. [10–12,20]

### Persistence and recovery limits

Native storage coalesces writes on a worker, writes temporary JSON, syncs the file and renames it. Read failure preserves the original file and keeps changes in memory. This is useful crash-resistance, not a transactional database: writes are asynchronous, and the inspected rename path does not fsync the parent directory. Browser prefixes prevent accidental key collisions, not hostile same-origin script access. Backups, migrations and recovery exercises remain application duties. [11,12]

### Development network surface

Local targets normally bind loopback; server-only/network targets default to all IPv4 interfaces unless overridden. WebSocket Origin checks defend browser access, but clients without Origin pass that check. Attached test control has a separate token. Neither is blanket authentication of the whole development server. Keep development sessions on trusted networks or explicit loopback; endpoints were not probed. [21,22]

## Compatibility and Maturity

The README claims iOS 15+, Android API 26+, macOS 14+, Windows 10 1809+, Linux GTK 4.14+, modern browsers, GPUI and terminal targets. Mobile needs its SDKs; Linux GTK deployment is not a dependency-free binary. TSX similarity is not React compatibility; the standard module catalog is not full Node.js (node: and child_process are not general drop-in APIs). Validate dependencies, text/input/accessibility and packaging on actual targets. [1,2,9]

CI definitions include core Clippy/tests, WebAssembly checks and separate platform/compat workflows. Representative process tests cover denied commands, failed launches, timeouts, output limits, process trees and teardown; storage/package modules also contain tests. **No tests ran here and no green CI result at this SHA was verified.** Rapid development and open issue reports argue for pinned versions and bounded pilots, not unattended main tracking. [17,18]

## Comparison

Architectural alternatives—not benchmarks or fresh audits of these projects:

| Choice | Prefer when | Tradeoff versus NSH |
|---|---|---|
| [React Native](https://reactnative.dev/) | Existing React/mobile ecosystem matters | Familiar ecosystem; NSH offers Rust roots and signed runtime modules |
| [Flutter](https://flutter.dev/) | Custom rendering and Dart suit the product | Different rendering/authoring model; compare native interaction needs |
| [Tauri](https://tauri.app/) | Reusing web UI in a Rust host is the goal | Webview-first rather than NSH's native-view mounts |
| NSH | Native Rust embedding and runtime TSX screens are central | Promising design; platform parity and trust settings need a pilot |

## Self-Hosting Notes

An application toolkit, not a hosted multi-user service. Static web builds can be hosted conventionally; native outputs need platform toolchains and distribution decisions. Review installers rather than blindly executing the README's pipe-to-shell examples. Pin source/runtime; declare minimal capabilities; apply host limits to dynamic UI; avoid broad process grants; protect signing roots; require signed manifests; test corrupt storage, failed trials and target-specific behavior. No installer or generated app was executed.

## Evidence and Limitations

Anonymous metadata and public HTTPS checkout established eligibility. Static inspection substantiates the implementation paths below, not claimed performance or platform parity. No dependency advisory scan, cryptographic audit, fuzzing, benchmark, store-policy assessment or end-to-end device verification was performed. Review-artifact checks are not product tests.

- **[1]** [README.md](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/README.md)
- **[2]** [Cargo.toml](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/Cargo.toml)
- **[3]** [crates/nsh-bundler/src/lib.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-bundler/src/lib.rs)
- **[4]** [crates/nsh-engine/src/lib.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-engine/src/lib.rs)
- **[5]** [crates/nsh-core/src/lib.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-core/src/lib.rs)
- **[6]** [crates/nsh-core/src/access.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-core/src/access.rs)
- **[7]** [crates/nsh-core/src/runtime/process.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-core/src/runtime/process.rs)
- **[8]** [crates/nsh-js/src/sandbox.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-js/src/sandbox.rs)
- **[9]** [docs/dev/sandbox.md](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/docs/dev/sandbox.md)
- **[10]** [crates/nsh-engine/src/access.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-engine/src/access.rs)
- **[11]** [crates/nsh-engine/src/storage.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-engine/src/storage.rs)
- **[12]** [crates/nsh-engine/src/local_storage.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-engine/src/local_storage.rs)
- **[13]** [crates/nsh-package/src/trust.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-package/src/trust.rs)
- **[14]** [crates/nsh-engine/src/updates.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-engine/src/updates.rs)
- **[15]** [crates/nsh-updater/src/lib.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-updater/src/lib.rs)
- **[16]** [crates/nsh-updater/src/install.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-updater/src/install.rs)
- **[17]** [.github/workflows/core.yml](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/.github/workflows/core.yml)
- **[18]** [crates/nsh-engine/tests/engine/process.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-engine/tests/engine/process.rs)
- **[19]** [LICENSE-APACHE](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/LICENSE-APACHE)
- **[20]** [website/docs/signed-packages.md](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/website/docs/signed-packages.md)
- **[21]** [crates/nsh-cli/src/main.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-cli/src/main.rs)
- **[22]** [crates/nsh-dev/src/server.rs](https://github.com/longbridge/nsh/blob/532920ed104e9f724b3dbe36cdeab54828df9263/crates/nsh-dev/src/server.rs)

**Attribution:** Longbridge / [longbridge/nsh](https://github.com/longbridge/nsh), Apache-2.0. Analysis only; no source components extracted.
