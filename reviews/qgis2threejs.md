# Qgis2threejs (minorua/Qgis2threejs)

**Repo:** https://github.com/minorua/Qgis2threejs
**Author:** Minoru Akagi and contributors
**License:** Mixed: root GPL-3.0 and package GPL-3.0-or-later; inspected Python files GPL-2.0-or-later; browser runtime MIT; vendored dependencies MIT/Apache-2.0. See boundaries below.
**Reviewed:** 2026-12-09 (UTC)
**Revision:** `922f1663e4767361fc98205d005ac63c8cfaa447`, default branch master; plugin, builders/exporters, preview IPC, browser runtime, manifests/licenses, test suite and benchmark scripts.
**Verification:** Static source review only. No source execution, installation, QGIS launch, browser/device testing, live preview probing, account access or paid service calls. Anonymous GitHub API retrieval and HTTPS clone established public identity; artifact-only validation is separate from product testing.
**Stack:** Python, QGIS 4/PyQt6, GDAL/NumPy, TypeScript, three.js, Qt WebEngine or external browser.
**What it is:** A QGIS plugin that turns DEMs and vector layers into interactive browser scenes, web-export directories, images and glTF models.

---

## Verdict

⚠️ **Interesting — strong desktop-to-web cartography, not a hardened arbitrary-data publishing service.** The separation between QGIS preparation and a portable three.js viewer is useful, and pyramid terrain adds a credible scaling mechanism. This exact development revision requires QGIS 4, exposes HTML trust boundaries in feature attributes and templates, and has unbounded producer queues plus non-transactional export writes. Use curated public data, verify the chosen release/environment, and inspect every export before hosting it.

## What It Is

Qgis2threejs is for GIS authors producing shareable terrain and thematic 3D illustrations without writing a viewer. DEM elevation, rendered map textures, styled points/lines/polygons, labels, animation and narration become browser assets. It is neither a GIS database nor a general-purpose globe/server, and a published scene is a copy of selected data rather than a permission-preserving view into QGIS. [S1][S3][S4]

Compatibility is a major distinction from older tutorials: metadata at this SHA says **QGIS 4.0–4.99**, version 3.3. The changelog says 3.0 dropped PyQt5/WebKit and raised the minimum to QGIS 4; 3.1 removed Potree support. A separate release-2.10 branch is mentioned for older maintenance, but was not inspected. Do not infer QGIS 3 compatibility from the project's long history or apply this review to that branch. The source tree needs a JavaScript build; a plugin release is not equivalent to cloning master. [S1][S2][S13]

## Stack

| Layer | Tech / boundary |
|---|---|
| Authoring | QGIS plugin actions and processing provider; Python/PyQt6 |
| Terrain and geometry | QGIS/GDAL raster providers, NumPy, QgsTessellator/Earcut |
| Orchestration | Controller, task manager, optional builder thread, acknowledged send queue |
| Preview | Qt WebEngine process/proxy or loopback HTTP/WebSocket external-browser bridge |
| Browser | TypeScript compiled by esbuild; three.js 0.184.0, 3d-tiles-renderer 0.5.0 |
| Additional dependencies | tween.js 18.6.4, dat.gui 0.7.9, meshline 3.3.1, proj4 2.2.1 |
| Persistence | JSON scene settings and generated HTML/JSON/binary/assets; no database/auth service |

Runtime dependency versions are exact in package.json; development tools use caret ranges and no package lock was found at the reviewed root. Vendored copies are present, but their complete equivalence to registry versions and vulnerability status were not established. [S3][S5][S13]

## Key Features

### Terrain that can graduate beyond a single mesh

Simple and tiled DEM builds coexist with pyramid tiles. The browser integrates a DEM plugin with 3d-tiles-renderer; preview replaces the renderer's cache/download queue and sets six jobs per origin. This is meaningful level-of-detail machinery, not proof of unlimited data scale or a hard whole-process memory bound. Raster resampling and NoData handling occur in the Python builders/providers before browser geometry assembly. [S6][S7]

### A real export pipeline rather than screenshots alone

