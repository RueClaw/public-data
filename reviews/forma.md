# Forma (wrong-nebula/forma)

**Repo:** https://github.com/wrong-nebula/forma
**License:** GPL-3.0-or-later (README and manifests; GPL v3 text in LICENSE). Distribution of covered modifications/combined software requires GPL compliance, including corresponding source; dependency terms remain separate.
**Reviewed:** 2026-12-04 (UTC)
**Revision:** main after v0.4.4 — f5cb42d815fbd62818d0bb5935a55d00fd4b772e; root repository, core/lang, CLI/MCP/WASM/HTTP adapters, packaging, tests and benchmark evidence.
**Verification:** Static source review; anonymous GitHub access and release/tag/CI metadata checked. No source execution, build, tests, installation, model calls, server probes or downloads of release binaries/models. Local artifact checks are not product tests.
**Stack:** Rust 2021; custom polyhedral mesh/CSG kernel and DSL; WebAssembly; Node.js ESM; stdio MCP; optional standard-library HTTP server.
**What it is:** An agent-oriented procedural 3D mesh engine for generating, inspecting and exporting parts without starting Blender. It is not a general Blender replacement or an analytic CAD kernel.

---

## Update Notes — 2026-12-04 (UTC)

Previous review: 2026-12-03, v0.4.2 at 2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c. Current: main at f5cb42d815fbd62818d0bb5935a55d00fd4b772e, after release v0.4.4 (2634f25098eb0bb8e44aa1da95f8e48b66496e2b).

- Dedicated evaluator savepoints fix the prior undo/rollback failure; regression coverage added.
- HTTP line/count/read-budget hardening and general PR CI added; durable recovery, filesystem confinement and geometry deadlines remain host responsibilities.
- Fused/batched MCP, staleness feedback, browser/edge embedding, units/language improvements and an opt-in print addon broaden scope. Fused export failure can leave committed geometry and earlier files.
- Expanded benchmark evidence remains qualified; old verification metrics are now labeled archival. Verdict stays **Interesting**. Static review only.

## Verdict

⚠️ **Interesting — a focused modeling tool worth an isolated trial, not an exposed production service.** The declarative language, semantic selectors and compact topology feedback are a useful agent interface backed by real geometry code. The prior evaluator rollback defect is fixed in inspected source, but export atomicity, durable recovery and filesystem authority remain concerns; benchmark headlines need independent reproduction. Prefer bounded local jobs with saved source scripts and externally validated output.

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

“Zero dependencies” means no external npm runtime packages / small implementation surface, not literally no Rust dependencies. Cargo.lock contains 14 external packages. Conditional exports now provide a separate Web-standard browser/edge loader and workerd adapter alongside the Node entry point. [2][9][23][24]

## Key Features

### Agent-friendly geometry feedback

Named parts and semantic edge/face selectors reduce brittle numeric indexing. Evaluation returns compact bounding-box, volume and manifold summaries; strict adapter defaults reject invalid parts instead of silently accepting every shape. The base Scene constructor itself defaults strict_manifold to false, so Rust embedders must opt in. Topological invariants do not certify dimensional tolerances, strength, manufacturability or slicer compatibility. [3][5][6]

### Useful outputs without a GPU

The code implements GLB/OBJ/STL/3MF/faceted STEP export plus a four-view PNG rasterizer and SVG blueprint renderer. PNG dimensions are clamped to 128–2048, and SVG title text escapes ampersands and less-than signs. These are useful preview/safety details, not evidence for the README's timing figures. Native CLI .blend export is a separate subprocess bridge; native scene export and npm export now also support that optional bridge. [10][11][13]

### A small, stateful tool surface

MCP retains eval, inspect, tx and export, adding fused eval(out=[...]), batched export(paths=[...]), inline PNG previews, topic inspection and scene output across native/npm adapters. Revision and stale render/export flags help identify old artifacts; delta-first observations and deterministic lint improve feedback. These are workflow improvements, not filesystem isolation. [6][8][30]

Units propagate into STEP/3MF and scale GLB output. Persistent scalars, gear primitives, macros and comprehensions extend the language. Main adds opt-in forma-print (DFM, orientation, heatmaps and print-oriented exports), a research corpus and E2E fixtures. Its crate is outside default-members and still declares version 0.4.2 despite workspace/npm 0.4.4. Only its manifest and entry-point scope were inspected here, not manufacturing correctness. [2][5][31]

## Architecture

The language parser constructs geometry through forma-core, stores parts in Scene and emits observations. Booleans normalize coordinates, use BVHs to localize intersections, classify fragments and perform tolerance-based repair/perturbation retries. This is a substantive bespoke geometry implementation, but not a proof of robustness on arbitrary imported meshes. [3][5][12]

### Persistence and recovery: snapshots are not durable transactions

