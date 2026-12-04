# vork (voyager-so/vork)

**Repo:** https://github.com/voyager-so/vork
**License:** Custom vork Preview License: source-available, not open source; internal commercial use permitted, modified redistribution and third-party render services restricted.
**Reviewed:** 2026-12-04 (UTC)
**Revision:** d76dcca1470eac100820e24a57847fbf44799e46 (main; commit dated 2026-12-03). Repository-wide static sampling, emphasizing CLI/session supervision, scene admission, canvas integration, SDK writes, media inputs, cache, licensing and release workflow.
**Release:** Latest observed v0.8.0, published 2026-12-03; tag resolves to 21549996a24eca149962bd8b75fdc4ad2b87e70d, not the reviewed main SHA.
**Verification:** Static only. No installation, source execution, tests, GPU renders, benchmarks, accounts or cloud calls. Anonymous public repository and release metadata checked.
**Stack:** Rust 2024 / Rust 1.96, wgpu 29, Slang 2026.21, Vulkan/Metal, Moda 2D/text engines, Python/TypeScript SDKs, FFmpeg and native encoding.
**What it is:** Voyager's local code-driven 3D/VFX and 2D motion-graphics renderer, intended for coding-agent iteration rather than generative-video inference.

---

## Verdict

⚠️ **Interesting — substantially broader than the initial preview, but still a bounded creative-pilot candidate.** Retained sessions, native 2D composition and explicit failure/reporting paths are substantive implementation, not just agent branding. Hardware/transport limitations, unverified performance and a non-open-source service/distribution license remain adoption gates. Use trusted scenes on qualified hardware; do not mistake a supervised worker for a hostile-job sandbox.

## Update Notes

This refresh replaces the 2026-11-07 review of 44188baab29ad1c174c9e949c982d9edb45308fc. Both revisions were acquired and targeted diffs inspected. Material changes include a much larger workspace with Moda canvas/text integration, kept-alive session and update-notifier modules, current SDK package naming, changed sidecar cleanup, broader hardware guidance and a public registry-publication workflow. The prior blanket volume limitation is obsolete: current documentation and transport code distinguish path media support from raster omissions/refusals. The license's third-party paragraph no longer singles out a Blender bridge; the commercial/service restrictions remain. Rating unchanged, rationale updated. [E1–E8]

## What It Is

An external coding agent or developer produces scene JSON, optionally through Python or TypeScript, then asks the CLI to render and examines the result. Vork is the rendering engine, not an LLM harness or model-provider credential manager. The inspected local render/session path does not require a model account. The README separately advertises a hosted cloud offering; that service's implementation, authentication, prices and retention were outside this review. [E1, E2]

The current engine covers declarative 3D scenes and a 2D canvas of text, paths, images and nested worlds. Native Moda pipelines draw the canvas; this is not a Chromium screenshot wrapper. Programmable Slang stages and standard render profiles expose control to code-generating clients. Scene correctness and artistic quality still require inspection of actual output. [E3, E4]

## Stack

| Layer | Technology / role |
|---|---|
| CLI | Clap commands including render, session, ask, setup and take |
| Scene contract | Rust/Serde schema, validation and generated Python/TypeScript interfaces |
| 3D | Retained GPU resources, wgpu 29, Vulkan/Metal, Slang programs |
| 2D | Moda scene/assets/drawing/text crates; shared animation and output pipeline |
| Media/output | FFmpeg/ffprobe fallbacks, native media paths, OIDN and native video encoding |
| State | Files, scene sidecars, content-keyed disk cache, temporary supervision journals, take archives |
| Auth | OS process/file access for local operation; no local HTTP auth layer identified in sampled entrypoints |

Workspace and render manifests show separate input, media, audio, time, take and splat crates alongside the original renderer/scene/compiler components. Vendored wgpu and other patches have provenance, but add maintenance obligations. Large renderer modules and native/GPU interfaces make this substantially more complex than a thin CLI. [E2, E3]

## Key Features

### Kept-alive, inspectable iteration

The session protocol uses JSON lines on stdin/stdout, with progress on stderr. Open/render/ask/close requests retain a device and installed scene. Whole-document edits are compared for reuse; receipts distinguish reused, updated, reinstalled, reloaded, replaced and recompiled installations. Compatible camera/light/material edits can update retained state instead of reinstalling everything. The protocol explicitly describes itself as same-build private, not a stable remote API. [E4]

Progressive RGBA8 stills enforce a declared sample budget, continuation ID and unchanged options. This is useful interactive accumulation, not a durable cross-process render checkpoint. The ask command parses structured questions and invokes renderer queries; its name does not imply a remote chatbot. [E4]

### Real 2D composition and better transport distinctions

