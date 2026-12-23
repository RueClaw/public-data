# Autobrane (MLTQ/Autobrane)

**Repo:** https://github.com/MLTQ/Autobrane

**License:** MIT; dependencies, Qt distribution and model weights require separate checks.

**Reviewed:** 2026-12-23 (UTC)

**Revision:** 84c54ae72b2a66507fc076871d4ee6c20848beb9 (2026-12-23T06:33:14Z). Scope: manifests, backend interfaces/adapters, interpretation engines, HTTP services, coordinator, tests, configuration and Studio structure.

**Release:** v0.1.0, published 2026-12-22T21:00:15Z; tag resolves to 3385eaaaf736ac8de0b7ea1763b429dca08014a8, not reviewed HEAD. Binary packs were not downloaded or validated.

**Verification:** Static only. No upstream installation, compilation, tests, inference, models, datasets, GPU access or service probes.

**Stack:** C++20, CUDA, cuBLAS/cuSOLVER, Qt6 Quick, cpp-httplib, SQLite, libcurl, OpenSSL, yaml-cpp.

## Verdict

⚠️ **Interesting research workstation, not a validated thought reader or deployment-ready service.** There is substantive projection, alignment, intervention and control machinery—not merely a visualization mockup. But fitted-bank agreement is not independent generalization, a labeled activation is not an established thought, and intervention thresholds do not establish a faithful causal explanation. Treat the daemon as a privileged single-user local research process, not a multi-user API.

## What It Is

Autobrane combines native inference adapters with a Qt observatory, activation capture, shared concept maps, branching generation sessions and intervention lenses. Integration is its distinctive contribution: the same process generates text, captures internal states, fits representations and displays trajectories. That convenience couples a large experimental surface to model loading and persistence. The README's seven-family support and 24 GB GPU / 48–64 GB RAM baseline are upstream claims, not compatibility or capacity measurements from this review. [README](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/README.md), [configuration](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/config/autobrane.example.yaml).

## Stack and architecture

| Layer | Implementation and boundary |
|---|---|
| Inference | Seven conditional registry entries and per-family custom runtimes, not a universal checkpoint loader. |
| Interpretation | CUDA/cuSOLVER fitting; concept banks, per-depth maps, alignment and intervention services. |
| Serving | cpp-httplib master and optional legacy listeners; shared coordinator/execution locks. |
| Desktop | Separate Qt6 Quick Studio project and packaging scripts. |
| Storage/egress | Sessions, concept libraries and steering files; native Hugging Face downloads and credential lookup. |

Evidence: [build](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/CMakeLists.txt), [registry](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/models/builtin_backends.cpp), [interface](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/include/autobrane/backend.h), [Studio](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/studio/autobrane.pro), [dependencies](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/cmake/Dependencies.cmake).

## Key findings

### 1. Real fitting; the map is not ground truth