The prior v0.4.2 rollback defect is addressed in source. eval_script now creates an independent SceneTransaction and explicitly aborts it on evaluation failure rather than popping the script-visible undo stack. Snapshots include parts, scalars, last_modified, operation counter and units; the transaction also captures revision, checkpoints and undo history. Abort restores these and clears transient notes/warnings. Regression tests cover rollback/checkpoint followed by error and undo followed by error. This is static evidence, not a locally executed regression pass. [3][4][32]

Arc shares cached mesh payloads, but cloning maps/history is not literally O(1) in scene size. Undo/checkpoints remain capped at 64, with lexicographic checkpoint eviction. Optional MCP JSONL journaling now records arguments, result text, revisions and stale flags. This is best-effort append logging, not durable recovery: write failures are ignored, no fsync/commit protocol or startup replay is supplied, and main creates a fresh Scene. Protect logs as design data and retain modeling scripts externally. HTTP still creates a fresh scene per request. [3][6][7][8]

**Fused eval/export is not atomic.** Native and npm adapters commit geometry evaluation before exporting requested paths sequentially. A later export failure can return an error after geometry changed and earlier files succeeded. Direct std::fs::write/writeFile calls can overwrite or partially write output without a batch rollback or atomic rename protocol. Reconcile scene revision and existing files before retrying; publish validated results atomically at the host layer. This is static control-flow analysis, not an executed exploit. [6][8]

### Security, authority and privacy

- **Local MCP is not a filesystem sandbox.** Native Scene permits filesystem mesh imports by default; export paths are supplied directly by tool callers. Both native and npm MCP can overwrite writable files; native multi-node export now restricts formats, but that does not confine output directories. Run with a restricted working directory, minimal filesystem permissions and no unrelated secrets. This is granted tool authority, not a remote attack demonstrated here. [3][6][8]
- **HTTP has useful limits but no authentication/TLS/tenant authorization.** It defaults to loopback, disables filesystem imports, caps request bodies at 16 MiB and eval statements at 1,024, and uses a bounded worker queue. Imports cap bytes/faces and rendering caps dimensions. Docker changes binding to all interfaces and declares no non-root USER. Put it behind authenticated TLS and OS/container isolation rather than exposing its port directly. [7][13][14][25]
- **Resource containment remains host-owned.** HTTP now bounds request/header lines at 16 KiB, counts at most 128 header lines as well as 64 distinct keys, rejects unsupported transfer encoding and adds a 15-second request-read budget. Remaining time is applied between lines/body reads, not within each fill_buf iteration of read_line_limited: this is not a proven strict wall-clock defense against trickled line input, nor a geometry execution deadline. Per-part face checks occur after geometry construction and do not establish total memory/time quotas. catch_unwind can recover some handler panics, not process OOM or a stuck calculation. No CORS policy is emitted, but that is not authentication and does not stop non-browser clients. [3][7]
- **No core model account is needed.** The inspected runtime paths perform local computation without a model API client or telemetry integration. An agent supplying scripts may still send design data to its own provider, and a deployed HTTP server receives uploaded meshes. Benchmark scripts explicitly call OpenRouter and can incur token charges; they are not required to use the engine and were not run. [6][7][9][26]

## Claims and Evidence

| Claim | Evidence and qualification |
|-------|----------------------------|
| Much smaller/faster than Blender | Real focused engine and bundled WASM; reported native footprint/latency were not rebuilt or measured. It implements a narrower workload, not feature-equivalent Blender. |
| 95.5–100% success, 3.49× fewer completion tokens | Author reports and raw JSONL exist. Small task sets, different reasoning levels, retries, retests and denominators must remain distinct; not an independent cross-lab replication. |
| Independent verification | The project uses external geometry libraries and checks, but the report is repository-authored, not a third-party audit. It explicitly substitutes planar slicing for unavailable Prusa/Orca slicers. |
| Transactional snapshots | Dedicated evaluator savepoints fix the prior undo-stack recovery defect; file outputs and durable crash recovery remain outside that transaction. |

The benchmark evidence is better than screenshots alone: task definitions, verifier code, reference meshes and result files are checked in. However, matrix_trials.jsonl contains **206 backend-result rows** at this revision (43 low, 24 medium, 24 high, 12 none for each of bpy and pipe), not a self-evident 254 paired trials. The report combines other Phase 1–2 suites, so this count alone does not disprove the aggregate; a versioned reconciliation is needed. Its aggregate cell “37/53 (79.1%)” means P1/P3 counts over 67 cases, not the fraction 37÷53. Headline 100% also refers to selected retest/sweep subsets, not all models on all trials. [15][16]

The verification report is now explicitly marked an archived v0.2 snapshot, correcting the earlier ambiguous 1.1 MB / 2.16 MB RSS / 722-token metrics. README now claims a 900-token MCP schema and roughly 0.8–0.99 MB WASM; the checked-in WASM is 1,002,345 bytes but was not rebuilt or executed. [1][17]

