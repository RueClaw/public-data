# Execute (disjukr/execute)

**Repo:** https://github.com/disjukr/execute
**License:** Mixed: original code MIT; kwemu GPL-2.0-or-later; Wine LGPL-2.1-or-later; distributed process.wasm GPL-3.0-only.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** `8f4144cf38e4528dd86b1f77fc8b879026e2a429`; repository-wide static sampling, focused on browser runtime, filesystem adapters, persistence, build and tests. Wine gitlink: `6a4bd25bb98dd0a840bef4a5ee8e8f4e07f3a987`.
**Verification:** Static only. No source execution, dependency installation, live application probes, accounts or paid calls; tests and builds were not run.
**Stack:** TypeScript/JavaScript, Solid 2, C, Zig/kwemu, Wine 11.23, WebAssembly memory64, Web Workers.
**What it is:** A browser desktop and embeddable runtime for Windows x86/x86-64 executables—not an AI command-execution service or a complete Windows virtual machine.

---

## Verdict

⚠️ **Interesting: a substantial browser compatibility experiment, not a hostile-code sandbox.** The Wine/kwemu split, shared-JIT workers and pluggable filesystem are genuinely useful architecture. Treat compatibility as application-specific, use disposable copies of files, and do not confuse browser containment with per-application file isolation or bounded resource use.

## What It Is

Execute loads PE binaries directly, emulates their machine instructions with kwemu, and supplies selected Windows services through Wine code compiled to Wasm and guest DLLs. The 32-bit path uses a WoW64 host; it does not boot a Windows installation. The top-level application now offers **Open folder**, obtaining a read/write directory handle; the library also supports a supplied in-memory or custom filesystem. ZIP/EXE unpacking code remains for legacy storage restoration and should not be mistaken for the current top-level import UI. [1][2][3]

The intended fit is browser-based access to selected older Windows applications or games, and experimentation with embedding a desktop in a Solid application. Broad Windows compatibility, arbitrary drivers, a complete Windows network stack, and malware-analysis safety are not established by this review.

## Stack

| Layer | Tech |
|-------|------|
| Desktop | Solid 2.0.4, TypeScript, Vite 8.4.1 |
| Execution | kwemu x86-to-Wasm translation; Wine 11.23; C/Zig |
| Concurrency | Worker per guest thread, shared memory, broker worker running Wine server |
| Storage | Filesystem adapter; linked local folders; IndexedDB; legacy OPFS copies |
| Build | Node 26.14.0, pnpm 12.26.0, Zig 0.16.0, Binaryen 130, WABT 1.0.41 as declared |
| Other dependencies | zip.js 2.25.1; WebAudio TinySynth ^1.1.3 |

Versions are manifest declarations, not locally verified installations or package-registry availability. A pnpm lockfile is present. [4]

## Key Features

### Direct PE loading and shared translation

The launcher reads an EXE from the adapter, selects extra i386 DLLs when appropriate, fetches runtime assets and compiles process.wasm. The broker manages process/thread endpoints, compiles hot-block Wasm once and broadcasts modules to that process’s workers. Wine server maintains guest handles and waits. This is a more targeted architecture than booting a complete PC OS, but the selected DLL/API surface still determines which applications work. [5][6]

### Windows-style files, not just read-only uploads

The host mediator implements creation modes, access flags, sharing violations, append and truncate. It checks handle ownership by PID and serializes operations by case-insensitive path across launches using the same adapter in one page. Failed adapter writes become Windows errors. These are meaningful correctness features, not an authorization policy assigning each EXE its own directory. [7]

### Desktop integration

The browser bridge handles windows, menus, keyboard/pointer input, canvas frames, audio and MIDI; guest titles/menu labels use textContent rather than HTML injection. Locale options cover Japanese, Korean, simplified and traditional Chinese; the library defaults to Japanese, while the top-level app defaults to Korean. This is a specific application surface, not evidence of universal browser or Windows API compatibility. [2][3][8]

## Architecture

The flow is: desktop → launcher → server worker → process/thread workers → process.wasm (Wine plus kwemu) → mediated filesystem and browser UI. Threads within a process share Wasm memory and translated code. Guest address translation/protection and host JavaScript imports sit between emulated instructions and browser capabilities. The memory-mapping coordinator uses atomics and reader/writer exclusion. [5][6][9]

### Execution and permission boundaries

**A linked folder is real write authority.** Open folder requests `readwrite`; host writes use createWritable and replace contents. There is no separate approval prompt for each guest write in this path. Browser permission to a directory therefore becomes permission for emulated applications to change reachable files there. Use copies, not valuable originals. [3][10]

**Process-group isolation is not filesystem isolation.** All desktop launches receive the same library.fileSystem. Its dispatcher selects a package by the numeric Import-N path, without receiving the originating EXE’s identity. The guest mediator restricts handle ownership and sharing but does not restrict opening paths to the launching package. Consequently another mounted package is not an application security boundary: a guest able to name its path can request access through the common adapter. This is a static trust-boundary finding, not a demonstrated exploit or browser sandbox escape. A custom embedder should expose only a narrow per-application adapter, preferably read-only. [3][7][11]