ThreeJSExporter builds scene/layers, writes scene JSON (or a scene.js path retained in code), copies libraries/models/narration images, substitutes HTML template values, and emits a localhost server batch file. JSONBinaryWriter packs JSON metadata plus typed binary chunks with optional zlib compression; Base64 is used where JSON transport is required. Image/model exporters use the viewer bridge, so glTF is a rendered-scene conversion, not a lossless GIS project interchange. Validate dimensions, axes, materials and units in the consuming application. [S4][S8]

### Styling, attributes and narratives travel with the result

Exported features can carry evaluated attributes and labels. Attribute export defaults false in the inspected layer code; enabling it exports fields whose editor widget is not Hidden, not a separate explicit field allowlist. Map textures and narration can disclose information even with attribute export off. [S9]

## Architecture

The plugin entry point registers toolbar/menu actions and a processing provider. ExportSettings resolves project layer IDs and scene configuration; ThreeJSBuilder dispatches terrain/vector builders. Vector builders first accumulate features and materials/models, then emit feature blocks (500 by default). Terrain builders produce grids/meshes/tiles. The controller/task manager coordinates build tasks; SendQueue delivers one packet at a time until the viewer acknowledges consumption. TypeScript constructs the three.js scene and supplies interaction/export behavior. [S3][S5][S9][S10]

This is a reasonably legible decomposition, but chunked transport does not imply bounded production: SendQueue uses an unconstrained deque and VectorLayerBuilder retains its feature list before block delivery. Slow rendering or large attribute/model payloads can create memory pressure upstream of the browser. Controller executeTask catches/logs broad exceptions without finalizing the task in that catch path; a queue stall is a plausible failure mode, not a reproduced bug. Builder failure signals and cancellation checks exist, predominantly at task/block boundaries. [S9][S10]

### Geometry and coordinate limits

- Vector layers use QgsCoordinateTransform into the scene CRS. MapTo3D then subtracts the chosen origin and scales Z; this is a local Cartesian scene, not ellipsoidal globe geometry. Choose a suitable projected CRS and reconcile horizontal/vertical units and datum yourself. Geographic-degree XY and metre Z do not become physically consistent merely through a display-coordinate conversion. [S9][S11]
- Origin shifting reduces large-coordinate precision pressure but is not anonymization: scene metadata includes the origin and base extent, and may include the projection string. Float32 DEM/binary and tessellation buffers remain relevant to precision; do not assume sub-centimetre fidelity or survey-grade vertical transformations. [S5][S8][S11]
- Z/M usage depends on object mode. Point/line conversion can use Z or M; polygon paths include centroid-derived height, optional Z dropping and Earcut tessellation. One mesh centroid-Z path takes the first vertex's Z. Invalid rings, holes, curved/special geometries and non-planar surfaces need representative validation; the code is not a blanket topology-repair guarantee. [S11]
- Extent intersection filtering and clipping are distinct options. The polygon object type is excluded from the generic clipping setup shown in VectorLayerBuilder: intersecting does not necessarily mean only the displayed footprint is exported. [S9]
- DEM providers offer reprojection/resampling, including bilinear GDAL sampling; NoData-aware grid/mesh paths exist. Resolution changes can smooth terrain and boundary behavior needs checking. No antimeridian, polar, vertical-datum or adversarial-geometry test matrix was verified. [S6]

### Security, privacy and export disclosure

**Attribute HTML is an important trust boundary.** gui.ts inserts field names and displayed attribute values directly into row.innerHTML, and also inserts a layer name as HTML. Python formats attributes with QGIS displayString, but no context-specific HTML escaping was established on this path. Malicious GIS text could therefore become active browser content; exploitability was not tested. Treat this as a static HTML-injection finding, not a claim of demonstrated host compromise. Prefer textContent/DOM construction for plain values and an explicit sanitizer for intentional markup. [S9][S12]

**Templates intentionally accept content, not just data.** The exporter substitutes title, header/footer and narration into HTML without an escaping pass at that boundary. Project/settings/template authors therefore belong inside the publishing trust perimeter. Do not render arbitrary uploaded projects on an origin containing privileged cookies or other sensitive applications. Use a dedicated static origin and review custom HTML; CSP hardening must account for generated inline scripts. [S4]

