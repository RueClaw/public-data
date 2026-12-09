# ArchLang (ChanMeng666/archlang)

**Repo:** https://github.com/ChanMeng666/archlang
**License:** MIT; retain copyright/permission notices and applicable third-party notices.
**Reviewed:** 2026-12-09 (UTC)
**Revision:** 0fe726931b69e2505046202c4b1a41aa79ca65dc (main snapshot; root package 1.72.1). Scope: compiler pipeline, environment/cache/budget boundaries, CLI writes, MCP, playground storage/sharing/telemetry, manifests, selected tests and CI.
**Verification:** Static source inspection and anonymous GitHub metadata only; no source execution, installations, builds, tests, hosted-tool calls or model calls.
**Stack:** TypeScript, Node ≥18, browser workers; optional PDFKit/resvg; MCP SDK/Zod; Cloudflare Workers/KV for hosted surfaces.
**What it is:** A textual floor-plan language and drawing/analysis toolchain for people and coding agents. Not a software-architecture diagram language, an image-to-plan model, or a BIM system.

## Verdict

⚠️ **Interesting — a substantial plan compiler worth a controlled local trial, not a construction authority.** Its strongest idea is giving agents a concrete language with geometric feedback instead of asking an image model for plausible plans. Implementation and regression infrastructure are substantive, but deterministic output depends on fixed inputs/environment and disciplined cache use; hosting, persistence and building-safety boundaries remain the integrator's responsibility.

## What It Is

ArchLang turns named rooms, walls, openings, dimensions and furniture in .arch text into plans and machine-readable diagnostics. A person or external AI writes the source; this repository supplies the compiler and feedback, not the AI model. SVG is default, with DXF/PDF/PNG export paths and a separate 3D-preview package. The README explicitly excludes permit drawings, BIM/IFC, image reading, and full sections/elevations. ArchCanvas is a separate hosted application built on it, not this repository's identity. [E1, E2]

Its useful audience is developers building constrained plan-authoring tools, agents iterating on spatial briefs, and designers exploring reproducible schematic layouts. Reachability and computed areas are useful feedback, not evidence of structural integrity, accessibility compliance, fire safety, surveyed accuracy or jurisdictional approval. Reproduced geometry is not a certified building. [E1, E3]

## Stack

| Layer | Technology and boundary |
|---|---|
| Compiler | TypeScript lexer/parser, import linker, resolved IR, scene builder, SVG backend |
| Environment | Injectable World for import reads and clock; default has no readable modules |
| Exports | Backend-neutral scene; optional PDFKit, native resvg and CJK font package |
| Agent interfaces | CLI/shared MCP tool definitions; local stdio or stateless Cloudflare HTTP |
| Browser | Playground compile worker, localStorage, optional hosted sharing; separate web component/3D packages |
| Tests/build | Vitest, fast-check, Playwright, TypeScript, Biome, tsup; npm lockfile |

The root SVG compiler declares no mandatory runtime dependencies. That is not a zero-dependency claim for the monorepo, native exporters, MCP or hosted viewer. MCP uses SDK and Zod ranges; a checkout lockfile does not pin every downstream consumer. No dependency vulnerability audit or registry-attestation verification was performed. [E2]

## Key Features

### A real compilation pipeline

The public compile entry memoizes a shared parse → link → resolve → render pipeline. A backend-neutral scene separates geometry from output formatting, with registry-based element definitions. Structured diagnostics/source spans support repair loops; MCP calls compiler/analysis functions rather than replacing geometry with model guesses. These are concrete advantages. Universal byte identity was not independently tested and should be interpreted at pinned versions/options/environment. [E3, E4]

### Explicit environmental authority

World isolates environmental reads. The default cannot resolve imports; a virtual World uses an in-memory map. The Node adapter checks lexical and real paths against the configured import root and entry plan's own directory, permits only .arch imports, and checks a 1 MiB per-module cap before and after reading. This is useful defense, not an OS sandbox: the plan directory remains an additional root, plugins are trusted JavaScript callbacks, and separate realpath/stat/read operations are not race-proof filesystem capabilities. Use an isolated read-only directory for hostile submissions. [E5]

### Real resource budgets, incomplete service isolation

The evaluator has a 5,000,000-step meter; drawing has a 300,000-unit estimate across storeys. Selected regression sources exercise nested loops, branching recursion, growing strings and multiplied drawing costs. However, the core has no input-byte/request-rate cap, synchronous work blocks its calling thread, and the 64-entry compile cache is count-bounded rather than byte-bounded. Large source strings/results can retain substantial memory below those limits. Use process/worker isolation plus byte, concurrency and memory quotas. [E6, E7]

