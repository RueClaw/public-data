# tui (vercel-labs/tui)

**Repo:** https://github.com/vercel-labs/tui
**License:** Apache-2.0; preserve license, attribution and applicable notices; Unicode data has separate terms.
**Reviewed:** 2026-12-06 (UTC)
**Revision:** 809573f2d12855a9dd46a796ab5dbc9410018287; repository-wide static review focused on packages/tui/src, tests, documentation, manifests and CI.
**Release:** package 0.2.1; latest public release v0.2.1 published 2026-12-05, tag points to 8bf20ef18ee932edbcfd22ae6b8b0f75e0cab1fa (not the reviewed HEAD).
**Verification:** Static inspection only. No installation, source execution, tests, native builds, terminal sessions or live MCP probes performed.
**Stack:** TypeScript, Node.js ≥24, optional scriptc 0.5.0 native compilation; pnpm workspace.
**What it is:** An immediate-mode terminal UI library, not a Vercel deployment dashboard or AI agent framework. Developers supply a state-driven view; tui handles cells, terminal protocols, components and optional agent control.

---

## Verdict

⚠️ **Interesting — strong terminal engineering, but gate production and agent-enabled use.** The compact rendering/input stack and testable component model are worth a prototype. Experimental APIs, incomplete agent confidentiality boundaries and an agent-server shutdown gap make unattended or sensitive applications premature without application-level safeguards and platform testing. Native speed figures remain upstream claims, not results reproduced here.

## What It Is

The same TypeScript application can run under Node or be compiled through scriptc. The main package has no declared runtime dependencies; the native compiler and documentation application are separate dependency surfaces. This is a new 0.x experiment: the README explicitly anticipates breaking API changes before 1.0. [S1]

Its distinguishing combination is full-screen and inline UI, Unicode-aware drawing, reusable stateful primitives, headless tests and an optional MCP bridge exposing semantic components plus screen text. No account or paid service is required by the inspected library. The bridge is opt-in, not a default remote service. [S1, S2, S6]

## Stack

| Layer | Technology |
|---|---|
| Application | TypeScript view(frame), mutable app state, controlled/uncontrolled primitives |
| Rendering | Typed cell arrays, interned styles, previous-frame diffing, reusable byte buffer |
| Input | Incremental UTF-8/key parser, bracketed paste, mouse and kitty key events |
| Runtime | Node.js ≥24; optional scriptc native build with clang/linker |
| Automation | createTestApp; optional stdio MCP bridge over local Unix-style sockets |
| Persistence/auth | None built into the renderer; application owns data and permissions |

## Key Features

### Efficient rendering without a React runtime

The view redraws a cell grid; dirty scheduling and a previous-screen comparison reduce terminal output. Character/style/width arrays distinguish wide-character continuation cells and multi-code-point clusters. Styles are interned; the renderer reuses a byte buffer and supports color-depth negotiation. This is a clear architecture, not proof of the advertised performance ratios. [S2, S3]

### Components share behavior with tests and agents

Inputs, tables, listboxes, dialogs and scroll areas compose through primitive state, focus and change callbacks. Tab/Shift+Tab and dialog focus scoping are implemented. createTestApp drives the same app loop without a terminal, while agent changes carry a source marker and can pass through an allow callback. [S2, S6]

### Defensive terminal text handling

Normal cell writes map C0/DEL/C1 controls to visible replacements; setCell and setCluster also defend against control bytes. Hyperlink styles remove control characters before OSC 8 output, and tests cover malicious control-containing text and links. Markdown recursion is capped at 16 levels. These are meaningful defenses against terminal escape injection through supported drawing APIs. [S3, S4, S9]

## Architecture and Trust Boundaries

### Input and output are not a universal sanitizer

The incremental key reader separates bracketed paste from keystrokes and handles split paste terminators. Input submission requires an isolated Enter rather than treating pasted newlines as confirmation. Unknown CSI sequences are skipped, and several incomplete escape/reply buffers have limits; accumulated paste content itself is not capped. Treat huge or adversarial input as an application resource-budget concern. [S4]

OSC 8 URL cleaning strips controls but does not enforce an HTTP(S) scheme or trusted destination. Applications must validate link targets from untrusted Markdown; escape safety does not make a link safe to open. Explicit copy uses OSC 52 to write the terminal clipboard, including over SSH. Low-level terminal.write accepts raw bytes by design; bypassing the cell APIs bypasses their protections. No claim is made that all possible terminal attacks are prevented. [S3, S5]

