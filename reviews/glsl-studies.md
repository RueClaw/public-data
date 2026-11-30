# GLSL Studies (gokayfem/glsl-studies)

**Repo:** https://github.com/gokayfem/glsl-studies
**License:** MIT, copyright 2026 Gökay Aydoğan; retain project and applicable third-party notices. Linked external works keep their own terms.
**Reviewed:** 2026-11-30 (UTC)
**Revision:** bda440a49f1601735a5247e66304b60281463c2d (main); commit dated 2026-11-29T11:40:00Z. Scope: complete tracked-file inventory and text-integrity checks, documentation, licenses, QA records, and representative shader/integration/check implementations—not a line-by-line audit of 307 studies.
**Verification:** Static only. No installs, source execution, shader compilation, browser/GPU access, live-demo probes, media downloads or exports. Independently checked numbered-study counts, README file targets, JSON parsing and Git blob hashes of 350 acquired text files.
**Stack:** GLSL ES 3.00 / WebGL2; host-supplied rendering; optional floating-point caustic framebuffer.
**What it is:** A licensed collection of procedural graphics studies and reference images for shader programmers, not a shipped interactive gallery, renderer application or production material SDK.

---

## Verdict

📚 **Study — unusually broad, well-attributed procedural graphics reference; bring your own host and validation.** The strongest learning material connects explicit approximations to small diagnostic shaders, relighting controls and geometric invariants. The current MIT grant makes reuse substantially clearer than the related Cloud City artwork, but rendering costs, heterogeneous integration contracts and non-reproducible author QA prevent treating the collection as a drop-in production library.

## What It Is

The [README][readme] advertises 307 studies across 20 collections. An independent tree count confirms **307 non-00 numbered lib shaders**, with 332 GLSL files overall; helper/example/check shaders account for the difference. The collection spans sculpting, materials, fur, fibres, leaves, terrain, volumes, interfaces and smaller object/surface studies. The tree also contains 308 JPG and 27 PNG files; their existence was checked, not their pixels or correspondence to current code. [Exact tree][tree]

There are three important integration modes: complete fragment shaders; function modules needing a common layer and caller entry point; and scene modules requiring supplied camera/transport passes. Volumes are not uniformly standalone shaders despite the broad repository description. Interfaces optionally add a separately rendered caustic map. There is no tracked HTML/JavaScript viewer, Python renderer, package manifest, lockfile or CI workflow at this revision. This is source material for an existing WebGL2 host, not something that starts by opening an index page. [Volumes guide][volumes] · [Interfaces guide][interfaces]

Anonymous metadata retrieved during this review reported **508 stars, 42 forks, 0 open issues**, last push **2026-11-29T11:40:02Z**; releases and tags returned empty arrays. These mutable counts do not establish quality or long-term maintenance. The reviewed commit specifically adds MIT licensing and helper provenance. [Metadata][meta] · [Commit][commit] · [Releases][releases] · [Tags][tags]

## Stack

| Layer | Tech |
|-------|------|
| Core | GLSL ES 3.00, high-precision arithmetic, procedural geometry/noise and analytic transport approximations |
| Execution | Caller-owned WebGL2 / compatible OpenGL ES host; fullscreen triangle for most render/check passes |
| Modules | Shared common layers; standalone copies of helpers in many complete studies |
| Optional interfaces pass | 256×256 RGBA16F receiver; EXT_color_buffer_float; additive point rendering |
| Validation material | Six GLSL check files; two JSON QA records; written procedures and image sheets |
| Tooling dependency | Author reports glslangValidator and Chrome/ANGLE Metal; render/QA harness is not shipped |
| Data generation | Volume documentation identifies miepython 3.0.2 for baked scattering tables, not a runtime dependency |
| Backend / auth / storage | None supplied |

## Key Features

### Teachable decomposition rather than just attractive thumbnails

