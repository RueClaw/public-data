# WSM (mxhm11cr/WSM)

**Repo:** https://github.com/mxhm11cr/WSM
**License:** Apache-2.0 for original code/documentation; bundled components and Apple software have separate terms.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** `92e4b99a743180aa0626fb4958c50ef61bf4d278` (main; release 0.2.6). Scope: README, performance/security/license documents, CMake/CI/tests, host runtime, compositor/streaming, guest provisioning, storage and updater.
**Verification:** Static source review only. No builds, source execution, installation, live API probes, accounts or downloads of runtime images. Anonymous GitHub metadata and HTTPS clone confirmed public eligibility.
**Stack:** C++20, Win32, CMake/MSVC, WebView2 HTML/JavaScript, QEMU/reims-vgpu, guest shell/Objective-C.
**What it is:** Windows Subsystem for macOS: a full virtualized macOS guest with individual app windows integrated into Windows, not a macOS API compatibility layer.

---

## Verdict

⚠️ **Interesting integration engineering; not a trustworthy production boundary yet.** WSM assembles substantial app-window, setup and resource-management plumbing around a macOS VM. The local control API lacks application authentication, drive sharing is broad and writable, and performance evidence remains developer-reported. Study or evaluate on a disposable, non-sensitive machine only after checking Apple's applicable licensing terms; do not treat it as a supported replacement for a Mac.

## What It Is

The WSL analogy describes desktop convenience, not implementation. WSM boots an x86-64 macOS environment, uses guest integration to discover/control applications, and presents their pixels through Windows windows. The README advertises Xcode, iOS Simulator, GarageBand, clipboard sharing, installer import and taskbar integration. Its own caveats say compatibility varies and AMD/ARM64 physical validation is limited. Windows on ARM64 runs the Windows x64 program under emulation and the x86-64 guest under QEMU TCG: this is not an ARM-native macOS guest. [1]

There is real implementation behind the demonstrations, but screenshots and videos are not a compatibility matrix. Neither Apple services such as iMessage/AirDrop nor arbitrary Mac applications are established as working. The roadmap explicitly distinguishes bundled apps from working online services. [1]

## Stack

| Layer | Tech |
|---|---|
| Manager and launchers | WebView2-hosted local HTML/JS, Win32 executables |
| Control plane | C++ daemon, loopback HTTP API, CLI and tray |
| Runtime | reims-ctl supervision, QEMU, QMP control, x86-64 macOS |
| Graphics/integration | reims-vgpu/Metal-to-Vulkan dependencies; VNC framebuffer capture, per-window cropping, Win32 compositor |
| Guest control | SSH/SCP, guest shell scripts, Objective-C agent |
| State | VM disk/config, JSON app registry, marker files and logs; no transactional database |

Build targets and dependency linkage are explicit in CMake; the live RuntimeHost delegates VM lifecycle to reims-ctl rather than making the separate core VmManager class a complete description of the running product. [2][3]

## Key Features

### App-window integration with practical fallbacks

WindowStreamer combines guest window discovery/control over SSH with a localhost RFB/VNC framebuffer, crops per-app content, tracks dirty rectangles, and retains clean window pixels to reduce overlapping-window artifacts. If VNC is unavailable, it falls back to QMP screendumps; the fallback comment describes roughly six frames per second when not typing. This is substantial integration work, but it remains streamed guest pixels rather than native Windows rendering of Mac APIs. [4]

### Setup and lifecycle orchestration

RuntimeHost detects VM state through verified process identity and QMP, handles pause/resume, blocks startup during setup, preserves stale PID records and has a targeted restart path for a known WHPX pause failure. Runtime setup and guest provisioning automate an account, SSH, autologin and maintenance privileges. These improve usability while expanding the trust placed in WSM and the guest. [3][8]

### Performance claims: plausible mechanism, insufficient reproducibility

The project reports approximately 60 fps, 31 ms median key-to-pixels, 29 ms click-to-pixels and 57 ms full-screen change for 0.2.6. The code's event-driven VNC path and wakeups support the direction of the optimization, not those measured numbers. The performance note does not supply a reproducible benchmark harness, raw samples, sample count, tail latencies or a sufficiently specified hardware/application matrix. Treat these as development measurements, not independently reproduced results or end-to-end guarantees. [4][5]