The hosted adapter separately caps an argument at 64 KiB, a body at 256 KiB, and MCP requests at 600 per address per 60 seconds; SVG cache misses have a separate 3,000/minute limit. Configuration sets 5,000 ms CPU, while the limits module still calls source sizing interim. These are source/config observations, not measured deployment guarantees. Per-request CPU and per-address abuse guards do not cap total spending under distributed traffic. [E8]

## Architecture and correctness findings

**Cache freshness is an integration footgun.** The compile key includes World object identity, not hashes of current imported content or clock results. Reusing a mutable World after an import changes can return a previous result for unchanged entry text/options. Recreate the environment and invalidate caches when its contents change; do not infer filesystem freshness from a compile call. This is a static control-flow finding, not an executed reproducer. [E7]

**Cached results are shared mutable objects.** A hit returns the same CompileResult reference; the cache test explicitly asserts identity. Treat returned results/AST/scenes as immutable or clone before mutation, otherwise caller edits can contaminate subsequent hits. The key is constructed even with noCache set: that option avoids retained compile results, not all key allocation or all pipeline caching. [E7]

**Safety claims must stay narrow.** The README distinguishes advisory checks from area/reachability, and the separate extruded 3D preview has documented omissions. Regression suites support engineering confidence, not architectural certification. Browser SVG sanitization is defense in depth for compiler output: its helper explicitly does not inspect CSS/other attributes and is not a general hostile-SVG sanitizer. Do not reuse it as an arbitrary-upload security boundary. [E1, E9]

## Security, privacy and authority

- **Local versus hosted matters:** local compilation needs no model credential/account. Hosted MCP necessarily discloses submitted source to that service and infrastructure. Its public Worker uses wildcard CORS and stateless sessions, with rate controls rather than account authorization: an intentional public compiler API, not tenant isolation. Add auth/quotas for a private deployment. [E4, E8]
- **Telemetry is minimized, not absent:** the hosted handler records allowlisted method/tool/outcome/diagnostic-code analytics. Configuration disables Workers observability because SVG paths contain plan payloads. Playground edit/action telemetry uses same-origin sendBeacon, honors DNT/GPC, and excludes plan text from inspected events. This does not verify live operator configuration or all infrastructure retention. [E8, E10]
- **Sharing discloses source:** full links contain compressed, not encrypted, plans. Short links upload payloads to KV using content-derived IDs, with no TTL on the inspected write. SVG URLs also carry source and may be publicly cached. Do not treat these links as confidential or as controlled-retention backups. [E11]
- **Agent permissions remain external:** source transformations/rendering are distinct from the surrounding agent's filesystem/process authority. Treat plans and upstream prompts as data, not permission for extra execution/network access. [E4, E5]

## Persistence and recovery

The core has no durable job queue/transactional project database: process caches are ephemeral and source files are the durable asset. Playground localStorage helpers swallow quota/disabled-storage failures so editing continues; graceful UI degradation is not an assured save. Export source and version it. [E7, E12]

CLI writeBack rechecks an expected source hash and can create a .bak before overwrite. But writeOutput uses direct writeFileSync, not temp-file plus atomic rename; crashes/concurrent writers still require external backups. Hosted short-link allocation uses read-then-write KV, with an explicitly documented eventually consistent prefix-collision race, not a strongly transactional immutable store. No recovery/durability behavior was exercised. [E12, E11]

## Maturity and evidence

Anonymous metadata on 2026-12-09 reported **354 stars, 35 forks, 16 open issues/PRs**, last push **2026-12-09T04:58:32Z**. The newest returned release was **v1.72.1**, published **2026-12-07T12:54:47Z**. These indicate activity, not safety. Governance names a single lead maintainer; the README acknowledges AI-assisted development. [E1, E13]