The [milkweed shader][milkweed] combines an SDF seed with 84 analytic filaments, each approximated by eight segments. It tests segment proximity, adjusts subpixel coverage, shades separate light lobes, then tone maps and gamma encodes. Debug modes expose tangent/normal, component ID and coverage. The [fibre guide][fibres] explains the R/TT/TRT approximation and distinguishes it from neural transport or traced internal bounces.

This is good intermediate/advanced reading, not a beginner course. The same implementation accumulates alpha in filament-index order, not sorted ray depth; a nearest-depth variable selects diagnostics but does not sort compositing. The guide candidly lists depth-unsorted crossings, missing inter-fibre shadows and aliasing in SDF fibres. Treat “energy-preserving” coverage and physical-reference citations as descriptions of approximations, not proof of radiometric accuracy or temporal stability.

### Wind with explicit forward/inverse and marching contracts

[Shared wind][wind] provides stable-ID gust variation, anchored deformation, inverse rest-position lookup, inverse-transpose normal handling, padding and a conservative march-scale helper. Preserving the axial coordinate makes its bend/twist mapping explicitly invertible. The caller still owns coordinate systems, attachment frames, bounds, time and stable IDs; this is art-directed deformation, not a fluid solver or collision system. [Integration guide][windguide]

The [geometry check][geometry] encodes fixed attachment, inverse-map error below 2×10⁻⁶, engraving geometry and coating material checks into RGBA. Its [instructions][geometryguide] even specify a negative control. That is a useful reusable testing pattern, though no host runner or CI executes it here.

### Transport models with clearly stated approximation budgets

The [single-scattering volume renderer][volumerender] uses 64 view samples and 12 light samples by default, with an additional six-sample sky path; reference mode raises these to 144/32/16. This nested work explains why shader size alone is a poor performance proxy. The [slab check][slab] compares exponential attenuation, constant-source accumulation and phase-function normalization against analytic expectations.

[Interface transport][transport] detects changes among air/glass/liquid/inclusion regions, refines crossings and applies Fresnel/refraction/absorption. The [camera pass][camera] follows up to 18 boundaries and up to 12 on a first reflected branch; further ordinary reflections use an environment approximation. The receiver pass launches 384² points, and its map must be rebuilt when relevant light/time changes. These are intelligible finite-budget optics experiments, not a complete spectral path tracer. Three-band prism/atmospheric effects and tuned material parameters should not be mistaken for calibrated physical simulation.

## Architecture

The main organization is collection/lib/numbered-study.glsl plus common layers, examples, checks and prose. Standalone studies duplicate helpers for easy copying; module families reduce duplication but require a specific assembly order. That tradeoff improves individual-study portability while increasing drift risk across hundreds of independent files. No generated build graph or standardized cross-collection uniform schema is supplied. [README][readme]

Uniform setup is part of correctness. Fibres need uLightMask=7 and the documented nondegenerate camera positions. In milkweed, the camera basis normalizes uCamTarget−uCamPos and its cross product with world-up without a degenerate-basis fallback: unset/equal positions or a vertical look direction are not safe host inputs. This is a static edge-case finding, not an observed browser failure. Terrain instead documents built-in zero-uniform camera defaults. [Milkweed main][milkweedmain] · [Terrain guide][terrain]

Sculpt modules can require additional dependencies (13 and 18 need facet-noise); the README documents a glslang 16.6.0 workaround for ClayStripsSpec.length. Integrators should compile the actual assembled shader, not assume every .glsl is a standalone fragment program. [README][readme]

## Claims, Evidence and Maturity

