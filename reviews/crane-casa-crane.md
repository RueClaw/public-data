# Crane (crane-casa/crane)

**Repo:** https://github.com/crane-casa/crane
**License:** MIT, copyright Brian Cardarella; bundled and translated components carry additional BSD, Apache-2.0 and other notices.
**Reviewed:** 2026-12-18 (UTC)
**Revision:** e23fab0d38b24ddd040d5bdd4a862df74fc9392e — main, package 0.2.0-dev; static scope: README, manifests, licensing, CLI/MCP/CDP, browser/profile/storage/layout modules, representative tests and workflows.
**Release context:** v0.1.0, published 2026-12-15, resolves to 1ca8672a7522843b620b2bc8cc97b00d7249e4c1; it is not the reviewed main snapshot. Nightly-2026-12-18 was also publicly listed.
**Verification:** Static source and anonymous public metadata only. No source installation, compilation, tests, services, account login, benchmark or security probe performed.
**Stack:** Zig, V8 15.7.112.43, generated WebIDL, libcurl/BoringSSL/nghttp2, SQLite; native CDP and MCP.
**What it is:** A headless web-platform implementation for browser automation, content extraction and embedding—not the similarly named container-image CLI or Nix build library.

## Verdict

⚠️ **Interesting: pilot for non-visual automation, not a drop-in Chromium or security boundary.** Crane combines a substantial web platform with direct MCP/CDP access and clear engine/platform interfaces. Its first stable release is only days old, main adds approximate geometry and extraction beyond that release, and the impressive compatibility and memory numbers remain publisher measurements. Use isolated, bounded pilots with representative sites; retain Chromium for visual correctness and production fallback. [Overview][overview] [layout][layout]

## What It Is

Crane supplies DOM, parsing, CSS cascade/computed style, Fetch, workers, storage and accessibility around V8 rather than wrapping an installed Chrome. It exposes a daemon, an MCP stdio mode, CDP automation and Zig/C embedding; WebDriver is a separate source-built target. This is useful where the desired result is page state or content rather than pixels. [Overview][overview] [CLI][cli]

Release and branch must be kept separate: v0.1.0 intentionally lacks layout and pixel rendering. Reviewed main implements approximate layout, plus HTML/Markdown/link dumps and MCP content tools. The layout source explicitly approximates flex, grid, positioning, floats and tables; scrolling/transforms are later phases. Older “no layout” wording in the MCP guide is not a complete description of main. Neither approximation nor a high WPT pass percentage establishes screenshot fidelity or real-site equivalence. [MCP][mcp] [layout][layout]

## Stack

| Layer | Technology and role |
|---|---|
| Platform implementation | Zig specification algorithms, DOM/CSS/HTML modules and generated WebIDL interfaces/implementations |
| JavaScript | Pinned V8 with ICU; separate engine protocol and V8 adapter |
| Network | libcurl with pinned forks/dependencies, BoringSSL, nghttp2, compression libraries |
| State | In-memory default; optional SQLite profile stores and asynchronous storage sequence |
| Control | CDP, built-in MCP HTTP/stdio, WebDriver target, Zig and C APIs |
| Geometry | Main-only approximate HTML layout behind platform capability; not a pixel renderer |

Evidence: [manifest][manifest], [architecture overview][overview], [instances][instances], [SQLite][sqlite].

## Key Features

### Direct agent interface, with meaningful defaults

MCP stdio opens no listener unless separately requested. The ordinary daemon enables CDP and MCP on loopback. HTTP MCP requires a bearer token even on loopback, enforces Host/Origin checks, and requires TLS for non-loopback binds. Persistent token files are documented as owner-only; otherwise a fresh token is printed at startup. These are useful controls, not an authorization model for mutually untrusted agents sharing one browser. [MCP][mcp] [HTTP implementation][http]

### DOM extraction rather than screenshot interpretation

On main, dump mode opens no listener, waits for a chosen milestone/selector, then serializes live DOM to HTML, Markdown or links. JSON reports timeout and truncation separately. A 30-second default wait can end with partial content; HTTP 4xx/5xx becomes a failing exit only with the explicit flag. The MCP Markdown tool defaults to a 100,000-byte cap. Treat output as untrusted page data, including prompt-injection text, not agent instructions. [CLI][cli] [MCP][mcp]

