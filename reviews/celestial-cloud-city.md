# Celestial Cloud City (gokayfem/celestial-cloud-city)

**Repo:** https://github.com/gokayfem/celestial-cloud-city
**License:** No repository-wide license specified; public visibility is not a general grant to reuse or redistribute. The bundled shader-skills helper section is labeled MIT, which does not license the surrounding artwork/code.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** aa5f7369b05a7289fe90dafba1a8a77df7e878a1 — repository root, viewer/generator, assembly/render/benchmark tools, combined shader and representative module paths.
**Verification:** Static review only. No source execution, installs, shader compilation, browser/GPU rendering, benchmark, video export or live-demo testing. Independent text checks found the embedded shader exactly matches the 232,860-byte distribution shader and no fetch/XHR/WebSocket or browser-storage APIs in the viewer.
**Stack:** GLSL ES 3.00, WebGL2, vanilla JavaScript/HTML, Python utilities, external shader-skills tooling, Chrome/ANGLE Metal and FFmpeg for optional exports.
**What it is:** A specific procedural architectural artwork with an interactive viewer and offline rendering helpers—not a cloud platform, city-building application, general scene editor or AI service.

---

## Verdict

📚 **Study — substantial procedural graphics, not a deployment-ready reusable package.** The six-part SDF/volumetric composition and self-contained viewer are worth reading. Missing project licensing, machine-specific build dependencies, incomplete GPU-context recovery and overstated loop/device-safety claims make direct adoption premature. Seek permission before copying; qualify performance and recovery on target hardware before embedding.

## What It Is

The [README][readme] describes a golden-hour cloud city assembled from lanterns, a curved bridge, palace architecture, a floating island/citadel, volumetric skies and botanical details. Geometry is represented by signed-distance functions and procedural noise rather than scene mesh assets. The viewer renders a fullscreen triangle whose fragment shader performs the scene work; “zero meshes” should be understood as no authored scene meshes, not literally no rasterized primitive.

The intended audience is shader artists and graphics programmers studying a finished aesthetic scene. A fixed camera follows the bridge, with play/pause, time, speed and quality presets. It is not an editor, asset pipeline or navigation engine. The README's resolution-scale description has drifted: the checked viewer exposes mode presets and an automatic pixel budget instead of a direct resolution slider. [Viewer generator][viewer]

Anonymous GitHub metadata on the review date reported **1 star, 0 forks, 0 open issues**, last push **2026-11-29T18:38:02Z**. Releases and tags endpoints returned empty arrays. These are mutable observations, not quality or adoption evidence. The shallow checkout establishes the exact revision, not a complete development history. [Metadata][meta] · [Releases][releases] · [Tags][tags]

## Stack

| Layer | Tech |
|-------|------|
| Browser delivery | Single checked-in HTML file; inline JavaScript and shader; no package runtime required |
| Graphics | WebGL2 / GLSL ES 3.00; SDF raymarching, procedural materials, cloud volume integration |
| Source organization | Six part shaders, generated master source, bundled distribution shader |
| Build | Python standard library plus an external shader-skills bundle/check utility and validator |
| Export / benchmark | macOS Chrome with ANGLE Metal; FFmpeg/libx264 for MP4; optional Pillow/NumPy for pixel comparison |
| Backend / auth / database | None in the shipped viewer |

## Key Features

### Detailed procedural scene composition

The [master shader][master] combines distance/material pairs, early bounding-volume rejection, repeated architectural bays, procedural stone/gold/flora shading, shadows, ambient occlusion and cloud integration. [Assembly][assembly] reuses six parts but depends on line slices, marker searches and textual replacements; this is art-specific code generation, not a stable module interface. Some comments still say five modules. Small source edits can invalidate the slices or patches.

### Adaptive quality with important limits

The [viewer][viewer] compiles a Q1 shader, warms it up at 256×144, measures two draws using readPixels synchronization and chooses a device/profile-dependent pixel budget. Software rendering or a very slow probe defaults to a still frame. It skips drawing when hidden and offers manual Q1/Q2 presets; the shader has a Q3 four-sample path for offline quality.

The “safe on any phone” and “thermal” descriptions are stronger than the evidence. There is no temperature measurement, thermal API, watchdog or device matrix. The live governor measures wall-frame spacing and CPU submission time, not completed GPU work. Its upscale threshold is below 65% of the target frame interval, while the draw gate normally waits at least 92% of that interval: once the EMA settles, normal steady-state upward recovery is effectively gated out. Long pause/resume intervals can also inflate the EMA. These are static control-flow findings, not measured frame rates. [Viewer timing/profile code][viewer]