- **Count and packaging:** Confirmed from the complete, non-truncated API tree. All README relative file targets resolve in that tree. No media was downloaded or inspected.
- **Compilation and visual QA:** Fur/fibre documents report glslang and Chrome/ANGLE Metal success and describe checks, but explicitly say their rendering/QA tooling is not included. The named GLSL_RENDER_QA.md checklist is not tracked. The two JSON records parse and each has ten entries; these are author-produced records, not independent reproduced results. [Fur report][fur] · [Fur JSON][furjson] · [Fibre JSON][fibrejson]
- **Performance:** The fibre guide reports roughly 0.1–0.4 seconds/frame at 2 Mpx on an M-series GPU, and a separate roughly 144 ms frame at 1365×768. These do not demonstrate a universal interactive frame rate. Every fur JSON avgOrbitMs field is zero, so that field is not useful timing evidence. No device/driver matrix or sustained-load qualification is supplied.
- **Physical accuracy:** Volume documentation carefully distinguishes convergence within its model from agreement with measured clouds; fibre/optics sections enumerate approximations. Scientific references improve traceability but do not independently validate the resulting shaders, anatomical claims or energy conservation. The cited papers and external image provenance were not exhaustively audited.
- **Tests versus automation:** Six GLSL check entry points exist across geometry, interfaces and volumes. It would be wrong to say “no tests”; equally, the absence of a shipped runner/CI and whole-gallery regression suite limits reproducibility. No tests were run in this review.

## Security, Browser Resources, Export and Recovery

The tracked runtime material is GLSL, not a JavaScript application. No supplied account system, secret input, network client, upload/export service, persistence layer or native command runner exists. GLSL programs do not themselves provide filesystem/network access; the embedding host supplies that authority. This limited surface is not a guarantee against compiler/driver bugs or resource exhaustion. Browser/GPU sandboxing and driver updates remain important.

Costs are local GPU work, battery/heat, shader compilation and optional output/storage bandwidth—not required paid APIs or model inference. Loop bounds do not make expensive nested marching cheap. Start small and render on demand; cap drawing-buffer pixels and device-pixel ratio, validate finite uniform values and camera bases, check extension/framebuffer availability, and retain a non-WebGL fallback. Treat reference mode and caustic recomputation as explicit quality costs, not free defaults.

**Recovery belongs to the host.** There are no browser event handlers to audit for pause/hidden-tab behavior, context loss or restoration. A host should stop animation while hidden, recreate programs/buffers/textures/framebuffers after context loss, reapply uniforms, and reconstruct the receiver map. It should keep selected study, seed, camera, time and quality in a reloadable record if repeatable output matters. Do not inherit Cloud City's context-restoration defect as a finding here: this repository does not ship that viewer.

**Export safety is not implemented here.** No localhost frame-upload server, FFmpeg invocation, file-path handler or resumable export protocol is tracked. Thus Cloud City's path-handling and sandbox-flag concerns do not transfer. Any added exporter needs its own bounded frame queue, output-size/storage limits, cancellation, safe filenames and failure cleanup. Browser downloads or native tools introduced by a host require separate review; no export was attempted.

## Licensing and Dependencies

The [MIT license][license] explicitly grants reuse subject to notice retention; the README and [credits][credits] include project-generated previews and review sheets. [Third-party notices][notices] identify Hoskins hashes, Hill's ACES fit, Quilez helpers, Narkowicz's curve (CC0 option) and Appleby's public-domain mixing. Preserve applicable notices when extracting substantial portions; linked photographs, papers and other external works are not relicensed by the project.

This is a materially better documented reuse position than an unlicensed public shader dump, but not a legal clearance audit of every external provenance assertion. No code or preview assets were extracted for this review. No package dependencies or install hooks ship; browser/validator versions and the missing QA harness still affect reproducibility. The baked miepython tables do not require installing Python to render the checked GLSL. [Volumes guide][volumes]

## Comparison

