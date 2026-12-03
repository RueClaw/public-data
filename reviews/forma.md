# Forma (wrong-nebula/forma)

**Repo:** https://github.com/wrong-nebula/forma
**License:** GPL-3.0-or-later (README and manifests; GPL v3 text in LICENSE). Distribution of covered modifications/combined software requires GPL compliance, including corresponding source; dependency terms remain separate.
**Reviewed:** 2026-12-03 (UTC)
**Revision:** v0.4.2 — 2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c; root repository, core/lang, CLI/MCP/WASM/HTTP adapters, packaging, tests and benchmark evidence.
**Verification:** Static source review; anonymous GitHub access and release/tag/CI metadata checked. No source execution, build, tests, installation, model calls, server probes or downloads of release binaries/models. Local artifact checks are not product tests.
**Stack:** Rust 2021; custom polyhedral mesh/CSG kernel and DSL; WebAssembly; Node.js ESM; stdio MCP; optional standard-library HTTP server.
**What it is:** An agent-oriented procedural 3D mesh engine for generating, inspecting and exporting parts without starting Blender. It is not a general Blender replacement or an analytic CAD kernel.

---

## Verdict

⚠️ **Interesting — a focused modeling tool worth an isolated trial, not an exposed production service.** The declarative language, semantic selectors and compact topology feedback are a useful agent interface backed by real geometry code. In-memory rollback is weaker than the advertised blanket transactional guarantee, host filesystem authority is substantial, and benchmark headlines need independent reproduction. Prefer bounded local jobs with saved source scripts and externally validated output.

---

## What It Is

Forma models polyhedral solids with named parts and pipelines such as primitive → bevel → shell → boolean. Its target is an agent producing mechanical-looking assets and studio previews, rather than an artist needing Blender animation, rigging, simulations, compositing or its ecosystem. The implementation contains primitives, topology checks, selectors, spatial queries, import/export and a software renderer; it is more than an MCP wrapper. [1][3][12][13]

The native CLI, native MCP server and npm/WASM wrappers share the Rust engine. A separate opt-in HTTP crate handles one-shot evaluation and asset processing. STEP output uses faceted planar geometry, not analytic cylinders or NURBS surfaces; spline-path features do not turn the mesh kernel into an exact B-rep CAD system. The optional .blend bridge still invokes installed Blender. [1][10][11]

## Stack

| Layer | Tech |
|-------|------|
| Geometry | Custom Rust mesh kernel, f64 coordinates, BVH-localized CSG, tolerance/repair/retry logic |
| Language | Forma-Pipe and compact DSL; named parts, semantic selectors, GBNF grammar |
| State | BTreeMap of Arc-backed meshes; in-memory undo/checkpoint maps |
| Interfaces | Native CLI, four-tool stdio MCP, Node ≥18 ESM and bundled WASM |
| Service | Optional hand-written HTTP/1.1 server, bounded worker queue; no database |
| Dependencies | serde/serde_json, thiserror, smallvec plus locked transitive crates; zero npm runtime dependencies |

“Zero dependencies” means no external npm runtime packages / small implementation surface, not literally no Rust dependencies. Cargo.lock contains 15 non-workspace packages. The JS entry point imports node:fs, node:url and node:path, so browser use of this exact entry point is not drop-in even though the underlying WASM can be embedded. [2][9][23][24]

## Key Features

### Agent-friendly geometry feedback

Named parts and semantic edge/face selectors reduce brittle numeric indexing. Evaluation returns compact bounding-box, volume and manifold summaries; strict adapter defaults reject invalid parts instead of silently accepting every shape. The base Scene constructor itself defaults strict_manifold to false, so Rust embedders must opt in. Topological invariants do not certify dimensional tolerances, strength, manufacturability or slicer compatibility. [3][5][6]

### Useful outputs without a GPU

