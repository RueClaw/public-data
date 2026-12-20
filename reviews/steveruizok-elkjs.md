# ELK.js native-JavaScript fork (steveruizok/elkjs)

**Repo:** https://github.com/steveruizok/elkjs
**License:** EPL-2.0; package/source SPDX declares EPL-2.0 OR GPL-3.0-or-later, with secondary-license conditions in inherited headers.
**Reviewed:** 2026-12-20 (UTC)
**Revision:** `c7d81b0f35fb55943159bc8e2883470f87f049ad`, master; commit dated 2026-12-18. Scope: README, manifests, build/release workflows, API and worker wrappers, engine modules, metadata, typings and selected Mocha assertions.
**Verification:** Static source review only. No source installation, build, tests or benchmarks executed. Anonymous GitHub and npm metadata checked.
**Stack:** JavaScript/CommonJS, esbuild-generated UMD/ESM, TypeScript declarations, browser Workers and Node worker_threads.
**What it is:** A native-JavaScript rewrite behind an ELK-shaped graph-layout API. It computes node/port/label coordinates and edge sections; it does not render, style or edit diagrams. [E1–E4]

## Verdict

⚠️ **Interesting performance experiment, not a verified drop-in replacement.** The implementation genuinely replaces the Java/GWT build with JavaScript algorithms and offers useful synchronous/batch interfaces. However, advertised metadata is broader than implemented semantics, multi-endpoint edges lose routing coverage, coordinate-sensitive layouts can receive stale cached results, and the headline benchmark does not establish equivalent work. Evaluate only behind a pinned adapter with a representative regression corpus; prefer upstream when ELK semantics matter. [E2–E8]

## What It Is

The fork targets browser and Node diagram applications that want less startup/build overhead. Its master branch is a new engine, not merely a faster compilation of upstream ELK. The old `gwt-optimized` branch still exists (observed ref `1da4bd802f08d109784c62d78154b05e7d1648d7`), but it was not reviewed here. Familiar names and JSON shapes ease integration without proving algorithmic equivalence. [E1, E3, M4]

The README reports approximately 113× overall speedup, 87% smaller bundled output, 13.3% fewer crossings and 55 passing tests. These are publisher claims, not reproduced results. Its warning about missing spline routing, hyperedge merging, comment boxes, inside self-loops, top-down layout and model-order tie-breakers materially qualifies the drop-in claim. Some inherited documentation still describes GWT, Browserify and Java release steps that no longer match master. [E1, E2, E9]

## Stack and Architecture

| Layer | Implementation | Consequence |
|---|---|---|
| Public API | `elk-api.js`, Node wrapper, declarations | Async calls, sync calls, batch, optional LRU snapshots |
| Execution | In-thread FakeWorker or browser/Node workers | Promise-returning default is not off-main-thread execution |
| Import/export | `engine/index.js` | Internal graph, algorithm dispatch, mutation of supplied graph on in-thread export |
| Layout | `layered.js`, `algorithms.js`, utilities | Twelve dispatch targets, independent JS implementations |
| Options | Lazy metadata catalog and normalized option keys | Discovery is not a supported-feature guarantee |
| Build/test | esbuild, Mocha/Chai | No Java build dependency in the actual build script |

A typical `a → b` graph enters the importer, resolves IDs and options, runs layered placement/routing, then receives coordinates and edge sections. The renderer remains the caller’s responsibility. The layered implementation includes cycle/layer handling, crossing reduction, port placement and orthogonal/polyline routing; other dispatches include fixed, box, random, tree, radial, force, stress, rectangle packing, disconnected-component packing and SPOrE variants. Dispatch existence is verified, not fidelity to each original ELK algorithm. [E2–E5]

## Compatibility Findings

### 1. Twelve names and 243 options are not semantic parity

`knownLayoutOptions()` exposes the metadata catalog. Tests check counts (12 algorithms, 243 options, eight categories), which cannot demonstrate that every option has an implementation. Normalization preserves unknown keys rather than validating all requested capabilities. Layered routing branches on `POLYLINE`; the inspected code has no spline implementation. An application must keep its own supported-option allowlist and reject unsupported requests rather than trust metadata discovery. [E3, E5, E7]

### 2. Multi-endpoint edge routing is incomplete

The importer resolves the first source/target and stores remaining endpoints in `extraSources`/`extraTargets`. Searching all engine JavaScript finds those extra fields only where they are constructed: routing does not consume them. Export writes a single section for the first pair. Thus an illustrative edge with sources `[a,b]` and target `[c]` can retain its original JSON endpoints while only the `a → c` pair receives computed routing. This is a static data-flow finding, not an executed reproduction, and is more consequential than different coordinates. [E3]

### 3. Optional cache omits semantically relevant node coordinates