Xenobrane computes neighbor graphs across candidate depths, chooses depths through a two-pass cross-model agreement sweep, computes top principal components, aligns them with generalized orthogonal Procrustes, and fits per-depth maps into the consensus. It records CKA, neighborhood overlap, variance captured and spherical layout fidelity. These are useful diagnostics, particularly because a low-dimensional display can distort the representation. [Builder](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/interp/xenobrane_engine.cu#L1080-L1270).

Its “LOFO” sweep excludes the current model from the comparison average, but uses the supplied concept rows for depth selection and subsequent fitting/reporting. It is not an untouched concept test set or unseen-family transfer evaluation. Reading those metrics as generalization accuracy would conflate selection and evaluation. Reserve prompts, concept families and models before selection and report untouched-set error without refitting before claiming transfer. [Selection/reporting](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/interp/xenobrane_engine.cu#L1114-L1268).

### 2. Held-out labels have useful but narrow controls

The concept service deduplicates exact formatted excerpts, separates strongest-first description positives from held-out positives, adds silent negatives, and compares AUROC with a different-description control. This is real evaluation logic. But it splits excerpts, not explicitly conversations/documents or semantic families; related contexts may cross the partition. The same backend generates descriptions and judges whether they fit excerpts. The score therefore evaluates a model-mediated description discriminator on selected examples, not independently established semantics. Small sample counts can proceed, and this path does not supply uncertainty estimates or independent replication. [Split](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/concept_library_service.cpp#L1075-L1115), [judging](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/concept_library_service.cpp#L1140-L1270), [thresholds](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/interp/nonverbal_engine.cu#L1287-L1298).

### 3. Causal controls exist; “verified” and “KL” need qualification

Thought Chain performs patched-forward interventions and constructs an orthogonal random-direction control. The control switches between scaled directional removal and a single-layer additive delta when the random projection is small. Its edge criterion compares geometry-adjusted effects with absolute and relative thresholds. These are local intervention tests, but the branches are not identical interventions, and a threshold is not a confidence interval or complete circuit explanation. “2×” here is an effect-size comparison, not evidence of two independent control replications. [Control](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/causal_lens_service.cpp#L1735-L1768), [edge criterion](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/causal_lens_service.cpp#L1858-L1878).

Concept knockout verification separately stores absolute sequence-NLL differences in fields named causal_kl_delta and control_kl_delta; when unavailable or negligible, it falls back to token divergence. Neither is exact full-distribution KL. The causal_verified flag is a heuristic effect threshold and ratio. Exported metric names need that caveat. No steering or model-safety bypass procedure is provided here. [Metric fallback](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/concept_library_service.cpp#L1452-L1497).

**Worked failure:** a label scores well on nearby excerpts, appears in a shared map, and an intervention changes the next token. This supports a local association plus an intervention effect under the protocol—not that the model “thought” the label, that all relevant directions survive projection, or that the explanation transfers to new prompts/models.

### 4. “0 B VRAM” is not an enforced postcondition

The coordinator serializes swaps, cancels generation when configured, unloads the previous backend, refreshes hardware information and attempts cleanup after load failure. However, verify_zero_vram_after_unload synchronizes devices, optionally waits and refreshes telemetry; it does not assert zero allocations, compare a clean baseline or reject residual memory. CUDA return values in this helper are not consistently enforced. Failed replacement does not automatically restore the old model. Treat “0 B” as intended ownership discipline, not a measured recovery guarantee. [Coordinator](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/vram_coordinator.cpp#L78-L233).

The benchmark CLI performs one generation and prints prefill/decode rates. It is not a repeated, warmed-up comparative benchmark recording checkpoint hashes, hardware/software versions and uncertainty. The advertised baseline does not establish that every family/context fits or achieves particular throughput. [Benchmark](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/apps/bench/main.cpp).

### 5. Local trust is the HTTP security boundary

The example binds loopback. Route registration sets wildcard CORS and permits the Authorization header name, but no corresponding request-authentication or role check was found in the reviewed server. Routes include configuration changes, load/unload, setup/downloads, adapters, sessions and persistent steering. Legacy model-pinned listeners register the broad route set too; pinning is not authorization. CORS is not authentication. Browser reachability depends on browser/network policy; no attack or probe was attempted. [Headers](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/server.cpp#L406-L412), [routes](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/server.cpp), [listeners](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/server.cpp#L3771-L3808), [default](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/config/autobrane.example.yaml#L1-L24).

Keep it loopback-only under a low-privilege account with nonsensitive research inputs. Do not expose it to a LAN/Internet without a separately audited access-control boundary. Restrict downloads and storage permissions. The native downloader contacts Hugging Face, follows redirects and resolves credentials from an explicit token, environment or standard token file: offline inference does not imply offline setup. Sessions, exemplars and steering persist, so local-only does not mean ephemeral. [Downloader](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/setup/hf_downloader.cpp#L90-L156), [sessions](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/loom_service.cpp#L795-L805), [concept persistence](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/concept_library_service.cpp), [steering](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/serve/steering_store.cpp#L369-L410).

## Maturity and reproducibility

Seven build-conditional families are registered: qwen4, nemochonk, deepseek_v4, muse_glimmer, inkling, braid and nemotron_cascade. Adapter implementations and several patched-forward overrides exist; this does not verify checkpoint availability, tokenizer parity, numerical equivalence or feature parity. The base interface permits an unsupported patched-forward result. External model identities and weight licenses were not independently validated. [Registry](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/models/builtin_backends.cpp), [interface](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/include/autobrane/backend.h#L90-L135).

Top-level CMake requires CUDA. Linux assumptions appear in hardware discovery and documented packaging. Default CUDA architecture is 89; 120a feature defines are conditional, so mixed-architecture builds deserve specific checking. Eight engine test targets cover coordinator, interpretation, concepts, Loom, causal and family-specific oracle/LoRA behavior. No .github workflow files were present in the checkout. Test registration is not a passing CI matrix; none was run here. [Build](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/CMakeLists.txt), [tests](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/tests/CMakeLists.txt), [hardware](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/src/core/hardware_probe.cpp).

At retrieval GitHub reported 16 stars, 2 forks, 0 open issues and last push 2026-12-23T06:33:15Z. The single listed release v0.1.0 offers a five-model consensus pack and individual packs, not a demonstrated seven-family evaluation matrix. Popularity and downloadable packs are not validation. [Metadata](https://api.github.com/repos/MLTQ/Autobrane), [release](https://github.com/MLTQ/Autobrane/releases/tag/v0.1.0).

## License and reuse

Root MIT permits reuse with its notice. Vendored libraries carry separate notices: cpp-httplib, nlohmann JSON, utf8proc, spdlog, llama-derived Jinja, stb and libwebp (including patent terms). System dependencies and Qt have separate obligations. Repository MIT does not relicense weights, gated-model terms or derived pack provenance. Verify exact model cards and redistribution terms before shipping binaries or packs. This is not a complete license audit and redistributes no upstream implementation or packs. [MIT](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/LICENSE), [vendored dependencies](https://github.com/MLTQ/Autobrane/blob/84c54ae72b2a66507fc076871d4ee6c20848beb9/third_party/CMakeLists.txt), [notices](https://github.com/MLTQ/Autobrane/tree/84c54ae72b2a66507fc076871d4ee6c20848beb9/third_party).

## Comparison and operational fit

- **Autobrane:** investigate for an integrated native CUDA/Qt activation observatory; budget for backend-specific validation and local-trust operation.
- **TransformerLens:** consider a Python interpretability-library workflow when explicit experiments/hooks matter more than a native desktop. This is not a compatibility claim. [Official project](https://github.com/TransformerLensOrg/TransformerLens).
- **llama.cpp:** consider a C/C++ inference workflow when inference, rather than this observatory, is the main requirement. It is not a replacement for this analysis UI. [Official project](https://github.com/ggml-org/llama.cpp).

**First bounded experiment (proposed, not executed):** use innocuous independently held-out prompts and one legally obtained supported checkpoint. Fix revisions/seeds; compare fitted-bank and untouched-set scores, repeat local interventions with multiple controls, and measure unload memory against a process baseline. Expected observation: fitted-bank agreement may exceed untouched-set agreement, and intervention effects may vary by prompt. That delimits usefulness rather than proving a semantic ontology. Do not use sensitive inputs or expose the daemon.

## Verification limits

Targeted static review, not a security audit, numerical proof or replication study. Public metadata and tag identity were checked; release assets, datasets and weights were not acquired separately. No upstream code was executed. Citations pin the reviewed commit except explicitly live metadata, release and alternative links. The companion guide is an original illustration, not an Autobrane run or benchmark.

**Attribution:** MLTQ / Autobrane, MIT. Independent analysis and illustrative guide.