**The preview listener is local, but not authenticated.** WebSocketServer binds LocalHost and confines static paths with realpath/commonpath, both good boundaries. Its handshake accepts an Upgrade/key without an Origin allowlist or per-session token; a new connection replaces the active one. Header/frame/fragment accumulation has no explicit application size cap in that class. This creates local-client/hostile-web-origin and resource-exhaustion concerns subject to browser networking restrictions; no live attack or arbitrary-code-execution claim is made. Add authentication/origin checks, message-size limits and timeout handling before treating it as an untrusted-client service. This listener is not the exported site's backend. [S14]

**Publishing is disclosure.** An export contains accessible geometry, elevation values, field names/values when enabled, labels, model references and rendered imagery; hiding a layer or popup is not access control. Origin/extent can recover geographic context even when displayed coordinates are suppressed. Remote models, external narrative assets and GIS map providers may make network requests; model loading already warns about CORS. Token-bearing URLs or confidential imagery must be removed before publication. No mandatory hosted account or telemetry dependency was identified in the inspected export path, but this is not a whole-repository network audit. [S4][S5][S9]

### Resource budgets and performance evidence

Set budgets for source feature count, vertices/triangles, DEM dimensions, texture pixels, total export bytes and peak authoring/browser memory. As a sizing illustration, a 4096×4096 float32 elevation array alone is 64 MiB; a same-sized decoded RGBA texture is another 64 MiB before mipmaps, geometry, copies and GPU overhead. Compression improves transfer/storage, not decoded RAM requirements. Base64 adds encoding overhead, and JSONBinaryWriter assembles chunk lists and a final byte string in memory. [S8]

Pyramid terrain and LRU machinery improve the design, while feature accumulation and the unbounded send queue remain contrary pressures. Exporter initialization has a 30-second timeout constant, not a universal CPU/memory/export deadline. Benchmark scripts measure DEM building and controller paths, but no reproducible machine-labelled results or browser/mobile frame-rate envelope was established. No speed, memory or maximum-scene claims are independently verified here. [S4][S7][S10][S15]

### Persistence and recovery

Settings are JSON with version information and older-format migration; layers are rebound to the current QGIS project by ID. Loading errors log and fall back to layer updates. Saving opens the destination directly with write mode: no atomic replace or backup is visible in that method. Keep the project, source assets and settings together under your own backup/versioning policy. [S16]

Web export similarly writes assets and final files incrementally into the chosen directory, without a transaction, rollback or resumable export manifest in the inspected path. Cancellation/failure can leave partial or stale files; reusing a published directory risks mixing versions. Export to a new directory, verify completeness and references, then deploy/swap the directory atomically. The external-browser proxy allows a three-second reconnection grace period, not durable scene-job recovery. [S4][S14][S16]

### Tests, CI and maturity

The public project has substantial history and source fixtures. On 2026-12-09, anonymous repository metadata reported 649 stars, 105 forks, 194 open issues/PRs combined, not archived, and last push 2026-12-08. The reviewed master commit itself is dated 2026-10-20; repository push time can reflect other refs. Latest-release API returned v3.3, published 2026-10-14. These are observations, not safety evidence. [M1][M2]

CLI tests cover imports, scene/DEM/vector building, controller transport, webpage export and image/glTF bridge paths; GUI tests exercise interactions and pyramid zoom. No GitHub Actions workflows were present under .github at this SHA. Tests require QGIS/Qt/browser infrastructure; the guide documents absent expected-image files and a missing GSI settings fixture, and contains stale filenames in its overview. The actual glTF check is non-empty-file evidence, not geometric correctness. AI-generated architecture documents also contain historical paths, so this review grounds critical claims in implementation rather than their prose. Tests and benchmarks were **not run**. [S15]

### Dependency and license boundaries

The root LICENSE contains GPLv3, package.json declares GPL-3.0-or-later, and inspected Python source headers say GPL-2.0-or-later. This is not a single uniform MIT package; obtain clarification if redistributing a modified plugin and preserve the applicable source/copyleft obligations. The inspected TypeScript runtime uses MIT SPDX headers. Vendored three.js, meshline, tween.js and Proj4js carry MIT-style terms; dat.gui and 3d-tiles-renderer carry Apache-2.0. Preserve copyright/license notices and applicable Apache notices when shipping exports. No source was harvested for this review. [S13][S17]