Canvas code converts scene nodes into Moda documents, lays out text and draws through native GPU pipelines; complex-script text can use a degraded raster tier. Nested 3D worlds enter as pictures, with shared clocks. This creates a useful mixed 2D/3D motion-graphics path, though typography and pixel parity need actual visual testing. [E3]

Current fog documentation describes world/finite media in std/path and raster omission with reporting. Source admission collects media use sites and has transport-specific refusals; path source contains medium stages. This substantiates implementation presence, not optical correctness. Current limits still document Metal glass/interior device failures, finite transport approximations, a single environment light and unsupported effects. Read structured warnings, not merely the process exit status. [E5]

### Supervision that improves diagnostics, not isolation

Render/session workers run under a parent-owned temporary compilation journal. Linux uses a parent-death signal; worker destruction kills/reaps a live child. Abnormal exits are classified using active compilation records and adapter details, while completed cache entries remain. Session handling distinguishes terminal GPU loss from replaceable worker failure and tells clients to reopen a scene after failure. These are meaningful lifecycle features, but no tenant separation, filesystem jail or general GPU quota follows. [E4]

## Architecture and Trust Boundaries

1. A host process or SDK supplies scene JSON and a base directory.
2. Schema/scene validation and resource resolution build the render inputs.
3. Asset import and Slang compilation create retained GPU resources or update compatible ones.
4. A 3D transport or native canvas pipeline evaluates frames; media/encoding writes outputs.
5. Disk caches preserve regenerable work; sessions retain in-memory state; explicit takes publish simulation data. [E2–E6]

**Execution authority remains that of the invoking OS user.** SDK authoring scripts are ordinary Python/JavaScript, resource paths can point outside the scene directory, and Slang/native tools are executable dependencies. Canonicalization and file-revision tracking improve identity, not confinement. VORK_SLANGC/tool search paths and the caller's environment are trusted configuration. Scene validation rejects unknown fields and inconsistent content, but is not authorization for hostile scenes. [E2, E6, E7]

No HTTP listener, bearer-token service or CORS policy is part of the sampled local CLI/session flow. Access to its pipes is the local control channel; do not expose it as a multi-user service without separate authentication, authorization, filesystem and resource boundaries. The license independently restricts third-party hosted rendering. For untrusted assets use a secret-free isolated worker, approved read-only inputs, separate output/cache storage, denied egress and external resource limits. This is a recommendation, not a tested containment recipe.

## Privacy, Network and Cost

**Local rendering is not an unconditional offline guarantee.** Packaged installations now have a best-effort background update notifier. Its implementation fetches a fixed public npm metadata endpoint, caches checks for a day, caps responses at 64 KiB, uses a three-second timeout and disallows redirects. No scene data, account token or installed-version header is sent by that fetch implementation, but ordinary IP/network metadata is necessarily exposed. Setting VORK_NO_UPDATE_NOTIFIER disables it; presence of CI also disables it. This corrects the earlier review's narrower network observation. [E8]

The inspected Moda asset loader refuses HTTP(S) sources and accepts local/data inputs. The current media revision code supplies an already-open file to FFmpeg through a file descriptor rather than simply treating the original asset string as a remote input operand. Neither finding certifies all native decoders, shader imports or dependencies as network-free or safe against malicious files. Failed-asset reports can retain the full source URL; sanitize logs before sharing, especially URLs with capability query strings. [E6, E9]

Installers/setup download software and optional OpenVDB support; external coding agents may transmit prompts, scenes or images under their own policies. No cloud privacy or pricing claims were independently verified. Local use is free under this version's preview license, but GPU time, VRAM, electricity, compilation/storage, external model calls and any optional cloud rendering remain real costs. New programs can compile after setup; a successful default warmup can defer work at its five-minute limit. No cost or speed guarantee is justified by source inspection. [E1, E5, E10]

## Persistence and Recovery

**SDK writes changed materially.** Both writers first complete UUID buffer sidecars, then rename/replace a temporary JSON destination and retire obsolete generated sidecars referenced by the prior document. They reject a destination symlink, use creation modes subject to umask, and preserve existing JSON file permissions. The API explicitly asks callers to serialize saves and buffer reads. An old JSON copy may no longer have its sidecar after another save: copy JSON plus resources for a lasting snapshot. Atomic rename is not a multi-file transaction or proof of power-loss durability. [E7]

The disk cache uses content/identity keys, checksums, advisory locking, temporary publication and eviction. Its write path explicitly omits fsync: incomplete data after power loss can be rejected and regenerated, not treated as a backup. Dedicate the cache directory to Vork. [E11]

