# hypr-computer (malik-na/hypr-computer)

**Repo:** https://github.com/malik-na/hypr-computer
**Author:** Naeem Malik (malik-na)
**License:** MIT; preserve copyright and permission notices for substantial redistribution. Dependencies retain their own terms.
**Reviewed:** 2026-12-16 (UTC)
**Revision:** 943d2a3332bb0a5674074736632e872db2f11cb7, annotated tag v1.5.1 (peeled commit verified); release published 2026-12-15 22:42:55 UTC. Scope: Rust workspace, installer, documentation, CI, test/spec definitions and public metadata.
**Verification:** Static review only; no source execution, builds, installs, desktop access, live probes, model calls or upstream tests run.
**Stack:** Rust 2024 / 1.100.0, Smithay, Tokio, rmcp, Chromium DevTools, AT-SPI2, systemd user sockets.
**What it is:** A local MCP service giving each agent a separate Wayland screen, with optional Hyprland live views. Not an LLM, hosted desktop or OS sandbox.

## Update Notes

This refresh supersedes the 2026-11-22 review of ac29d4702ffdb52e8496d6c4b97bb4f1ce6e6d5d (plugin 0.3.0). The Python adapter controlling the existing desktop was replaced by a Rust daemon and per-agent Smithay compositor. Current code adds takeover/stop controls, app/site limits, profiles, accessibility and workflow replay; release artifacts, a lockfile, extensive tests and TLA+ models now exist. The old whole-desktop capture, uinput installation and missing-uninstaller findings must not be applied to v1.5.1. Earlier helper assertions are historical, not tests of this revision.

## Verdict

⚠️ **Interesting — substantial desktop separation, not a hostile-agent sandbox.** The separate compositor and centralized input guard are useful engineering. Consider supervised evaluation with disposable data, not unrestricted access to a sensitive login session. Same-user filesystem/process authority, cooperative network limits and incomplete aggregate resource controls remain decisive boundaries.

## What It Is

An MCP client starts a stdio shim connected to a socket-activated local daemon. Each connection gets its own compositor and apps. The agent receives that compositor’s pixels, not an all-monitor host screenshot. Optional live-view windows appear on Hyprland workspace 10; clicking one transfers control to the human, and double Escape hands it back. The client supplies the model, approvals UX and reasoning loop. [1][2]

The current registry has 17 tools, including screenshots, pointer/keyboard actions, app launch, browser navigation, accessibility text/controls, batching and saved workflow replay. Native accessibility uses a private AT-SPI bus; Chromium uses its DevTools pipe. App accessibility quality remains a prerequisite. The old nine-tool pixel-only description is obsolete. [3][4]

## Stack

| Layer | Implementation |
|---|---|
| Transport | MCP stdio shim → Unix socket → rmcp daemon |
| State | Pure domain state machines; owner task and message passing |
| Desktop | Per-agent Smithay compositor; GLES with Pixman fallback |
| Browser | Chromium-family browser, dedicated profile/home, DevTools pipe |
| Accessibility | Chromium AX tree and native AT-SPI2 |
| Persistence | Private action logs, optional screenshots, profiles and workflows |
| Build | Cargo.lock, pinned Rust 1.100.0, native graphics/keymap libraries |

## Key Features and Claim Checks

### Separate screen, not a separate security principal

Capture renders the agent compositor and caches unchanged PNGs; input is delivered within its seat. App launches replace display/runtime paths, strip several host-session variables and force Wayland toolkit backends. This is materially better than global input-device control. It is not a portal permission grant over the host desktop, and the implementation does not require the old uinput setup. [4][5]

Ordinary apps still inherit the parent environment except selected removals: the launcher does not clear it to a minimal allowlist. They run under the same Unix user with normal filesystem/process permissions. A replacement runtime path does not prevent malicious programs locating same-user sockets or files. Environment-held secrets may remain available if present in the daemon environment. The browser gets a replacement HOME and XDG paths, not a filesystem jail. Documentation explicitly admits an agent with a shell can change its limits. Interpret isolation as normal-operation desktop routing, not containment of adversarial code. [2][5]