### Explicit state ownership

The engine boundary keeps V8-specific calls out of general platform code; the platform boundary concentrates OS access. Browser/agent/tab/realm ownership and generated-interface boundaries are unusually well documented. Main's Profile can share cookies, storage, networking and workers among Browser renderers; these renderers are threads, not Chrome-style sandboxed processes. The older “two Browsers share nothing mutable” description is qualified by the newer explicit shared-Profile model. [Instances][instances] [renderer pool][pool]

## Architecture

A client request enters MCP/CDP, reaches browser targets and BrowserHost commands, and runs page work through a Browser's window-agent V8 isolate/event loop. Dedicated/shared/service worker agents use their own threads. DOM and generated WebIDL bindings connect script to Zig algorithms; network, file and storage operations cross the platform interface. Optional approximate layout reads a platform-facing tree/style source and retains node IDs, not core DOM pointers. [Instances][instances] [layout][layout]

For CDP-created tabs, the renderer pool chooses an idle renderer, otherwise creates one below its limit, otherwise places the tab on the least-populated renderer. The default cap is the smaller of a memory-derived 3–82 figure and max(4, logical processors). This caps renderer count per context, not total tabs, workers, process RSS or outbound traffic. [Pool][pool]

**Worked example:** An authorized crawler asks main to load a documentation page, wait for its article selector, then return Markdown. Scripts update the DOM; computed style filters hidden content; the dump returns text plus crawl metadata. If the article never appears before the deadline, partial text can still be emitted with a timeout indication. If the requirement changes to verifying whether an overlay intercepts a click, switch to a full renderer: approximate geometry and element-directed input are not adequate evidence for that visual assertion. [CLI][cli] [MCP][mcp] [layout][layout]

## Security, Privacy and Execution Authority

- **MCP authentication does not protect CDP.** The inspected CDP HTTP/upgrade path applies Host and Origin checks but no equivalent bearer check; clients without an Origin can connect. Local processes with socket access can drive it. Keep debugging endpoints private, prefer stdio/pipe where appropriate, and do not expose a shared daemon as a multi-tenant service. [CDP server][cdp] [HTTP helpers][cdp-http]
- **Tools have real authority.** Clients can evaluate JavaScript, navigate authenticated pages, submit inputs and read content. MCP file tools use canonicalized configured/client roots plus the OS temporary directory, with owner-only writes and a 64 MiB read ceiling. Client roots extend access; this is not a hostile-client confinement mechanism. File navigation and JavaScript evaluation are enabled by default in the inspected URL policy, separately from file-tool workspace checks. Do not treat “workspace” as a universal filesystem sandbox. [Paths][paths] [URL checks][url-check]
- **Egress needs a deployment boundary.** URL allow/block patterns cover attached page and worker requests, but no isolated network namespace or comprehensive deny-private-network default was established by this review. Use external egress restrictions and a low-privilege runtime for arbitrary URLs; same-origin policy controls reads, not every outbound side effect. No SSRF exploit was attempted or claimed. [URL policy][url-policy]
- **Memory hardening is not process isolation.** Per-Browser partitioned heaps and V8 defenses are valuable, but a pool of in-process renderer threads is not equivalent to Chromium's separate renderer-process security architecture. An independent containment audit remains necessary. [Instances][instances] [Pool][pool] [Security policy][security]
- **Local data stays sensitive.** Profiles contain cookies and web storage; console/navigation logs expose page data, and generated startup tokens may enter captured stderr. Crash uploads to Sentry are opt-in/off by default and described as narrowly filtered, but the local crash log is explicitly unfiltered and the crash banner includes the command line. Scrub reports manually despite broader reassurance in SECURITY.md. Disabled crash reporting does not stop ordinary page traffic or data sent to an external agent/model by its client. [Crash reporting][crash] [CLI][cli] [Security policy][security]

## Persistence and Recovery

Without a profile directory, browser stores are in memory. A profile directory persists localStorage, persistent cookies, IndexedDB, HTTP cache and Cache Storage through SQLite; sessionStorage, session cookies and tabs remain session state. An exclusive advisory directory lock is released by the kernel on process death. Shared Profiles own their writer/thread and flush on last release; nonshared Browsers flush on shutdown. [Instances][instances] [Store wiring][stores]