Path handling is reasonably deliberate: guest paths normalize dot segments and reject UNC/NUL inputs; folder/import validation rejects invalid Windows components, traversal-like trailing dots, case collisions, and ZIP links/encryption. Those measures protect path interpretation, not confidentiality between apps sharing the adapter. [10][12]

**Browser containment remains valuable but limited.** Wasm imports mediate file/UI/process operations; this is not a native host shell. However the page, its workers, runtime assets and dependencies remain trusted, including the locally loaded MIDI script. COOP/COEP enable shared memory; they do not certify malicious-binary safety. No upload/telemetry endpoint was identified in the inspected execution/storage paths; asset fetching is explicit. This is not a network audit, and a custom filesystem adapter can itself perform network I/O. There is no account/authentication layer to evaluate as a server service. [5][7][8]

### Resources and responsiveness

Each process memory declaration starts at 256 Wasm pages (16 MiB), with a declared maximum of 262,144 pages (16 GiB). This is a ceiling, **not** an upfront allocation or a promise the browser can provide that memory. Guest threads add workers; files, canvases, audio, translated code and JavaScript allocations consume additional memory outside that linear-memory ceiling. [13]

The worker loop checks approximately four-millisecond slice deadlines and services translation notifications; that is scheduling machinery, not a total CPU budget. No configurable overall wall-clock, aggregate memory or worker-count quota was identified in the reviewed host orchestration. Normal close requests are guest window messages; cancellation/reload and worker termination are stronger lifecycle controls. A guest can still monopolize resources or make the tab unusable without escaping the browser. [6][8][13]

The legacy unpacker checks 256 MiB input and declared aggregate uncompressed size, rejects collisions and requests ZIP signature checks. This limit does not apply to live linked-directory reads or runtime writes. Writes in guest-files construct complete replacement byte arrays, and the folder adapter copies again before writing: repeated small appends to large files can incur substantial copying and write amplification. No decompression-bomb resistance or peak-memory benchmark was performed. [7][10][12]

### Persistence and recovery

IndexedDB stores package metadata, retained directory handles and imported contents. On reload, denied handles appear as reconnect actions; permission must be requested again when needed. Legacy archive restoration commits converted contents and archive removal in one IndexedDB transaction. An origin-wide Web Lock coordinates orphan OPFS cleanup with folder registration, and version-change handling closes old database connections. These are thoughtful recovery details. [11]

They do not provide process checkpoints or crash-resumable execution: Restart reloads the page. The default memoryFileSystem survives launches only while its object survives, not reloads. Linked-folder writes persist to the real folder; imported contents depend on browser storage retention. Per-path serialization is a module-local WeakMap, not a cross-tab write lock, so the BroadcastChannel refresh mechanism is not cross-tab data-write serialization. No backup/export or multi-file atomic guest transaction guarantee was identified. Removing the last shortcut deletes stored imported contents/legacy OPFS copies, while linked external folder contents are not recursively deleted by that path. [2][3][7][11][14]

## Maturity, Tests and CI

Anonymous GitHub metadata on 2026-12-07 showed 39 stars and 3 forks; last push was 2026-12-06T16:51:26Z. The releases endpoint listed lib-v0.1.1, published 2026-12-06T16:46:37Z, while the checked source manifest still declares 0.1.0; release automation sets the package version from its tag. The issue listing included open issue #1, an opt-in shortcut auto-launch request. These are activity snapshots, not quality or support guarantees. [4][15]

There is real test code: loader failures, malformed sections, dependency attach order, memory pressure, guest access violations, window queues and input; separate file tests cover rejection, append, sharing and truncation. The desktop harness launches headless Chrome and exercises the compiled fixtures. Vendored kwemu has its own test sources. **None was run here.** [16]

The two checked workflows build/deploy the website and package/publish the library. Actions are SHA-pinned, checkout avoids persistent credentials, installs use the frozen lockfile, and npm publication requests OIDC. Neither workflow explicitly runs the runtime test suite or desktop test harness. Website build includes root TypeScript checking and an asset-existence check, which is weaker than runtime compatibility/security testing. No passing CI-run claim, dependency vulnerability audit, fuzzing result, performance measurement or compiled-package reproducibility claim is made. [17]

## License and Reuse

Do not label the delivered runtime simply MIT. LICENSE explicitly distinguishes original MIT code, GPL-2.0-or-later kwemu, Wine LGPL-2.1-or-later (subject to file notices), and Apache-2.0 TinySynth. The combined process.wasm is declared GPL-3.0-only, process-server.wasm LGPL-2.1-or-later. Build code copies component license texts into the distribution. Browser delivery of binaries still requires attention to applicable redistribution/source and notice obligations; consult the actual terms for the planned distribution, not GitHub’s generic license badge. This review copies no implementation code. [18]

## Comparison

