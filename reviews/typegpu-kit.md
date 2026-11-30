# TypeGPU Kit (software-mansion/typegpu-kit)

**Repo:** https://github.com/software-mansion/typegpu-kit
**License:** MIT for the kit; preserve copyright and permission notices. Bundled Inter font/baked data are OFL-1.1; native vendored Draco carries Apache-2.0.
**Reviewed:** 2026-11-30 (UTC)
**Revision:** `7a44e704d60c3bb8b8e9b0f3c16333714a1b0439`, tag `v0.1.1`; package version 0.1.1. Scope: core kit, browser/shared hosting, selected native adapters, asset loaders, starter CLI, tests, workspace and workflows; rendering modules sampled, not exhaustively audited.
**Verification:** Static source review only. No installation, source execution, tests, builds, browser/GPU/device access, camera access, model downloads or live application probes. Anonymous GitHub metadata and HTTPS checkout verified.
**Stack:** TypeScript, TypeGPU/WebGPU, pnpm; optional React Native/WebGPU/worklets; Astro documentation and Vite starters.
**What it is:** Software Mansion’s composable GPU modules for graphics and simulation, not an AI kit, complete game engine or hosted rendering service.

---

## Verdict

⚠️ **Interesting — unusually explicit GPU ownership, but adopt with application-level recovery and asset controls.** The encoder-first design is useful for developers who want reusable rendering and compute pieces without surrendering their frame loop. Lifecycle handling and regression-test source are substantial; version 0.1.1, GPU tests outside ordinary CI, and unverified hardware behavior make a production-readiness claim premature.

## What It Is

The kit sits above TypeGPU. It supplies frame clocks, render targets, post-processing, particles, text, geometry, glTF ingestion, readback and simulation structures. You choose modules and pass your root, encoder or render pass into them. This is a lower-level composition library, not a retained scene graph that decides pass ordering for you. The README’s web and React Native scope matches the exports and host adapters [1,2,5].

The repository also contains a project generator, shared examples, an Astro documentation application and an Expo native example host. Its large visual catalog is evidence of intended breadth, not independently reproduced rendering quality. Web imports do not require React; native entry points do. The optional TypeScript fork enables vector operators, while ordinary TypeScript can use explicit math functions [1,2].

## Stack

| Layer | Tech |
|-------|------|
| Core | TypeScript modules on TypeGPU; WGSL generated through the TypeGPU toolchain |
| GPU | WebGPU roots, encoders, passes, buffers and textures |
| Web | Canvas, ResizeObserver, requestAnimationFrame, optional video elements |
| Native | React Native, react-native-webgpu, react-native-worklets; separate entry points |
| Development | pnpm 11.18.0, Node >=24.2.0, Vite, Vitest; Astro docs |
| Storage/auth/backend | No application database or authentication service; caller supplies asset access policy |

The workspace selects TypeGPU 0.12.12, whereas the published kit declares peer compatibility with `^0.12.11`; React is an optional `*` peer. `wgpu-matrix` is the direct runtime dependency. Noise/color peers, optional native/test/font-baking dependencies, and patched compiler/Metro tooling mean the complete toolchain is more involved than the core dependency count suggests. A lockfile and frozen installs improve reproducibility, not proof of dependency safety [2,11].

## Key Features

### Modules record; the application decides

`frames.create` supplies one fresh frame/encoder and submits after a synchronous recorder. It rejects nested frames, decreasing/nonfinite time and promise-returning recorders. Explicit `frame.submit()` permits additional submits: the README’s “one submit” describes the normal composition path, not an unconditional guarantee. This is a useful boundary for combining custom compute and rendering [1,3].

### Ownership is a real API

`owner` collects resources and cleanup callbacks, destroys in reverse order, attempts remaining cleanups after errors, and immediately frees resources registered after destruction. Browser surfaces disconnect resize observers, and a WeakMap ensures an old host cannot unconfigure the canvas claimed by its replacement. These are concrete defenses against asynchronous scene replacement races, not just lifecycle documentation [4,5,17].

### Bounded asynchronous work, when requested

Pipeline warm-up yields after a default 8 ms startup budget and supports `maxInFlight` and AbortSignal. The default concurrency remains unlimited; the cap counts warmable items, each of which may start multiple pipelines. Abort prevents new starts but waits for started work to settle, so it is not a hard timeout. Readback uses a configurable staging ring (three buffers by default), skips busy slots and rejects pending readers on destroy; `next()` can wait indefinitely if the application never captures again [6,7].

### Rendering and asset building blocks

The exports cover lighting, mesh pools, ambient occlusion, bloom, TAA, depth of field, text, particles and simulation utilities. Target sets rebuild on size change, release old textures before allocating replacements, and mark failed rebuilds unfitted for retry. This avoids holding two complete target sets during resize, at the cost of losing the old set before replacement succeeds [2,8]. No comparative speed, image-quality or memory benchmark was reproduced.

## Architecture

