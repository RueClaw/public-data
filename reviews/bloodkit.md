# BloodKit (luizsdev/BloodKit)

**Repo:** [luizsdev/BloodKit](https://github.com/luizsdev/BloodKit)
**License:** [MIT](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/LICENSE). Retain copyright and permission notices in copies or substantial portions; check the [runtime license](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/Vendor/Blood/LICENSE) and [third-party notices](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/Vendor/Blood/THIRD-PARTY-NOTICES.md) for compiled redistribution.
**Reviewed:** 2026-12-27 UTC
**Revision:** [03eee9139dd9b14357ef4d14163bedb2090110ba](https://github.com/luizsdev/BloodKit/commit/03eee9139dd9b14357ef4d14163bedb2090110ba), pushed December 27. Scope: manifests, build and release scripts, bindings, tests and two of 46 kernels.
**Verification:** Static review of public source text and metadata, including hand traces. No upstream execution, builds, installs, artifact inspection, tests or timing runs.
**Stack:** Blood 0.0.23, C ABI, SwiftPM, Node-API with TypeScript declarations, Python ctypes.
**What it is:** Small native operations for teams that want the same computation in multiple host languages.

## Verdict

⚠️ **Interesting for Apple Silicon batch jobs; benchmark the caller before switching.** The same byte encoder can leave a JavaScript cache holding eight times the visible payload while Swift explicitly copies the short result. The shared kernel buys consistency, not identical memory use or evidence of acceleration.

## What it is

The [catalog](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/README.md#native-packages) spans images, audio, text, time series, tables and geometry. The source tree contains 46 package kernels. The Swift package combines them; local Node and Python wrappers use per-module libraries. The linked Swift projects and synthetic gesture simulator are separate work, not additional validation of these kernels.

## Key features and architecture

### A short answer can keep a large allocation alive

[ByteRuns](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/packages/ByteRuns/lib.blood) emits count then value, stopping each run at 255. Hand trace: eight sevens become two bytes, 8 and 7. The kernel returns 3 because the ABI adds one to the output count: 1 means empty success, 0 failure. Alternating 7 and 3 across eight positions emits 16 bytes and returns 17. At 256 identical bytes the run splits into counts 255 and 1, preserving the full length.

| Caller | Input and output for eight sevens | Failure and lifetime |
|---|---|---|
| [Node](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/packages/ByteRuns/index.js) / [addon](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/tools/addon.c.in) | Borrows a regular Uint8Array synchronously. Allocates 16 bytes; the two-byte view retains all 16. | TypeError for rejected inputs, failed entry or invalid counts. Leaves before validating the count. |
| [Python](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/packages/ByteRuns/byteruns.py) | Copies input to ctypes, allocates 16 output slots, slices the used prefix and constructs bytes. | RuntimeError on entry failure; ValueError for invalid counts. Leaves in finally after successful entry. |
| [Swift](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/Sources/BloodKit/Text.swift) / [runtime](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/Sources/BloodKit/Runtime.swift) | Passes array storage with a count. Copies a prefix below half the scratch size; otherwise trims the array. | Deferred leave. Distinguishes runtime failure, trap code, invalid input and oversized result. |
| [C](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/README.md#use-the-c-abi) | Caller supplies storage and reads the count convention directly. | On each calling thread check entry for zero, then balance successful entry with leave. Resolve runtime and kernel on the same library handle. |

These are in-process native calls, not an authenticated service. HTTP auth and CORS belong to any application exposing them. Bound work before dispatch: exact typed arrays and range checks do not set a latency budget. [Generated Node checks](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/tools/build_node.py) exclude shared buffers through the addon, require safe integer scalar Numbers within native limits and expose 64-bit integer elements as BigInts. Type declarations alone cannot enforce those runtime conditions.

### Two spellings, two edits

[TextDistance](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/packages/TextDistance/lib.blood) initializes a row of insertion costs, then takes the cheapest substitution, deletion or insertion using the prior diagonal, upper and left cells. For precomposed é versus e plus U+0301, substitute once and insert once: **2**, not 0. With the shorter sequence across the row, the rows before result packing are (0,1), (1,1), (2,2). Normalize both strings first for canonical equivalence. Grapheme-aware editing needs segmentation too.

The [JS wrapper](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/packages/TextDistance/index.js) converts strings to Uint32Array and returns a one-element BigUint64Array view; [Swift](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/Sources/BloodKit/TextDistance.swift) accepts strings or UInt32 arrays and returns UInt64. [Python](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/packages/TextDistance/textdistance.py) maps ord over the strings and returns an integer. All three put the shorter sequence second: one scratch row of min(m,n)+1 words, but m×n cell updates plus input conversion. Large synchronous calls can stall Node’s event loop; measure worker handoff too.

## Packaging and reproducibility

- [SwiftPM](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/Package.swift) uses Swift tools 6 and a local static XCFramework for macOS 15+ arm64. The [builder](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/tools/build_swift.py) checks Blood 0.0.23 and 46 sources, combines sorted kernels and prefixes runtime symbols. Consumers need no separate Blood install. The [Node generator](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/tools/build_node.py) parses signatures with a regex and needs matching Node headers and a C compiler. Recheck generated types after signature changes.
- The [installation guide](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/README.md) targets the same platform for prebuilt npm and Python packages. Swift 6+, Node 20+ and Python 3.9+ are compatibility claims; upstream reports Swift 6.4.4, Node 26.15.1 and Python 3.15.3, not the minimums. Linux has an unverified [source path](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/packages/ByteRuns/build.sh); Windows is unsupported by those scripts.
- The December 27 [v0.2.0 release](https://github.com/luizsdev/BloodKit/releases/tag/v0.2.0) points to f63cb7c094da33029760a8390ae756d567cdb644. **The tag still says 0.1.2 in [tools/version.txt](https://github.com/luizsdev/BloodKit/blob/f63cb7c094da33029760a8390ae756d567cdb644/tools/version.txt).** The [subsequent change](https://github.com/luizsdev/BloodKit/compare/v0.2.0...03eee9139dd9b14357ef4d14163bedb2090110ba) sets 0.2.0. [Distribution](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/tools/distribute.py) and [wheel tooling](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/tools/pypi_build.py) use that value. Check archive metadata when rebuilding; this does not establish a defect in published packages or SwiftPM tag resolution.

## Evidence and comparison

[Node checks](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/tools/check_node.js) include the 256-byte split and rejected shared storage. [Swift tests](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/Tests/BloodKitTests/RuntimeTests.swift) cover Unicode, recovery and concurrent calls. The [shell harness](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/check.sh) runs Python examples and a C client, optionally Node checks. The two workflows concern [GitHub Packages](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/.github/workflows/github-packages.yml) and [PyPI](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/.github/workflows/publish-pypi.yml), not a cross-platform PR test matrix. GitHub reported 16 stars, two forks and zero open issues at review time; none establishes correctness.

The [benchmark table](https://github.com/luizsdev/BloodKit/blob/03eee9139dd9b14357ef4d14163bedb2090110ba/README.md#benchmarks) reports a shared index and result checks on one M4 Pro. FuzzyKit’s million-label search favors Blood (6.49 vs 7.50 ms); RectIndex point picking favors Swift, and its area-query median advantage for Blood reverses at p95. Warm medians exclude index construction and RectIndex averages batches of 64 queries. These are separate projects, not timings for the 46 modules. The table does not pin all baseline versions.

For one language, start with a direct host loop for runs or compare distance against RapidFuzz in Python. Pin versions and match code-point semantics and output ownership. Test equal results on short and long inputs, repeated and alternating masks, and both Unicode spellings. Report cold load separately, then warm p50/p95 including conversion, allocation and any compact copy, retained bytes and Node event-loop delay. Adopt only if the full path improves the target workload or cross-language consistency justifies the cost.

**Attribution:** [luizsdev/BloodKit](https://github.com/luizsdev/BloodKit), MIT.