The cache key strips node `x`/`y`, while fixed layout imports and uses those coordinates. Two fresh fixed-layout inputs with identical IDs, dimensions/options and root dimensions but different node coordinates therefore share a key; a cache hit reapplies the earlier snapshot. The same design deserves scrutiny for interactive force and position-based compaction. Cache defaults to off; disable it for position-sensitive layouts until algorithm-aware keys are tested. The regression test compares identical DAG inputs, not this changed-coordinate case. [E4, E5, E7]

### 4. Mutation depends on execution mode

In-thread `layoutSync` exports into and returns the original graph; default `layout()` defers that same operation through a microtask. Real workers use message passing and return the worker result, so callers should always use the resolved graph rather than depend on input mutation. This also matters to benchmark quality scoring. [E3, E4, E6]

## Workers, Cancellation and Resource Bounds

The pool chooses the least-inflight worker, increments pending work before initialization completes, and batch execution uses `Promise.all`. It is load distribution, not bounded admission: there is no maximum pending-job count or batch-byte budget. `maxWorkers` is floored but lacks a finite upper-bound check. Cache eviction is by entry count (128 by default), not total bytes, and external-worker calls do not use the synchronous cache path. The global canonical-option-name cache also has no eviction. [E4, E6, E8]

Termination rejects registered pending resolvers and calls worker termination; worker errors reject outstanding requests. There is no per-layout AbortSignal, deadline, automatic worker replacement or cooperative cancellation in the progress monitor. The Node wrapper listens for messages/errors but not a distinct exit event. A throwing `postMessage` rejects its Promise through the executor, but leaves its resolver entry until later cleanup. These are static lifecycle observations, not a stress test. [E4, E6]

Graph import validates ID types and references and substitutes finite numeric defaults, but recursive graph traversal has no explicit depth/node/edge/byte quota. Iteration and worker settings should not come directly from untrusted graph documents. Keep worker URLs application-controlled, validate sizes/options before submission, limit queues, and terminate/recreate isolated workers on application deadlines. Default Promise use alone does not prevent a UI stall. No credential handling, network service, auth or CORS boundary is supplied by this layout library. [E3–E6, E8]

## Benchmark Evidence: Useful Harness, Insufficient Headline

The benchmark has seeded synthetic graphs, warmup, an optional external Ptolemy corpus, separate async/sync timings and quality counters. Those are useful foundations. But the claimed speed ratio is not an equal-semantics guarantee: [E9]

- Overall comparison selects fork synchronous timings where available against baseline async timings. The algorithm suite also selects sync versus async by feature detection. This conflates API scheduling overhead with engine work.
- The baseline is loaded from an external scorecard; the repository does not supply pinned baseline results or a pinned dataset revision establishing the README figures. A missing corpus silently becomes zero models, not a failing benchmark.
- Timed async calls discard their returned graph. Quality is then computed on original inputs. The fork’s in-thread path mutates those inputs, but this assumption must be verified for each baseline/execution mode; the harness does not enforce it. Use resolved outputs on both sides.
- Quality checks count sibling overlaps, finite coordinates, per-container segment crossings, bends, edge length and area. They do not validate complete endpoint coverage, all options, diagonals or edge-through-node intersections. The README’s zero-diagonal/zero-node-crossing claim is therefore not established by this scorecard.
- Cold-start timing starts inside the child process before `require`, excluding process-spawn time despite the printed label. It reports the median of three runs; larger suites lack repeated-run uncertainty intervals.
- Performance of a reduced-semantic engine may still be valuable, but benchmark equivalent accepted options and graph features first. No speed, size, memory or visual-quality result was independently measured here.

## Tests and Maturity

Selected tests contain real assertions: directional polarity, orthogonal segments, finite geometry, spacing precedence, nested coordinate modes, entry points, termination rejection and worker error propagation. The all-algorithm test deliberately does not require no-overlap for several algorithms; the pool test checks returned geometry, not concurrency saturation, hard cancellation or resource bounds. A test named for avoiding sibling crossings checks orthogonality and node overlap, not edge/node intersection. No comprehensive upstream differential oracle was found in the inspected suite. [E7]

CI declares Node 20/22/24 install/build/test plus a package smoke check. Anonymous API observations on 2026-12-20 showed 23 stars, zero forks, zero open issues/PRs in the combined repository counter, no returned releases and no returned Actions runs. Last push was 2026-12-18. These snapshots are not proof of absent private activity or of passing CI. [E10, M1–M3]

## Installation and Release Identity