### Human arbitration is implemented

One registry guard checks admission/limits; composed batch/workflow steps re-enter it. Per-session calls are serialized. Stop checks and input-release coordination exist; takeover queues agent calls. The stop response warns that part of an action may already have happened. These are meaningful controls, not per-action approvals, rollback or exactly-once effects. Stopping input does not freeze apps, undo submissions or revoke established connections. [3][6]

### Policies are cooperative guardrails

The loopback HTTP proxy checks the request-target host before DNS/connect, including CONNECT destinations. Chromium uses it with loopback bypass disabled, QUIC disabled and restrictive WebRTC UDP policy. Known password-manager windows are vetted before mapping and killed; launch/input rules check app identity/name. [5][7]

Other programs can ignore proxy variables; same-user apps can alter limits; unknown password-manager names/app IDs evade the fixed blocklist. Site rules cover subdomains and any port. Established CONNECT tunnels survive policy changes. Resolved IPs are not generally excluded for private/loopback ranges, so hostname policy is not an SSRF/network boundary. The reviewed proxy handler has no per-client authentication: loopback is not per-UID isolation on a shared host. MCP/control Unix sockets rely on filesystem permissions, not independently authenticated agent identities. There is no supplied remote MCP HTTP endpoint; CORS is not the relevant protection. [2][7][8]

Timed allow rules expire to unrestricted operation, not deny-all. Read-only protects desktop input, not all disk mutation: controls/read_screen are look operations, while save/forget-workflow use Effect::Unchecked. The design text saying only screenshot is read-only is stale relative to code. [2][3]

## Privacy and Secrets

“No account/no telemetry” is narrower than “nothing leaves your machine”: the README says the client can send screenshots to its model provider; browsers/apps access the network. Page/accessibility content can prompt-inject the agent. No local guard infers whether typing into a terminal, payment form or delete dialog is authorized. [1][2]

Action logging redacts typed arguments to lengths; screenshot logging is opt-in and retention defaults to three days. However, recording retains up to 1,000 actions with **unredacted arguments in memory** and small target image patches. Saving a workflow turns typed text/URLs into inputs by default; explicitly fixed values are written literally, while declared secrets remain required inputs. Other action arguments and reference patches require review before persistence. “Typed text is never stored” describes the action log, not every memory/persistence path. Named profiles deliberately retain cookies/authenticated state; fresh profiles are default. [9]

Accessibility skips known password fields and known vault applications are blocked, but this is not general secret detection or pixel redaction. Plain-text secrets in editors, terminals, websites or command output remain possible. Clipboard sharing is limited to takeover by design, itself a deliberate information transfer. [2][4][7]

## Architecture, Budgets and Recovery

The domain/ports/adapters/tools split and pure lifecycle functions make rules inspectable. Workspace lints forbid project unsafe code and deny several panic/placeholder patterns; this does not audit dependencies. TLA+ models cover lifecycle, stop, takeover, notices, profiles and limits. Models check modeled rules, not the entire running compositor/OS. [6][10]

Concrete bounds include 50 batch steps, 1,000 recorded steps, 64 MiB screen replies, 10-second screen startup/answer deadlines, 20-second browser-load waits, and accessibility limits of 500 nodes, depth 32, 16 KiB text and a three-second walk deadline. App output tails retain 2,000 bytes. Proxy heads are capped at 64 KiB with 30-second header/connect budgets. [4][5][7][9][11]

These are not aggregate resource controls. Four is the **live-view** cap, not an agent/session cap. The owner uses an unbounded channel; session/proxy accept paths spawn tasks without a visible aggregate semaphore. CONNECT copying has no lifetime/byte ceiling there. Generated systemd units set no explicit CPUQuota, MemoryMax or TasksMax. No RAM/CPU/latency benchmark was reproduced. Screen size is currently a compile-time 1280×800 constant, despite design prose describing configurability. [5][7][8][11]