### A designed loop, not exact seamlessness throughout

Camera position wraps at 48 metres / 2.4 metres per second = 20 seconds; repeated architecture, periodic cloud noise and dust-mote phase support the loop design. However, lantern-flame deformation uses time frequencies 2.1 and 1.7 radians/second, which do not complete integer cycles in 20 seconds. Resetting viewer time therefore introduces a flame-state discontinuity. Its visibility was not rendered or measured; the unconditional “seamless” claim is not established. [Flame deformation][flame] · [Camera and final render][camera]

## Architecture

The flow is **six part shaders → assemble_master.py → src master → external bundler/checker → dist shader → build_viewer.py → index.html**. Export and benchmark tools consume the shader separately. The static equality check confirms the published viewer embeds the checked distribution shader verbatim; it does not establish that current source plus unavailable build-tool revision reproducibly generates that distribution.

The viewer caches programs by quality and sends resolution/time/frame/mouse uniforms to a fullscreen draw. Geometry, shading and volumes run in one fragment program rather than a multipass render graph. The low quality path reduces primary steps from 224 to 128 and shadow steps from 38 to 18, loosens the hit tolerance and reduces cloud work. That is a meaningful fidelity tradeoff, not a universal zero-loss optimization. [Quality branches][quality]

### Persistence and recovery

There is no saved scene, database, account, browser storage or durable preference state in the viewer. Reload resets time and controls; recovery is cheap because it is a deterministic visual demo, not an authoring tool.

The context-lost handler prevents default handling and stops draws, but the restored handler only clears flags and hides the overlay. It does **not** recreate cached WebGL programs, shaders or uniform locations, which become invalid on context loss. Its “tap or reload” copy has no corresponding tap recovery handler. Reload is the practical fallback; seamless restoration is not implemented. [Viewer lifecycle][viewer]

Video export stages PNG frames in a temporary directory, waits for completion, then invokes FFmpeg and deletes frames after success. Failures can leave frames behind, but there is no resumable job manifest or restart protocol; outputs may be overwritten. The default video duration is 10 seconds, not the claimed full 20-second loop. [Video exporter][video]

## Security, Privacy, Authority and Cost

- **Viewer:** No credential input, remote API client, account requirement, telemetry upload or browser-storage calls were found in the checked inline application. Device classification reads user agent, hardware concurrency and an optional unmasked GPU renderer locally; no exfiltration path was found. Hosting still exposes ordinary request metadata to the chosen host. This is a bounded source finding, not a network audit.
- **GPU authority/cost:** The browser runs a substantial shader automatically and performs a synchronous probe. No model, API or subscription spend is required by the source. Costs are hosting bandwidth, client GPU/battery/heat and optional export compute/storage; no timings or monetary estimates were verified.
- **Native helper boundary:** Build/render scripts invoke external Python tooling, Chrome and FFmpeg with the user's filesystem/process permissions. Chrome commands include GPU-sandbox disabling and GPU-blocklist overrides. Treat them as developer utilities, not safe-to-run untrusted rendering infrastructure. Paths for the bundler and browser are hardcoded for the author's machine; versions are not pinned. [Build helper][build] · [Benchmark][benchmark] · [Video][video]
- **Local HTTP export endpoints:** Benchmark/video servers bind only to loopback, a useful containment choice, but accept unauthenticated POST bodies without size limits or origin validation. The video frame route joins an unvalidated request suffix to the frame directory; traversal segments can escape it before filename-to-index parsing raises an error. A client able to reach the local server could write files with the renderer user's authority. This was not exploited. Do not expose these servers; constrain filenames, canonicalize paths, cap bodies and authenticate local jobs before using them around untrusted callers. [Video handler][handler]
- **Input/build integrity:** JSON serialization of the fixed shader is not a general safe HTML embedding solution for arbitrary untrusted shaders containing script-closing text. The shipped shader was the reviewed fixed input; no source-upload feature exists. Keep that trust boundary if extending the generator.

## Licensing, Dependencies and Maturity

No LICENSE/COPYING file, dependency manifest/lockfile, test suite or CI workflow is tracked at this revision. The bundled helpers cite shader-skills as MIT, and its separately inspected [upstream license][dependencylicense] contains the MIT notice and inclusion condition. The checked bundle has an attribution comment but not the full MIT permission/copyright notice. Clarify notice packaging and the city's own license before redistribution; an upstream library license does not grant rights to all surrounding work. No source code or artwork is extracted into this review.