Do **not** assume `npm install elkjs` installs this rewrite. The fork manifest still calls itself `elkjs` version `0.13.0` and points its repository field to `kieler/elkjs`. The anonymous npm latest record observed here was `0.12.2`, also pointing upstream. The retained publish workflow explicitly gates its build to `github.repository == kieler/elkjs` and references removed Java-release scripts. No public release artifact linking this fork SHA to an npm package was verified. A source consumer must pin the fork revision, build in an appropriate isolated environment, and verify entry points/worker assets rather than follow inherited publishing prose. [E1, E2, E10, M5]

## License and Reuse

`LICENSE.md` contains EPL-2.0; package and source headers declare the EPL/GPL alternative, with inherited headers conditioning secondary-license availability. Preserve copyright/license notices and review applicable source-availability obligations before distribution; do not treat this as MIT-style unrestricted relicensing. The build uses `legalComments: none`, so downstream bundle distribution needs an explicit notice/license strategy. Build/test dependencies retain their own terms; no exhaustive transitive license or vulnerability audit was performed. No source components were extracted into this review. [E2, E11]

## Comparison and Adoption Gate

| Choice | Best fit | Tradeoff |
|---|---|---|
| This fork | Controlled feature subset; experiment with native-JS startup and synchronous layout | New semantics, incomplete parity and unresolved release identity |
| Upstream kieler/elkjs | Existing ELK options, ports and established integrations | Java-derived engine/build pipeline; measure cost for your workload |
| dagrejs/dagre | Directed graph layout with a separate integration | Not an ELK API replacement |
| d3/d3-force | Force-directed simulation | Different model/API; not orthogonal port-aware ELK routing |

Primary project documentation supports these categories; this is not a new comparative benchmark. [A1–A3]

Before adoption: pin a source artifact; enumerate required options; reject unsupported endpoints/options; disable coordinate-insensitive caching where inappropriate; compare resolved outputs against upstream on real compound/port/label fixtures; measure equal APIs and feature sets; exercise worker failure and queue limits; verify license notices and an actual green build. The fork is worth studying, but those gates precede production replacement.

## Evidence

All E-links are pinned to the reviewed commit. M/A links are retrieval-time public records or alternative documentation.

- **E1:** [README.md](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/README.md)
- **E2:** [package.json](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/package.json), [scripts/build.cjs](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/scripts/build.cjs), [typings/elk-api.d.ts](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/typings/elk-api.d.ts)
- **E3:** [src/js/engine/index.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/src/js/engine/index.js)
- **E4:** [src/js/elk-api.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/src/js/elk-api.js)
- **E5:** [src/js/engine/layered.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/src/js/engine/layered.js), [src/js/engine/algorithms.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/src/js/engine/algorithms.js)
- **E6:** [src/js/engine/worker.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/src/js/engine/worker.js), [src/js/main-node.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/src/js/main-node.js), [src/js/engine/monitor.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/src/js/engine/monitor.js)
- **E7:** [test/mocha/testPureJsEngine.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/test/mocha/testPureJsEngine.js), [test/mocha/testOptions.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/test/mocha/testOptions.js), [test/mocha/testLayouters.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/test/mocha/testLayouters.js), [test/mocha/testEntryPoints.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/test/mocha/testEntryPoints.js)
- **E8:** [src/js/engine/options.js](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/src/js/engine/options.js)
- **E9:** [scripts/benchmark.cjs](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/scripts/benchmark.cjs)
- **E10:** [.github/workflows/ci.yml](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/.github/workflows/ci.yml), [.github/workflows/publish.yml](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/.github/workflows/publish.yml), [scripts/check-release-package.cjs](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/scripts/check-release-package.cjs)
- **E11:** [LICENSE.md](https://github.com/steveruizok/elkjs/blob/c7d81b0f35fb55943159bc8e2883470f87f049ad/LICENSE.md)
- **M1:** [https://api.github.com/repos/steveruizok/elkjs](https://api.github.com/repos/steveruizok/elkjs)
- **M2:** [https://api.github.com/repos/steveruizok/elkjs/releases](https://api.github.com/repos/steveruizok/elkjs/releases)
- **M3:** [https://api.github.com/repos/steveruizok/elkjs/actions/runs](https://api.github.com/repos/steveruizok/elkjs/actions/runs)
- **M4:** [https://github.com/steveruizok/elkjs/branches](https://github.com/steveruizok/elkjs/branches)
- **M5:** [https://registry.npmjs.org/elkjs/latest](https://registry.npmjs.org/elkjs/latest)
- **A1:** [https://github.com/kieler/elkjs](https://github.com/kieler/elkjs)
- **A2:** [https://github.com/dagrejs/dagre](https://github.com/dagrejs/dagre)
- **A3:** [https://github.com/d3/d3-force](https://github.com/d3/d3-force)

**Attribution:** Steve Ruiz and contributors; fork of Kiel University / kieler/elkjs. EPL-2.0 and declared conditional GPL secondary terms as above.