The code implements GLB/OBJ/STL/3MF/faceted STEP export plus a four-view PNG rasterizer and SVG blueprint renderer. PNG dimensions are clamped to 128–2048, and SVG title text escapes ampersands and less-than signs. These are useful preview/safety details, not evidence for the README's timing figures. Native CLI .blend export is a separate subprocess bridge; native MCP's generic mesh export dispatcher does not implement that bridge. [10][11][13]

### A small, stateful tool surface

MCP provides eval, inspect, tx and export. Native inspect supports topic-specific specs and native export supports multi-node scene output; the npm MCP schema lacks those options. Do not assume every advertised native feature is at parity across adapters. The Node wrapper instantiates bundled WASM without imports, but its host-side export still writes files. [6][8][9]

## Architecture

The language parser constructs geometry through forma-core, stores parts in Scene and emits observations. Booleans normalize coordinates, use BVHs to localize intersections, classify fragments and perform tolerance-based repair/perturbation retries. This is a substantive bespoke geometry implementation, but not a proof of robustness on arbitrary imported meshes. [3][5][12]

### Persistence and recovery: snapshots are not durable transactions

SceneSnapshot contains only parts and op_counter. The map is cloned while Arc shares mesh payloads, avoiding full mesh copies but not making total snapshot work literally O(1) in the number of parts. Undo history and checkpoint count are capped at 64; checkpoint eviction removes the lexicographically first key, not necessarily the oldest checkpoint. No database, journal or restart recovery is present in these adapters; save modeling scripts and exported results externally. HTTP creates a fresh scene per request. [3][7]

More importantly, eval_script pushes an undo record and, on parser failure, calls scene.undo(). The language itself exposes undo() and rollback(), which mutate that same stack. Thus a script that consumes the pre-evaluation undo entry and subsequently errors can make the error handler pop an older entry instead of restoring the original scene. Named checkpoints, last_modified and other metadata are not part of SceneSnapshot either. This is a static control-flow finding, not an executed exploit: blanket “auto-rollback on any error” is too strong. Isolate transaction-control calls from modeling batches until regression-tested. [3][4][5]

Export writes are separate side effects, not rolled back with scene state. Native exporters use file creation/writes and npm uses writeFile without a temp-file/atomic-rename protocol. Failures can leave partial or overwritten output; use unique job directories and publish validated results atomically at the host layer. A killed process loses its in-memory scene. [6][8][11]

### Security, authority and privacy

- **Local MCP is not a filesystem sandbox.** Native Scene permits filesystem mesh imports by default; export paths are supplied directly by tool callers. Both native and npm MCP can overwrite writable files; native multi-node scene export writes bytes to the caller path without an extension restriction. Run with a restricted working directory, minimal filesystem permissions and no unrelated secrets. This is granted tool authority, not a remote attack demonstrated here. [3][6][8]
- **HTTP has useful limits but no authentication/TLS/tenant authorization.** It defaults to loopback, disables filesystem imports, caps request bodies at 16 MiB and eval statements at 1,024, and uses a bounded worker queue. Imports cap bytes/faces and rendering caps dimensions. Docker changes binding to all interfaces and declares no non-root USER. Put it behind authenticated TLS and OS/container isolation rather than exposing its port directly. [7][13][14][25]
- **Resource containment remains host-owned.** HTTP read_line has no request-line/header-byte cap; the 64-header check counts distinct map keys. Socket timeouts are not total geometry execution deadlines. Per-part face checks occur after geometry construction and do not establish total memory/time quotas. catch_unwind can recover some handler panics, not process OOM or a stuck calculation. No CORS policy is emitted, but that is not authentication and does not stop non-browser clients. [3][7]
- **No core model account is needed.** The inspected runtime paths perform local computation without a model API client or telemetry integration. An agent supplying scripts may still send design data to its own provider, and a deployed HTTP server receives uploaded meshes. Benchmark scripts explicitly call OpenRouter and can incur token charges; they are not required to use the engine and were not run. [6][7][9][26]