| Aspect | Execute | Alternative |
|--------|---------|-------------|
| Browser execution architecture | Loads PE apps and selected Wine APIs directly | [v86](https://github.com/copy/v86) emulates a PC and boots an OS image; more OS machinery and different compatibility tradeoffs |
| Browser Wine approach | Native-to-Wasm selected Wine components plus kwemu | [Boxedwine](https://github.com/danoon2/Boxedwine) runs a 32-bit Linux Wine build through emulation; compare actual target apps, not architecture slogans |
| Desktop appearance | Executes original machine code | [98.js](https://github.com/1j01/98) recreates a desktop with web applications; simpler when original binaries are unnecessary |
| Production compatibility | Experimental browser subset, modern browser features required | Native Wine or a Windows VM is a more conventional starting point for established application workflows; native Wine alone is not a security sandbox |

The first three comparisons follow the project’s stated architectural distinctions and are not independent benchmarks of those alternatives. No alternative was installed or tested. [1]

## Self-Hosting Notes

This is primarily static asset hosting plus client-side execution, not a remote execution backend. Serve page and workers in a secure browser context with COOP `same-origin`, COEP `require-corp`, Wasm MIME type and same-origin runtime assets. Memory64/shared-memory support and directory-picker support materially narrow browser eligibility; the library’s supplied-file adapter is distinct from the app’s local-folder UI. The checked Vite and Vercel configurations set the isolation headers. [2][3][19]

A source build requires the pinned Wine submodule and declared native/Wasm toolchain, not only a JavaScript bundler. The review verified Wine’s VERSION and license at its exact public gitlink but did not recursively acquire or audit the entire Wine tree. For a pilot, host on a dedicated origin, use a read-only or isolated disposable adapter, back up data, limit concurrent launches externally, and test a named application/browser matrix before broader use. There is no evidence here that an arbitrary EXE will run safely or correctly.

## Evidence

All code links below pin the reviewed revision. Public source eligibility was verified with anonymous HTTPS repository metadata, clone and raw-file retrieval. Canonical review-index searches found no earlier review for this source/scope.

1. [README.md](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/README.md)
2. [lib/README.md](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/README.md)
3. [src/main.tsx](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/src/main.tsx)
4. [package.json](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/package.json); [lib/package.json](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/package.json); [mise.toml](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/mise.toml); [pnpm-lock.yaml](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/pnpm-lock.yaml)
5. [lib/browser/launch.ts#L71-L154](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/launch.ts#L71-L154)
6. [lib/browser/server-worker.js#L126-L235](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/server-worker.js#L126-L235)
7. [lib/browser/guest-files.ts#L53-L203](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/guest-files.ts#L53-L203)
8. [lib/browser/process-group.js#L54-L137](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/process-group.js#L54-L137); [lib/browser/process-group.js#L211-L432](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/process-group.js#L211-L432)
9. [lib/browser/threads.js](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/threads.js); [lib/process/memory.c](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/process/memory.c); [lib/process/core.c](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/process/core.c)
10. [src/folder-storage.ts#L19-L98](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/src/folder-storage.ts#L19-L98)
11. [src/library.ts#L48-L194](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/src/library.ts#L48-L194)
12. [src/imports.ts](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/src/imports.ts); [lib/browser/windows-path.ts](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/windows-path.ts)
13. [lib/browser/run.js#L89-L90](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/run.js#L89-L90); [lib/browser/run.js#L495-L517](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/run.js#L495-L517); [lib/process/process-memory.js](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/process/process-memory.js)
14. [lib/browser/file-system.ts](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/browser/file-system.ts)
15. [Repository metadata](https://api.github.com/repos/disjukr/execute); [releases](https://github.com/disjukr/execute/releases); [issue #1](https://github.com/disjukr/execute/issues/1)
16. [lib/tests/check.mjs](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/tests/check.mjs); [lib/tests/file-operations.mjs](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/tests/file-operations.mjs); [lib/tests/desktop.mjs](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/tests/desktop.mjs)
17. [.github/workflows/deploy.yml](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/.github/workflows/deploy.yml); [.github/workflows/publish-lib.yml](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/.github/workflows/publish-lib.yml); [lib/build.js](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/build.js)
18. [LICENSE](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/LICENSE); [lib/build.js#L98-L108](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/lib/build.js#L98-L108); [vendor/kwemu/LICENSE](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/vendor/kwemu/LICENSE)
19. [vite.config.ts](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/vite.config.ts); [vercel.json](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/vercel.json); [.gitmodules](https://github.com/disjukr/execute/blob/8f4144cf38e4528dd86b1f77fc8b879026e2a429/.gitmodules)
20. Wine gitlink: [VERSION](https://github.com/wine-mirror/wine/blob/6a4bd25bb98dd0a840bef4a5ee8e8f4e07f3a987/VERSION) and [LICENSE](https://github.com/wine-mirror/wine/blob/6a4bd25bb98dd0a840bef4a5ee8e8f4e07f3a987/LICENSE).

---

**Attribution:** disjukr/execute and its contributors; original code MIT, with GPL/LGPL/Apache component terms described above.