### Agent confidentiality is narrower than the label suggests

**Static finding:** agent: "secret" redacts component state/items and recorded changes, but snapshot() independently returns app.screen() unchanged. Input.Field draws its value directly. A visibly rendered secret therefore remains observable in the screen portion of an agent snapshot; "hidden" suppresses registration, not screen text. The existing secret test checks component state, not comprehensive screen confidentiality. Do not treat these flags as a data-loss prevention boundary. Mask sensitive values at rendering time or omit the bridge entirely. [S6]

**Authority caveat:** createAgent defaults to allowing actions unless supplied a policy. agentServer requires an allow callback, but generic no-ref press/type requests reach it with empty component/ref fields. A component-only deny rule can fail to represent the effects of global keys or focused controls. Hidden registration likewise does not establish keyboard isolation. Authorize actual business operations in their callbacks, deny ambiguous generic actions where appropriate, and remember multi-step act is sequential, not transactional: earlier actions remain applied if a later step is refused. [S6]

The inspected transport uses a per-UID temporary directory with mode 0700 and socket mode 0600, not TCP or account authentication. It trusts the same OS user, and clients select the newest instance by socket mtime. No per-request token, length limit or response timeout appears in that transport. A connected same-user process can request snapshots; the action policy is not a read-consent gate. Snapshots sent onward by an MCP client inherit that client's privacy and model-provider risks. This is not a sandbox for application callbacks or a network-facing service. [S7]

### Lifecycle is strong for terminals, incomplete for the bridge

Terminal restoration covers exit, common termination signals and uncaught exceptions; it disables modes, shows the cursor and leaves the alternate screen. Suspend/resume reinstalls modes, replays size changes and invalidates the renderer. runApp clears animation timers and offers stop(), exit() and done(); an awaited done() lets unhandled Ctrl+C return control instead of immediately exiting. PTY-based signal tests are present. Hard kill and power loss cannot run cleanup. Host applications should also note that terminal signal/crash handling is process-global. [S2, S5, S9]

**Static finding:** listenForAgents returns a stop function, but agentServer.listen discards it, AppAgent.listen returns void, and runApp.release does not close the listener. Thus stopping an agent-enabled UI without exiting its process does not explicitly dispose of its socket server; it can remain listening and keep the process alive until exit. Review cleanup ownership before embedding repeated or long-lived app sessions. This follows the call graph; it was not reproduced at runtime. [S2, S7]

## Accessibility and Platform Compatibility

Keyboard focus, non-color text, Unicode 17 widths, NO_COLOR handling and plain output for non-TTY/TERM=dumb environments are positive foundations. Full-screen plain output emits the final frame rather than a continuous accessibility event stream; agent component metadata is not a screen-reader integration. No dedicated screen-reader conformance evidence was found in the inspected docs/tests. Test real assistive technology, Unicode/font behavior and keyboard-only workflows rather than equating terminal support with accessibility. [S2, S3, S5]

Images use kitty/Ghostty graphics capability checks, disabled inside tmux/screen; keyboard release tracking has a timed fallback where terminal protocols lack releases. CI runs JS checks on Ubuntu and native shards on macOS. This is not evidence of Windows parity, universal terminal compatibility, native Linux runtime validation or every terminal-multiplexer combination. POSIX signals and socket paths make the agent/job-control paths especially important to validate on target systems. [S2, S5, S7, S8]

## Maturity, Tests and Claims

Anonymous GitHub metadata retrieved 2026-12-06 showed 365 stars, 18 forks, zero open issues/PRs combined, and last push 2026-12-05T15:42:35Z. These are a time-specific snapshot, not reliability metrics. v0.2.0 and v0.2.1 were both published on December 5. [S10]

The repository contains cell/renderer/control-byte tests, split-input parsing tests, agent tests, headless app/component tests and real-PTY signal/recovery tests. CI declares typecheck, lint, formatting, unit tests, documentation checks/build and macOS native coverage/build shards. Public check-run metadata for the reviewed SHA reported check, docs and native successful. However, **Vercel Security Review failed because "Review did not complete" / "The security review stopped before it finished."** That is an incomplete review, not evidence of a discovered vulnerability or a security pass. Socket Security's project report was successful; neither replaces an audit. [S8–S10]