## Claims and Evidence

| Claim | Evidence and qualification |
|-------|----------------------------|
| Much smaller/faster than Blender | Real focused engine and bundled WASM; reported native footprint/latency were not rebuilt or measured. It implements a narrower workload, not feature-equivalent Blender. |
| 95.5–100% success, 3.49× fewer completion tokens | Author reports and raw JSONL exist. Small task sets, different reasoning levels, retries, retests and denominators must remain distinct; not an independent cross-lab replication. |
| Independent verification | The project uses external geometry libraries and checks, but the report is repository-authored, not a third-party audit. It explicitly substitutes planar slicing for unavailable Prusa/Orca slicers. |
| Transactional snapshots | Mesh-sharing and undo are implemented; durable crash recovery and all-state atomic rollback are not. |

The benchmark evidence is better than screenshots alone: task definitions, verifier code, reference meshes and result files are checked in. However, matrix_trials.jsonl contains **206 backend-result rows** at this revision (43 low, 24 medium, 24 high, 12 none for each of bpy and pipe), not a self-evident 254 paired trials. The report combines other Phase 1–2 suites, so this count alone does not disprove the aggregate; a versioned reconciliation is needed. Its aggregate cell “37/53 (79.1%)” means P1/P3 counts over 67 cases, not the fraction 37÷53. Headline 100% also refers to selected retest/sweep subsets, not all models on all trials. [15][16]

Documentation mixes historical measurements: the verification report lists 1.1 MB native / 2.16 MB RSS / 722 schema tokens, while README lists about 1.7–1.8 MB / 6–14 MB RSS / 789 tokens. Treat these as different experiment snapshots, not simultaneously current measurements. No speed, quality, model availability, cost or binary reproducibility claim was independently reproduced here. [1][17]

## Maturity, License and Verification

Anonymous GitHub metadata observed on 2026-12-03 showed **956 stars, 68 forks and 17 open issues/PRs combined**, with last push 2026-12-03T00:57:40Z. These are a snapshot, not quality evidence. Release **v0.4.2**, published 2026-12-03T00:57:41Z, resolves to the exact reviewed commit; the preceding listed release is v0.4.1. The v0.4.2 commit explicitly switches licensing to GPL-3.0-or-later. [27][28]

There are substantive Rust kernel, clearance and randomized/determinism tests plus language regression tests. npm smoke coverage checks library exports, CLI outputs, documented recipes and a basic MCP conversation. The two checked-in workflows are npm publication and optional server release; no general push/PR Rust test workflow was found. GitHub reports the reviewed SHA's npm publication run successful, whose definition builds WASM with --locked and runs npm test before publishing. This is observed upstream CI, not a locally reproduced pass or a comprehensive HTTP/security test. Server release builds without --locked; some actions/toolchains are moving tags. [18][19][20][21][29]

The root GPL v3 text plus explicit “or later” declarations establish the intended current license. Preserve notices and assess copyleft compatibility before distributing modified/embedded versions; do not infer older releases had the same license. This review extracts no project code. Dependencies were inventoried from manifests/lockfile, not installed, vulnerability-scanned or independently license-audited. Bundled WASM was not executed or rebuilt to prove it matches the source. [2][22][23][24]

**Checks actually performed:** static inspection of the cited modules, all package manifests and both workflow files; anonymous repository/release/tag/CI reads; parsing/counting supplied JSONL and Cargo.lock as data; review citation/path, public-only content, template CSS/JS, link/markup and task-diff validation. **Not performed:** Rust/Node tests, build, performance or geometry validation, live service attacks, hardware access, external accounts, paid calls or dependency/model installation.

## Comparison