Take archives have a stronger explicit publication boundary: the writer appends an index/footer, syncs the archive and uses no-clobber persistence; unfinished queues discard unpublished generations. This does not establish durable recovery for every image sequence, session or simulation state. Session GPU state and progressive exposures are transient. Use new output directories, verify frame completeness, and promote only accepted results; interrupt/restart behavior was not exercised. [E4, E12]

The Unix installer checks release SHA-256 sums, but checksums fetched with the distribution are not independent publisher attestation. It can modify shell PATH configuration. A setup failure leaves the new installation present; do not assume automatic rollback. Archive a known-good version and validate the complete shot before upgrading a production pipeline. [E10]

## Claims, Tests and Maturity

| Source claim/evidence | Assessment |
|---|---|
| Agent-oriented 3D/VFX and motion graphics | Scene/SDK interfaces, retained workers and canvas implementation substantiate the architecture; no agent-success evaluation run. |
| Seven 1080p movies 1.1–2.3× faster than EEVEE | README attributes this to historical build 81ae2b075 and explicitly different quality/timing boundaries; not equal-quality evidence for reviewed HEAD. |
| 2D exports 6–13× faster than Remotion | Vendor reports warm median pairs for logo/chart; the same table reports moving-shadow cards 3.59× slower. Different versions, render settings and delivered bitrates limit generalization. |
| Public release quality | Source includes tests and packaging checks; release archives are built privately, and public registry publication is not a full public build/test pipeline. |

The 2D table compares Vork 0.6.2 or build b27346d15 with Remotion 4.0.547, not this HEAD, and excludes dependencies/authoring/setup. Read these as disclosed vendor measurements, not independently reproduced results. [E1, E13]

Tests present include session/recovery, canvas output/packing, source admission, ranges, media formats, shader failure, SDK serialization and installer/registry checks. Build documentation distinguishes CPU tests from ignored GPU tests requiring explicit opt-in and supported adapters, and states that corpus-dependent unshipped tests are excluded. This is useful transparency, not executed coverage. [E14]

The one observed public workflow is manually dispatched registry publishing with dry-run default, tested-file manifest checks, environment gates and OIDC publishing. Its workflow comment references docs/CI.md, absent in this tree; docs/BUILD.md does explain the private archive build boundary. Anonymous GitHub checks at the reviewed SHA returned zero check runs and zero commit statuses; the aggregate status value was pending, not a passing check. No inference about private CI success is made. [E14–E16]

Metadata observed 2026-12-04 UTC: 2,341 stars, 190 forks, seven open issues/PRs in the aggregate, last push 2026-12-03; latest release v0.8.0. These show activity, not safety or reliability. **Tests run: none.** No dependency vulnerability audit, binary provenance verification, GPU compatibility test, visual comparison or recovery drill was performed. [E16]

## License and Reuse

The copyright holder is Nullframe, Inc. The custom Preview License explicitly says not open source. It allows free use, including internal commercial work, private modifications and unmodified sharing with notices. Distributing modified versions, selling/relicensing Vork and hosting a service where other people submit render jobs require permission. Internal rendering and delivering finished client media are explicitly allowed. This version's rights survive later paid terms; contributions grant broad perpetual relicensing rights. [E17]

Separately licensed dependencies and example assets retain their own terms; NOTICE and provenance/credits must be checked for the specific material reused. No code or assets were extracted here. This is not a default foundation for an open-source fork or public render farm.

## Comparison

