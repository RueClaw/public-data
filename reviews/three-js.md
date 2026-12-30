# Three.js (mrdoob/three.js)

**Repo:** https://github.com/mrdoob/three.js · [Offline guide source](three-js.html)<br>
**License:** [MIT core](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/LICENSE); keep copyright and permission notices in copies or substantial portions. Check third-party components and example assets separately.<br>
**Reviewed:** 2026-12-30 UTC<br>
**Revision:** [r188](https://github.com/mrdoob/three.js/releases/tag/r188), released 2026-12-21, package `three@0.188.0`, commit `ef8cc6431ec0caea30aa9326dcf5d55d83f77391`. The observed [dev tip](https://github.com/mrdoob/three.js/commit/88a99efe17046e89692d1fc35299628a79a994d8) was a different December 30 commit, not the review target.<br>
**Verification:** Static reading of selected renderer, scene, loader and instancing paths, manuals, package/build metadata, unit tests and CI. No upstream install, execution, tests, demos, device benchmarks or asset inspection. The guide is an independent ownership model.<br>
**Stack:** JavaScript modules, WebGL 2, WebGPU, GLSL, WGSL and Three.js Shading Language (TSL).<br>
**What it is:** A browser 3D library for teams building custom product viewers, maps or interactive scenes that need control over rendering and loading.

## Verdict

✅ **Deploy candidate for a WebGL 2 viewer with an explicit resource lifecycle.** A mesh can leave the scene while its texture still serves another mesh. Three.js lets applications express that sharing efficiently, but only the application knows when the final user has gone. Treat WebGPU as a separate compatibility project, especially if the viewer already has custom shaders.

## Architecture and renderer choice

The [package](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/package.json) declares development tooling but no regular runtime dependencies. Its exports separate the [classic entry](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/Three.js), [WebGPU entry](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/Three.WebGPU.js), TSL and addons. The [build](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/utils/build/rollup.config.js) processes shader sources; consuming published modules avoids rebuilding the library. [GLTFLoader](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/examples/jsm/loaders/GLTFLoader.js) imports core types from `three`. Resolve core and addons to one release and one installation; for CDN imports follow the [same-version, same-provider rule](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/manual/pages/installation.html#L253). Upgrade them together and rerun a representative material, loader and post-processing scene at each migration.

| Starting point | Choice at r188 | Why |
|---|---|---|
| Existing GLSL custom materials or EffectComposer passes | [WebGLRenderer](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/renderers/WebGLRenderer.js#L58-L104) | Targets WebGL 2, not WebGL 1. Keeps the existing shader path. |
| New node-based materials | [WebGPURenderer](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/renderers/webgpu/WebGPURenderer.js) with a fallback test | TSL can produce WGSL or GLSL. Exercise native WebGPU and forced WebGL 2 separately. |
| Neither backend initializes | Offer a static alternative | A second initialization attempt can also fail. |

The [common renderer](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/renderers/common/Renderer.js#L950-L995) can retry backend initialization with WebGL 2. **That does not instantiate the classic renderer.** The [r188 manual](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/manual/pages/webgpurenderer.html#L140-L160) still calls the new renderer experimental and excludes ShaderMaterial, RawShaderMaterial, onBeforeCompile modifications and the old composer stack. Port those effects to node materials and the new post-processing pipeline before counting fallback as supported. For manual rendering [await initialization](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/renderers/common/Renderer.js#L1885-L1907); [setAnimationLoop](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/renderers/common/Renderer.js#L2472-L2480) handles initialization on this path.

## Worked failure: one checkerboard, two boxes

Suppose A and B have private geometries and materials but share one texture. A product switch retires A. [Object3D.remove](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/core/Object3D.js#L822-L851) changes parentage; it does not free buffers. Dispose A’s private geometry and material if neither will return. **Keep the map**: disposing a material does not dispose its textures. Walking every texture on A and disposing it unconditionally can force a fresh upload when B draws, even if the picture looks correct.

When B retires, release its private resources and call `texture.dispose()` once no cache or other scene needs the map. Count ownership by resource identity, not by subtree. If the source is a shared ImageBitmap, manage its final close separately. The [disposal manual](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/manual/pages/how-to-dispose-of-objects.html) also distinguishes reusable resources from disposed renderers and controls. During repeated swaps, look for a plateau in renderer memory counters rather than zero: internal resources may persist.

## Frame budget and image correctness

- **Size once per change.** For a continuous scene use one [animation loop](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/README.md); for a static viewer redraw on changes, including completed loads. With CSS owning layout, [resize the buffer](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/manual/pages/responsive.html), update the perspective camera aspect and projection, and avoid applying device scale twice. [WebGLRenderer](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/renderers/WebGLRenderer.js#L688-L689) multiplies both axes by pixel ratio. A 1200 × 800 view becomes 2400 × 1600 at 2×: 3.84 million pixels instead of 0.96 million per full-size pass. That is not a measured fourfold frame-time increase. Cap scale based on measurements.
- **Separate image readiness from handle creation.** [TextureLoader.load](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/loaders/TextureLoader.js#L50-L73) returns a texture before the image callback marks it for upload. Gate initial presentation on successful loading, handle errors, and ignore stale completions after a scene swap. A load callback is not proof of GPU upload.
- **Label by meaning.** For ordinary sRGB base-color images set `SRGBColorSpace`; keep normal and roughness data at `NoColorSpace`. Lighting uses Linear-sRGB. Check the final output conversion, particularly in custom shaders, before compensating with brighter lights. See the [color pipeline](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/manual/pages/color-management.html).

## Drawing, picking and physics are different budgets

[InstancedMesh](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/objects/InstancedMesh.js) reduces draw submissions for copies sharing geometry and material. After transform edits, flag the instance matrix for upload and refresh stale bounds. A single broad bound can admit an entire spread-out batch. Its [raycast](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/src/objects/InstancedMesh.js#L268-L310) checks a sphere, then visits each instance and marks hits with instanceId. Fewer draws do not guarantee faster picking.

Profile the bottleneck: use a [mesh BVH](three-mesh-bvh.md) for expensive triangle searches, spatial grouping or an object index for too many candidate objects. A ray reports intersections; it cannot integrate moving bodies or solve contacts. For that compare [JoltPhysics.js](jolt-physics-js.md) as a complementary simulation layer, with explicit synchronization of transforms. For a single static product angle, a pre-rendered image avoids the whole runtime.

## Shipping boundaries and confidence

Serve the client and approved assets over HTTPS. Keep authorization on the asset service, not in public JavaScript. Restrict loader URLs to intended origins, configure cross-origin access deliberately and budget decoded textures and geometry, not just transfer size. These are deployment recommendations, not a security assessment.

Check the distribution manifest beyond the root license. The bundled [Draco documentation](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/examples/jsm/libs/draco/README.md) identifies Apache 2.0; the example [Damaged Helmet notice](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/examples/models/gltf/DamagedHelmet/README.md) identifies Attribution-NonCommercial terms. Do not assume that model is cleared for commercial use by the engine license.

[CI configuration](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/.github/workflows/ci.yml) includes lint, unit and addon checks, builds and end-to-end work. The sampled [InstancedMesh disposal test](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/test/unit/src/objects/InstancedMesh.tests.js) calls disposal with zero assertions. It can catch a throw, not establish GPU reclamation. No CI result or renderer parity is inferred. Before shipping, repeat a shared-texture swap on target devices, compare expected colors and measure frame time and picking separately.

**Attribution:** [three.js authors](https://github.com/mrdoob/three.js), MIT core. Independent review and illustration.