`packages/typegpu-kit/src/index.ts` and subpath exports form the library boundary. `frames`, `targets`, `owner`, `pipelines` and `readback` establish the common execution/resource contracts; `render`, `post`, `particles` and `text` supply specialized GPU work. `hosting.stage` owns a scene’s frame animation, attachments and teardown; `web.host` supplies browser root/surface creation. Native host/react/runtime adapters connect the same scene contract to native canvases and worklets. Geometry and radix sort are vendored from identified TypeGPU revisions with local differences documented [2–8,14].

### Browser/GPU lifecycle and recovery

- Canvas size follows layout with a default pixel-ratio cap of 2 and clamps to the device’s maximum texture dimension. Size application is deferred to texture acquisition; the implementation notes a WebKit pixel-ratio-change limitation [5].
- Pausing is explicit for offscreen canvases; hidden-tab behavior relies on browser animation-frame suspension. Native `useScene` also tracks app foreground state. Neither observation proves a cross-browser/device support matrix [5,10].
- Default uncaptured GPU errors stop a stage. The new `onUncaptured` callback can keep web/shared-host frames running, but device loss still stops them. Events on a shared device cannot identify which scene caused an error [4,5].
- **Stopping is not teardown or restoration.** `stage.fail` destroys animation/frame recording, not the scene and all host resources; callers still must destroy the host. There is no automatic device reacquisition and scene-state replay in this reviewed path. Native documentation directs remounting with a new key to restart [4,10].
- Releasing owned values does not await every promise previously started through them. Keep cancellation and late-result handling explicit in application code [4].

### Persistence

GPU buffers and temporal history are runtime state, not durable scene checkpoints. The inspected debug panel persists layout through localStorage with failures caught; docs store presentation/album preferences separately. Neither provides recovery of an application’s simulation after reload or device loss. Keep authoritative state or deterministic reconstruction inputs outside GPU-only resources if continuity matters [4,9,10].

## Security and Privacy

**Asset URLs are a trust boundary.** `gltf.load` accepts a caller-supplied fetch or global fetch, resolves dependent buffers/images and loads them concurrently. Absolute schemes pass through its URI resolver; each response is fully materialized with `arrayBuffer()`. It checks HTTP status, GLB chunk/accessor bounds and unsupported extensions, and defaults to a 256 MiB mesh-output budget. That budget is not a network-download, image-decode or aggregate-memory cap: dependent assets have already been fetched before `modelOf` applies it [12].

For untrusted models, supply a fetch wrapper with allowed origins/schemes, redirect checks, byte/concurrency limits and cancellation. Never attach authorization headers indiscriminately to model-selected absolute URLs. Browsers retain their own fetch/CORS restrictions; this library does not introduce an authenticated server or CORS bypass. In a privileged non-browser loader, unrestricted URLs become a separate request-policy risk. These are static integration risks, not a demonstrated exploit [12].

**Video cleanup is deliberately split.** `web.video.destroy()` cancels its frame watcher but leaves the video/stream alive. The docs camera helper requests permission when initialized and stops tracks on normal stop/abort, including a late stream after cancellation. Applications reusing the core wrapper must provide their own consent flow and stop MediaStream tracks; destroying the GPU wrapper alone does not turn the camera off [5,13].

No credential store or telemetry uploader was identified in the inspected core/host/asset paths; this is not an exhaustive network audit of the deployed docs or dependency tree. Asset fetching and browser permissions remain real external interactions. The starter CLI copies packaged files to a new/empty directory and prints installation commands rather than automatically installing dependencies; source, build plugins and optional native decoders still execute with developer authority if installed [15].

## Maturity, Tests and Evidence

Anonymous repository metadata retrieved 2026-11-30 reported 96 stars, 10 forks, 13 open items in GitHub’s combined issue/PR counter, and last push 2026-11-26T14:51:36Z. These are a dated activity snapshot, not quality metrics. Releases list v0.1.0 (2026-11-23) and latest v0.1.1 (2026-11-26T14:51:37Z); the v0.1.1 tag resolves to the reviewed SHA [16].

The latest release describes error-reporting continuation, capped/cancellable pipeline compiles, canvas replacement cleanup, bloom rebinding and TAA changes. The reviewed host/compile code and regression-test cases substantiate the first three design changes; visual/performance claims were not measured [4–6,16].

The kit contains **69 `*.test.ts` files and 40 `*.test.gpu.ts` files**, counted statically under its tests directory, not test cases or passing results. Sampled tests cover teardown errors, late scene creation, uncaptured errors/device loss, canvas replacement and compile abort/caps. The recording-root approach exercises contracts without a physical GPU; Dawn helpers support GPU tests [17].

Ordinary CI runs type checks, lint/format, unit tests and package checks with a frozen lockfile. It explicitly omits GPU tests and the docs build; a separate docs workflow builds on the release branch/manual dispatch. The local aggregate test script includes GPU/docs checks. Publication configuration requests npm provenance and uses an OIDC-capable workflow, but no npm artifact/signature audit or CI run-result verification was performed. Actions use version tags rather than immutable commit pins [11,18].

