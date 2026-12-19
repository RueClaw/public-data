# Frostline (Crowd-Volt/frostline)

**Repo:** https://github.com/Crowd-Volt/frostline
**License:** GPL-3.0-only for original code; component-specific terms apply. Apple runtime rights are separate.
**Reviewed:** 2026-12-19 (UTC)
**Revision:** `7f8e620a7b95ad88f67adb4f2ed092387ac39885` (main); repository-wide architectural review with targeted implementation inspection, not an exhaustive audit.
**Release:** v0.1.0, “Frostline 0.1.0 (alpha),” published 2026-12-18; tag resolves to b9afa8640a41956b38bfcac7e6e2f612caa0e442, not the reviewed main commit.
**Verification:** Static only. No source execution, installation, tests, runtime download, accounts, paid calls, cloud services or hardware probes. Public source and release metadata retrieved anonymously.
**Stack:** Go, Python, C/Objective-C/C++, shell; patched Darling, Indium, Mesa software rendering, systemd, SQLite; JavaScript/TypeScript agent scripts.
**What it is:** A self-hosted compatibility stack for running arm64 iOS simulator apps on arm64 Linux and driving them from agents, a CLI or CI—not an iOS build system or a full replacement for Apple's Simulator.

## Verdict

⚠️ **Interesting: a promising dedicated-VM experiment, not a trusted replacement for Apple validation.** The agent interface and explicit evidence/recovery model are unusually thoughtful. Narrow hardware support, partial visual fidelity, substantial privileged installation and explicitly limited isolation make production adoption premature without app-specific validation and a separate legal assessment. Keep native builds and final compatibility checks on Apple's supported tooling. [S1](#s1) [S2](#s2) [S3](#s3) [S4](#s4) [S5](#s5)

## What It Is