The advertised 40–60 minute SSD setup estimate and approximately 20 GB clean runtime do not describe peak disk needs. The earlier 82 versus 139 minute slower-machine setup comparison is a separate experiment. The reported 57% idle runtime CPU with a Simulator device open is not a low-overhead guarantee. [1][5]

## Architecture

Manager/CLI → loopback daemon → reims-ctl/QEMU and QMP → guest SSH/integration → framebuffer capture and Windows compositor. Parallel subsystems manage app metadata/shortcuts, WebDAV drive access, input/clipboard, updates and diagnostics. [2][3][4][6]

The decomposition into runtime, core, compositor and services is understandable. However, the daemon is approximately 1,700 lines and WindowStreamer approximately 2,400 lines at this revision; lifecycle, HTTP routing, OS process management and UI integration remain tightly coupled. Ad-hoc text/JSON handling and many state files make careful failure-path tests particularly important. These are maintainability observations, not proof of incorrect behavior. [4][6][11]

## Security, Privacy and Authority

**The control API is the principal deployment blocker.** It binds to loopback, which prevents ordinary direct LAN access, but the request dispatch contains no application token/authentication or Origin validation and replies with wildcard CORS. It exposes state-changing operations including runtime control, sharing, app management and provisioning. This is not equivalent to a browser-safe authenticated local service. Local processes can reach it; browser-origin exposure depends on browser local-network protections and request behavior, which were not tested. Do not claim a demonstrated remote exploit from this static finding. [6]

A particularly consequential route starts a deletion workflow that stops QEMU processes by executable name before deleting the default VM. That is broader than the installation-aware process ownership checks used by normal shutdown. Templates are copied from the VM disk without a quiesce/snapshot guard in the route itself. Remove or strictly authorize destructive/debug routes, and use installation-specific process ownership throughout. [6: destructive paths]

**Drive sharing intentionally crosses the VM boundary.** The daemon enables sharing unless a disable marker exists and stores a persistent random 32-hex-character token. WebDAV binds to loopback, checks the token prefix, rejects dot segments/invalid path characters and limits concurrent clients to 32. Those are useful controls. But the path mapping covers Windows drive letters and supports PUT, recursive DELETE, MOVE and COPY with the daemon account's filesystem permissions: this is not a narrow read-only exchange folder. A compromised guest with the mounted token can affect accessible host files. Disable sharing for untrusted workloads; prefer an explicit allowlisted exchange directory. [7]

PUT truncates the destination directly rather than staging an atomic replacement, so interruption can leave a partial file. The server has a two-minute receive timeout and bounded line buffering, but no evident total upload/disk quota in the inspected body-writing path. Windows ACLs and available disk remain critical limits. [7]

**Guest convenience weakens isolation.** Offline provisioning grants the guest account passwordless unrestricted sudo and configures autologin/SSH. SSH calls disable host-key checking and discard known-host state. The private-key helper does attempt current-account ACL enforcement, verifies it, and falls back to a protected per-install profile copy—a good defensive detail. Runtime password handling deliberately avoids command-line transport and implements pending-change reconciliation, but keeps a locally readable saved password and reversible macOS autologin representation, not a hardware-backed secret vault. Treat runtime files and diagnostics as sensitive. [8][9][9: private key]

**The display parser trusts its local peer too much.** In the RFB handshake, a peer-supplied one-byte security-type count is read into a 64-byte stack buffer without a matching count bound; server name/cut-text lengths also drive allocations without a clear product-level ceiling. This is a static memory-safety/resource finding, not an exploit demonstration. Exposure requires a malicious or impersonated local display peer; validate lengths before reads/allocations and cap framebuffer dimensions. [4: RFB parser]

