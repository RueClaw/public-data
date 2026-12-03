# Safe C and Safe C++ (safe-c-project/safe-c)

**Repo:** https://github.com/safe-c-project/safe-c
**License:** Apache-2.0 WITH LLVM-exception; retain applicable notices and audit bundled third-party terms.
**Reviewed:** 2026-12-03 (UTC)
**Revision:** `7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e`, main; commit dated 2026-12-03T06:59:28Z. Scope: Safe C/C++ driver, semantic and ownership enforcement, wrappers, headers/contracts, selected regressions, proof models, documentation and CI—not the entire LLVM monorepo.
**Verification:** Static source review only. Anonymous GitHub API/raw access and HTTPS clone succeeded. No installation, compiler execution, source tests, proof builds, benchmarks or playground probes.
**Stack:** C++ / LLVM–Clang / ClangIR–MLIR; C headers; Lean 4 models; shell and Bun/TypeScript test tooling.
**What it is:** Two experimental compiler modes that restrict and annotate C/C++ to reject memory and race hazards, with runtime traps for remaining checked operations. This is a substantial Clang fork, not the similarly named safe-string C libraries.

---

## Verdict

⚠️ **Interesting: credible enforcement work, not yet a production safety guarantee.** The ownership checker, strict C++ subset, explicit foreign-library contracts and regression corpus are real implementation, not just a proposal. But “as strong as Rust” is a project goal, not independently established equivalence: the compiler is unproved, trusted boundaries are broad, platform regressions are recent, and this exact revision has no successful observed CI result. Pilot on a small maintained component; do not replace an established security boundary with it. [1] [2] [3] [4] [5] [6] [7] [8] [9] [10]

## What It Is

Safe C adds ownership moves, restricted borrows, nullability, buffer counts and locking contracts to C. Safe C++ instead restricts standard C++20 ownership/container idioms and upgrades Clang lifetime diagnostics to errors. Both intend accepted checked programs to run safely or stop before memory corruption. The authors explicitly say neither has outside production adoption yet. [1] [2]

The attraction is incremental migration: annotate maintained C rather than rewrite it, or constrain C++ to an analyzable subset. Annotation compatibility and stock-library linkage ease integration, but do not make arbitrary existing code safe. Checker-only use omits generated bounds, null and integer traps. Compiling the same annotated source with an ordinary compiler likewise does not retain Safe C's guarantees. [2] [3]

## Stack

| Layer | Tech |
|-------|------|
| Compiler base | Apple's swiftlang/llvm-project lineage plus nullability-safety changes |
| C temporal analysis | ClangIR ownership analysis and AST/Sema rules |
| C spatial checks | Apple's bounds-safety plus generated checks |
| C++ enforcement | Strict semantic allowlist, Clang lifetime analysis, hardened libc++ |
| Interfaces | safec.h, safe-c-std, trusted safe-c-types overlays |
| Verification tooling | LLVM lit/FileCheck, shell, Bun corpus judges, Lean 4 models |
| Deployment | Local native toolchain; no application server/database/auth layer |

## Key Features

### 1. Temporal safety is implemented, but conditional

The CIR analyzer represents owners, dead values, static values and borrows, tracks parent/root relationships and invalidates borrows on ownership-changing operations. Unknown operations are intended to fail closed. Its frontend wrapper attaches to syntax-only and normal object/assembly/LLVM emission when CIR support and ownership checking are enabled. This is stronger than optional lint warnings. [4]

The normal driver enables ownership, but deliberately permits `-mllvm -safe-c-ownership=false`. A build with that migration switch is not evidence of use-after-free/double-free protection. Unsafe functions also bypass ownership; unsafe blocks have a narrower exception model. `_Unchecked` pointers and unsafe wrappers move responsibility to reviewers. [3] [4] [5]

### 2. Spatial and null safety need the generated program

C uses annotated counts and bounds-aware pointer handling, with runtime checks where static proof is unavailable. Null safety is not exclusively compile-time: the inspected regression explicitly expects a trap when loading a zero-filled non-null field. C++ depends on libc++ hardening; the Linux wrapper refuses normal builds without `-stdlib=libc++`, while allowing syntax-only checking. Running a checker and shipping a stock-compiler binary loses these dynamic protections. [2] [5] [6]

### 3. Race prevention is a restricted programming model

C restricts mutable globals to guarded, atomic, thread-local or constant forms; `_Send` jobs must own reachable memory rather than carry arbitrary borrows. The thread regression checks use-after-send, missing joins and unlocked access. C++ rejects mutable globals and other patterns its lifetime/allowlist combination cannot justify. These are substantive static restrictions, not a runtime race detector. [7] [8]

They do not establish deadlock freedom, starvation freedom, correct atomic protocols or general application correctness. The supplied pthread bridge contains unsafe implementations; its header documents that array-held handles require manual joins and overwriting a live handle can leak a thread. A failed spawn runs the job synchronously, changing latency/concurrency behavior without losing the job. [7]