SQLite uses WAL and synchronous FULL; committed store transactions are designed to be durable on return. IndexedDB completion waits for storage writes, while localStorage/cookie updates are batched. Therefore a crash before a batch reaches SQLite can lose recent state even though SQLite itself is durable. A clean shutdown drains queued work; it is not a cross-store transaction, session replay system or proven backup strategy. Back up profiles only with a consistency-aware procedure, and test abrupt termination/restart separately before relying on recovery. [SQLite][sqlite] [Store wiring][stores]

## Resource and Cost Limits

No paid service or LLM key is required by the browser itself; CPU, RAM, disk, bandwidth and any external agent/model remain operational costs. Building is unusually heavyweight: the README warns that an unnamed build step can compile roughly nineteen artifacts at about 6 GB each and recommends a named target with two jobs. Do not interpret lower steady memory as lower CPU cost. [Overview][overview]

HTTP MCP defaults include 32 authenticated connections, 64 pending connections, 10-second initial authentication, 60-second request deadline, and 600 requests/token per 10 seconds. Those are transport limits, not a browser-work or monetary budget. BrowserConfig exposes an optional per-agent JavaScript memory limit (default engine-derived ceiling); it does not bound all native memory or all isolates in aggregate. Add an external wall-clock deadline, process/container memory and CPU limits, tab/worker concurrency controls and disk quotas. [HTTP][http] [Browser configuration][browser]

## Evidence, Tests and Maturity

| Evidence | What it establishes | What it does not establish |
|---|---|---|
| Release README: 1,908,694 / 1,916,839 WPT subtests, 99.58%; 98.9% excluding encoding, 96.1% mean per file | Publisher provides denominator and alternate aggregations | Independent replication, whole-web compatibility, or visual correctness |
| Gate: no worklist file crashes/times out/errors/passes zero; 408 documented exemptions | Explicit bounded release gate and exceptions | Every test passing; renderer/decoder cases are among exclusions |
| Linux performance round 19L: 6% of Chrome steady memory, 165% of its instructions (geometric means) | Claimed memory/CPU tradeoff, not universally faster | Latency, throughput, energy or production RSS for a new workload |
| MCP differential: 107/121 cases equal, 14 expected differences; 64/66 reference tools | A defined reference/version and disclosed differences | Complete semantic parity or identical interactions on every site |
| Main Test Suite workflow | Unit/integration/lints/codegen, browser tests, CDP-off and release-linkage/package checks are configured | Success at the reviewed SHA |

All numerical results above are **publisher claims at release context**, not this review's measurements or results for reviewed main. [README results][overview] [Published results](https://crane-casa.github.io/crane/) [Performance](https://crane-casa.github.io/crane/performance/) [MCP differential](https://crane-casa.github.io/crane/mcp/)