| Option | Best fit | Tradeoff |
|--------|----------|----------|
| GLSL Studies | Broad source-level procedural study and selective MIT reuse | Many examples and explicit caveats, but heterogeneous assembly and no shipped host |
| [The Book of Shaders](https://thebookofshaders.com/) | Learning shader fundamentals progressively | More guided introduction; not this breadth of complete natural-material/transport specimens |
| [Lygia](https://github.com/patriciogonzalezvivo/lygia) | Reusable shader building blocks | Library-oriented integration rather than a gallery of specific studies; check its current licensing/integration terms |
| [Three.js](https://github.com/mrdoob/three.js) | Owning an interactive browser scene/application | Supplies engine/lifecycle infrastructure, but embedding custom shaders still requires integration and profiling |
| [Celestial Cloud City review](celestial-cloud-city.md) | Studying a single composed SDF/volume artwork and its viewer | The earlier review covers a different repository/revision, not shared guarantees or defects |

The public Cloud City review (2026-11-29, aa5f7369b05a7289fe90dafba1a8a77df7e878a1) found no project-wide license and reviewed a bundled viewer/export pipeline. Here, independently inspected MIT/notices and the absence of those application files change both reuse and attack-surface conclusions. Related procedural techniques make the comparison useful; shared authorship does not establish shared bugs. Prefer this collection for licensed examples; prefer an existing engine/host for an application rather than building infrastructure merely to browse it.

## Self-Hosting Notes

There is no deployable site bundled. Use a trusted existing WebGL2 host; start with a leaf or terrain shader using documented defaults, then move to fibres and multipass interfaces. Supply version/precision/common blocks exactly where needed and avoid duplicating version directives. Do not assume Shadertoy's uniform/entry-point convention matches these files.

Before production reuse, automate compile/link coverage per integration mode, run the provided numerical checks with negative controls, verify finite outputs at uniform extremes, qualify browser/GPU compatibility and context restoration, and add deterministic image/animation comparisons. Retain notices and a source revision alongside exported assets. A good first learning exercise is the forward/inverse wind check or slab attenuation check, not rendering the whole gallery at full resolution.

## Verification and Limits

Performed: anonymous API/raw-text access; canonical deduplication against existing public reviews/index; exact commit and release/tag checks; complete inventory; Git blob-hash verification of all 350 non-media files; count of 307 numbered studies in 20 collections; README file-target checks; parsing both JSON reports; static inspection of license/notices, integration guides, representative wind/sculpt/fibre/terrain/volume/interface paths and diagnostic shaders; comparison with the public Cloud City review.

Not performed: source execution, installations, compilation, GPU/device/browser tests, media downloads/visual inspection, live application probes, export, dependency scanner runs, measured performance or exhaustive audit of every shader/citation. No finding implies universal visual correctness, security, physical accuracy or cross-device performance. Review-page template/markup/link checks concern these publication artifacts only.

---

**Attribution:** Gökay Aydoğan / gokayfem/glsl-studies, MIT with applicable third-party notices. Independent public-source analysis; no shader or media redistribution.

[readme]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/README.md
[volumes]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/volumes/README.md
[interfaces]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/interfaces/README.md
[milkweed]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/fibres/lib/01_milkweed_seed.glsl
[fibres]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/fibres/README.md
[wind]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/common/wind.glsl
[windguide]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/common/WIND.md
[geometry]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/common/checks/geometry.glsl
[geometryguide]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/common/checks/README.md
[volumerender]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/volumes/examples/render.glsl
[slab]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/volumes/checks/slab.glsl
[transport]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/interfaces/examples/transport.glsl
[camera]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/interfaces/examples/render.glsl
[milkweedmain]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/fibres/lib/01_milkweed_seed.glsl#L335-L343
[terrain]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/terrain/README.md
[fur]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/fur/FUR_REPORT.md
[furjson]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/fur/review/verification_summary.json
[fibrejson]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/fibres/review/orbit_stability.json
[license]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/LICENSE
[credits]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/credit.md
[notices]: https://github.com/gokayfem/glsl-studies/blob/bda440a49f1601735a5247e66304b60281463c2d/THIRD_PARTY_NOTICES.md
[tree]: https://github.com/gokayfem/glsl-studies/tree/bda440a49f1601735a5247e66304b60281463c2d
[commit]: https://github.com/gokayfem/glsl-studies/commit/bda440a49f1601735a5247e66304b60281463c2d
[meta]: https://api.github.com/repos/gokayfem/glsl-studies
[releases]: https://api.github.com/repos/gokayfem/glsl-studies/releases
[tags]: https://api.github.com/repos/gokayfem/glsl-studies/tags