**Updater trust is centralized.** Updates use HTTPS GitHub release metadata, HTTPS-only redirects, download-size limits and a SHA-256 check when the release supplies a digest. The digest check is optional, and no independent publisher-signature verification is apparent in this installer path. It then launches a silent installer (or delegates to winget). A checksum from the same metadata source does not protect against a compromised release publisher. No installer was downloaded or its signature examined. [10]

No hosted WSM account is required by the inspected architecture, but setup/update downloads contact external providers and guest apps have their own network/account behavior. This review did not establish an exhaustive telemetry inventory or assess Apple Account safety. The security policy correctly warns that diagnostic redaction is incomplete. [1][10][13]

## Resource Limits, Persistence and Recovery

- **Compute:** settings accept 2–16 vCPUs within host availability and at least 4 GiB guest RAM, with a host-reserve calculation and 64 GiB ceiling. The reserve is a configuration heuristic, not a runtime resource isolation guarantee; the 4 GiB floor can still pressure small machines. Simulator guidance is at least 16 GB host RAM, 8 GB guest RAM and preferably six vCPUs. [5][6: resources]
- **Storage:** initial alternate-storage selection requires an empty local directory and about 59.7 GB available; it uses junctions and removes only created junctions on failure. It refuses to relocate an existing populated runtime. This is a setup-location feature, not a mature live migration system. [11: storage]
- **Idle:** the idle helper requires a running/ready desktop, no windows, no busy operation and over three quiet minutes. Pause/resume is not durable hibernation; the daemon comments distinguish pausing from shutting down to release memory. [3][12]
- **Durability:** the guest disk persists across ordinary WSM updates. The app registry truncates and rewrites its JSON file without atomic rename or journal; interrupted writes can lose metadata. Setup-resume markers/log interpretation, stale-PID preservation and password reconciliation cover specific failures, not end-to-end crash consistency. [1][3][9][11][12: resume]
- **Recovery recommendation:** shut down the guest and back up the VM disk plus configuration before changing versions or experimenting. Do not equate the exposed template-copy route with a validated live backup/restore procedure. No restore, crash or disk-full tests were run. [6: destructive paths]

## Dependencies, License and Redistribution

The checked LICENSE is Apache-2.0, with a NOTICE requiring preservation of applicable attribution and modification notices. This grants rights to original WSM code, not all packaged software, media, trademarks, macOS or third-party apps. [14][14: license][14: notice]

The third-party notice lists QEMU, reims-vgpu/metal2vulkan, maclator, rebar, WebView2, EDK2 and OpenCore, including some upstream commit references. It explicitly says those references do not prove which binaries every release contains and that the table is not a complete SBOM. GPL/LGPL corresponding-source/relinking obligations remain relevant to redistribution; WebView2 and firmware have their own terms. Packaging needs prepared runtime binaries/firmware beyond the native CI build. [1][14]

Downloading macOS from Apple does not itself establish permission to run it on arbitrary Windows hardware. Check the applicable Apple software license and deployment eligibility separately; WSM's Apache license cannot grant those rights. This review makes no legal-compliance determination and extracts no upstream source code. [14]

## Maturity and Verification

