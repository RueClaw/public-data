# God's Eye View (bilawalsidhu/gods-eye-view)

**Repo:** https://github.com/bilawalsidhu/gods-eye-view
**License:** MIT source code; bundled data, external services and some assets have separate, sometimes non-commercial terms.
**Reviewed:** 2026-12-09 (UTC)
**Revision:** `51e7149b6e49a2d06e4b2dfd22810ba595d425b0` (main); selected application, workflow, privacy, provider, MCP, deployment, dependency and test paths.
**Verification:** Static source/history review only. No installation, application execution, live feed probes, accounts, paid API calls, model downloads or device access.
**Stack:** JavaScript ES modules, Vue 3/Pinia, Cesium/WebGL, Vite, Node.js; satellite.js, GeoTIFF and GeoParquet readers.
**What it is:** A browser-based globe that combines public spatial feeds, cinematic views, scene storytelling and optional AI/MCP controls for exploration and visualization.

## Verdict

⚠️ **Interesting — strong visualization and reusable boundaries, not a hardened intelligence service.** The modular globe, explicit source provenance and bounded provider adapters are worth studying. Use locally with restricted provider credentials; public hosting, reliable analytical conclusions and commercial redistribution require substantially more policy and operational work.

## Update Notes — 2026-12-09

- **Previous reviewed date/ref: unavailable.** No canonical review for this repository or its WorldView alias was found in the public review collection, README/research index or available publication history. This establishes a first recorded baseline, not a fabricated update to an earlier verdict. No prior findings can honestly be marked resolved.
- **Current ref:** [51e7149b6e49a2d06e4b2dfd22810ba595d425b0](https://github.com/bilawalsidhu/gods-eye-view/commit/51e7149b6e49a2d06e4b2dfd22810ba595d425b0).
- **Comparison baseline, not a previous review:** [v0.4.0](https://github.com/bilawalsidhu/gods-eye-view/releases/tag/v0.4.0), commit `1bfcd6603025ec744aefcaa75e7ef824ea7f084d`. The release was published December 4 UTC; the changelog labels it December 3. Its Omnibar, unified Context, satellite cockpit, Stories and Data Library already belong to that release.
- The [actual release-to-main diff](https://github.com/bilawalsidhu/gods-eye-view/compare/1bfcd6603025ec744aefcaa75e7ef824ea7f084d...51e7149b6e49a2d06e4b2dfd22810ba595d425b0) adds session analysis-workflow records, a host-controlled external-media policy, GeoTIFF 2.1.3 and explicit trusted-proxy handling. It also contains substantial rendering/data changes: 1,414 changed files, not just the two assembled Unreleased bullets. This review samples the relevant implementation rather than claiming exhaustive coverage.
- **Rust clarification:** neither the current tracked tree nor v0.4.0 contains `.rs` source or Cargo manifests/lockfiles. No Rust rewrite or Rust-specific change is substantiated. The project remains a JavaScript/Vue/Node application; this does not establish the implementation language of every transitive native/WASM dependency.

## Architecture and useful patterns

The application separates scene, controls, data and tools. [Application lifecycle][lifecycle] starts them in that order, passes cancellation signals and registered cleanup callbacks, and unwinds tools → controls → data → scene on failure/destruction. This is a meaningful recovery pattern rather than a single giant initialization script. Cesium provides the renderer; the package exposes a broad application/provider/layer API, but its manifest remains private and versioned 0.4.0: an export map is not proof of stable SDK compatibility. [Manifest][manifest]

Node/Vite middleware brokers keyed providers; browser-side layers render normalized data. [Data Library proxy][library] resolves registered manifests, pins derived requests to the configured host, refuses redirects, caps response bodies and sanitizes failures. [Route admission][libraryroute] distinguishes keyed and keyless routes and adds rate limiting. These controls are useful, but a manifest or operator-configured upstream remains trusted configuration, not an arbitrary-URL sandbox.

The newly added [workflow runner][runs] freezes requested scope/parameters, retains evidence, fallbacks and artifacts, rejects overlapping runs of the same workflow and supports cancellation. Reopening a completed record does not call the tool again. Its default retention is 50 ended session records; it is not durable job storage, crash recovery or an exactly-once external-effects guarantee. Cancelling a local record cannot undo an already-issued provider request.

## Security, privacy and authority

1. **Local is a network boundary, not user authentication.** [Same-site gate][gate] checks Origin/fetch metadata and forwarding shape; some requests without Origin remain valid. [MCP transport][mcp] requires direct loopback access, a matching local host/port and no forwarding headers, caps request bodies at 1 MiB and cancels on disconnect. Any eligible local process can still invoke its tools. Do not confuse these controls with per-user authorization or tenant isolation.
2. **Trusted-proxy support changes exposure.** Main adds `GEV_TRUSTED_PROXY_IPS` handling; a listed peer can forward selected headers through cost-bearing gates. Authentication belongs at the proxy, and users behind it share socket-address throttles. MCP, Provider Settings and OAuth have stricter exceptions. [Gate implementation][same-site] and [security model][security] explain the distinction. Do not broaden trust ranges as a shortcut.
3. **Provider keys are spending authority.** Secret-bearing credentials are server-side, but browser Google Maps, Cesium and Mapillary tokens are intentionally public and need provider restrictions. LAN exposure lets reachable clients consume configured quotas. The optional Codex/ChatGPT OAuth reuse is explicitly experimental and reads another application's local sign-in; compatibility and terms are not guaranteed. Keep it disabled unless separately understood and authorized. [Security model][security]
4. **Local-first is not offline or private-by-default.** Maps, imagery, radio, external embeds and optional AI calls contact third parties. The new [external-media policy][media] can defer/revoke provider embeds, but its implementation allows them when no host policy exists. That is an integration hook, not a universal consent guarantee. Source-specific Play gates are additional controls. Queries, locations, conversation context and IP addresses can leave the device depending on features used.
5. **Public signals are not verified intelligence.** The README distinguishes simulated traffic and approximate camera/launch poses; shader FLIR is a visual treatment, not a thermal sensor. Feed age, coverage gaps, orbital extrapolation and AI interpretation matter. Do not use the presentation as identification evidence or for safety-critical decisions; aggregation also increases privacy risk even when individual sources are public. [README][readme]

## Resource budgets and recovery

- [Library implementation][library] sets 30-second dataset, 10-second tile and 20-second index-read timeouts, 64 in-flight requests, 512 tile entries and a 2 MiB per-tile body ceiling. At those individual maxima, cached tile bodies alone could approach 1 GiB before overhead; these bounds are not a small whole-process RAM guarantee. Browser textures, terrain, histories and concurrent layers add GPU/CPU pressure.
- App-level rate windows reset on process restart and are not monetary caps. Use provider-enforced quotas/limits where available; budget alerts alone do not prevent spending. [Security model][security]
- Cache/stale-result handling and application teardown are valuable graceful-degradation mechanisms. They do not create a durable authoritative data archive. The security documentation also explicitly notes that a CCTV media response without declared length can lack a body ceiling; do not generalize the stricter library/HLS bounds to every stream. [Security model][security]
- Startup uses local configuration files and optional caches/logs. Preserve credentials privately, restrict file permissions, keep logs/assets separate and plan manual recovery. This review did not verify long-running memory behavior, outages, provider access or GPU performance.

## Dependencies, licensing and commercial fit

The [license][license] is MIT for source and the project's procedural fleet models, not everything in the repository. TeleGeography cable data is CC BY-NC-SA 3.0; Bhote Koshi imagery/derived coordinates are CC BY-NC 4.0; OSM-derived datasets carry ODbL obligations. Provider terms and branding rights remain separate. A commercially usable code license does not make the default data bundle commercially reusable.

The release-to-main manifest diff adds pinned GeoTIFF 2.1.3 and privacy/geography exports, while removing the `test:perf` npm alias; it does not establish removal of every performance check. A committed npm lockfile and [third-party notices][notices] improve traceability, but no vulnerability audit or complete transitive-license audit was performed. Cesium, image/geospatial parsers, WASM/native tooling and the browser enlarge the dependency surface beyond the top-level JavaScript files.

## Tests, CI and maturity

[CI definition][ci] pins actions to commits, uses read-only repository permissions and disabled checkout credential persistence, checks Node 24.22.2/26.x, formatting, package boundaries, unit tests and builds. Separate browser fixture/stub-renderer gates and Windows onboarding checks are present. A public [CI run for the exact reviewed commit](https://github.com/bilawalsidhu/gods-eye-view/actions/runs/48228401436) reported **completed / success** when checked on December 9; that is upstream evidence, not tests rerun here.

Representative tests cover same-site gates, library policy and workflow records. The manual [TESTING guide][testing] explicitly identifies its older field-test scope; it is not a current all-features certification. Popularity (68,718 stars and 13,698 forks in the anonymous metadata snapshot) and rapid commits indicate attention, not correctness. The large post-release diff and incomplete assembled changelog make exact-ref review especially important.

## Alternatives and self-hosting fit

| Option | Prefer it when | Tradeoff |
|---|---|---|
| God's Eye View | An integrated globe, cinematic exploration and optional natural-language controls are the goal | Broad provider, privacy, GPU and licensing responsibilities |
| [CesiumJS](https://github.com/CesiumGS/cesium) | Building a smaller application with a deliberately limited authority/data surface | You implement feeds, UI and policy yourself |
| [TerriaJS](https://github.com/TerriaJS/terriajs) | Catalog-oriented geospatial discovery and publishing are central | Different interaction model; not a drop-in cockpit/agent console |
| [QGIS](https://github.com/qgis/QGIS) | Repeatable desktop GIS analysis and explicit datasets matter more than live spectacle | Less turnkey live-globe storytelling |

For evaluation, keep the default localhost binding and enable only necessary layers/providers. [Compose][compose] publishes to loopback, but its gateway trust for Provider Settings is safe only under that assumption: widening the port requires revisiting credential-panel access as well as authentication. Prefer the tagged release for a reproducible starting point; treat the reviewed main revision as newer, rapidly changing code. No deployment was performed for this review.

## Verification limits

Anonymous GitHub API/HTTPS access confirmed the canonical public repository. Tracked trees, bounded Git history, the exact release diff, selected code/tests, license/manifests and public CI metadata were inspected. Missing prior review provenance remains unresolved; no invented previous date, Rust rewrite, benchmark, successful feed access or security certification is implied. No source code was executed and no surveillance service/device was contacted.

**Attribution:** Bilawal Sidhu and contributors, bilawalsidhu/gods-eye-view; MIT source code with separate third-party data/assets/service terms. This review contains analysis, not redistributed datasets.

[lifecycle]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/src/app/application.js
[manifest]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/package.json
[library]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/src/library/proxy.js
[libraryroute]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/server/providers/library.js
[runs]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/src/workflows/runs.js
[gate]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/src/localRequestGate.mjs
[mcp]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/server/mcp/plugin.js
[same-site]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/server/providers/common/same-site.js
[security]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/SECURITY.md
[media]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/src/privacy/externalMedia.js
[readme]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/README.md
[license]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/LICENSE
[notices]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/THIRD_PARTY_NOTICES.md
[ci]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/.github/workflows/ci.yml
[testing]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/TESTING.md
[compose]: https://github.com/bilawalsidhu/gods-eye-view/blob/51e7149b6e49a2d06e4b2dfd22810ba595d425b0/compose.yaml