New evidence includes 35 complex-ABC JSONL rows, stress suites and live-LLM/autoresearch reports. live_llm_ab_sweep.json reports 33 cases per arm: main 18/33 pass@3 and 33/33 watertight, versus new 17/33 pass@3 and 29/33 watertight. These experiment labels are not a measured comparison of reviewed HEAD against v0.4.2. The sagent report's Track A lists a 3.88% gain for its own run, not a universal kernel speedup. Selected 100% subsets must not be generalized; no performance, cost or binary reproducibility claim was reproduced here. [33][34][35]

## Maturity, License and Verification

Anonymous metadata checked on 2026-12-04 showed 5,291 stars, 426 forks and last push 2026-12-03T21:46:56Z: popularity snapshots, not quality evidence. Latest release v0.4.4 was published 2026-12-03T16:52:34Z at 2634f25098eb0bb8e44aa1da95f8e48b66496e2b; v0.4.3 resolves to 06d7898ff7dd4f5bd1b1ec591ea2094dc1d9bbd2. Reviewed main is newer than the release, with 48 commits reachable after the old v0.4.2 SHA. [27][28]

New push/PR CI runs locked release-mode core/lang/CLI/MCP/server tests, WASM/npm smoke and a local-path guard. It explicitly skips the named 10,000-operation fuzz test; its package list excludes forma-print. GitHub reports reviewed HEAD's CI successful. That is observed upstream CI, not local testing or proof all new E2E/print features are gated. Server release builds now use --locked; some actions/toolchains remain moving tags. Added adversarial and transaction/ergonomics regressions strengthen the evidence. [18][19][20][21][29][32][36]

The root GPL v3 text plus explicit “or later” declarations establish the intended current license. Preserve notices and assess copyleft compatibility before distributing modified/embedded versions; do not infer older releases had the same license. This review extracts no project code. Dependencies were inventoried from manifests/lockfile, not installed, vulnerability-scanned or independently license-audited. Bundled WASM was not executed or rebuilt to prove it matches the source. [2][22][23][24]

**Checks actually performed:** static inspection of the cited modules, workspace/package manifests, selected new-addon entry points and all three workflow files; anonymous repository/release/tag/CI reads; parsing/counting supplied JSONL and Cargo.lock as data; review citation/path, public-only content, template CSS/JS, link/markup and task-diff validation. **Not performed:** Rust/Node tests, build, performance or geometry validation, live service attacks, hardware access, external accounts, paid calls or dependency/model installation.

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

[1]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/README.md "Product and manifests"
[2]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/Cargo.toml "Workspace and GPL declaration"
[3]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-core/src/scene.rs "Scene, snapshots and limits"
[4]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-lang/src/lib.rs "Transactional evaluation"
[5]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-lang/src/pipeline.rs "Pipe parser and transaction commands"
[6]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-mcp/src/main.rs "Native MCP authority"
[7]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-server/src/main.rs "HTTP server"
[8]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/bin/forma-mcp.mjs "npm MCP host writes"
[9]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/lib/index.mjs "JavaScript/WASM loader"
[10]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-cli/src/main.rs "CLI Blender bridge"
[11]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-core/src/export.rs "Mesh export formats"
[12]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-core/src/boolean.rs "Boolean implementation"
[13]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-core/src/render.rs "Render bounds and SVG escaping"
[14]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-core/src/import.rs "Import bounds"
[15]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/docs/EXTENDED_BENCHMARK_REPORT.md "Extended benchmark report"
[16]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/bench/results/matrix_trials.jsonl "Raw matrix results"
[17]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/docs/VERIFICATION_REPORT.md "Verification report"
[18]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-core/tests/fuzz_invariants.rs "Randomized tests"
[19]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/tests/npm_smoke.mjs "npm smoke tests"
[20]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/.github/workflows/npm-publish.yml "npm publishing workflow"
[21]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/.github/workflows/server-release.yml "Server release workflow"
[22]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/LICENSE "GPL license text"
[23]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/package.json "Package manifest"
[24]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/Cargo.lock "Locked dependencies"
[25]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/Dockerfile "Container configuration"
[26]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/bench/eval_matrix.py "Paid benchmark harness"
[27]: https://api.github.com/repos/wrong-nebula/forma "Public metadata snapshot"
[28]: https://github.com/wrong-nebula/forma/releases/tag/v0.4.4 "Latest release; reviewed main is newer"
[29]: https://github.com/wrong-nebula/forma/actions/runs/47210323594 "Observed successful CI for reviewed HEAD"

[30]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-core/tests/mcp_ergonomics.rs

[31]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-print/Cargo.toml

[32]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/crates/forma-lang/tests/audit_regressions.rs

[33]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/bench/results/live_llm_ab_sweep.json

[34]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/bench/results/sagent_abcd_report.json

[35]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/bench/results/complex_abc/trials.jsonl

[36]: https://github.com/wrong-nebula/forma/blob/f5cb42d815fbd62818d0bb5935a55d00fd4b772e/.github/workflows/ci.yml