**Review verification:** inspected source and pinned provenance; counted test files; reviewed workflow definitions and selected regression assertions. Tests/builds were not run. No dependency vulnerability scan, browser rendering, performance comparison, camera/native test, GPU leak measurement, release-binary inspection or hostile-input fuzzing was performed.

## License and Reuse

MIT permits commercial reuse/modification with the copyright and permission notice retained and no warranty. Do not flatten third-party materials into that grant: Inter’s font and baked outputs carry SIL OFL 1.1, and the native app’s vendored Draco license is Apache-2.0. The vendored geometry/sort READMEs identify upstream source revisions; examples and downstream assets/dependencies still deserve their own distribution audit. No source modules or media were extracted into this review [14,19].

## Comparison

These are architectural fit comparisons, not benchmark rankings.

| Aspect | TypeGPU Kit | Direct TypeGPU/WebGPU | Three.js / Babylon.js |
|--------|-------------|----------------------|-----------------------|
| Control | Caller-owned loop, encoder and pass order | Maximum control; implement utilities yourself | Higher-level engine/scene abstractions |
| Reuse | Ready-made GPU effects and simulation modules | Lower-level primitives | Broader conventional 3D application ecosystem |
| Burden | Integrate state, recovery and asset policy | Integrate those plus rendering utilities | Accept engine architecture; validate chosen backend/features |
| Best fit | Custom render/compute composition | Bespoke minimal pipeline | General scene-oriented applications |

See [TypeGPU](https://github.com/software-mansion/TypeGPU), [Three.js](https://github.com/mrdoob/three.js) and [Babylon.js](https://github.com/BabylonJS/Babylon.js). For UI shader presets rather than scene/simulation building blocks, the existing [Shaders review](shaders.md) covers a different abstraction level; it is not a current compatibility certification.

## Self-Hosting Notes

This is a client library, not a server to deploy. A web application can bundle its selected modules and host static output/assets over HTTPS on a WebGPU-capable browser. Feature-detect support and present a useful unavailable/error state; the reviewed browser host is not a WebGL fallback renderer. Keep compatible TypeGPU/plugin versions pinned, and treat native worklets/Metro integration as a separate platform project [1,2,5,11].

Before shipping: run the unit/package and GPU suites in an approved environment, then test the real browser/device matrix; stress repeated mount/unmount/resize and device-loss recovery; bound model loading and allocation; explicitly own streams and controls; decide which uncaptured errors may continue; and implement restart/checkpoint behavior. Those checks would justify upgrading this from an interesting integration candidate to a deployment recommendation.

## Evidence

All source links below are pinned to the reviewed revision. Release/metadata links are retrieval-time evidence.

[1] [README](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/README.md)

[2] [Package exports and dependencies](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/package.json)

[3] [Frame execution](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/frames.ts)

[4] [Shared hosting and failure/teardown](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/hosting.ts)

[5] [Browser surfaces, host, pacing and video](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/web.ts)

[6] [Pipeline compile implementation](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/pipelines.ts)

[7] [Readback implementation](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/readback.ts)

[8] [Target allocation/rebuild](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/targets.ts)

[9] [Debug panel storage](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/debug/panel.ts)

[10] [Native React lifecycle](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/native/react.ts)

[11] [Workspace version/build policy](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/pnpm-workspace.yaml)

[12] [glTF loading and parsing](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/gltf/read.ts)

[13] [Docs camera ownership](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/apps/typegpu-kit-docs/src/examples/camera.ts)

[14] [Vendored geometry provenance](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/geometry/README.md)

[15] [Starter CLI](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-create-kit/index.js)

[16] [v0.1.1 release](https://github.com/software-mansion/typegpu-kit/releases/tag/v0.1.1), [anonymous repository metadata](https://api.github.com/repos/software-mansion/typegpu-kit), [releases](https://api.github.com/repos/software-mansion/typegpu-kit/releases).

[17] [Tests directory](https://github.com/software-mansion/typegpu-kit/tree/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/tests), [owner implementation](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/owner.ts).

[18] [CI](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/.github/workflows/ci.yml), [workflows](https://github.com/software-mansion/typegpu-kit/tree/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/.github/workflows), [local test scripts](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/package.json).

[19] [MIT license](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/LICENSE), [font provenance](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/fonts/README.md), [Draco license](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/apps/typegpu-kit-native/vendor/draco/LICENSE), [vendored sort provenance](https://github.com/software-mansion/typegpu-kit/blob/7a44e704d60c3bb8b8e9b0f3c16333714a1b0439/packages/typegpu-kit/src/sort/README.md).

---

**Attribution:** Software Mansion, software-mansion/typegpu-kit. MIT code; third-party terms as described above. Independent static analysis; no affiliation or endorsement implied.
