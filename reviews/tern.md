# Tern (stencil-hq/tern)

**Repo:** https://github.com/stencil-hq/tern

**Author:** Stencil Labs, Inc.

**License:** MIT for Tern; bundled dependencies, fonts, icons, grammars and platform components retain separate terms.

**Reviewed:** 2026-12-20 (UTC)

**Revision:** `fd4e0778c098439708a2106897c451c36f30e7d9` (main snapshot; commit dated 2026-12-20T18:30:49Z). Scope: README, manifests, notices, daemon transport/recovery/remote/web paths, plugin VM and host APIs, updater/installers, platform/release workflows, benchmark harness and documentation.

**Release distinction:** Public tags and the Linux x86-64 stable build API identify **1.0.0**, commit `02e75c17b911e9dcbce7e77285e505fcf335d7f8`, published 2026-12-20T10:33:12Z. The reviewed main snapshot includes later Unreleased changes, notably the SDK move. GitHub’s latest-release endpoint returned 404; this is not evidence of no downloadable release. [Build metadata](https://build.stencil.so/api/products/tern/latest/linux-x86_64?channel=stable) · [v1.0.0](https://github.com/stencil-hq/tern/tree/v1.0.0).

**Verification:** Static public-source review only. No Tern build, installer, tests, benchmark, service, account, device or network probe was run. Cryptographic algorithms, protection strength and key-recovery analysis are excluded.

**Stack:** Rust 2024 workspace; retained native UI/CSS/layout/text/GPU stack; Luau via mlua; QUIC remote transport; WebAssembly/WebGPU browser client; Rust/Python/Go/TypeScript Surface Protocol SDKs.

---

## Verdict

⚠️ **Interesting — a substantial native workspace, worth a controlled pilot rather than blind replacement of a trusted terminal.** Tern combines a real daemon-backed terminal with native document/application blocks and programmable UI. The important qualifications are operational: reboot recovery is not arbitrary process restoration, ordinary plugins are trusted host code despite the VM sandbox, and remote/browser access grants the power of the host account. Its benchmark reporting is unusually explicit about tradeoffs, but does not establish whole-application superiority. [Architecture and claims][readme] · [recovery][state] · [plugin VM][vm].

## What It Is

Tern is both a terminal and a workspace shell. A per-user daemon owns panes and programs; windows attach to that state. The native UI stack lives under `lib/`, application code under `app/`, and the multi-language Surface Protocol libraries under `sdk/`. Programs can emit structured native views, while built-in blocks cover editing, files, git, notebooks, data, boards, browser content and agent chats. This is much broader than a faster VT parser. The README’s counts (seven platforms, thirteen blocks, seventy-three lenses, five GPU backends and forty-three languages) are project claims, not independently enumerated or usability-tested here. [README][readme] · [feature-to-source map][features].

| Layer | Implementation / consequence |
|---|---|
| Terminal ownership | Daemon owns sessions; clients can close without intentionally ending host programs. |
| Native rendering | `stencil-ui`, CSS/layout/text and GPU crates implement the shell rather than bundling an Electron interface. |
| Rich output | `tern-surface` plus SDKs render structured output; source documents plain-text fallback outside Tern. |
| Extensions | Separate host/window Luau contexts; host filesystem, subprocess and HTTP APIs are intentionally exposed. |
| Remote clients | Native/mobile clients connect to host sessions; browser client bridges the daemon protocol over WebSocket. |

Sources: [workspace manifest][cargo], [README][readme], [web bridge][web], [plugin VM][vm].

## Key Findings

### 1. Closing a window, upgrading a daemon and rebooting are three different promises

**Window closure:** keeping a daemon alive preserves running programs. **Unix upgrade:** the handoff implementation preserves PTYs and session state; Linux can replace the daemon image, while macOS uses a successor process for code-identity reasons. Plugin blocks restart from saved state rather than retaining their VM execution. **Reboot or daemon loss:** saved panes start fresh in their last directories with saved screen/scrollback; supported programs resume through their own session protocols or known relaunch rules. Other panes become login shells. None of this checkpoints an arbitrary compiler, REPL heap, transaction or unsaved editor buffer. [Handoff][handoff] · [persistent state and relaunch rules][state].

A concrete example: an `omp` conversation with a recorded session can resume into a restored pane. A long-running build that loses its host does not continue from its instruction pointer merely because its previous output is visible. Treat the README’s “never lose work” heading as a workflow aspiration, not a durability guarantee. Keep project files, application checkpoints and backups independently.

### 2. A sandboxed VM is not a least-privilege plugin system

The Luau VM installs sandboxing, confined module loading, a **256 MiB per-VM allocation limit**, and ordinary hook budgets of **2 s on host workers / 50 ms on the window thread**, with separate CPU/wall backstops and paused over-budget hooks. Subprocess capture and non-streaming HTTP responses have bounded buffers; streaming uses backpressure. These are meaningful responsiveness controls. [VM][vm] · [process API][process] · [fetch API][fetch].

However, the ordinary `Plugin` profile is explicitly trusted: the optional capability gate is absent by default, and host APIs permit subprocess execution, filesystem access and network requests. Filesystem paths resolve relative to the plugin directory without making it a mandatory confinement root. Unbounded `fs.read` remains available when no maximum is supplied. Consequently, the Lua allocation limit is not a comprehensive host-memory, child-process or permission boundary. Review plugin provenance and updates as carefully as a local executable; do not install unknown plugins on the assumption that “sandboxed” means they cannot read or change your files. This is an intended trust model observed in code, not an exploit claim. [VM gate and path handling][vm] · [filesystem API][fs].

### 3. Remote access has real authorization controls—and account-level consequences

Local Unix transport checks peer identity and restricts socket permissions; Windows uses a user-SID pipe ACL, rejects remote pipe clients and checks server ownership. Remote serving separates per-user hosting from a privileged Unix multi-user service, applies admission/rate/deadline controls, and in system mode uses login/PAM/account handling. Windows serves its running user, not the Unix multi-user login service. These are stronger boundaries than an unrestricted local TCP listener. [Local transport][transport] · [remote service][serve] · [login handling][login].

The browser server defaults to loopback, checks authorization and browser origins, and limits pre-authentication concurrency and request time. Its URL token acts as the user, not a read-only share link; optional Tailscale admission also relies on policy. Treat URLs, screenshots, browser history and proxy logs accordingly. Use an explicitly secured transport/deployment boundary before changing the listener away from loopback. Turning sharing off does **not** stop an already running web server according to its lifecycle contract: stop that service as well. [Web bridge and access lifecycle][web].

Remote browser forwarding defaults to any destination reachable by the host; policies can restrict it to private/local destinations or turn it off. This is consistent with granting a shell account, but inappropriate to mistake for narrowly scoped document sharing. [Forwarding policy][access].

### 4. Relay privacy is not the same as “no third-party involvement”

The client relay implementation uses Stencil infrastructure unless configured otherwise and upgrades to a direct path when available. The documented architecture forwards opaque end-to-end session datagrams, but the relay necessarily participates in endpoint routing and can observe connection/traffic metadata. That metadata observation is an architectural inference, not a measured retention claim. The production Go relay is identified as belonging to another platform repository; this checkout contains a routing-only test stand-in. We did not inspect the production service, retention practices or operations, and do not certify confidentiality from source comments. The remote service supports `--relay none` for deployments willing to manage direct reachability. [Client routing][relayclient] · [relay architecture][relay] · [server options][serve].

### 5. Installation and updates are deliberate trust decisions

The README recommends fetching a shell/PowerShell installer and executing it immediately. The installers implement release-manifest and archive-validation checks; those checks do not remove the initial trust placed in the fetched installer itself. Prefer inspecting and retaining the installer and selected version in a controlled rollout. The updater checks build metadata, validates package identity/content, stages replacements and has rollback handling; packaged builds can install a ready update on quit when automatic updates are enabled. Its check includes the installed commit and can be account-attributed when signed in. These are implementation observations, not independent supply-chain assurance. [Install script][install] · [PowerShell installer][installps] · [updater][update].

Version 1.0.0 removes the account waitlist for installing/updating; remote SSH setup installs under the user account without sudo. Multi-user system hosting is a separate administrative installation, and optional unattended Mac setup changes the user’s crontab. Do not conflate these paths. [Changelog][changes] · [remote setup guide][remote].

## Platforms, Tests and Maturity

There is real platform implementation and packaging evidence, not just a README matrix: release workflows include desktop, Android and WebAssembly targets plus an iOS TestFlight path. Mobile apps are clients of a computer’s sessions rather than an equivalent local desktop shell. CI defines Linux and macOS tests, cross-target lints, and Windows D3D11 WARP tests; packaging has smoke and CI dependencies. That does not prove equal functional coverage across seven platform labels. [Release workflow][releaseci] · [CI][ci] · [remote/mobile guide][remote].

At retrieval, GitHub metadata reported repository creation on **2026-12-08**, 1,339 stars, 114 forks and 59 open items. This measures the public repository snapshot, not development age or quality. At the reviewed SHA, the **SDK workflow had succeeded while CI and Tern packaging were still in progress**; therefore no all-green result is asserted. Numerous recently fixed lifecycle, rendering and responsiveness issues in the changelog support a cautious adoption pace, not a claim that the current build still has each old defect. [Public metadata](https://api.github.com/repos/stencil-hq/tern) · [CI run](https://github.com/stencil-hq/tern/actions/runs/50663541386) · [packaging run](https://github.com/stencil-hq/tern/actions/runs/50663541556) · [SDK run](https://github.com/stencil-hq/tern/actions/runs/50663541315) · [changelog][changes].

No tests were run for this review. Source builds also fetch separately hosted fixtures/assets; the pinned nightly toolchain, large workspace and external asset requirements belong in reproducibility planning. Source presence and workflow definitions are not test results. [Build instructions][readme] · [CI][ci].

## Benchmark Scope and Alternatives

The project reports greater terminal-engine throughput than Ghostty on six of eight streams and lower peak memory on all eight, while **Ghostty uses less total CPU on six**. This is a windowless terminal-stream benchmark, not typing latency, GPU presentation, battery use or an entire workspace comparison. The harness uses identical cached corpora and configurable retention, acknowledges differing retention semantics, and excludes cross-engine parser ratios. We inspected the method, not reproduced its measurements. [README claims][readme] · [VT harness][vtbench].

The UI comparison covers StencilKit, Electron, GPUI and Rune workloads, including full and idiomatic/virtualized lists. It documents repeated/interleaved runs, process-tree CPU and memory accounting, noise and validity checks, plus important caveats: warm starts, framework-specific frame events rather than scanout, hardware/environment dependence and results with vsync off. Those are useful engineering measurements, not evidence that every Tern feature is faster than every alternative. [UI benchmark methods and results][uibench].

| Need | Reasonable comparison | Decision |
|---|---|---|
| Native terminal without a broad workspace | [Ghostty](https://github.com/ghostty-org/ghostty) | Compare terminal compatibility and real interaction on your machine, not just throughput. |
| Detachable shells with composable tools | [tmux](https://github.com/tmux/tmux) plus a terminal/SSH | Simpler conceptual scope; detached sessions still depend on the host remaining alive. |
| Integrated terminal multiplexing | [WezTerm](https://wezterm.org/multiplexing.html) | Compare its multiplexing model before adopting Tern’s much broader application surface. |
| Native rich agent/document blocks across devices | Tern | Its distinctive fit; accept host-service, extension and rendering integration responsibilities. |

This is an operational-fit comparison, not a tested ranking.

## License and Reuse

Tern’s MIT license permits reuse with its required copyright/permission notice. The substantial, manually maintained third-party notices file covers dependencies, vendored patches, fonts, icons, grammars, ported code and platform bundle components. Preserve those terms when redistributing; “MIT repository” does not make every included asset MIT. Notice completeness and compiled-package compliance were not independently audited. No source code was extracted for this review. [LICENSE][license] · [third-party notices][notices].

## Adoption Checklist

- Pilot on a noncritical workspace; separately test window closure, daemon upgrade, host reboot and reconnect behavior with expendable work.
- Treat plugins and paired clients as trusted account-level capabilities; keep the extension set small.
- Keep browser service loopback unless deliberately secured, restrict forwarding, and decide whether relay involvement fits your policy.
- Pin a rollout version, choose automatic-update behavior deliberately, retain project backups, and validate your actual platform/accessibility/IME/GPU needs.

**Bottom line:** compelling architecture and unusually inspectable boundaries, but the safe mental model is **a programmable native workspace with powerful host access**, not a risk-free terminal skin or a universal process-checkpoint system.

---

**Attribution:** Stencil Labs, Inc., [stencil-hq/tern](https://github.com/stencil-hq/tern), MIT plus third-party terms. All implementation citations below are pinned to the reviewed source revision; live metadata and alternative documentation can change.

[readme]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/README.md
[cargo]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/Cargo.toml
[features]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/FEATURES.md
[state]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/daemon/state.rs
[vm]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern-plugins/src/vm.rs
[process]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern-plugins/src/api/process.rs
[fetch]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern-plugins/src/api/fetch.rs
[fs]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern-plugins/src/api/fs.rs
[transport]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/daemon/transport.rs
[serve]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/daemon/remote/serve.rs
[login]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/daemon/remote/login.rs
[web]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/daemon/web.rs
[access]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/daemon/remote/access.rs
[relayclient]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/daemon/remote/relay.rs
[relay]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/lib/net/src/relay/mod.rs
[install]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/install.sh
[installps]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/install.ps1
[update]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/update.rs
[changes]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/CHANGELOG.md
[remote]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/docs/src/guide/remote.md
[releaseci]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/.github/workflows/tern.yml
[ci]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/.github/workflows/ci.yml
[vtbench]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/tools/tern/vt-bench.ts
[uibench]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/bench/perf/README.md
[license]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/LICENSE
[notices]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/THIRD-PARTY-NOTICES.txt
[handoff]: https://github.com/stencil-hq/tern/blob/fd4e0778c098439708a2106897c451c36f30e7d9/app/tern/src/daemon/server/handoff.rs