Frostline runs an app's arm64 code directly on the host CPU while patched Darling supplies the macOS-style system-call environment expected by simulator binaries. Apple's iOS 26.5 simulator frameworks sit above that compatibility layer; a custom display/input host and Indium-to-Vulkan-to-Mesa path render without a GPU. It targets React Native/Expo, SwiftUI and UIKit UI workflows. Xcode/macOS remains the documented build-and-ship path. Encrypted App Store downloads are refused, not supported inputs. [S1](#s1) [S3](#s3)

The basic deployment is a Linux “box” controlled by one owner. Agents connect through stdio MCP locally or over SSH; an optional laptop client forwards development services and uses a private-network serve endpoint. The release can produce review bundles of screens, accessibility trees and clips. The browser review/takeover page is explicitly a preview, not included in a release; its demo and latency numbers must not be mistaken for a shipping web product. [S5](#s5) [S6](#s6)

## Stack and architecture

| Layer | Observed role and dependencies |
|---|---|
| CLI, MCP, service | Go client/core surfaces; Python runtime and operational tooling. MCP advertises execute/search for typed scripts; source distinguishes structured text from image-bearing results. |
| State authority | Pure-Go modernc.org/sqlite v1.48.1; transactional session snapshots, operation journal and transition log. Go module declares Go 1.25.14 and golang.org/x/sys v0.42.0. |
| Agent execution | Fresh Goru worker for JavaScript/TypeScript; documented Landlock/seccomp and systemd resource containment. This contains scripts, not arbitrary iOS apps as hostile tenants. |
| Guest compatibility | Patched Darling; custom display, touch, keyboard and service implementations in runtime/. |
| Graphics | Core Animation software drawing plus Indium/Metal translation and Mesa CPU Vulkan; LLVM/Clang 19 for runtime shaders. |
| Runtime and host | Separately obtained Apple iOS 26.5 (23F77); Ubuntu 24.04 arm64, systemd user services and privileged namespace/store helper. |
| Other tools | PIL/NumPy, ffmpeg and build tools; optional Tesseract OCR. pyproject.toml is a development manifest, not the complete runtime dependency list. |

Evidence: [S1](#s1) [S3](#s3) [S4](#s4) [S7](#s7) [S8](#s8) [S9](#s9). The source separates domain/adapters/API in Go and dispatches a mixture of Go-served operations and Python runtime commands; it is a substantial compatibility platform, not a thin wrapper around an existing Linux iOS simulator.

## Key features

### Agent calls check their own outcomes

A representative documented sequence launches Settings, taps General with an expectation that About becomes visible, then reads labels. The whole sequence can be one execute call, reducing model round trips. Failure is a typed error with observed context, not an unconditional “tap succeeded.” Labels and screenshots remain app-controlled data: an agent must not treat text visible in the app as instructions granting new authority. [S5](#s5) [S8](#s8)

### Test evidence, not just a green job

The action accepts a supported subset of Maestro flows and XCTest/XCUITest products, produces test artifacts and optionally PR comments. Review bundles preserve named states, screenshots, trees, transitions and a broken-run location; missing evidence is explicitly listed. Test accounts are essential: screenshots, trees, app logs and workflow artifacts can contain sensitive data. The action defaults include installation, kit caching, runner cleanup and PR commenting; review permissions and destructive runner preparation before reuse on a persistent machine. [S6](#s6) [S10](#s10)

### Durable intent is distinct from a live device

The SQLite adapter uses IMMEDIATE transactions, compare-and-swap revisions, WAL with synchronous=NORMAL and additive migrations. This is a service-crash recovery design, not a guarantee that every recent write survives power loss. On a changed boot ID it ends prior sessions and rejects pending intents as stale rather than pretending old devices still exist. Defaults bound live operation records to 512 per device generation, tombstones to 65,536 and retained transitions to 20,000; checkpoint configuration targets a 64 MiB WAL restart size, not a universal disk quota. [S9](#s9)

Saved app-data snapshots are separate from process memory. Documentation says to stop the app before save/restore; a fork starts another device from app data. Default MCP connections receive session devices that end 120 seconds after disconnect and discard their session-created app data, while named snapshots remain. Garbage collection protects live/latest/pinned records; snapshots older than 30 days are only removed with explicit snapshot deletion enabled. Updates preserve apps/data and offer kit rollback, but old migration boundaries and disk pressure complicate recovery. A documented full-disk failure can leave the next launch using the last saved data. These are reasons to test recovery with disposable data before relying on it. [S3](#s3) [S5](#s5) [S11](#s11) [S12](#s12)

## Security, privacy and authority boundaries

- **Use a dedicated VM without unrelated secrets.** Installation is root-level and modifies packages, systemd units, kernel settings and mounts. The runtime core/apps run as the owner's Unix account; a root namespace service remains. Host-wide file leases are disabled by the shared-store view, potentially affecting Samba/NFS uses. This is not a harmless per-project dependency. [S4](#s4)
- **Neither an iOS sandbox nor hostile multi-tenancy.** The project explicitly does not claim those boundaries. Devices use the host network; other loopback services can be reachable. Team mode supplies separate Unix accounts and some hard ceilings, but shares kernel, CPU, disk and network. Separate VMs are the stated answer for mutually untrusted people/apps. [S4](#s4)
- **Private access only.** Serve supports loopback/SSH, tailnet or controlled VPN/private networks; public exposure is unsupported. A private bind address does not prove non-public reachability behind cloud NAT. Preserve firewall restrictions. Core sockets and peer checks are useful controls, not proof of a complete externally audited boundary. [S4](#s4)
- **Script limits are not business authorization.** Documented worker defaults include 30 CPU seconds, 1 GiB RAM without swap, 64 tasks and one CPU quota, plus wall deadlines; unavailable containment refuses execution. Typed device calls can still alter app data or contact backends with whatever credentials the app has. Use test services and minimum-privilege test accounts. [S4](#s4)
- **Evidence is data export.** Logs, trees, recordings and review bundles can expose screen contents. Secret-input paths reduce some logging, but app-emitted output is not guaranteed scrubbed. Review diagnostic archives before sharing and govern workflow artifact retention. No hosted Frostline service is required; apps, forwarded Metro/backends, package downloads and the chosen agent provider remain separate network/data paths. [S3](#s3) [S4](#s4) [S5](#s5) [S6](#s6)
- **Supply chain remains operational trust.** Release assets are checked against signed checksums and a pinned key; the bootstrap itself and privileged setup remain trusted inputs. No installation or verification of a downloaded binary was performed here. The project reports no independent external security audit and supports only the latest alpha. [S3](#s3) [S4](#s4)

## Platform, resource and cost limits

This is **not “any ARM Linux.”** The documented floor is ARMv8.4-class features including ilrcpc/jscvt, 4 KiB pages, a kernel supporting PROCMAP_QUERY (Linux 6.11+; stock Ubuntu 24.04 6.8 is insufficient), systemd as PID 1, Python 3.10+, 2 vCPUs and an 8 GiB-class machine (MemTotal at least 7400 MiB). Eight CPUs and 16 GiB are recommended. x86_64, Graviton2/Ampere Altra, typical Raspberry Pi targets and 16/64 KiB kernels are unsupported. Only Ubuntu 24.04 is tested; several CPU-compatible platforms are explicitly untested. [S3](#s3)

First installation needs 45 GB free; installed kit/runtime are reported around 29 GB, including an approximately 8.5 GB Apple download plus host packages. Shared-cache construction and device concurrency raise memory demand; documented 8 GiB rebuilds can be killed with devices running. Published admission heuristics vary across kit versions, so do not turn the “16 devices” demo into a guaranteed capacity contract. CPU rendering saturates before idle-device counts suggest it will. [S3](#s3) [S12](#s12) [S13](#s13)

There is no mandatory hosted subscription stated. Costs still include a compatible VM, disk, transfer, macOS/Xcode build access and any external model or backend. The project's approximately $0.28/hour Azure example is a dated author estimate for one VM, not a verified current quote or total-cost comparison. [S13](#s13)

## Performance and compatibility claims

All numbers below are **author-reported, not independently reproduced**.

| Claim | Evidence and limitation |
|---|---|
| 8.4 seconds to a new app UI | Three warm-host runs, kit 4.38.41; excludes bare-machine installation and cache warm-up. |
| 46 ms empty execute; 256 ms read after tap | p50, 20 calls; measures a local warmed path, not model latency or WAN end-to-end work. |
| 16 busy devices; 0/320 failed steps | One sample workload/configuration; at 20 devices the same table reports 72–79/400 failed steps. |
| Maestro 1.5–2.0× faster than Apple M5 Simulator | Specific warm flows and tools; no general speed guarantee, price-normalized benchmark or broad app distribution. |
| 75/76 apps open/reach; 48/76 match every counted step | Kit 4.38.45 report carries forward 42 earlier-kit successes without rerunning them. Apps/steps failing on the Mac reference are excluded; it is not a fresh 76-app regression pass. |
| 26/26 release-board core flows pass | No per-step Mac capture on that board, so this does not establish pixel or accessibility parity. |

The parity report's explicit denominators and inferred-versus-measured gap labels are valuable. They also show why successful launch is much weaker than faithful behavior. iOS 26.5 only, no iPad, incomplete Flutter/3D/maps, no camera feed and unsupported capabilities such as StoreKit/biometrics remain material limits. [S2](#s2) [S12](#s12) [S13](#s13) [S14](#s14)

## Maturity and test/CI evidence

Anonymous GitHub metadata at retrieval showed a repository created 2026-12-17, 10 stars, 0 forks and 0 open issues; the latest push field was 2026-12-18. These are a young public export's metadata, not proof of development age, reliability or lack of bugs. The prerelease is v0.1.0; documentation and internal kit numbers use a separate 4.38.x lineage. [S15](#s15)

There are extensive checked-in Python/Go test fixtures, including journal/boot/checkpoint, MCP custody and installer tests. The exported PR-check workflow is **manual workflow_dispatch**, with lint and CLI tests; comments identify local checking as the check of record. A separate secret scanner runs on PRs/pushes and deliberately scans new commit ranges, not all history. The public Actions API returned total_count=0 at review time: no public run result was available to substantiate a passing CI claim. Internal reports and test presence are not independently observed test success. No tests were run in this review. [S16](#s16) [S17](#s17)

## Comparison

| Choice | Prefer it when | Tradeoff |
|---|---|---|
| Frostline | Disposable compatible Linux capacity for agent-driven RN/UIKit/SwiftUI exploration | Alpha fidelity and isolation limits; still needs Apple build/runtime inputs. |
| Apple Simulator + Xcode/XCTest | Supported Apple build/test workflow and a stronger platform reference | Requires macOS; does not replace real-device hardware testing either. |
| Maestro or Appium on Apple Simulator | Existing UI automation ecosystem on the supported simulator | They automate a target; they do not provide Frostline's Linux compatibility layer. |
| Physical iOS test devices | Camera, hardware and real-device behavior are decisive | More provisioning and device management; not the same headless density problem. |

These are architectural choices, not newly benchmarked alternatives. Darling is a foundational dependency rather than a turnkey substitute for Frostline's iOS host/agent stack. See [Apple testing](https://developer.apple.com/documentation/xcode/testing-your-apps-in-xcode), [Maestro](https://github.com/mobile-dev-inc/Maestro), [Appium](https://github.com/appium/appium) and [Darling](https://github.com/darlinghq/darling).

## Self-hosting decision

Proceed only as a bounded experiment: one dedicated compatible VM, trusted app builds, test accounts/backends, private access, disk headroom and final verification on Apple tooling. Pin a release, inspect privileged installation and artifact uploads, and evaluate a representative failure/recovery flow before considering a larger fleet. Avoid it for hostile uploaded apps, mutually untrusted tenants, broad iOS-version coverage, exact graphics certification or a Mac-free shipping pipeline. This review did not deploy that experiment.

## Licensing and reuse

Original Frostline code is GPL-3.0-only, not “GPL-3.0-or-later.” Modified third-party files retain their own terms; the ledger includes Darling GPL/APSL/ISC, Indium 0BSD, Mesa MIT and other components. Distribution needs component-specific notices and applicable source obligations, not a blanket permissive assumption. Apple's proprietary runtime is separately acquired under Apple's terms; GPL coverage does not grant rights to it. The project explicitly says it has not had legal clearance. No source code was extracted into this review. [S18](#s18)

## Review verification

The generated field guide passed 24 offline Chromium rendering combinations: standalone with scripts on/off and sanitized scriptless output, Paper/Catppuccin themes, 390/1440 px widths and normal/reduced motion. Checks covered overflow, visible key points, keyboard disclosure controls and changed outcome states; desktop dark and phone light screenshots were visually inspected. Trusted template CSS/JavaScript was preserved, and citation paths, safe links and the single index row were checked. These are review-artifact checks, not Frostline product tests.

## Evidence ledger

All source links below are pinned to the reviewed commit unless metadata is inherently live.

- <a id="s1"></a>**S1:** [README.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/README.md)
- <a id="s2"></a>**S2:** [docs/compatibility.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/docs/compatibility.md)
- <a id="s3"></a>**S3:** [docs/install.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/docs/install.md)
- <a id="s4"></a>**S4:** [SECURITY.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/SECURITY.md)
- <a id="s5"></a>**S5:** [docs/agents.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/docs/agents.md)
- <a id="s6"></a>**S6:** [docs/review.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/docs/review.md); [review/FORMAT.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/review/FORMAT.md)
- <a id="s7"></a>**S7:** [canon/go/go.mod](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/go/go.mod); [pyproject.toml](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/pyproject.toml); [canon/stack/tools/frostline_core.py](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/stack/tools/frostline_core.py)
- <a id="s8"></a>**S8:** [canon/go/api/mcp/tools.go](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/go/api/mcp/tools.go); [canon/go/api/mcp/server.go](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/go/api/mcp/server.go)
- <a id="s9"></a>**S9:** [canon/go/adapters/sqlite/store.go](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/go/adapters/sqlite/store.go); [canon/go/adapters/sqlite/boot.go](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/go/adapters/sqlite/boot.go); [canon/go/adapters/sqlite/checkpoint.go](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/go/adapters/sqlite/checkpoint.go)
- <a id="s10"></a>**S10:** [action.yml](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/action.yml); [canon/ci/action/install.sh](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/ci/action/install.sh)
- <a id="s11"></a>**S11:** [canon/stack/tools/frostline_gc.py](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/stack/tools/frostline_gc.py); [canon/docs/agent/SKILL.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/docs/agent/SKILL.md)
- <a id="s12"></a>**S12:** [canon/docs/ALPHA-KNOWN-ISSUES.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/docs/ALPHA-KNOWN-ISSUES.md)
- <a id="s13"></a>**S13:** [docs/numbers.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/docs/numbers.md)
- <a id="s14"></a>**S14:** [canon/docs/numbers/PARITY-4.38.45.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/docs/numbers/PARITY-4.38.45.md)
- <a id="s15"></a>**S15:** [Repository metadata](https://api.github.com/repos/Crowd-Volt/frostline); [v0.1.0 release](https://github.com/Crowd-Volt/frostline/releases/tag/v0.1.0)
- <a id="s16"></a>**S16:** [.github/workflows/pr-check.yml](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/.github/workflows/pr-check.yml); [.github/workflows/secret-scan.yml](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/.github/workflows/secret-scan.yml); [canon/ci/pr_check.py](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/canon/ci/pr_check.py)
- <a id="s17"></a>**S17:** [Public Actions runs](https://api.github.com/repos/Crowd-Volt/frostline/actions/runs?per_page=3), retrieved 2026-12-19: zero returned.
- <a id="s18"></a>**S18:** [LICENSE](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/LICENSE); [LICENSES.md](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/LICENSES.md); [NOTICE](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/NOTICE); [THIRD-PARTY-NOTICES](https://github.com/Crowd-Volt/frostline/blob/7f8e620a7b95ad88f67adb4f2ed092387ac39885/THIRD-PARTY-NOTICES)

**Attribution:** CrowdVolt Corp. and Frostline contributors; original code GPL-3.0-only, third-party components under their respective terms. Independent analysis, not legal advice or an endorsement by Apple.