| Aspect | Forma | Blender | OpenSCAD / CadQuery |
|--------|-------|---------|--------------------|
| Best fit | Agent-generated polyhedral parts and compact previews | Broad creative production, rendering and established tooling | Scripted CSG (OpenSCAD); engineering B-rep modeling (CadQuery) |
| Interface | Compact purpose-built DSL, CLI, MCP, WASM | Extensive Python API and application/runtime | Declarative CAD language / Python CAD API |
| Tradeoff | Smaller scope; bespoke kernel and operational hardening required | Heavier runtime, much broader capabilities | Different modeling ecosystems; not a drop-in Forma-Pipe interface |
| Choose when | Mesh-centric jobs benefit from small explicit tool vocabulary | Existing bpy workflow or non-mesh features matter | Parametric CAD and downstream engineering semantics dominate |

For an embedded boolean kernel rather than a complete agent interface, also evaluate [Manifold](https://github.com/elalish/manifold). These are architectural fit comparisons, not fresh measured head-to-head tests. Public alternative references: [Blender](https://www.blender.org/), [OpenSCAD](https://openscad.org/), [CadQuery](https://github.com/CadQuery/cadquery).

## Self-Hosting Notes

Prefer a pinned native or WASM version in a non-privileged isolated worker with explicit input/output directories. Retain source scripts, validate meshes with an independent downstream tool, and keep human approval for manufacturing-critical output. Avoid treating npx -y with a floating version as a reproducible deployment.

The optional HTTP service needs a reverse proxy with authentication/TLS, byte and connection limits, container CPU/memory limits, job deadlines and restart supervision. The included scratch image is compact, not a complete secure production deployment. Its synchronous endpoints provide no persistent jobs, resumable uploads or idempotency/result store; clients must reconcile output and retry at their own layer. Save work before process restart, and do not mistake exported mesh files for a complete editable scene backup. [7][25]

---

**Attribution:** wrong-nebula/forma, GPL-3.0-or-later. Public source facts and independent static analysis; no source code extracted.

## Evidence

[1]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/README.md "Product and manifests"
[2]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/Cargo.toml "Workspace and GPL declaration"
[3]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-core/src/scene.rs "Scene, snapshots and limits"
[4]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-lang/src/lib.rs "Transactional evaluation"
[5]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-lang/src/pipeline.rs "Pipe parser and transaction commands"
[6]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-mcp/src/main.rs "Native MCP authority"
[7]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-server/src/main.rs "HTTP server"
[8]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/bin/forma-mcp.mjs "npm MCP host writes"
[9]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/lib/index.mjs "JavaScript/WASM loader"
[10]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-cli/src/main.rs "CLI Blender bridge"
[11]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-core/src/export.rs "Mesh export formats"
[12]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-core/src/boolean.rs "Boolean implementation"
[13]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-core/src/render.rs "Render bounds and SVG escaping"
[14]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-core/src/import.rs "Import bounds"
[15]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/docs/EXTENDED_BENCHMARK_REPORT.md "Extended benchmark report"
[16]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/bench/results/matrix_trials.jsonl "Raw matrix results"
[17]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/docs/VERIFICATION_REPORT.md "Verification report"
[18]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/crates/forma-core/tests/fuzz_invariants.rs "Randomized tests"
[19]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/tests/npm_smoke.mjs "npm smoke tests"
[20]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/.github/workflows/npm-publish.yml "npm publishing workflow"
[21]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/.github/workflows/server-release.yml "Server release workflow"
[22]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/LICENSE "GPL license text"
[23]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/package.json "Package manifest"
[24]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/Cargo.lock "Locked dependencies"
[25]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/Dockerfile "Container configuration"
[26]: https://github.com/wrong-nebula/forma/blob/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c/bench/eval_matrix.py "Paid benchmark harness"
[27]: https://api.github.com/repos/wrong-nebula/forma "Public metadata snapshot"
[28]: https://github.com/wrong-nebula/forma/releases/tag/v0.4.2 "Reviewed release"
[29]: https://github.com/wrong-nebula/forma/actions/runs/47007535380 "Observed successful npm publication run"