At inspection the exact-SHA [Test Suite run](https://github.com/crane-casa/crane/actions/runs/50255196602) was **in progress**, not green. Main tests run on a self-hosted Linux runner, triggered by main pushes/manual dispatch, not untrusted PRs. The WPT workflow is manual and defaults to a URL slice; do not confuse workflow existence with a fresh full sweep. WPT is a pinned fork submodule at a288d2e49ef2409fc27012769766fdc360f44df8. Representative profile-sharing, checkpoint, path-policy and transport test source exists; none was executed here. [CI][ci] [WPT workflow][wpt-ci] [Checkpoint test][checkpoint] [Submodule][submodule]

Anonymous repository metadata at retrieval showed 35 stars, 3 forks and 277 open issues (GitHub's aggregate can include PRs), with recent pushes; those are activity indicators, not quality scores. The contribution model directs reports to Discussions and does not accept PRs. Security policy supports 0.1.x until the next minor release and fixes nightlies in subsequent nightlies. This makes downstream maintenance expectations worth checking before adopting a fork. [Contribution policy][contributing] [Security policy][security]

## Comparison

| Option | Prefer when | Tradeoff versus Crane |
|---|---|---|
| [Playwright](https://github.com/microsoft/playwright) with Chromium | Real layout, screenshots, broad automation and mature browser behavior matter | Larger browser/runtime footprint; still requires secure deployment |
| [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Agent tooling should target a real Chrome instance | Node/browser processes instead of Crane's integrated server |
| [Lightpanda](https://github.com/lightpanda-io/browser) | Evaluating purpose-built non-visual CDP engines | Compare actual site/API coverage and costs; Crane's publisher comparison is not independent evidence |
| [jsdom](https://github.com/jsdom/jsdom) | Controlled Node-side DOM tests rather than full network browser semantics | Not a real rendering browser; different integration and compatibility surface |
| Crane | Non-visual extraction or embedded web-platform experiments benefit from native MCP/C/Zig | Young release, pinned toolchain, evolving main, approximation and containment qualifications |

These are functional fit comparisons, not head-to-head tests performed here.

## Self-Hosting Notes

Published binaries target macOS 13+ on Intel/Apple silicon and Linux glibc 2.31+ on x86_64/arm64. Other platforms require separate build validation. Source builds require exactly Zig 0.17.1-dev+77c319a0f0, pinned V8 15.7.112.43 with ICU and Python 3; a generic system V8 is not enough. The package minimum-version field is not the effective accepted compiler version. Avoid piping an unreviewed moving installer directly into a shell; pin and verify release artifacts and notices instead. No installation was performed. [Overview][overview] [Manifest][manifest] [Install guide][install]

For a pilot: select stable versus nightly explicitly; use a dedicated low-privilege environment without valuable host credentials; choose stdio or tightly confined endpoints; constrain egress and filesystem exposure; isolate profiles between trust domains; and validate representative navigation, auth, worker, timeout, storage and geometry cases against Chromium. Keep full-browser fallback. This is a recommendation, not a claim that these deployment controls ship automatically.

## Review Artifact Checks

The companion guide passed 24 offline render combinations: 390/1280-pixel widths, Paper/Catppuccin, normal/reduced motion, standalone scripted, standalone scriptless and sanitized modes. Checks covered visible key points, horizontal overflow and keyboard-operated details; representative screenshots were inspected. Trusted template CSS and JavaScript were preserved unchanged. Citation paths, placeholder removal and the single index row were checked. These are review-artifact checks, not Crane runtime tests.

## License and Reuse

The root MIT license permits commercial use/modification/distribution with its copyright and permission notice. THIRD_PARTY_NOTICES covers translated Chromium and chrome-devtools-mcp material as well as compiled dependencies; redistributors must preserve applicable additional notices and terms. MIT at the repository root does not erase those obligations. This review extracts no source code. [License][license] [Third-party terms][notices]

---

**Attribution:** crane-casa/crane; Brian Cardarella and contributors. MIT plus third-party terms. Public source and anonymous metadata retrieved 2026-12-18 UTC. Static, bounded review; not a security audit or deployment certification.

[overview]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/README.md
[manifest]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/build.zig.zon
[layout]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/platform/kit/html_layout/root.zig
[mcp]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/docs/mcp.md
[cli]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/docs/cli.md
[instances]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/docs/instances.md
[sqlite]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/platform/kit/sqlite/root.zig
[http]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/devtools/mcp/http.zig
[pool]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/browser/RendererPool.zig
[cdp]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/devtools/server.zig
[cdp-http]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/devtools/http.zig
[paths]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/devtools/mcp/paths.zig
[url-check]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/devtools/mcp/url_check.zig
[url-policy]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/devtools/mcp/url_policy.zig
[security]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/SECURITY.md
[crash]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/docs/crash-reports.md
[stores]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/browser/profile_stores.zig
[browser]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/src/browser/Browser.zig
[ci]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/.github/workflows/test.yml
[wpt-ci]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/.github/workflows/wpt.yml
[checkpoint]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/tests/html/conc1_profile_storage_checkpoint_test.zig
[submodule]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/.gitmodules
[contributing]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/CONTRIBUTING.md
[install]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/docs/install.md
[license]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/LICENSE
[notices]: https://github.com/crane-casa/crane/blob/e23fab0d38b24ddd040d5bdd4a862df74fc9392e/THIRD_PARTY_NOTICES.md
