# GPUI (zed-industries/gpui)

**Repo:** https://github.com/zed-industries/gpui
**License:** Apache-2.0 for the framework; fonts, example artwork and dependencies have separate terms.
**Reviewed:** 2026-12-10 (UTC)
**Revision:** 94babd9d69f9efda955c070fe2022416ce93183b (main). Scope: workspace/package manifests, core element/entity/executor interfaces, selected Linux window and wgpu lifecycle paths, accessibility, documentation, examples and CI definitions.
**Release baseline:** v0.3.0 → 531fd5df2f7fb9c6f8406f885c5254dfa5755ba9; published gpui 0.3.0 archive records that same commit and crates/gpui path. Development HEAD is not the release archive.
**Verification:** Static source and anonymous public metadata review only. No dependency installation, source execution, compilation, GPU testing, screen-reader testing or application deployment.
**Stack:** Rust 2024, Taffy, AccessKit, platform backends, Metal/Direct3D 11/wgpu, custom scheduler and entity-based state.
**What it is:** A GPU-accelerated UI framework for Rust applications needing custom interfaces, explicit state ownership and native desktop integration; also includes WebAssembly and experimental iOS support.

---

## Verdict

⚠️ **Interesting — a serious framework candidate for a version-pinned pilot, not a stable drop-in desktop SDK.** The requested repository now contains the actual framework, with a published 0.3.0 crate family and substantial platform qualification. Its strengths are explicit entity/task lifetimes, custom rendering and increasingly concrete accessibility infrastructure. Pre-1.0 API movement, native build dependencies, driver recovery and application-owned control semantics still require a team willing to maintain and test the integration.

## What It Is

**This is no longer merely a placeholder or a pointer to Zed's monorepo.** Anonymous GitHub HTML/API retrieval preserved the canonical identity zed-industries/gpui, and a credential-free HTTPS clone contained the complete multi-crate framework workspace. At the separately pinned [Zed revision 1ca4abb38f24eff690db1e896ed4df6d9ffd041d](https://github.com/zed-industries/zed/blob/1ca4abb38f24eff690db1e896ed4df6d9ffd041d/Cargo.toml), Zed imports GPUI from this repository at **72729192efec27c9f1072f5fba3c272dc38ee2fa**. Its old crates/gpui manifest and README returned 404 at that revision. Zed retains application integration such as gpui_tokio; it is not the implementation location for the framework reviewed here.

The core crate supplies App, Window, entities, elements, actions and rendering primitives. Standalone applications also use **gpui_platform**, which selects the platform backend. That distinction matters: enabling legacy-looking features on gpui alone is not the same as enabling Linux window support on gpui_platform. The [installation guide][install], [platform manifest][platform] and [hello-world example][hello] agree on the current entry point.

