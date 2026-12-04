# PixiJS (pixijs/pixijs)

**Repo:** https://github.com/pixijs/pixijs
**License:** MIT; preserve copyright and permission notices. Dependencies and assets need separate license checks.
**Reviewed:** 2026-12-04 (UTC)
**Revision:** 5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5 (default dev branch; commit dated 2026-11-30). Package version 8.23.0. Latest release observed: [v8.23.0](https://github.com/pixijs/pixijs/releases/tag/v8.23.0), published 2026-11-11, tag peeled to 1e707686d00a2a8cd6432b047e56034fc7e7a909. **This newer development snapshot is not verification of the release's contents.**
**Scope:** Manifests/license; application/scene/render groups; WebGL/WebGPU/Canvas systems; texture ownership/GC; asset parsers; HTML text; accessibility; tests/CI.
**Verification:** Static only. No installation, source execution, builds, unit/visual/GPU tests, exploit tests, accessibility-device tests or benchmarks. Anonymous public access checked.
**Stack:** TypeScript; WebGL/WebGPU/Canvas 2D; GLSL/WGSL; Jest/Electron; Rollup/esbuild.
**What it is:** A scene-graph 2D renderer for interactive graphics, games and visual editors, not a complete game engine or semantic web UI toolkit.

## Verdict

✅ **Deploy candidate for graphics-heavy 2D applications, with explicit asset and lifecycle boundaries.** Scene/render-pipe separation and batching are strong foundations. Fallback is not feature parity; resource GC is not application ownership; HTML text is not sanitized input; a canvas accessibility overlay is not an accessible application.

## What It Is

PixiJS supplies containers, sprites, graphics, text, meshes, masks, filters and asset loading/cache infrastructure. Application initialization and ticker/plugins connect these; persistence, authorization, physics and document semantics remain outside the core.

The README calls it the “fastest” and says it works “across all devices.” Those are marketing claims, not conclusions established here. Batching and reusable render-group instructions plausibly support good performance; workload, resolution, filters, texture churn and hardware decide actual results. [E1–E3]

## Stack

| Layer | Technology / responsibility |
|-------|-----------------------------|
| API | TypeScript; ESM/CommonJS exports and declaration routing |
| Scene | Containers, sprites, graphics, meshes and text |
| Rendering | Backend systems/adaptors and common render pipes |
| Assets | Resolver, promise-caching Loader, parsers and cache |
| Dependencies | earcut, eventemitter3, colord, xmldom, gifuct-js and others |
| Verification | Jest/Electron; visual, type, lint and declaration checks |
| Backend/auth | Application responsibility |

The manifest includes a prepare hook and build tooling; none was executed. Dependency ranges are not a vulnerability audit. [E1]

## Key Features

### Backend flexibility is conditional

At this snapshot, auto-detection defaults to **WebGL → WebGPU → Canvas**. A string preference reorders candidates; an array restricts them. Selection happens before a single renderer initialization: no catch-and-try-next loop surrounds initialization. Handle failures yourself. WebGL prefers WebGL2 but can fall back to WebGL1. [E2, E4]

Canvas 2D is present; claims that this source has no Canvas backend would be wrong. Its systems differ, and the mesh pipe registers only for WebGL/WebGPU. Treat it as a reduced-feature path that needs application testing, not identical GPU-scene output. WebGPU depends on a browser-exposed adapter/device, not just API naming. [E2, E5]

### Resource ownership remains explicit

Sprite destruction defaults to preserving texture; Texture destruction defaults to preserving source. TextureSource unload releases backend allocations; destroy tears down source state. Assets unload removes cache entries and delegates to parsers; image-parser unloading destroys texture and source. Shared atlas users need one ownership policy: unloading while live sprites reference the asset is not reference-counted scene ownership. [E6, E10]

Unified GC defaults to active, 60,000 ms maximum unused time and 30,000 ms frequency. It manages tracked rendering resources, not every application reference, asset-cache entry or subscription. Pair application destruction with intentional asset release; avoid destroying shared textures independently from each consumer. [E7]

### Device recovery exists, with limits

WebGL prevents default context-loss handling and broadcasts contextChange on restoration. Forced loss requests restoration; actual platform loss depends on browser restoration. WebGPU observes device.lost for **owned** devices, requests replacements and broadcasts contextChange; texture caches are invalidated. Teardown guards handle destruction during replacement. Shared devices are intentionally neither restored nor destroyed by PixiJS. [E4, E8]

Failed WebGPU restoration warns rather than switching to WebGL. Allocation recreation cannot reconstruct application-generated render-target contents or discarded CPU originals. Retain repaint/reload state and recovery UX. The device-loss test suite uses describeLocalOnly, which skips under GITHUB_ACTIONS: CI configuration is not evidence that this suite passes in hosted CI. [E8, E9]

### Asset loading is a trust boundary

Image/JSON parsers use fetch or image elements. Image-element CORS defaults to anonymous; fetch paths do not universally set credentials to omit, so browser defaults apply. CORS controls response readability, not destination authorization or privacy. Remote hosts observe requests. Control origins/redirects, CSP and fetch policy; budget bytes, decoded dimensions and asset counts. The reviewed loaders are not a universal hostile-input quota or authenticity layer. [E10]

Spritesheet metadata triggers subordinate image/multipack requests and copies source query parameters. Review derived destinations; avoid sensitive query strings. One manifest does not mean one request. No exhaustive telemetry audit or network trace was performed, so no blanket “zero network” claim is made. [E11]

**HTMLText needs special care:** measurement interpolates text and CSS into innerHTML and temporarily attaches an SVG/foreignObject tree to document.body. The inspected path is not a sanitizer or isolated origin. Prefer plain text for untrusted content or a separately vetted restrictive sanitization policy; trust CSS deliberately too. This is a source-confirmed injection sink, not a reproduced exploit or a claim that every HTML string executes. Accessibility debug output also interpolates title into innerHTML; leave debug off for untrusted labels. Normal accessibleText uses innerText and hints use an attribute. [E12, E13]

### Accessibility needs authored semantics

AccessibilitySystem overlays DOM controls on opted-in objects and maps names, hints, tab order and bounds. Authors still choose meaningful labels, focus behavior and keyboard interactions. Canvas pixels/text do not automatically become semantic content. Screen readers, moving/scaled scenes, reduced motion and complete keyboard workflows require application testing; no WCAG conformance is claimed. [E13]

## Architecture

The split is **scene → render-group instructions → pipes/batches → backend adaptors/systems**. RenderGroupSystem validates renderables, rebuilds instructions when needed and uploads batches. Renderer constructors assemble named extension lists for textures, buffers, shaders, targets and context/device state. Extension registration and optional imports make bundle composition behavioral, not merely packaging. [E2, E3, E5]

Texture versus TextureSource separates subimage frames from shared storage. This is useful architecture with a real lifetime contract—not a promise that destroying a scene object frees exactly its share of memory. No code was extracted. [E6]

## Maturity, Compatibility and Performance

Anonymous GitHub metadata observed 2026-12-04 reported 49,012 stars, 5,197 forks, last push 2026-12-01 and 487 open issues/pull requests combined. These are popularity/activity signals, not quality scores. Release, push and source-commit times are different clocks. [E14]

Static enumeration found **236 src/**/*.test.ts files**, not 236 passing tests. PR CI declares checks, unit, dist and visual jobs with an aggregate build gate. Units use Electron/Jest under Linux Xvfb; visuals use a fixed macOS runner profile. This is meaningful infrastructure, not an exhaustive browser/GPU matrix or proof of current green runs. Actions include mutable version tags; the push workflow references an action at master. Supply-chain hardening deserves separate review. [E9, E15]

README guidance distinguishes TypeScript/WebGPU declaration compatibility. Device code contains browser/vendor-specific capability choices—evidence of platform complexity, not universal correctness. Benchmark representative scenes on target browsers and integrated/mobile GPUs, including memory pressure, tail frame time and recovery. “Fastest” remains unverified. [E1, E8]

## Comparison

Scope comparisons, not measured rankings or fresh alternative audits:

| Choice | Prefer when | Tradeoff |
|--------|-------------|----------|
| [Phaser](https://github.com/phaserjs/phaser) | A complete 2D game framework is wanted | More game systems/conventions; PixiJS leaves engine composition to you |
| [Three.js](https://github.com/mrdoob/three.js) | Scenes are fundamentally 3D | 3D ecosystem rather than a 2D-centric model |
| [Konva](https://github.com/konvajs/konva) / [Fabric.js](https://github.com/fabricjs/fabric.js) | Editing/manipulation dominates | Compare editor/object-model features before building your own |
| DOM/SVG | Documents, forms and semantic UI dominate | Native semantics; dense animated sprite scenes may favor a renderer |

## Self-Hosting Notes

Bundle a pinned release and controlled assets into the application. This is a library, not a service requiring an account, database or paid core offering. Retain MIT notices and check dependency/asset licenses. The reviewed development SHA is evidence, not advice to ship an unreleased branch.

Before shipping: define ownership; test backend/feature compatibility and recovery; constrain untrusted HTML/assets; verify keyboard/screen-reader workflows; benchmark realistic scenes. Test the actual release deployed.

## Evidence

- **E1:** [README.md](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/README.md); [package.json](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/package.json); [LICENSE](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/LICENSE).
- **E2:** [src/rendering/renderers/autoDetectRenderer.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/autoDetectRenderer.ts).
- **E3:** [src/scene/container/RenderGroupSystem.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/scene/container/RenderGroupSystem.ts); [src/app/Application.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/app/Application.ts).
- **E4:** [src/rendering/renderers/gl/context/GlContextSystem.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/gl/context/GlContextSystem.ts).
- **E5:** [src/rendering/renderers/canvas/CanvasRenderer.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/canvas/CanvasRenderer.ts); [src/rendering/renderers/gl/WebGLRenderer.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/gl/WebGLRenderer.ts); [src/rendering/renderers/gpu/WebGPURenderer.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/gpu/WebGPURenderer.ts); [src/scene/mesh/shared/MeshPipe.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/scene/mesh/shared/MeshPipe.ts).
- **E6:** [src/scene/sprite/Sprite.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/scene/sprite/Sprite.ts); [src/rendering/renderers/shared/texture/Texture.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/shared/texture/Texture.ts); [src/rendering/renderers/shared/texture/sources/TextureSource.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/shared/texture/sources/TextureSource.ts); [src/assets/Assets.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/assets/Assets.ts).
- **E7:** [src/rendering/renderers/shared/GCSystem.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/shared/GCSystem.ts).
- **E8:** [src/rendering/renderers/gpu/GpuDeviceSystem.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/gpu/GpuDeviceSystem.ts); [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/gpu/texture/GpuTextureSystem.ts).
- **E9:** [src/rendering/renderers/gpu/__tests__/GpuDeviceSystem.test.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/rendering/renderers/gpu/__tests__/GpuDeviceSystem.test.ts); [tests/utils/localTest.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/tests/utils/localTest.ts).
- **E10:** [src/assets/loader/Loader.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/assets/loader/Loader.ts); [src/assets/loader/parsers/loadJson.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/assets/loader/parsers/loadJson.ts); [src/assets/loader/parsers/textures/loadTextures.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/assets/loader/parsers/textures/loadTextures.ts); [src/assets/loader/workers/loadImageBitmap.worker.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/assets/loader/workers/loadImageBitmap.worker.ts).
- **E11:** [src/spritesheet/spritesheetAsset.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/spritesheet/spritesheetAsset.ts); [src/assets/utils/copySearchParams.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/assets/utils/copySearchParams.ts).
- **E12:** [src/scene/text-html/utils/measureHtmlText.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/scene/text-html/utils/measureHtmlText.ts); [src/scene/text-html/utils/getSVGUrl.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/scene/text-html/utils/getSVGUrl.ts); [src/scene/text-html/HTMLTextRenderData.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/scene/text-html/HTMLTextRenderData.ts).
- **E13:** [src/accessibility/AccessibilitySystem.ts](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/accessibility/AccessibilitySystem.ts).
- **E14:** [public metadata](https://api.github.com/repos/pixijs/pixijs) and [release metadata](https://api.github.com/repos/pixijs/pixijs/releases/latest), observed 2026-12-04; mutable endpoints.
- **E15:** [.github/workflows/pull-request.yml](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/.github/workflows/pull-request.yml); [.github/workflows/push.yml](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/.github/workflows/push.yml); [.configs/jest.config.js](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/.configs/jest.config.js).

## Verification Results and Limitations

Citation paths were checked against the exact checkout; canonical-source dedup found no same-scope review. Artifact checks cover template substitution, unchanged template CSS/JavaScript, HTML structure, safe links, public-only content and task-only diffs—not PixiJS runtime behavior. No repository code, GPU workload or CI job was run. No exploit reproduction, exhaustive dependency/license audit, vulnerability-database review or current CI-result verification was performed.

---

**Attribution:** PixiJS Team, pixijs/pixijs; MIT. License credits Mathew Groves and Chad Engler (2013–2023). Independent analysis without copied implementation code.