Disconnect cancels session work and triggers teardown; protocol failure kills the screen process group. Cleanup also scans processes for the screen’s inherited runtime-directory marker to catch ordinary detached children. This is pragmatic recovery, not an adversarial process cage: an escaping process can change its marker. Saved-profile browsers get bounded graceful-close time; daemon shutdown has bounded grace periods. Systemd can restart the service, not restore a durable task checkpoint. Re-observe after interruption rather than repeating possibly completed external actions. [5][6][8]

## Hyprland / Wayland and Self-Hosting Notes

- Linux x86-64/ARM64 and systemd are documented targets. README reports Hyprland 0.57.2 testing; architecture notes mention 0.56/0.57 on Apple Silicon Linux, not macOS. [1][2]
- Host Hyprland supplies live views/watch integration and fallback notice; headless agent screens do not require that integration. GNOME/KDE live-view parity is unestablished. [2]
- X11-only apps are unsupported: no X server is provided. Chromium-family browsers are supported for open_url, not arbitrary Firefox integration. Native toolkit/graphics compatibility needs machine-specific validation. [2][5]
- Installer changes user binaries, systemd socket/service and client registrations without sudo. Update/uninstall and recovery now exist. The checked-in bootstrap downloads/extracts binaries and executes their version command without a separate checksum/signature gate; HTTPS/release-account trust is not artifact attestation. The hosted bootstrap was not executed or independently audited. [12]
- Evaluate under a dedicated low-privilege OS user or disposable VM with no valuable data/tokens. Prefer browser-specific automation when desktop access is unnecessary. Separate HOME, user-service installation and site allowlists are not sandboxing.

## Maturity and Verification