| Option | Better fit | Tradeoff against Vork |
|---|---|---|
| [Blender](https://www.blender.org/) / EEVEE / Cycles | Established full 3D production and interchange | Broader ecosystem and headless scripting; Vork offers a compact scene/help surface and retained agent iteration, not demonstrated feature/quality parity. |
| [Remotion](https://www.remotion.dev/) | React/browser-based video and existing web UI skills | Vork avoids the browser for native canvas rendering and adds 3D transport; benchmark wins are workload-specific. Check Remotion's separate commercial terms. |
| [Mitsuba 3](https://github.com/mitsuba-renderer/mitsuba3) | Research and differentiable light transport | Different priorities from agent-authored mixed VFX/video delivery. |
| [Three.js](https://threejs.org/) | Interactive browser graphics | Easier web delivery; not an equivalent offline movie/path-rendering pipeline. |

These are architectural fit comparisons, not new benchmark results. Try Vork where a trusted code-to-preview loop is the main need; prefer established alternatives when production completeness, broad deployment or permissive service rights dominate.

## Self-Hosting / Local Operation Notes

Published support now includes Apple Silicon macOS 15+, recent NVIDIA Vulkan on Windows/Linux, and Linux AMD Vulkan with ray queries and storage buffer arrays (RADV/RDNA3 specifically tested by the project). Intel GPUs remain unsupported. Opt-in CPU Vulkan is documented for Linux; it is slow, macOS CPU mode is unavailable and Windows CPU rendering is unqualified. Do not carry forward the prior review's macOS 26/NVIDIA-only guidance. [E5]

Source builds need Rust 1.96, native tooling/libclang, pinned Slang and companion libraries; Node/npm participates in SDK checks. The current TypeScript package is @voyager-so/vork, not the old @usevoyager name. Linux release requirements include x64/glibc 2.35+; FFmpeg/ffprobe remain relevant. Preserve the distribution's companions/notices, check the exact platform release, and budget for shader warmup. [E1, E7, E14]

Pilot gates: qualify actual GPU/driver and representative glass/fog/text scenes, measure cold and warm complete exports at comparable quality, inspect warnings and final frames, test interruption and snapshot restoration, review outbound behavior, and confirm license fit. Nothing in this review authorizes running untrusted render jobs or proves the hosted cloud product suitable.

## Evidence / Source Map

Source citations are pinned to d76dcca1470eac100820e24a57847fbf44799e46; metadata endpoints are explicitly live.

- **E1:** [README.md](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/README.md).
- **E2:** [Cargo.toml](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/Cargo.toml), [crates/vork-cli/src/main.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-cli/src/main.rs), [crates/vork-scene/src/v2/mod.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-scene/src/v2/mod.rs), [crates/vork-render/Cargo.toml](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-render/Cargo.toml).
- **E3:** [crates/vork-render/src/canvas.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-render/src/canvas.rs), [crates/vork-render/src/canvas_draw.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-render/src/canvas_draw.rs).
- **E4:** [crates/vork-cli/src/session.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-cli/src/session.rs), [crates/vork-cli/src/supervise.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-cli/src/supervise.rs), [crates/vork-cli/src/ask.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-cli/src/ask.rs), [crates/vork-render/src/shot/worker.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-render/src/shot/worker.rs).
- **E5:** [docs/help/fog.md](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/docs/help/fog.md), [docs/help/limits.md](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/docs/help/limits.md), [crates/vork-render/src/install.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-render/src/install.rs), [crates/vork-render/src/passes/path.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-render/src/passes/path.rs), [crates/vork-render/src/raster_admission.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-render/src/raster_admission.rs).
- **E6:** [crates/vork-inputs/src/lib.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-inputs/src/lib.rs), [crates/vork-media/src/revision.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-media/src/revision.rs), [crates/vork-slang/src/lib.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-slang/src/lib.rs).
- **E7:** [packages/ts/src/index.ts](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/packages/ts/src/index.ts), [packages/ts/package.json](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/packages/ts/package.json), [packages/python/vork/__init__.py](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/packages/python/vork/__init__.py).
- **E8:** [crates/vork-cli/src/update_notice.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-cli/src/update_notice.rs).
- **E9:** [crates/moda-assets/src/fetch.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/moda-assets/src/fetch.rs).
- **E10:** [install.sh](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/install.sh), [crates/vork-cli/src/setup_vdb.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-cli/src/setup_vdb.rs).
- **E11:** [crates/vork-render/src/disk_cache.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-render/src/disk_cache.rs).
- **E12:** [crates/vork-take/src/lib.rs](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-take/src/lib.rs).
- **E13:** [benchmarks/RESULTS.md](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/benchmarks/RESULTS.md), [benchmarks/2d-export.md](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/benchmarks/2d-export.md).
- **E14:** [docs/BUILD.md](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/docs/BUILD.md), [crates/vork-cli/tests](https://github.com/voyager-so/vork/tree/d76dcca1470eac100820e24a57847fbf44799e46/crates/vork-cli/tests), [packages/ts/test](https://github.com/voyager-so/vork/tree/d76dcca1470eac100820e24a57847fbf44799e46/packages/ts/test).
- **E15:** [.github/workflows/registry-publish.yml](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/.github/workflows/registry-publish.yml).
- **E16:** [Repository metadata](https://api.github.com/repos/voyager-so/vork), [releases](https://github.com/voyager-so/vork/releases), [check runs](https://api.github.com/repos/voyager-so/vork/commits/d76dcca1470eac100820e24a57847fbf44799e46/check-runs), [commit statuses](https://api.github.com/repos/voyager-so/vork/commits/d76dcca1470eac100820e24a57847fbf44799e46/status) (live, observed 2026-12-04 UTC).
- **E17:** [LICENSE](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/LICENSE), [NOTICE](https://github.com/voyager-so/vork/blob/d76dcca1470eac100820e24a57847fbf44799e46/NOTICE).

---

**Attribution:** voyager-so/vork / Nullframe, Inc.; custom vork Preview License, with separately licensed dependencies and assets. Independent analysis, not legal advice or endorsement.