### 4. Foreign contracts are part of the trusted computing base

A types overlay includes the real library header and uses `#pragma clang safe_c types` to declare trusted ownership, bounds and lifetime promises. Coverage is partial: missing pointer contracts are rejected or require unsafe wrappers. The zlib overlay visibly describes stream buffers and leaves opaque state unchecked. That validates callers against a declaration, not the actual stock library implementation. [9]

System/legacy headers, `-isystem` paths, unsafe code and supplied contracts are trust boundaries. The wrapper searches user-local types before packaged types, so reproducible safety also depends on the effective include path and local overrides. ABI compatibility permits linking unchecked code; it cannot extend memory-safety guarantees into that code. [3] [5] [9]

## Architecture

The C path combines driver-injected flags/header, Sema checks, a separate CIR ownership consumer, and normal code generation with bounds/null/integer checks. The C++ path combines an explicit restricted language/library surface with lifetime analysis and libc++ checks. Ownership analysis uses CIR without bounds instrumentation for analysis; this is not evidence that emitted code lacks bounds checks. [4] [6] [8]

The separation is useful: policy is inspectable in Sema and ownership rules, contracts live in headers, and regressions encode accepted/rejected neighbors and emitted traps. The cost is a large, fast-moving compiler fork and several interacting trusted layers. This review sampled those layers; it is not a soundness audit of all Clang/LLVM transformations.

### Proofs, tests and CI: meaningful, not interchangeable

- **Formal models:** Lean sources include ownership, threads and C++ core-borrow models. The thread model abstracts heap blocks to one cell and schedules statement interleavings; C++ documentation explicitly says rules were modeled from their statement, not compiler source. The gate checks imports and prohibited proof shortcuts before building. None proves that Clang implements the model. The older protection page's single-thread-only summary is narrower than the current model tree, a documentation consistency issue rather than evidence that no thread model exists. [10]
- **Corpus evidence:** the README reports 10,394 memory attack programs, 21/21 rewritten Magma CVEs, and 8,330 ported Juliet cases. These are author-reported results on adapted workloads, not independently reproduced results or an arbitrary-C coverage percentage. The corpus gate compares verdict baselines, flags newly accepted cases and uses ASan-backed judges; Linux audit mode tests accepted programs at two optimization levels. [1] [11]
- **Platform gap and recovery:** open issues #6 and #7 report v0.3.5 Linux buffer-contract and readdir-lifetime holes. The reviewed tree contains specific regressions for both and a native Linux corpus gate; do not mistake those old reports for demonstrated unfixed HEAD bugs, or their new test files for demonstrated shipped fixes. Neither issue had comments at retrieval. [12]
- **CI definition:** Linux x86_64, Linux arm64 and macOS arm64 builds plus Lean are configured. macOS gets the broad named gate set; Linux gets the native corpus audit, not every macOS gate. C++ package compile/run smoke is macOS-only. The macOS named gate list omits the separately defined fuzz gate. [11] [13]
- **Observed result:** all four check runs for reviewed SHA were cancelled. An earlier SHA's run was still in progress when queried. Workflow presence is not a green build or release certification. [14]

### Releases, activity and performance

At retrieval, GitHub reported 145 stars, 6 forks, 6 open issues and last push 2026-12-03T06:59:32Z; these indicate activity, not reliability. Latest listed release was prerelease `safe-c-v0.4.0`, published 2026-12-03T03:39:34Z, tag resolving to `13debbda421e7ec6714535f4ebb54f34e5bdcd11`—not the reviewed main SHA. Its observed asset list contained only `safe-c-linux-x86_64.tar.gz`. Documentation mentions other platforms, but this snapshot does not establish their availability in that release. [15]

The README's performance figures are self-reported macOS arm64 measurements, not reproduced here. Crucially, zlib and lz4 compile-time comparisons have ownership disabled; stb_image's faster variant disables bounds checks in seven hot unsafe functions. Do not present these as full-safety, general-purpose overhead figures. C++ port reports are useful feasibility anecdotes, not representative migration costs. [1] [16]

## Comparison

| Aspect | Safe C / Safe C++ | Rust | Fil-C / existing C tooling |
|--------|------------------|------|--------------------------|
| Migration | C annotations or strict C++ subset; some rewrites | Usually larger language/API migration | Fil-C emphasizes existing C/C++ with runtime machinery; sanitizers need less source change |
| Temporal strategy | Static ownership/lifetime restrictions with trusted escapes | Mature ownership/borrowing ecosystem, also trusts unsafe/FFI | Fil-C uses runtime capabilities/collection; ASan detects many exercised bugs, not all possible executions |
| Bounds | Generated checks / hardened libc++ | Checked safe indexing | Runtime checks or diagnostic instrumentation, depending on tool |
| Operational fit | Small experimental migration pilot | Stronger default choice for new security-sensitive components | Hardened libc++, ASan/UBSan/TSan and fuzzing remain complementary |