The external helper checkout is neither vendored as a build dependency nor pinned by revision. Chrome/Metal assumptions make the helper scripts nonportable out of the box. Optional Pillow/NumPy improve PNG comparison; without them the benchmark compares encoded file bytes, which is not equivalent to decoded pixel comparison. The benchmark samples time zero and reports medians rather than enforcing a correctness threshold. Build scripts request validation, but README claims of “0 errors, 0 warnings” and independently verified modules remain author assertions without a checked-in CI report or reproduced run. [Build][build] · [Benchmark][benchmark]

## Comparison

| Option | Best fit | Tradeoff relative to this project |
|--------|----------|----------------------------------|
| [Shadertoy](https://www.shadertoy.com/) | Interactive shader experimentation and sharing | More convenient shader iteration; each shader's rights and platform terms still matter. Not a license for this scene. |
| [Three.js](https://github.com/mrdoob/three.js) | General web scenes, interaction, assets and application integration | More engine structure and scene flexibility; this artwork offers a specific procedural result rather than an engine. |
| [shader-skills](https://github.com/gokayfem/shader-skills) | Study/reuse of the explicitly MIT helper toolkit | A clearer licensing starting point for helpers; not a grant to reuse Cloud City's unlicensed composition. |
| [ThreeUI review](threeui.md) | Evaluating reusable visual components and authored web scenes | Broader component/catalog scope; its lifecycle and asset qualifications are relevant, but it is not the same raymarched artwork. |

Prefer studying this implementation for SDF composition and rendering shortcuts. For a production interactive scene, start with a licensed engine or component and own lifecycle/accessibility/performance explicitly; for this exact art, first obtain a license and repair/verify the viewer.

## Self-Hosting Notes

Technically the checked-in HTML is a self-contained static artifact, so no application server or Python build is required to serve it. That is a packaging observation, **not permission to republish the artwork**. After resolving licensing, use a static host and qualify WebGL2 support, constrained devices, sustained load, paused/hidden-tab behavior and actual context loss/restoration. Provide a non-WebGL fallback and reduced-motion treatment: the current viewer auto-plays except in its slow/software tier, has no prefers-reduced-motion logic and disables viewport zoom.

For rebuilding/exporting, parameterize the hardcoded tool locations, pin the helper/validator/browser versions, preserve license notices, repair local-server validation and retain sandbox protections wherever feasible. Add deterministic image/loop-boundary tests and context-restore tests before treating the generated artifact as production-ready.

## Verification and Limits

Performed: anonymous public API/source acquisition; canonical-source deduplication; exact commit and release/tag checks; static inspection of all five Python utility files, viewer and representative combined/part shader logic; tracked-file inventory; embedded/bundle byte equality; viewer network/storage API scan; upstream helper-license inspection. No existing review of this canonical repository was found.

Not performed: source execution, installs, compilation, dependency/security scanner runs, GPU probing, media generation, visual comparison, real-device or accessibility tests, live-demo checks, or reconstruction of the unpinned external build environment. No measured FPS, heat, image quality, exploitability or seamless animation guarantee is implied. Template/markup/publication checks validate the review artifacts, not the reviewed application's runtime behavior.

---

**Attribution:** gokayfem / Celestial Cloud City; no project-wide license specified. Bundled shader-skills helpers identify MIT licensing; preserve applicable notices if separately authorized to reuse. This review contains independent analysis, not redistributed shader/art assets.

[readme]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/README.md
[viewer]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/build_viewer.py#L90-L391
[master]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/src/celestial_cloud_city.glsl
[assembly]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/assemble_master.py
[flame]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/src/celestial_cloud_city.glsl#L291-L305
[camera]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/src/celestial_cloud_city.glsl#L4069-L4215
[quality]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/src/celestial_cloud_city.glsl#L3836-L3879
[build]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/build_and_render.py
[benchmark]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/benchmark.py
[video]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/render_video.py
[handler]: https://github.com/gokayfem/celestial-cloud-city/blob/aa5f7369b05a7289fe90dafba1a8a77df7e878a1/render_video.py#L159-L205
[dependencylicense]: https://github.com/gokayfem/shader-skills/blob/2e3d0b30d9b588d727159cc7e21b4a0dce50bb3e/LICENSE
[meta]: https://api.github.com/repos/gokayfem/celestial-cloud-city
[releases]: https://api.github.com/repos/gokayfem/celestial-cloud-city/releases
[tags]: https://api.github.com/repos/gokayfem/celestial-cloud-city/tags