There are **614 .test.ts files under root test/**, plus workspace suites. Inspected cases cover cache eviction, evaluation budgets and drawing estimates. Vitest wires workspace tests/fast-check; coverage is intentionally report-only without thresholds. CI includes Node/Windows legs, E2E, drift checks and path/proven-tree skip logic: green aggregate status is not evidence every test ran on every event. [E6, E7, E14]

The anonymous Actions API for this exact SHA returned completed/success CI, CodeQL, Plugin validate and Deploy workflows. Individual jobs/logs were not exhaustively inspected. Release configuration uses OIDC and npm --provenance, evidence of a configured supply-chain mechanism rather than independent verification of a published tarball. [E14, E15]

## Comparison

| Need | ArchLang | Alternative/category |
|---|---|---|
| Diffable plans and agent diagnostics | Targeted geometry and feedback | Generic SVG scripting needs custom room semantics |
| Manual interior layout | Text-first with preview | Sweet Home 3D offers a GUI-first workflow |
| BIM/IFC building models | Explicitly out of scope | FreeCAD BIM or Bonsai/IfcOpenShell |
| General programmable solids | Separate limited 3D preview | OpenSCAD targets solid modeling, not floor-plan semantics |

These are scope comparisons, not fresh comparative benchmarks. Start locally for schematic experiments; choose BIM/CAD when its model and professional workflow are the actual deliverable. A floor-plan DSL is justified by semantic diagnostics and reproducibility, not replacing every CAD tool.

## Self-Hosting Notes

For a future trial, pin versions/dependencies, separate plan input from credentials, supply a narrow World, isolate synchronous compilation, and enforce byte/memory/concurrency ceilings. Test import invalidation and output invariants before embedding. Start with local SVG; optional native PNG/PDF/fonts expand the dependency surface. Cloudflare hosting adds paid CPU configuration, rate bindings, analytics and potentially KV retention responsibilities; none were provisioned. Keep real building decisions under qualified human review.

## Evidence

Source citations are pinned to the reviewed SHA. API links are mutable metadata snapshots.

- **E1:** [README.md](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/README.md), [GOVERNANCE.md](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/GOVERNANCE.md).
- **E2:** [package.json](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/package.json), [packages/mcp/package.json](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/packages/mcp/package.json).
- **E3:** [src/compile.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/compile.ts), [src/pipeline.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/pipeline.ts).
- **E4:** [packages/mcp/src/tools.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/packages/mcp/src/tools.ts).
- **E5:** [src/world.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/world.ts), [src/cli/io.ts#L430-L482](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/cli/io.ts#L430-L482), [src/types.ts#L135-L158](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/types.ts#L135-L158).
- **E6:** [src/expr.ts#L780-L796](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/expr.ts#L780-L796), [src/draw-budget.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/draw-budget.ts), [test/step-budget.test.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/test/step-budget.test.ts), [test/drawing-budget.test.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/test/drawing-budget.test.ts).
- **E7:** [src/compile-memo.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/compile-memo.ts), [test/cache.test.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/test/cache.test.ts), [src/input-limit.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/input-limit.ts).
- **E8:** [packages/mcp-worker/src/app.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/packages/mcp-worker/src/app.ts), [packages/mcp-worker/src/limits.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/packages/mcp-worker/src/limits.ts), [packages/mcp-worker/wrangler.jsonc](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/packages/mcp-worker/wrangler.jsonc).
- **E9:** [packages/web-component/src/svg-sanitize.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/packages/web-component/src/svg-sanitize.ts).
- **E10:** [playground/src/telemetry.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/playground/src/telemetry.ts).
- **E11:** [src/share.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/share.ts), [playground/worker/app.ts#L286-L310](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/playground/worker/app.ts#L286-L310), [playground/worker/share-core.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/playground/worker/share-core.ts).
- **E12:** [playground/src/storage.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/playground/src/storage.ts), [src/cli/io.ts#L855-L902](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/src/cli/io.ts#L855-L902).
- **E13:** [GitHub metadata](https://api.github.com/repos/ChanMeng666/archlang), [GitHub metadata](https://api.github.com/repos/ChanMeng666/archlang/releases?per_page=5).
- **E14:** [vitest.config.ts](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/vitest.config.ts), [.github/workflows/ci.yml](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/.github/workflows/ci.yml), [GitHub metadata](https://api.github.com/repos/ChanMeng666/archlang/actions/runs?head_sha=0fe726931b69e2505046202c4b1a41aa79ca65dc&per_page=10).
- **E15:** [.github/workflows/release.yml](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/.github/workflows/release.yml).
- **E16:** [LICENSE](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/LICENSE), [THIRD-PARTY-NOTICES.md](https://github.com/ChanMeng666/archlang/blob/0fe726931b69e2505046202c4b1a41aa79ca65dc/THIRD-PARTY-NOTICES.md).

## Verification limits and licensing

Anonymous public access and cited source paths were checked. This is a selective static review, not a complete audit of the compiler, dependencies, geometry algorithms or hosted infrastructure. No benchmark, exploit, visual output, crash-recovery or design-code compliance test was run. Public CI status is separate from reviewer execution. Next checks should cover import/cache invalidation, realistic memory ceilings, interrupted writes, target-CAD interoperability and professional evaluation of generated plans.

The actual MIT license permits modification/commercial reuse with notice obligations and a warranty disclaimer. THIRD-PARTY-NOTICES includes adapted OpenPlan3D and ezdxf material under MIT notices; fonts and optional packages have their own applicable terms. No upstream code was extracted. [E16]

**Attribution:** Chan Meng / ChanMeng666/archlang, MIT and applicable third-party notices.