Checked C is also relevant for checked-pointer/bounds work, but that alone is not the complete temporal/race guarantee sought here. The project's Fil-C speed and compatibility comparisons are its claims, not independently benchmarked comparisons in this review. No alternative eliminates unsafe dependencies or the need for process isolation. [1] [17]

## Self-Hosting Notes

This is a compiler, not a hosted service requiring auth/CORS setup. A normal compiler/build has the invoking user's file access and toolchain authority; memory-safe output is not a capability sandbox. Keep compilation of hostile source and especially execution of produced binaries in a disposable, unprivileged environment without credentials. Do not enable compiler plugins, arbitrary build scripts or network access merely because the source is called “safe.” The browser playground was not executed or audited here.

For a pilot: pin an exact compiler build, preserve the previous toolchain, record all flags and header overlays, start with syntax-only checks, then build and test selected components with runtime enforcement. Audit unsafe regions and ownership-off files explicitly. Keep sanitizer/fuzzer coverage and test against the actual libc/libc++ and target platform. A clean syntax check is not a substitute for that rollout gate. [2] [3] [5] [13]

A trap is fail-stop containment, not rollback: prior file writes, requests or transactions may already have occurred. Applications need their own transaction boundaries, idempotency and restart supervision. Reverting to a previous compiler is straightforward operational recovery, but reverting to stock compilation also removes Safe C-specific protections. This is independent operational analysis, not a promise made by the compiler.

### Licensing and supply chain

The root license is Apache-2.0 with LLVM exceptions and expressly identifies separately licensed third-party material and legacy LLVM terms. Compiler distribution and reuse must retain relevant notices; do not assume every imported port or bundled dependency has one uniform license. No source was extracted into this review. [18]

Build dependencies include CMake/Ninja, a C++ bootstrap compiler and CIR/LLVM components; tests add Bun, Lean and platform SDK/tooling. CI uses version-tagged actions and downloads the elan installer from a moving master URL, with workflow-wide contents-write permission for release packaging. Those are concrete reproducibility/least-privilege hardening opportunities, not proof of compromise. No dependency-vulnerability scan or binary provenance/signature verification was performed. [13]

## Verification and Limits

Verified repository identity/public access, exact checked-out SHA, tag ref, observed release assets, targeted source enforcement, regression definitions, CI configuration/check statuses and canonical deduplication. The source checkout remained unmodified. No tests or proofs were run, no binaries were downloaded/executed, and no new exploitable hole is claimed. Public metadata is a retrieval-time snapshot, not a guarantee of future main/release state.

## Evidence

All source citations below are pinned to the reviewed commit unless explicitly marked live metadata.

[1]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/README.md
[2]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/safe-c-docs/status.md
[3]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/safe-c-docs/building.md
[4]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/lib/CIR/FrontendAction/SafeCOwnership.cpp
[5]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/lib/Driver/ToolChains/Clang.cpp
[6]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/test/CodeGen/safe-c-null-load.c
[7]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/safe-c-std/thread.h
[8]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/lib/Sema/SemaSafeCXX.cpp
[9]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/safe-c-types/README.md
[10]: https://github.com/safe-c-project/safe-c/tree/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/safe-c-lean
[11]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/utils/safe-c/check-all.sh
[12]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/test/CodeGen/safe-c-glibc.c
[13]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/.github/workflows/safe-c.yml
[14]: https://github.com/safe-c-project/safe-c/actions/runs/47054298097
[15]: https://github.com/safe-c-project/safe-c/releases/tag/safe-c-v0.4.0
[16]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/safe-c-notes/ports/zlib/PORT.md
[17]: https://fil-c.org/
[18]: https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/LICENSE.TXT

Additional inspected implementation: [C semantic checks](https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/lib/Sema/SemaSafeC.cpp), [frontend attachment](https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/lib/FrontendTool/ExecuteCompilerInvocation.cpp), [C wrapper](https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/utils/safe-c/safecc), [C++ wrapper](https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/utils/safe-cxx/safec++), [thread tests](https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/test/Frontend/safe-c-threads.c), [corpus judge](https://github.com/safe-c-project/safe-c/blob/7ee54d34b0a9cb5fe4a26b58b78f65b851cc8a1e/clang/utils/safe-c/corpus/check.ts). Live issue reports: [#6](https://github.com/safe-c-project/safe-c/issues/6), [#7](https://github.com/safe-c-project/safe-c/issues/7). Live metadata: [repository API](https://api.github.com/repos/safe-c-project/safe-c).

---

**Attribution:** safe-c-project/safe-c contributors and upstream LLVM contributors; Apache-2.0 WITH LLVM-exception, with applicable third-party terms. Independent public-source review.