Anonymous GitHub metadata retrieved 2026-12-07 UTC showed 4,468 stars, 284 forks, 34 open issues (GitHub's combined issue/PR counter), and last push 2026-12-06T18:15:46Z. Latest release observed: v0.2.6, published 2026-12-06T18:24:15Z; the preceding releases were arriving daily. These indicate attention and rapid iteration, not reliability. [15][15: releases]

The exact reviewed SHA has a public CI run reported completed/success. Its workflow builds Windows native targets on windows-2022 with WebView2 SDK 1.0.4370.26 and runs five named headless tests: app sync, child processes, QMP input, QMP inheritance and runtime storage. Checkout is commit-pinned and credentials are not persisted. Additional core/fullscreen/recovery/installer tests exist, but are not all in that CI selection; some shell tests depend on a specifically located Bash. CI explicitly does not boot macOS or establish real app/device behavior. [16][16: tests][16: run]

**Actually verified here:** anonymous source eligibility; canonical-source deduplication; exact checkout revision; static source/document/CI inspection; artifact citation targets and line ranges; public-output redaction; template-only CSS/JS and HTML structure; task-only diff. **Not verified:** source execution, Windows compilation, runtime installation, hardware support, frame rate/latency, app compatibility, restore behavior, binary provenance, signatures, dynamic exploitability or full dependency audit. This is a new review, not a refresh of an existing canonical artifact.

## Comparison

| Aspect | WSM | Conventional QEMU/reims VM desktop | Actual Mac accessed remotely |
|---|---|---|---|
| Main value | Individual Windows app windows and setup/library integration | Direct VM controls with less desktop-integration machinery | Native Apple OS/hardware execution behind remote access |
| Cost/complexity | Significant guest disk/RAM and integration trust | Still a full guest; more manual setup | Requires access to suitable hardware and a remote-display path |
| Compatibility confidence | Project-specific, hardware/app dependent | Same guest/driver constraints; not automatically better | Preferable baseline for Mac development, though remote-display latency still matters |
| Security decision | Broad local API and host sharing need hardening | Sharing can be kept minimal; configuration still matters | Remote access must be secured; not automatically risk-free |

For learning about the mechanism, inspect the referenced reims-vgpu/QEMU upstreams rather than mistaking WSM for a wholly new virtualization stack. For dependable Xcode/device workflows, prefer eligible Apple hardware; for a disposable experiment, a conventional VM with explicit sharing boundaries is easier to reason about. These are architectural comparisons, not a benchmark or comprehensive audit of the alternatives. Upstream identities and their relationship to WSM are recorded in the exact-revision dependency notice. [14]

## Self-Hosting Notes

This is a Windows desktop runtime, not a containerized web service. The documented requirements include recent Windows, firmware virtualization and WHPX for accelerated x64, a Vulkan-capable GPU and substantial disk/RAM. ARM64 is the slower emulated route. Building original native code requires CMake 3.25+, C++20/MSVC and WebView2; producing a distributable requires additional runtime/firmware inputs. [1][2]

Before any future evaluation: establish licensing eligibility, use non-sensitive data, disable broad drive sharing, avoid Apple/production credentials, inspect the installer supply chain, and take a cold backup. Production adoption should wait for authenticated local control, bounded display parsing, narrower file authority, reproducible hardware/app benchmarks and demonstrated recovery tests.

## Evidence

All source links below are pinned to the reviewed commit; metadata and CI run links are time-specific observations rather than immutable source files.

[1]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/README.md
[2]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/CMakeLists.txt
[3]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/runtime_host.cpp#L35-L190
[4]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/window_streamer.cpp#L1237-L1640
[4: RFB parser]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/window_streamer.cpp#L1260-L1355
[5]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/docs/PERFORMANCE.md
[6]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/wsmd.cpp
[6: destructive paths]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/wsmd.cpp#L1445-L1510
[6: resources]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/wsmd.cpp#L1351-L1384
[7]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/webdav_server.cpp#L197-L590
[8]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-guest/provision/wsm-offline-setup.sh#L35-L160
[9]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/runtime_password.cpp
[9: private key]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/include/wsm/ssh_private_key.hpp
[10]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/updater.cpp
[11]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/app_registry.cpp#L249-L255
[11: storage]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/src/runtime_storage.cpp
[12]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/include/wsm/runtime_idle.hpp
[12: resume]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/src/wsm-runtime/include/wsm/setup_resume.hpp
[13]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/SECURITY.md
[14]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/THIRD_PARTY_NOTICES.md
[14: license]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/LICENSE
[14: notice]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/NOTICE
[15]: https://api.github.com/repos/mxhm11cr/WSM
[15: releases]: https://github.com/mxhm11cr/WSM/releases/tag/v0.2.6
[16]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/.github/workflows/ci.yml
[16: tests]: https://github.com/mxhm11cr/WSM/blob/92e4b99a743180aa0626fb4958c50ef61bf4d278/tests/CMakeLists.txt
[16: run]: https://github.com/mxhm11cr/WSM/actions/runs/47684151595

---

**Attribution:** mxhm11cr and WSM contributors, WSM; original source Apache-2.0 with separate third-party terms. Analysis only; no source code or project media reproduced.