Public metadata observed on the review date: 3,831 stars, 87 forks, 257 open issues/PRs combined, not archived, last push 2026-12-10T07:12:15Z. These are activity indicators, not reliability measurements. The [GitHub releases endpoint](https://api.github.com/repos/zed-industries/gpui/releases) returned an empty list even though the [v0.3.0 tag](https://github.com/zed-industries/gpui/tree/531fd5df2f7fb9c6f8406f885c5254dfa5755ba9) and [crates.io gpui 0.3.0](https://crates.io/crates/gpui/0.3.0) exist. The registry dates gpui publication to 2026-12-09T17:39:16Z and gpui_platform 0.3.0 to 18:37:27Z. Do not infer “unreleased project” from the empty GitHub release list, or infer that current main equals the published package.

## Stack

| Layer | Technology / responsibility |
|-------|-----------------------------|
| UI model | `Entity<T>`, `Context<T>`, App and Window; Render / RenderOnce |
| Layout and input | Taffy flex/grid/block layout; elements, hit testing, actions and focus |
| Rendering | Metal on Apple platforms, Direct3D 11 on Windows, wgpu for Linux/web paths |
| Linux integration | Wayland / X11, calloop, xkbcommon, Fontconfig, desktop portals |
| Accessibility | AccessKit; macOS native accessibility, Windows UI Automation, Linux AT-SPI |
| Async | Foreground and background executors; task handles and weak-entity updates |
| Storage / auth | No application database, transaction model or auth policy supplied by these UI abstractions |

Source: [workspace manifest][workspace], [core manifest][core], [platform manifest][platform]. Dependencies include native libraries and selected Git-pinned forks, not just a small pure-Rust widget crate.

## Key Features

### Custom UI without surrendering state ownership

Render builds an element tree from a Rust entity's state; RenderOnce is useful for disposable components. Custom Element implementations participate in **request_layout → prepaint → paint**. Stable element IDs anchor transient UI state and accessibility identity. Built-in div, text, list and uniform_list elements avoid forcing every application to implement raw drawing. This is a hybrid of retained application state and rebuilt element trees, not a browser DOM or a bag of OS-native widgets. [Element contract][element], [views/elements guide][views].

### Explicit state and lifetime rules

Entity handles share one managed value. Strong reference cycles can leak; WeakEntity is the back-reference tool. Re-entering an entity through its handle during an exclusive update can panic. Mutating through update does not automatically notify render observers: the application must call cx.notify() when appropriate. Subscription handles unregister on drop; detaching changes ownership of their lifetime. These rules are learnable and documented, but they are not eliminated by Rust's compile-time borrow checker. [Entities guide][entities], [entity map][entitymap].

### Accessibility is implemented, not automatic

The source contains AccessKit adapters in **both Linux Wayland and X11 windows**, plus documented macOS and Windows adapters. It would be inaccurate to describe current GPUI as having no accessibility infrastructure. Conversely, a painted div with an ID is not automatically a semantic control: developers must provide roles, names, states, stable identity, keyboard focus and accessible actions. Custom elements may need synthetic children for text/selection. A role does not implement keyboard behavior. [Accessibility guide][a11y], [Wayland window][wayland], [X11 window][x11].

Treat Orca, VoiceOver and Narrator acceptance tests as release gates for the actual application. The inspected docs explicitly separate test-harness input from native input and screen-reader integration; neither adapters nor internal tests establish accessibility conformance. Web/mobile parity was not independently established.

## Architecture

### A useful separation of core, platform and renderer

The workspace separates UI APIs, scheduler, platform selection, individual OS integrations and GPU renderers. This makes the source easier to inspect than copying UI internals out of an editor. It does not promise independent compatibility of arbitrary crate versions. The versioning guide recommends upgrading gpui and gpui_platform together and checking for duplicate incompatible GPUI types. The README explicitly declares pre-1.0 breaking changes and **no MSRV guarantee**, tracking latest stable Rust instead. [Workspace][workspace], [versioning][versioning], [README][readme].

Current main's RELEASE_NOTES has an Unreleased section, including backend/renderer crate renames, a Linux executor change and window sizing fixes. Some renamed crate structure already exists in the 0.3.0 tag; the Unreleased list is not a precise migration diff from that tag. A direct static comparison found **87 changed files** between the tag and reviewed HEAD. Pin examples, docs, lockfile and the entire crate family together rather than mixing a 0.2 tutorial with main or assuming the version field describes identical code. [Release notes][notes], [release workspace](https://github.com/zed-industries/gpui/blob/531fd5df2f7fb9c6f8406f885c5254dfa5755ba9/Cargo.toml).

### Linux / Wayland: real support with concrete prerequisites

Enable wayland, x11 or both on **gpui_platform**; neither Linux backend is enabled by its default feature set. The Linux guide describes Wayland selection when WAYLAND_DISPLAY is nonempty, otherwise X11 when DISPLAY is set; an unreachable selected display does **not** trigger automatic switching to the other backend. Wayland needs xdg-shell; fractional scaling and other capabilities depend on extra compositor protocols. Native file dialogs need an appropriate desktop portal, while a basic window does not. [Linux guide][linux], [platform manifest][platform].

A compatible Vulkan or OpenGL adapter, native development packages and a graphical session are necessary operational considerations. The project documents no minimum distro/kernel/glibc baseline; shipping teams must choose and test theirs. Wayland support is not a guarantee for every compositor, GPU, IME or mixed-DPI setup. The latest reviewed commit specifically fixes **X11** minimum-window-size conversion; its presence should not be misreported as a Wayland fix. [Release notes][notes].

The README also identifies optional root-level patches for calloop idle-callback starvation and unusual EGL error handling. Cargo ignores a dependency's patch section: downstreams needing those fixes must deliberately carry the corresponding patch in their own root manifest. This is an unusually helpful operational disclosure and an extra dependency-maintenance responsibility. [README][readme].

### GPU lifecycle: substantive recovery, not immunity

The inspected wgpu renderer distinguishes ready, unconfigured and released resources; surface unconfiguration preserves device/atlas resources, whereas destroy releases surface-bound resources before native-window destruction. It reconfigures lost/outdated surfaces, skips timeout/occluded frames and coordinates native device recovery across windows. Atlas clearing and reclaim polling explicitly handle GPU-resource lifetimes. Both Linux window backends invoke the recovery path. [Renderer][renderer], [atlas][atlas], [Wayland][wayland], [X11][x11].

Recovery has visible limitations: recreating a lost native device sleeps for 350 ms and rejects software adapters during that recovery attempt; callers retry on subsequent frames. Browser device/context loss instead stops rendering and instructs a reload in the inspected path. This is not a uniform, seamless recovery guarantee. Application image/cache budgets, repeated window churn, suspend/resume, large uploads, retained entities and poor-driver behavior still need measurement. The README's 120fps wording is a project performance claim, **not a benchmark reproduced here**. [Renderer][renderer], [README][readme].

### Concurrency is not persistence or a job system

Foreground tasks execute on the UI thread and only yield at awaits. Slow synchronous work there still freezes the interface. Background work requires owned Send + 'static inputs/results, then a foreground weak-entity update can apply the result if the target still exists. Holding, awaiting, replacing or detaching a Task changes its lifetime. Dropping a task requests cooperative cancellation; it neither interrupts already-running synchronous work nor rolls back completed side effects. [Async guide][async], [executor][executor].

Consequently, applications still own bounded work queues, stale-result suppression, cancellation protocols, durable writes, database migrations, atomic save/restore, shutdown flushing and crash recovery. Entity IDs and UI state are not durable transaction IDs. GPUI's UI/test scheduler is not an exactly-once worker service. Keeping domain and persistence logic independent of views is the strongest reusable pattern here.

## Security and Licensing

GPUI is an in-process framework, not a sandbox for plugins or hostile files. UI code, filesystem access, URLs, clipboard operations, optional screen capture, image/font decoding and custom GPU work inherit application authority. Authentication, remote authorization, input size limits and permission prompts belong to the app. This review found no basis for claiming a blanket security audit or vulnerability-free dependency graph.

For browser builds, the docs require a secure context and cross-origin isolation for shared-memory workers, with COOP/COEP response headers. Those are deployment prerequisites, **not authentication or an application CORS policy**. Optional hot reload and screen capture should be deliberately selected rather than enabled indiscriminately in production. [Web guide][web], [core features][core].

The actual [Apache-2.0 license][license] permits broad reuse subject to its terms, including notice preservation, change notices and applicable patent provisions. It does not relicense Zed application code copied from elsewhere. The README separately identifies bundled-font licenses, CC BY-SA 3.0 dragon example artwork and an image fixture's license notice. Audit exactly what is redistributed; do not label an application plus all example assets simply “Apache-2.0.” No upstream code or assets were extracted for this review. [License and asset notes][readme].

## Maturity and Verification

There is stronger evidence here than merely a CI YAML file. Anonymous GitHub API observation found [run 48493638451](https://github.com/zed-industries/gpui/actions/runs/48493638451) completed successfully on the exact reviewed HEAD, with **27 successful jobs**, including desktop tests/Clippy, independent Linux backend checks, Wayland/X11 window qualification, Metal atlas upload checks, browser testing, iOS simulator input and scheduler Miri. Another run on the same SHA also reported success. These are upstream-reported results, not tests executed by this reviewer.

The [native workflow][ci-native] enables entity leak detection for workspace tests and separately checks builds without test-support. The [platform workflow][ci-platform] exercises more than compilation, but its boundaries matter: [Linux smoke][smoke] uses Xvfb or a headless Sway compositor with software-rendering configuration. This does not qualify physical GPUs or every Wayland desktop. The Windows smoke can exit successfully with a warning if the runner is headless; its green job alone does not prove visible Windows presentation. No job logs were audited to resolve that case. [Workflow orchestration][ci].

The [testing guide][testing] offers deterministic executor timers, simulated input and reproducible seeds—valuable for application logic and race-sensitive tests. It explicitly says simulated input does not exercise native input or screen readers. Static review cannot establish battery use, memory ceilings, latency, text/IME fidelity, suspend/resume reliability, accessibility conformance or production readiness on a particular target device.

## Comparison

These are fit comparisons, not comparative benchmarks or full audits of the alternatives.

| Option | Prefer it when | Main tradeoff against GPUI |
|--------|----------------|--------------------------|
| [egui / eframe](https://github.com/emilk/egui) | You want immediate-mode tooling, embedded game/debug UI, or a compact Rust interface | Different state/composition model; evaluate complex text/accessibility and application-specific polish separately |
| [Iced](https://github.com/iced-rs/iced) | You prefer explicit Elm-style messages/update/view and built-in widgets | Different architecture; its README also calls it experimental, so this is not an escape from all maturity risk |
| [GTK](https://www.gtk.org/) / [Qt](https://www.qt.io/development/qt-framework) | Established desktop controls, platform conventions and broader tooling matter more than a Rust-first custom renderer | Native dependencies, language/binding choices and separate license obligations; prototype real accessibility requirements rather than assume parity |
| [GPUI Kit](https://github.com/longbridge/gpui-kit) | GPUI fits, but you need a styled control system rather than building one from primitives | A layer on GPUI, not an independent backend; verify its matching release and accept another API surface |

The separate [awesome-gpui review](https://github.com/RueClaw/public-data/blob/main/reviews/awesome-gpui.md) evaluates an ecosystem catalog, not this framework. Its older source-location/version observations should not override the pinned evidence above. [Flea](https://github.com/RueClaw/public-data/blob/main/reviews/flea.md) is an example of a downstream application with its own GPUI fork and operational constraints, not proof of upstream interchangeability.

## Integration Notes

This is not a server to self-host and has no required account or paid service for a local native UI. Start with one version-pinned, minimal application and the matching examples. Explicitly choose OS features, native packages, driver baseline and whether a component layer is needed; keep the application lockfile and any dependency patches under review.

Before adopting it broadly, require a small acceptance matrix: actual Wayland and X11 sessions, the oldest shipped OS/runtime, multiple monitor scales, text/IME and clipboard, portal dialogs, keyboard-only and screen-reader navigation, repeated window open/close, large-image/cache pressure, sleep/wake and device-loss behavior. Add task-cancellation and save/crash-recovery tests to the domain layer. Prefer another toolkit if stable long-lived APIs and ready-made native control semantics outweigh custom GPU rendering. None of those runtime gates was executed in this review.

---

**Attribution:** Zed Industries and GPUI contributors; framework Apache-2.0, separately licensed assets/dependencies as noted. Public-source facts retrieved 2026-12-10 UTC.

[readme]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/README.md
[workspace]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/Cargo.toml
[core]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui/Cargo.toml
[platform]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui_platform/Cargo.toml
[hello]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui/examples/hello_world.rs
[install]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/installation.md
[element]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui/src/element.rs
[views]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/concepts/views-elements.md
[entities]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/concepts/entities.md
[entitymap]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui/src/app/entity_map.rs
[a11y]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/app/accessibility.md
[wayland]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui_platform_linux/src/linux/wayland/window.rs
[x11]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui_platform_linux/src/linux/x11/window.rs
[versioning]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/reference/versioning.md
[notes]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/RELEASE_NOTES.md
[linux]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/platforms/linux.md
[renderer]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui_renderer_wgpu/src/wgpu_renderer.rs
[atlas]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui_renderer_wgpu/src/wgpu_atlas.rs
[async]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/concepts/async.md
[executor]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/crates/gpui/src/executor.rs
[web]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/platforms/web.md
[license]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/LICENSE-APACHE
[ci-native]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/.github/workflows/native.yml
[ci-platform]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/.github/workflows/platform.yml
[smoke]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/.github/scripts/linux-window-smoke.sh
[ci]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/.github/workflows/run_tests.yml
[testing]: https://github.com/zed-industries/gpui/blob/94babd9d69f9efda955c070fe2022416ce93183b/docs/src/concepts/testing.md