A generated map is not automatically GPL simply because a GPL authoring tool produced it; copied runtime/library code retains its own terms. Separately verify DEM, vector data, basemap tile, texture, font and model redistribution permissions. Neither plugin licensing nor a successful export grants those rights. The old proj4 pin and vendored dependency inventory deserve maintenance review, but version age alone is not proof of a specific vulnerability. [S13][S17]

## Comparison

These are architectural alternatives, not benchmarked substitutes:

| Choice | Better fit | Tradeoff versus Qgis2threejs |
|---|---|---|
| QGIS native 3D | Desktop exploration within a GIS project | Avoids a separate web-export pipeline; not the same shareable browser package |
| qgis2web | Leaflet/OpenLayers 2D web maps | Better when conventional interactive mapping is enough; not the same DEM/mesh scene authoring |
| CesiumJS | Globe-scale, geospatial streaming applications | Stronger globe/3D Tiles application foundation; more application/data-pipeline work; hosted services are optional, not assumed |
| Potree | Large point-cloud browsing | Specialized point-cloud workflow; relevant because this branch removed Potree support rather than providing a universal replacement |

Public project references: [QGIS](https://qgis.org/), [qgis2web](https://github.com/qgis2web/qgis2web), [CesiumJS](https://github.com/CesiumGS/cesium), [Potree](https://github.com/potree/potree). Alternatives were not installed or reviewed at exact revisions.

## Self-Hosting Notes

Use a version-matched QGIS 4 release environment, validate a small representative project first, and distinguish release bundles from the development build. Serve the **whole** generated directory over HTTP(S) rather than assuming file:// will load module/JSON assets. The supplied Windows helper binds localhost; it is a convenience preview server, not a production deployment. [S1][S4]

Before hosting: remove sensitive fields and imagery, inspect all generated URLs/HTML/data, retain notices, verify models/textures load without accidental external requests, set data-size budgets, test target browsers, and deploy to a dedicated origin. Prefer curated static publication over multi-tenant automated conversion. The highest-value engineering improvements are safe attribute rendering, authenticated preview IPC, bounded production queues and atomic export/settings writes.

## Evidence

All S references resolve to the exact reviewed commit, not moving master. M references are mutable public metadata observed on the review date.

[S1]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/metadata.txt
[S2]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/CHANGELOG.md
[S3]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/qgis2threejs.py
[S4]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/core/export/export.py
[S5]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/core/build/builder.py
[S6]: https://github.com/minorua/Qgis2threejs/tree/922f1663e4767361fc98205d005ac63c8cfaa447/core/build/dem
[S7]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/web/src/layer/demlayer.ts
[S8]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/core/build/jsonbinarywriter.py
[S9]: https://github.com/minorua/Qgis2threejs/tree/922f1663e4767361fc98205d005ac63c8cfaa447/core/build/vector
[S10]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/gui/webview/sendqueue.py
[S11]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/core/geometry.py
[S12]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/web/src/gui.ts#L225-L232
[S13]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/package.json
[S14]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/gui/ipc/websocketserver.py
[S15]: https://github.com/minorua/Qgis2threejs/tree/922f1663e4767361fc98205d005ac63c8cfaa447/tests
[S16]: https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/core/exportsettings.py#L190-L245
[S17]: https://github.com/minorua/Qgis2threejs/tree/922f1663e4767361fc98205d005ac63c8cfaa447/web/js/lib
[M1]: https://api.github.com/repos/minorua/Qgis2threejs
[M2]: https://api.github.com/repos/minorua/Qgis2threejs/releases/latest

Additional exact-source anchors: [coordinate transform](https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/core/mapto3d.py), [controller exception path](https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/core/controller/controller.py#L270-L299), [preview reconnect](https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/gui/webview/webbrowserproxy.py), [runtime license](https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/web/src/Qgis2threejs.ts), [root license](https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/LICENSE), [localhost helper](https://github.com/minorua/Qgis2threejs/blob/922f1663e4767361fc98205d005ac63c8cfaa447/core/export/local_server.bat.tmpl).

---

**Attribution:** Minoru Akagi and contributors, minorua/Qgis2threejs. GPL-family plugin and MIT browser runtime with third-party terms as detailed above. Independent analysis; no endorsement implied.