Anonymous metadata retrieved 2026-12-16 UTC reported 29 stars, 3 forks, 7 open issues and last push 2026-12-15 22:42:35 UTC. v1.5.1 matches the checked-out commit and workspace/plugin versions. Popularity is not quality proof. Open reports include possible negative-size surface-damage crashes in debug builds (#146), missing GPU-startup-probe coverage (#148), and no-network follow-ups (#163); these are upstream reports, not reproduced findings. [13]

Tests now span lifecycle, input isolation, limits/proxy, privacy, profiles, takeover, install/update and accessibility. Rust CI defines locked tests, formatting and Clippy on x86-64/ARM64, but rust.yml is manual-dispatch, not push/PR-triggered. The old ci.yml is also manual and runs Python tests. Binaries/TLA run on main pushes. The exact-head actions query returned successful binaries, TLA and tests-untouched-selftest runs, **not an exact-head Rust test run**. Those observations support only those specific conclusions. [10][14]

The live suite is separately gated, ignored by ordinary cargo test, requires authenticated Claude Code and can incur model charges. Its README describes nested fake host/Hyprland fixtures for views even when run on real hardware; it is not broad compositor compatibility proof. No live result was independently reproduced. [15]

**Actually verified:** anonymous eligibility, canonical prior-review comparison, release tag peeling, static code/doc/test/workflow inspection, and review-artifact citation/link/template/markup/redaction/diff checks. **Not verified:** compilation, runtime behavior, install/rollback correctness, real desktop delivery/capture, leak resistance, model task success, performance, dependency vulnerability status or end-to-end client compatibility. No source code ran.

## Comparison

| Option | Prefer when | Tradeoff |
|---|---|---|
| hypr-computer | Supervised native Wayland use without normal host-focus interference | Dedicated-screen UX; same-user authority remains |
| [Playwright](https://github.com/microsoft/playwright) | Browser-only work with DOM targeting | Deterministic locators; contexts are not OS isolation |
| [cua](https://github.com/trycua/cua) | Broader computer-use or VM-oriented environments | More orchestration; assess the selected backend boundary |
| [xdg-desktop-portal](https://github.com/flatpak/xdg-desktop-portal) designs | Compositor-mediated capture/remote-desktop consent | Different authority model, not a drop-in isolated-screen MCP server |

These are scope comparisons, not newly benchmarked replacements. The useful patterns are centralized admission for composed tools, pure lifecycle machines and headless rendering decoupled from live-view windows. No source extraction is needed.

## Evidence

Code/document links pin v1.5.1; metadata, issue and action pages are mutable observations retrieved 2026-12-16 UTC.

1. [README.md](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/README.md).
2. [docs/design.md](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/docs/design.md); [docs/how-it-works.md](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/docs/how-it-works.md).
3. [rust/crates/tools/src/registry.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/tools/src/registry.rs); [rust/crates/tools/src/save_workflow.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/tools/src/save_workflow.rs); [rust/crates/tools/src/forget_workflow.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/tools/src/forget_workflow.rs).
4. [rust/crates/screen/src/a11y.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/screen/src/a11y.rs); [rust/crates/screen/src/compositor/capture.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/screen/src/compositor/capture.rs).
5. [rust/crates/screen/src/launch.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/screen/src/launch.rs); [rust/crates/screen/src/browser.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/screen/src/browser.rs); [rust/crates/screen/src/process.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/screen/src/process.rs); [rust/crates/screen/src/strays.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/screen/src/strays.rs); [rust/crates/screen/src/lib.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/screen/src/lib.rs).
6. [rust/crates/domain/src/lifecycle.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/domain/src/lifecycle.rs); [rust/crates/daemon/src/owner/stops.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/daemon/src/owner/stops.rs).
7. [rust/crates/daemon/src/proxy.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/daemon/src/proxy.rs); [rust/crates/screen/src/compositor/vaults.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/screen/src/compositor/vaults.rs).
8. [rust/crates/daemon/src/listen.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/daemon/src/listen.rs); [rust/crates/daemon/src/serve.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/daemon/src/serve.rs).
9. [rust/crates/tools/src/type.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/tools/src/type.rs); [rust/crates/tools/src/recording.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/tools/src/recording.rs); [rust/crates/tools/src/workflow.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/tools/src/workflow.rs); [rust/crates/daemon/src/config.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/daemon/src/config.rs).
10. [rust/Cargo.toml](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/Cargo.toml); [.github/workflows/rust.yml](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/.github/workflows/rust.yml); [.github/workflows/tla.yml](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/.github/workflows/tla.yml); [specs/README.md](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/specs/README.md).
11. [rust/crates/tools/src/batch.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/tools/src/batch.rs); [rust/crates/daemon/src/owner.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/daemon/src/owner.rs); [rust/crates/domain/src/view.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/domain/src/view.rs).
12. [install.sh](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/install.sh); [rust/crates/cli/src/main.rs](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/rust/crates/cli/src/main.rs).
13. [Metadata](https://api.github.com/repos/malik-na/hypr-computer); [v1.5.1](https://github.com/malik-na/hypr-computer/releases/tag/v1.5.1); [issues](https://github.com/malik-na/hypr-computer/issues).
14. [.github/workflows/binaries.yml](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/.github/workflows/binaries.yml); [.github/workflows/ci.yml](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/.github/workflows/ci.yml); [exact-head binaries run](https://github.com/malik-na/hypr-computer/actions/runs/49665650076); [TLA run](https://github.com/malik-na/hypr-computer/actions/runs/49665650362).
15. [tests/live/README.md](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/tests/live/README.md).

---

**Attribution:** Naeem Malik / malik-na/hypr-computer, [MIT](https://github.com/malik-na/hypr-computer/blob/943d2a3332bb0a5674074736632e872db2f11cb7/LICENSE). Independent analysis; no implementation code redistributed.