Upstream claims roughly 2 ms native startup, up to 80× faster first frame, 2.2 MB stripped binaries and much lower memory than Node. Benchmarks exist, but this review did not reproduce them, inspect every benchmark assumption, audit scriptc or verify published npm/native artifacts against source. No dependency-vulnerability or exploit-testing conclusion is offered. [S1]

## Comparison

| Option | Prefer it when | Tradeoff relative to tui |
|---|---|---|
| [Ink](https://github.com/vadimdemedes/ink) | React composition and its Node ecosystem fit the team | Different component/layout model; not tui's scriptc-first immediate-mode design |
| [Bubble Tea](https://github.com/charmbracelet/bubbletea) | Go binaries and an explicit update/view architecture fit deployment | Language switch; compare required components and terminal behavior directly |
| [Ratatui](https://github.com/ratatui/ratatui) | Rust control and widget-oriented terminal rendering are desirable | More Rust integration work; not a TypeScript authoring path |
| tui | TypeScript plus native compilation and semantic agent/testing hooks are central | Very early API and security/lifecycle integration duties |

These are architectural alternatives, not fresh security audits or comparative benchmarks. For an existing React/Go/Rust application, keep its established toolkit unless a measured requirement justifies migration.

## Self-Hosting Notes

This is an embedded library, not a server deployment. Start with a pinned version, a normal non-privileged process and the agent bridge disabled. Native packaging requires the compiler toolchain, whose support and supply chain need separate review. Validate interrupt/resize/suspend recovery and output fallbacks on actual supported terminals. Bound paste/document sizes and validate external links. Before enabling agents, fix disposal ownership, explicitly mask secrets in screen text, test policy against generic keys and enforce destructive-operation authorization in application code.

## License and Reuse

Apache-2.0 permits commercial reuse subject to its license, change-marking and attribution obligations, includes a patent grant with conditions, and grants no trademark license. THIRD_PARTY_NOTICES identifies Unicode 17 data under Unicode License v3 and documentation Geist fonts under SIL OFL 1.1. Package metadata agrees with Apache-2.0; published-package inclusion of all required notices was not verified. No source components were extracted in this review. [S11]

## Evidence

All source links below are pinned to the reviewed commit; GitHub API/check metadata is time-varying.

- **S1:** [README](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/README.md), [package manifest](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/package.json), [changelog](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/CHANGELOG.md).
- **S2:** [app loop, focus, scheduling and release](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/app/app.ts).
- **S3:** [cells](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/cells/cells.ts), [styles and hyperlink cleaning](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/cells/style.ts), [renderer](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/cells/renderer.ts).
- **S4:** [key reader](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/terminal/keys.ts), [Input drawing/submission](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/components/input.ts), [Markdown parser](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/markdown/markdown.ts).
- **S5:** [terminal binding, signals, plain mode and clipboard](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/terminal/terminal.ts).
- **S6:** [agent snapshots/actions](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/agent/agent.ts), [primitive registration](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/primitive/primitive.ts), [agent tests](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/test/agent.test.ts).
- **S7:** [socket and MCP bridge](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/src/agent/serve.ts).
- **S8:** [CI workflow](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/.github/workflows/ci.yml).
- **S9:** [test directory](https://github.com/vercel-labs/tui/tree/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/test), [PTY signal tests](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/packages/tui/test/signals.test.ts).
- **S10:** [public repository metadata](https://api.github.com/repos/vercel-labs/tui), [releases](https://github.com/vercel-labs/tui/releases), [commit checks](https://api.github.com/repos/vercel-labs/tui/commits/809573f2d12855a9dd46a796ab5dbc9410018287/check-runs), [incomplete security review](https://github.com/vercel-labs/tui/runs/145728947285).
- **S11:** [LICENSE](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/LICENSE), [third-party notices](https://github.com/vercel-labs/tui/blob/809573f2d12855a9dd46a796ab5dbc9410018287/THIRD_PARTY_NOTICES.md).

---

**Attribution:** Vercel Labs / vercel-labs/tui; Apache-2.0 with the third-party notices above. Independent static analysis, not an upstream endorsement or completed security audit.
